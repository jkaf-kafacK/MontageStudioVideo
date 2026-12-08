"""Opérations sur un clip de la timeline : lecture à l'envers, arrêt sur image, rotation et miroir.

Champs d'un clip (projet JSON, éditeur vidéo) :
  "reverse": true            le clip est lu à l'envers (image et son)
  "freeze": true             arrêt sur image : l'image du fichier au temps "start" reste affichée "duration" secondes
  "rotate": 0/90/180/270     rotation dans le sens des aiguilles d'une montre (avant le recadrage)
  "flip_h", "flip_v": true   miroir horizontal / vertical (après la rotation)

La lecture à l'envers et l'arrêt sur image passent par des fichiers préparés une fois, gardés dans le cache privé :
  * à l'envers : le passage gardé est inversé par morceaux de quelques secondes (le filtre « reverse » de FFmpeg garde
    toutes les images en mémoire : un clip long d'un seul coup saturerait la mémoire), puis les morceaux sont recollés
    du dernier au premier ;
  * arrêt sur image : l'image est extraite en PNG (sans perte).
"""
from __future__ import annotations

import hashlib
import math
from pathlib import Path

from PIL import Image

from . import ff, paths

CHUNK = 4.0                                 # durée des morceaux inversés (s) : mémoire bornée, même pour un long clip
ROTATIONS = (0, 90, 180, 270)


def _key(*parts) -> str:
    return hashlib.sha1(repr(parts).encode()).hexdigest()[:24]


def _stamp(path: str) -> tuple:
    st = Path(path).stat()
    return (str(Path(path).resolve()), st.st_mtime_ns, st.st_size)


def _cache(sub: str) -> Path:
    d = paths.CACHE_DIR / sub
    d.mkdir(parents=True, exist_ok=True)
    return d


def orientation(c: dict) -> dict:
    """Rotation (0, 90, 180, 270) et miroirs d'un clip, valeurs sûres."""
    try:
        r = int(round(float(c.get("rotate") or 0) / 90)) * 90 % 360
    except (TypeError, ValueError):
        r = 0
    return {"rotate": r, "flip_h": bool(c.get("flip_h")), "flip_v": bool(c.get("flip_v"))}


def orient_filter(seg: dict) -> str:
    """Filtres FFmpeg de la rotation puis des miroirs (« ,transpose=1,hflip »), vide si rien à faire."""
    r = seg.get("rotate") or 0
    f = {90: ["transpose=1"], 180: ["hflip", "vflip"], 270: ["transpose=2"]}.get(r, [])
    if seg.get("flip_h"):
        f.append("hflip")
    if seg.get("flip_v"):
        f.append("vflip")
    return "".join("," + x for x in f)


def orient_image(img: Image.Image, seg: dict) -> Image.Image:
    """Même rotation et mêmes miroirs pour une image fixe (Pillow)."""
    r = seg.get("rotate") or 0
    if r == 90:
        img = img.transpose(Image.Transpose.ROTATE_270)          # Pillow tourne dans le sens inverse
    elif r == 180:
        img = img.transpose(Image.Transpose.ROTATE_180)
    elif r == 270:
        img = img.transpose(Image.Transpose.ROTATE_90)
    if seg.get("flip_h"):
        img = img.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    if seg.get("flip_v"):
        img = img.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    return img


def freeze_frame(path: str, t: float) -> Path:
    """Image du fichier au temps t (PNG, gardée en cache)."""
    info = ff.probe(path)
    t = max(0.0, min(float(t or 0), max(0.0, (info.duration or 0) - 0.05)))
    out = _cache("arrets") / f"{_key(_stamp(path), round(t, 3))}.png"
    if not out.exists():
        part = out.with_suffix(".part.png")
        ff.run_ffmpeg(["-ss", f"{t:.3f}", "-i", str(path), "-frames:v", "1", "-update", "1", str(part)])
        part.replace(out)
    return out


def reversed_source(path: str, start: float, end: float, has_audio: bool, log: list | None = None) -> Path:
    """Passage [start, end] du fichier lu à l'envers (image et son), dans un fichier de travail gardé en cache."""
    out = _cache("inverses") / f"{_key(_stamp(path), round(start, 3), round(end, 3))}.mkv"
    if out.exists():
        return out
    work = out.with_suffix(".parts")
    work.mkdir(exist_ok=True)
    n = max(1, math.ceil((end - start) / CHUNK - 1e-6))
    pieces = []
    for k in range(n - 1, -1, -1):                              # du dernier morceau au premier
        a = start + k * CHUNK
        d = min(CHUNK, end - a)
        if d < 0.02:
            continue
        piece = work / f"{k:05d}.mkv"
        audio = ["-map", "0:a:0", "-af", "areverse", "-c:a", "pcm_s16le", "-ar", "48000"] if has_audio else ["-an"]
        ff.run_ffmpeg(["-ss", f"{a:.3f}", "-t", f"{d:.3f}", "-i", str(path), "-map", "0:v:0", "-vf", "reverse",
                       *ff.x264_args(["-preset", "veryfast", "-crf", "16"]), "-pix_fmt", "yuv420p", *audio,
                       str(piece)], log=log)
        pieces.append(piece)
    lst = work / "liste.txt"
    lst.write_text("".join("file '" + p.resolve().as_posix().replace("'", "'\\''") + "'\n" for p in pieces),
                   encoding="utf-8")
    part = out.with_suffix(".part.mkv")
    ff.run_ffmpeg(["-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(part)], log=log)
    part.replace(out)
    for p in [*pieces, lst]:
        p.unlink(missing_ok=True)
    work.rmdir()
    return out
