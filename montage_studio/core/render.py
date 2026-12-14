"""Moteur de rendu : transforme un projet (dict JSON) en vidéo MP4.

Pipeline en 3 étapes :
  1. chaque segment (extrait vidéo ou image) est normalisé : coupe, vitesse, cadrage,
     fps, audio stéréo 48 kHz  -> fichiers intermédiaires identiques en format ;
  2. assemblage : concaténation ou transitions (xfade + acrossfade) ;
  0. intro et fin (scènes animées) fabriquées au format du projet et ajoutées à la timeline ;
  3. finition : effets spéciaux, calques (incrustations, stickers, textes animés), titre, sous-titres, logo, fondus, voix off,
     musique (fichier ou générée à la durée exacte) avec ducking,
     normalisation du volume (-14 LUFS, cible YouTube), encodage final.
"""
from __future__ import annotations

import copy
import json
import re
import shutil
import tempfile
import time
from pathlib import Path
from typing import Callable, Optional

from . import speedcurve  # noqa: E402  (courbes de vitesse des clips)
from . import clipops, colour, denoise, effects, ff, keyframes, layers, loudness, luts, reframe, rhythm, sfx, subanim, subs, voices
from .i18n import _
from .textimg import DEFAULT_STYLE, blank, render_text
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter, ImageOps
from .tools import detect_speech_ranges, extract_audio

BASE_DIR = Path(__file__).resolve().parent.parent
from .paths import CACHE_DIR  # noqa: E402

FORMATS = {
    "9:16": (1080, 1920),
    "16:9": (1920, 1080),
    "1:1": (1080, 1080),
    "4:5": (1080, 1350),
}

TRANSITIONS = {
    "aucune": None,
    "fondu enchaîné": "fade",
    "fondu au noir": "fadeblack",
    "dissolution": "dissolve",
    "glissement gauche": "slideleft",
    "glissement haut": "slideup",
    "balayage": "wipeleft",
    "zoom": "zoomin",
    "cercle": "circleopen",
}

QUALITY = {
    "aperçu": {"scale": 0.5, "inter": ["-preset", "ultrafast", "-crf", "26"],
               "final": ["-preset", "ultrafast", "-crf", "28"], "abr": "128k"},
    "standard": {"scale": 1.0, "inter": ["-preset", "veryfast", "-crf", "18"],
                 "final": ["-preset", "fast", "-crf", "21"], "abr": "160k"},
    "haute": {"scale": 1.0, "inter": ["-preset", "veryfast", "-crf", "16"],
              "final": ["-preset", "medium", "-crf", "18"], "abr": "192k"},
    # FilCutPush Pro avec licence active (core/licence.py) : 2160 px sur le petit côté (3840 × 2160 en 16:9)
    "4K": {"scale": 2.0, "inter": ["-preset", "veryfast", "-crf", "16"],
           "final": ["-preset", "medium", "-crf", "18"], "abr": "192k"},
}
PRO_QUALITY = {"4K": "4k"}      # qualité -> extra de la version pro qu'elle demande

# Mouvement des images fixes. « Ken Burns » alterne quatre trajets (zoom + déplacement) d'une image à l'autre.
MOTIONS = ["aucun", "zoom avant", "zoom arrière", "panoramique vers la droite", "panoramique vers la gauche",
           "Ken Burns"]
KEN_BURNS = [   # (zoom début, zoom fin, point visé au début (x, y), point visé à la fin (x, y)), 0 = gauche/haut
    (1.0, 1.22, (0.5, 0.5), (0.75, 0.35)),
    (1.22, 1.0, (0.25, 0.65), (0.5, 0.5)),
    (1.0, 1.22, (0.5, 0.5), (0.25, 0.3)),
    (1.22, 1.04, (0.8, 0.7), (0.4, 0.45)),
]
PAN_ZOOM = 1.18   # agrandissement pendant un panoramique (marge pour se déplacer)

ENCODERS = {
    "cpu (x264)": None,
    "nvidia (nvenc)": ["-c:v", "h264_nvenc", "-preset", "p5", "-rc", "vbr", "-cq", "21", "-b:v", "0"],
    "apple (videotoolbox)": ["-c:v", "h264_videotoolbox", "-b:v", "12M"],
    "intel (quicksync)": ["-c:v", "h264_qsv", "-global_quality", "21"],
}

FACE = "suivre le visage"   # rogner, en gardant le visage principal dans le cadre (voir core/reframe.py)
FITS = ["flou", "rogner", "bandes", "cadre", FACE]   # « cadre » : le clip dans un rectangle, voir parse_frame

DEFAULT_PROJECT = {
    "name": "projet",
    "format": "9:16",
    "fit": "flou",                     # rogner | flou | bandes | cadre ; un clip peut avoir le sien (clé "fit")
    "background": "#000000",           # couleur autour du clip en mode bandes ou cadre
    "fps": 30,
    "quality": "haute",
    "encoder": "cpu (x264)",
    "clips": [],                       # voir _expand_clips
    "transition": {"type": "aucune", "duration": 0.4},
    "fade_in": 0.0,
    "fade_out": 0.0,
    "remove_silence": {"enabled": False, "threshold_db": -35, "min_silence": 0.45, "padding": 0.12},
    "normalize_audio": True,
    # normalisation : « simple » (loudnorm, une passe) ou « deux passes » (FilCutPush Pro, sans pompage, voir
    # core/loudness.py) ; cible −14 LUFS (YouTube) ou −16 LUFS (parole)
    "loudness": {"mode": "simple", "target": -14},
    "denoise": "aucune",              # réduction du bruit du son des clips : aucune | légère | forte (voix)
    "image_duration": 3.0,
    "image_zoom": "zoom avant",        # voir MOTIONS ; une image peut avoir son propre mouvement (clip "zoom")
    "fit_images_to_voiceover": False,
    "voiceover": {"path": "", "volume": 1.0, "offset": 0.0},
    "music": {"path": "", "volume": 0.18, "ducking": True,
              "auto": "aucune"},           # musique générée si aucun fichier : voir core/music.py
    "intro": {"enabled": False},       # scène animée d'ouverture (voir core/scenes.py)
    "outro": {"enabled": False},       # scène animée de fin
    "title": {"text": "", "start": 0.0, "end": 3.0,
              "style": {"size": 96, "position": 0.18, "box": True, "uppercase": True}},
    # source « traduction » (FilCutPush Pro) : le texte traduit (translation) est calé sur la voix, dite dans la
    # langue « language » (voir core/traduction.py)
    "subtitles": {"source": "aucun", "script": "", "srt_path": "", "translation": "", "max_words": 3,
                  "karaoke": True, "animation": "aucune", "language": "fr", "whisper_model": "small",
                  "style": {}},
    "captions": [],                    # sous-titres de la timeline (source "liste"), voir core/autocaptions.py
    "voices": [],                      # voix enregistrées au micro {"path", "start", "end", "skip", "volume"}, voir core/voices.py
    "logo": {"path": "", "position": "haut droite", "size": 0.14, "opacity": 0.9},
    "lut": {"name": "aucun", "intensity": 1.0},   # filtre couleur LUT sur toute la vidéo (voir core/luts.py)
    "adjust": {},                      # réglages couleur de toute la vidéo (voir core/colour.py) ; aussi par clip
    "overlays": [],                    # incrustations image/vidéo, voir core/layers.py
    "texts": [],                       # textes animés, voir core/layers.py
    "effects": [],                     # effets spéciaux sur un passage (secousse, zoom, flash…), voir core/effects.py
    "sfx": [],                         # effets sonores {"path", "start", "volume"}, voir core/sfx.py
    # montage au rythme et coupes animées, calculés au rendu (voir core/rhythm.py)
    "beat_sync": {"effect": "aucun", "every": 2, "intensity": 0.5, "images": False},
    "on_cuts": {"effect": "aucun", "sound": "aucun", "intensity": 0.5, "volume": 0.8},
    # Voix off générée automatiquement en production en série (voir core/voice.py)
    "tts": {"enabled": False, "provider": "piper", "voice": "Pierre — homme, français",
            "model": "eleven_multilingual_v2", "speed": 1.0, "pitch": 0.0},
}

Progress = Optional[Callable[[float, str], None]]


def merge_defaults(project: dict) -> dict:
    """Complète un projet partiel avec les valeurs par défaut (fusion récursive)."""
    def deep(base, over):
        out = copy.deepcopy(base)
        for k, v in (over or {}).items():
            if isinstance(v, dict) and isinstance(out.get(k), dict):
                out[k] = deep(out[k], v)
            else:
                out[k] = v
        return out
    return deep(DEFAULT_PROJECT, project)


def load_project(path: str | Path) -> dict:
    return merge_defaults(json.loads(Path(path).read_text(encoding="utf-8")))


def save_project(project: dict, path: str | Path) -> str:
    Path(path).write_text(json.dumps(project, ensure_ascii=False, indent=2), encoding="utf-8")
    return str(path)


# --------------------------------------------------------------------------- utilitaires

def _even(x: float) -> int:
    return max(2, int(round(x / 2)) * 2)


def _f(x) -> float:
    try:
        return float(x)
    except (TypeError, ValueError):
        return 0.0


def _atempo_chain(speed: float) -> str:
    parts, s = [], speed
    while s > 2.0:
        parts.append("atempo=2.0")
        s /= 2.0
    while s < 0.5:
        parts.append("atempo=0.5")
        s /= 0.5
    parts.append(f"atempo={s:.4f}")
    return ",".join(parts)


MIN_FRAME = 5.0   # côté minimal d'un cadre, en % de l'image


def parse_frame(value) -> Optional[tuple[float, float, float, float]]:
    """Rectangle du mode « cadre » : coin haut gauche (x, y), largeur et hauteur, en % de l'image.

    Accepte {"x", "y", "largeur", "hauteur"}, une liste [x, y, l, h] ou un texte « 40/20/60/60 ».
    Renvoie des fractions (0-1), le rectangle étant ramené dans l'image. None s'il n'y a pas de cadre.
    """
    if value is None:
        return None
    if isinstance(value, dict):
        vals = [value.get(k) for k in ("x", "y", "largeur", "hauteur")]
    elif isinstance(value, (list, tuple)):
        vals = list(value)
    else:
        txt = str(value).strip()
        if not txt or txt.lower() == "nan":
            return None
        vals = [x.replace(",", ".") for x in re.split(r"[;/|\s]+", txt) if x]
    if len(vals) != 4:
        raise ValueError(_("Cadre invalide : « {v} » (attendu : x/y/largeur/hauteur en %, ex. 40/20/60/60)", v=value))
    x, y = (min(100 - MIN_FRAME, max(0.0, _f(v))) for v in vals[:2])
    w = min(100 - x, max(MIN_FRAME, _f(vals[2])))
    h = min(100 - y, max(MIN_FRAME, _f(vals[3])))
    return tuple(round(v / 100, 4) for v in (x, y, w, h))


def _frame_box(frame, W: int, H: int) -> tuple[int, int, int, int]:
    """Rectangle en pixels (x, y, largeur, hauteur), tout pair (exigé par H.264) et dans l'image."""
    fx, fy, fw, fh = frame or (0.0, 0.0, 1.0, 1.0)
    x, y = int(W * fx) // 2 * 2, int(H * fy) // 2 * 2
    return x, y, min(_even(W * fw), (W - x) // 2 * 2), min(_even(H * fh), (H - y) // 2 * 2)


def _ffmpeg_color(color: str) -> str:
    """Couleur pour FFmpeg ; le noir garde son nom, pour que les commandes d'avant restent identiques."""
    c = layers.norm_color(color)
    return "black" if c.upper() == "#000000" else "0x" + c.lstrip("#")[:6]


def _fit(inp: str, out: str, W: int, H: int, mode: str, cx: float = 0.5, cy: float = 0.5,
         frame=None, background: str = "#000000") -> str:
    if mode in ("rogner", FACE):          # suivre le visage sans visage trouvé : rogner au centre
        return (f"[{inp}]scale={W}:{H}:force_original_aspect_ratio=increase,"
                f"crop={W}:{H}:(iw-{W})*{cx:.3f}:(ih-{H})*{cy:.3f}[{out}]")
    if mode == "bandes":
        return (f"[{inp}]scale={W}:{H}:force_original_aspect_ratio=decrease:force_divisible_by=2,"
                f"pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:color={_ffmpeg_color(background)}[{out}]")
    if mode == "cadre":   # le clip entier dans le rectangle, centré, le reste de l'image de la couleur du fond
        x, y, w, h = _frame_box(frame, W, H)
        return (f"[{inp}]scale={w}:{h}:force_original_aspect_ratio=decrease:force_divisible_by=2,"
                f"pad={W}:{H}:{x}+({w}-iw)/2:{y}+({h}-ih)/2:color={_ffmpeg_color(background)}[{out}]")
    w4, h4 = _even(W / 4), _even(H / 4)
    return (f"[{inp}]split=2[{out}b0][{out}f0];"
            f"[{out}b0]scale={w4}:{h4}:force_original_aspect_ratio=increase,crop={w4}:{h4},"
            f"gblur=sigma=10,lutyuv=y='clip(val-15,minval,maxval)',scale={W}:{H}[{out}bg];"
            f"[{out}f0]scale={W}:{H}:force_original_aspect_ratio=decrease:force_divisible_by=2[{out}fg];"
            f"[{out}bg][{out}fg]overlay=(W-w)/2:(H-h)/2[{out}]")


def _centering(face: tuple[float, float], iw: int, ih: int, W: int, H: int) -> tuple[float, float]:
    """Réglage « centering » de ImageOps.fit qui place le visage (fractions de l'image) au centre du cadre."""
    k = max(W / iw, H / ih)
    cw, ch = W / k, H / k                    # taille du cadre dans l'image d'origine
    cx = 0.5 if iw - cw < 1 else (face[0] * iw - cw / 2) / (iw - cw)
    cy = 0.5 if ih - ch < 1 else (face[1] * ih - ch / 2) / (ih - ch)
    return min(1.0, max(0.0, cx)), min(1.0, max(0.0, cy))


MAX_CROP = 0.45   # on ne retire jamais plus de 45 % d'un côté (il reste toujours au moins 10 % de l'image)


def parse_crop(value) -> Optional[dict]:
    """Recadrage d'un extrait : pourcentage retiré de chaque bord, {"left", "top", "right", "bottom"}.

    Accepte un dict, une liste [g, h, d, b] ou un texte « 10/0/10/5 » (aussi « 10;0;10;5 » ou « 10 0 10 5 »).
    Renvoie None s'il n'y a rien à retirer.
    """
    if value is None:
        return None
    if isinstance(value, dict):
        vals = [value.get(k, 0) for k in ("left", "top", "right", "bottom")]
    elif isinstance(value, (list, tuple)):
        vals = list(value)
    else:
        txt = str(value).strip()
        if not txt or txt.lower() == "nan":
            return None
        parts = [x for x in re.split(r"[;/|\s]+", txt) if x]
        if len(parts) != 4:
            parts = [x for x in txt.split(",") if x.strip()]
        vals = [x.replace(",", ".") for x in parts]
    if len(vals) != 4:
        raise ValueError(_("Recadrage invalide : « {v} » (attendu : gauche/haut/droite/bas en %, ex. 10/0/10/0)",
                           v=value))
    nums = [min(MAX_CROP * 100, max(0.0, _f(v))) for v in vals]
    if not any(nums):
        return None
    return dict(zip(("left", "top", "right", "bottom"), (round(v, 2) for v in nums)))


def crop_text(crop: Optional[dict]) -> str:
    """{"left": 10, ...} -> « 10/0/10/5 » (affichage dans la timeline)."""
    c = parse_crop(crop)
    if not c:
        return ""
    return "/".join(f"{c[k]:g}" for k in ("left", "top", "right", "bottom"))


def _crop_fractions(crop) -> Optional[tuple[float, float, float, float]]:
    c = parse_crop(crop)
    return tuple(c[k] / 100 for k in ("left", "top", "right", "bottom")) if c else None


def fit_image(path: str, W: int, H: int, mode: str, cx: float = 0.5, cy: float = 0.5,
              crop=None, frame=None, background: str = "#000000", orient: dict | None = None) -> Image.Image:
    """Cadre une image fixe au format W×H (rogner, bandes, fond flou ou cadre), après rotation, miroirs
    (orient, voir core/clipops.py) et recadrage éventuels."""
    img = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    if orient:
        img = clipops.orient_image(img, orient)
    fr = _crop_fractions(crop)
    if fr:
        l, t, r, b = fr
        img = img.crop((round(img.width * l), round(img.height * t),
                        round(img.width * (1 - r)), round(img.height * (1 - b))))
    if mode == FACE and not fr and not reframe.problem():
        face = reframe.detect_image(np.asarray(img)[:, :, ::-1])     # BGR
        if face:
            cx, cy = _centering(face, img.width, img.height, W, H)
    if mode in ("rogner", FACE):
        return ImageOps.fit(img, (W, H), Image.LANCZOS, centering=(cx, cy))
    if mode == "cadre":
        x, y, w, h = _frame_box(frame, W, H)
        fg = ImageOps.contain(img, (w, h), Image.LANCZOS)
        bg = Image.new("RGB", (W, H), layers.norm_color(background))
        bg.paste(fg, (x + (w - fg.width) // 2, y + (h - fg.height) // 2))
        return bg
    fg = ImageOps.contain(img, (W, H), Image.LANCZOS)
    if mode == "bandes":
        bg = Image.new("RGB", (W, H), layers.norm_color(background))
    else:
        bg = ImageOps.fit(img, (max(2, W // 8), max(2, H // 8)), Image.BILINEAR)
        bg = bg.filter(ImageFilter.GaussianBlur(3)).resize((W, H), Image.BILINEAR)
        bg = ImageEnhance.Brightness(bg).enhance(0.8)
    bg.paste(fg, ((W - fg.width) // 2, (H - fg.height) // 2))
    return bg


def _concat_path(p: Path) -> str:
    return "'" + p.resolve().as_posix().replace("'", "'\\''") + "'"


# --------------------------------------------------------------------------- étape 0 : segments

def _expand_clips(p: dict, log: list) -> list[dict]:
    segs = []
    rs = p["remove_silence"]
    n_img = 0
    for c in p["clips"]:
        path = str(c.get("path") or "").strip()
        if not path:
            continue
        info = ff.probe(path)
        # cadrage propre au clip (sinon celui du projet) et rectangle du mode « cadre »
        own = {"fit": layers.norm_choice(c.get("fit"), FITS, ""), "frame": parse_frame(c.get("frame")),
               "keyframes": keyframes.norm_text(c.get("keyframes")), **clipops.orientation(c),
               "adjust": colour.norm(c.get("adjust"))}   # réglages couleur du clip
        if info.kind == "video" and c.get("freeze"):    # arrêt sur image : l'image au temps « start », figée
            segs.append({"type": "image", "path": str(clipops.freeze_frame(path, _f(c.get("start")))), **own,
                         "freeze": True, "dur": max(0.1, _f(c.get("duration")) or 2.0),
                         "zoom": layers.norm_choice(c.get("zoom"), MOTIONS, "aucun"), "kb": 0,
                         "crop_x": _f(c.get("crop_x", 0.5)), "crop_y": _f(c.get("crop_y", 0.5)),
                         "crop": parse_crop(c.get("crop"))})
            continue
        if info.kind == "image":
            segs.append({"type": "image", "path": path, **own,
                         "dur": _f(c.get("duration")) or _f(p["image_duration"]) or 3.0,
                         "zoom": layers.norm_choice(c.get("zoom"), MOTIONS, "")
                                 or layers.norm_choice(p.get("image_zoom"), MOTIONS, "aucun"),
                         "kb": n_img,   # rang de l'image : choisit le trajet Ken Burns
                         "crop_x": _f(c.get("crop_x", 0.5)), "crop_y": _f(c.get("crop_y", 0.5)),
                         "crop": parse_crop(c.get("crop"))})
            n_img += 1
        elif info.kind == "video":
            s = max(0.0, _f(c.get("start")))
            e = _f(c.get("end")) or info.duration
            e = min(e, info.duration) if info.duration else e
            if e - s < 0.05:
                log.append(_("⚠ Segment ignoré (durée nulle) : {name}", name=Path(path).name))
                continue
            speed = _f(c.get("speed")) or 1.0
            mute = bool(c.get("mute"))
            src = path
            if c.get("reverse"):                           # à l'envers : passage inversé, lu depuis son début
                src = str(clipops.reversed_source(path, s, e, info.has_audio, log))
                s, e = 0.0, e - s
                log.append(_("⏪ {name} : lu à l'envers", name=Path(path).name))
            ranges = [(s, e)]
            curve = speedcurve.parse(c.get("speed_curve"))     # vitesse qui change au cours du clip
            if rs.get("enabled") and info.has_audio and not mute and not c.get("scene") and not curve:
                ranges = detect_speech_ranges(src, s, e, rs["threshold_db"], rs["min_silence"], rs["padding"])
                gain = (e - s) - sum(b - a for a, b in ranges)
                if gain > 0.05:
                    log.append(_("✂ {name} : {n} morceaux, {gain:.1f} s de silence retirés",
                                 name=Path(path).name, n=len(ranges), gain=gain))
            for a, b in ranges:
                pcs = speedcurve.pieces(a, b, speed, c.get("speed_curve")) if curve else None
                d_out = sum((y - x) / v for x, y, v in pcs) if pcs else (b - a) / speed
                segs.append({"type": "video", "path": src, "start": a, "end": b, **own,
                             "speed": (b - a) / d_out if pcs else speed, "curve": pcs,
                             "volume": _f(c.get("volume", 1.0)) if c.get("volume") is not None else 1.0,
                             "mute": mute, "has_audio": info.has_audio,
                             "crop_x": _f(c.get("crop_x", 0.5)), "crop_y": _f(c.get("crop_y", 0.5)),
                             "crop": parse_crop(c.get("crop")), "scene": c.get("scene"),
                             "dur": d_out,
                             "kf_offset": (a - s) / speed,   # images clés : temps depuis le début du clip
                             "reversed": bool(c.get("reverse"))})   # son à l'envers : pas de sous-titres auto
        else:
            log.append(_("⚠ Fichier ignoré dans la timeline (audio ou inconnu) : {name}", name=Path(path).name))

    n_adj = sum(1 for c in p["clips"] if colour.norm(c.get("adjust")))
    if n_adj:
        log.append(_("🎛 Réglages couleur : {n} clip(s)", n=n_adj))

    # Images calées sur la durée de la voix off (storytelling)
    vo = p["voiceover"]
    imgs = [s for s in segs if s["type"] == "image" and not s.get("freeze")]
    if p.get("fit_images_to_voiceover") and vo.get("path") and imgs:
        vo_end = ff.probe(vo["path"]).duration + _f(vo.get("offset")) + 0.4
        vid_total = sum(s["dur"] for s in segs if (s["type"] == "video" or s.get("freeze")) and s.get("scene") != "outro")
        tr = TRANSITIONS.get(p["transition"]["type"])
        overlap = _f(p["transition"]["duration"]) * (len(segs) - 1) if tr else 0.0
        per = max(0.8, (vo_end - vid_total + overlap) / len(imgs))
        for s in imgs:
            s["dur"] = per
        log.append(_("🖼 {n} images calées sur la voix off : {per:.2f} s chacune", n=len(imgs), per=per))
    return segs


# --------------------------------------------------------------------------- étape 1 : normalisation

def _motion(zoom: str, frames: int, kb: int = 0) -> Optional[tuple[str, str, str]]:
    """Expressions zoompan (z, x, y) du mouvement d'une image fixe, ou None si elle reste immobile."""
    if zoom in ("zoom avant", "zoom arrière"):
        zmax = 1.15
        rate = (zmax - 1) / frames
        z = f"1+{rate:.6f}*on" if zoom == "zoom avant" else f"{zmax}-{rate:.6f}*on"
        return z, "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"
    if zoom.startswith("panoramique"):
        z0 = z1 = PAN_ZOOM
        a, b = ((0.0, 0.5), (1.0, 0.5)) if zoom.endswith("droite") else ((1.0, 0.5), (0.0, 0.5))
    elif zoom == "Ken Burns":
        z0, z1, a, b = KEN_BURNS[kb % len(KEN_BURNS)]
    else:
        return None
    e = f"(1-cos(PI*min(1,on/{max(1, frames - 1)})))/2"   # départ et arrivée en douceur
    fx = f"({a[0]}+{b[0] - a[0]:.3f}*{e})"
    fy = f"({a[1]}+{b[1] - a[1]:.3f}*{e})"
    return f"{z0}+{z1 - z0:.3f}*{e}", f"(iw-iw/zoom)*{fx}", f"(ih-ih/zoom)*{fy}"


def _face_filter(seg: dict, crop: str, fr, W: int, H: int, fps: int, out: Path, log: list) -> Optional[str]:
    """Filtre « suivre le visage » d'un extrait vidéo, ou None (pas de visage, OpenCV absent : rogner au centre)."""
    err = reframe.problem()
    name = Path(seg["path"]).name
    if err:
        log.append(f"⚠ {err}")
        return None
    info = ff.probe(seg["path"])
    sw, sh = info.width, info.height
    if seg.get("rotate") in (90, 270):       # image tournée d'un quart de tour avant le recadrage
        sw, sh = sh, sw
    if fr:                                   # recadrage manuel d'abord (mêmes arrondis que le filtre crop)
        l, t, r, b = fr
        sw, sh = int(sw * (1 - l - r) / 2) * 2, int(sh * (1 - t - b) / 2) * 2
    try:
        tr = reframe.track(seg["path"], seg["start"], seg["end"], seg["speed"], W, H, fps, pre_vf=crop,
                           src_size=(sw, sh))
    except Exception as e:                   # détection impossible : on rogne au centre plutôt que d'échouer
        log.append(f"⚠ {name} : {str(e)[:200]}")
        return None
    if tr is None:
        log.append(_("🙂 {name} : aucun visage trouvé, cadrage au centre", name=name))
        return None
    log.append(_("🙂 {name} : cadrage qui suit le visage", name=name))
    return reframe.crop_filter(tr, out.with_suffix(".visage.cmd"), fps, W, H)


def _keyframe_zoom(seg: dict, W: int, H: int, fps: int, log: list) -> str:
    """Images clés d'un clip (zoom et point visé) -> filtres FFmpeg terminés par une virgule, ou "".
    L'image est d'abord agrandie deux fois : un zoom lent reste fluide (zoompan travaille au pixel près)."""
    if not seg.get("keyframes"):
        return ""
    try:
        kf = keyframes.parse(seg["keyframes"])
    except ValueError as err:
        log.append(f"⚠ {Path(seg['path']).name} : {err}")
        return ""
    if not kf:
        return ""
    t = f"({_f(seg.get('kf_offset')):.4f}+on/{fps})"
    z = f"max(1,{keyframes.expr(kf, 'scale', t)})"
    x = f"clip(({keyframes.expr(kf, 'x', t)})/100*iw-iw/zoom/2,0,iw-iw/zoom)"
    y = f"clip(({keyframes.expr(kf, 'y', t)})/100*ih-ih/zoom/2,0,ih-ih/zoom)"
    return (f"scale={2 * W}:{2 * H}:flags=bicubic,"
            f"zoompan=z='{z}':x='{x}':y='{y}':d=1:s={W}x{H}:fps={fps},")


def _render_segment(seg: dict, out: Path, W: int, H: int, fps: int, q: dict, fit: str, log: list,
                    background: str = "#000000"):
    dur = seg["dur"]
    common_out = ["-t", f"{dur:.3f}", "-r", str(fps), *ff.x264_args(q["inter"]), "-pix_fmt", "yuv420p",
                  "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2", str(out)]
    silent = ["-f", "lavfi", "-t", f"{dur:.3f}", "-i", "anullsrc=r=48000:cl=stereo"]
    adj = colour.chain(seg.get("adjust"))      # réglages couleur du clip (après le cadrage, avant les calques)

    if seg["type"] == "image":
        # L'image est cadrée une seule fois avec Pillow, puis animée : bien plus rapide
        # que de recalculer le cadrage à chaque image.
        frames = max(1, int(round(dur * fps)))
        # en mode cadre, l'image reste immobile : un zoom agrandirait aussi le cadre et le fond
        kz = _keyframe_zoom(seg, W, H, fps, log)
        # images clés : elles remplacent le mouvement automatique (Ken Burns…)
        motion = None if (fit == "cadre" or kz) else _motion(seg.get("zoom", "aucun"), frames, seg.get("kb", 0))
        k = 2 if motion else 1   # image deux fois plus grande : mouvement plus fluide (moins de « tremblement »)
        still = out.with_suffix(".png")
        fit_image(seg["path"], W * k, H * k, fit, seg["crop_x"], seg["crop_y"], seg.get("crop"),
                  seg.get("frame"), background, orient=seg).save(still)
        args = ["-i", str(still), *silent]
        if motion:
            z, x, y = motion
            fc = (f"[0:v]zoompan=z='{z}':x='{x}':y='{y}':d={frames}:"
                  f"s={W}x{H}:fps={fps},{adj}format=yuv420p,setsar=1[v]")
        else:
            fc = f"[0:v]loop=loop={frames}:size=1:start=0,setpts=N/{fps}/TB,{kz}{adj}format=yuv420p,setsar=1[v]"
        fc += ";[1:a]anull[a]"
    else:
        src_dur = seg["end"] - seg["start"]
        args = ["-ss", f"{seg['start']:.3f}", "-t", f"{src_dur:.3f}", "-i", seg["path"]]
        sp = seg["speed"]
        fr = _crop_fractions(seg.get("crop"))
        crop = clipops.orient_filter(seg)    # rotation et miroirs d'abord : le recadrage vaut pour l'image tournée
        if fr:
            l, t, r, b = fr
            # dimensions paires (exigées par H.264), positions arrondies au pixel
            crop += (f",crop=trunc(iw*{1 - l - r:.4f}/2)*2:trunc(ih*{1 - t - b:.4f}/2)*2"
                     f":trunc(iw*{l:.4f}):trunc(ih*{t:.4f})")
        pcs = seg.get("curve")
        if pcs and fit == FACE:              # le suivi du visage suppose une vitesse fixe : cadrage rogné à la place
            log.append(_("⚠ Courbe de vitesse : cadrage « rogner » au lieu de « suivre le visage » pour ce clip"))
            fit = "rogner"
        face = _face_filter(seg, crop, fr, W, H, fps, out, log) if fit == FACE else None
        kz = _keyframe_zoom(seg, W, H, fps, log)
        if pcs:                              # morceaux de vitesse constante, recollés : [0:v] -> [spd]
            s0, n = seg["start"], len(pcs)
            vin = (f"[0:v]split={n}" + "".join(f"[cv{i}]" for i in range(n)) + ";"
                   + ";".join(f"[cv{i}]trim=start={a - s0:.4f}:end={b - s0:.4f},setpts=(PTS-STARTPTS)/{v:.4f}[pv{i}]"
                              for i, (a, b, v) in enumerate(pcs))
                   + ";" + "".join(f"[pv{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0[spd];[spd]")
        else:
            vin = f"[0:v]setpts=(PTS-STARTPTS)/{sp:.4f},"
        if face:
            fc = f"{vin}fps={fps}{crop},{face},{kz}{adj}format=yuv420p,setsar=1[v]"
        else:
            fc = (f"{vin}fps={fps}{crop}[pre];"
                  + _fit("pre", "fit", W, H, fit, seg["crop_x"], seg["crop_y"], seg.get("frame"), background)
                  + f";[fit]{kz}{adj}format=yuv420p,setsar=1[v]")
        if seg["has_audio"] and not seg["mute"]:
            if pcs:
                n = len(pcs)
                ain = (f";[0:a]asplit={n}" + "".join(f"[ca{i}]" for i in range(n)) + ";"
                       + ";".join(f"[ca{i}]atrim=start={a - s0:.4f}:end={b - s0:.4f},asetpts=PTS-STARTPTS,"
                                  f"{_atempo_chain(v)}[pa{i}]" for i, (a, b, v) in enumerate(pcs))
                       + ";" + "".join(f"[pa{i}]" for i in range(n)) + f"concat=n={n}:v=0:a=1[spa];[spa]")
            else:
                ain = f";[0:a]asetpts=PTS-STARTPTS,{_atempo_chain(sp)},"
            fc += (f"{ain}volume={seg['volume']:.3f},"
                   f"aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,apad,"
                   # micro-fondus de 15-25 ms : évitent les « clics » audibles aux raccords
                   f"atrim=0:{dur:.3f},afade=t=in:d=0.015,afade=t=out:st={max(0, dur - 0.025):.3f}:d=0.025[a]")
        else:
            args += silent
            fc += ";[1:a]anull[a]"

    ff.run_ffmpeg([*args, "-filter_complex", fc, "-map", "[v]", "-map", "[a]", *common_out], log=log)


# --------------------------------------------------------------------------- étape 2 : assemblage

def _transition_overlap(tr_name: str, td: float, durs: list[float]) -> float:
    """Chevauchement réel entre deux segments (0 sans transition)."""
    if not TRANSITIONS.get(tr_name) or len(durs) < 2:
        return 0.0
    return max(0.1, min(td, min(durs) * 0.45))


def _segment_starts(p: dict, durs: list[float]) -> list[float]:
    """Moment où chaque segment commence dans la vidéo assemblée."""
    ov = _transition_overlap(p["transition"]["type"], _f(p["transition"]["duration"]), durs)
    starts, t = [], 0.0
    for d in durs:
        starts.append(t)
        t += d - ov
    return starts

def _assemble(parts: list[Path], durs: list[float], out: Path, tr_name: str, td: float,
              fps: int, q: dict, log: list, on_p) -> float:
    n = len(parts)
    args = []
    for pth in parts:
        args += ["-i", str(pth)]
    xf = TRANSITIONS.get(tr_name)
    if n == 1:
        fc = "[0:v]null[v];[0:a]anull[a]"
        total = durs[0]
    elif not xf:
        # Segments au format identique (x264 + PCM en MKV) : concaténation sans réencodage
        lst = out.with_suffix(".txt")
        lst.write_text("ffconcat version 1.0\n" + "\n".join(f"file {_concat_path(x)}" for x in parts),
                       encoding="utf-8")
        ff.run_ffmpeg(["-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(out)], log=log)
        on_p(1.0)
        return sum(durs)
    else:
        td = _transition_overlap(tr_name, td, durs)
        fc_parts = [f"[{i}:v]settb=AVTB,fps={fps}[sv{i}]" for i in range(n)]
        cur_v, cur_a, acc = "sv0", "0:a", durs[0]
        for i in range(1, n):
            off = acc - td
            fc_parts.append(f"[{cur_v}][sv{i}]xfade=transition={xf}:duration={td:.3f}:offset={off:.3f}[xv{i}]")
            fc_parts.append(f"[{cur_a}][{i}:a]acrossfade=d={td:.3f}[xa{i}]")
            cur_v, cur_a = f"xv{i}", f"xa{i}"
            acc += durs[i] - td
        fc_parts.append(f"[{cur_v}]null[v];[{cur_a}]anull[a]")
        fc = ";".join(fc_parts)
        total = acc
    ff.run_ffmpeg([*args, "-filter_complex", fc, "-map", "[v]", "-map", "[a]",
                   *ff.x264_args(q["inter"]), "-pix_fmt", "yuv420p", "-r", str(fps),
                   "-c:a", "pcm_s16le", "-ar", "48000", str(out)],
                  duration=total, on_progress=on_p, log=log)
    return total


# --------------------------------------------------------------------------- sous-titres

def _embedded_cues(segs: list[dict], starts: list[float], language: str | None, log: list) -> list[dict]:
    """Reprend les sous-titres intégrés aux vidéos de la timeline, recalés sur le montage
    (coupe, vitesse, silences retirés, transitions)."""
    per_file: dict[str, list[dict]] = {}
    out = []
    for seg, t0 in zip(segs, starts):
        if seg["type"] != "video" or seg.get("scene"):
            continue
        path = seg["path"]
        name = Path(path).name
        if path not in per_file:
            per_file[path] = []
            track = subs.pick_track(ff.probe(path).subtitles, language)
            if track is None:
                log.append(_("⚠ Aucune piste de sous-titres dans {name}", name=name))
            elif not track["text"]:
                log.append(_("⚠ Sous-titres en image dans {name} : non pris en charge, utilise Whisper", name=name))
            else:
                try:
                    per_file[path] = subs.extract_embedded(path, track["index"])
                    log.append(_("💬 {n} sous-titres repris de {name} (piste {lang})",
                                 n=len(per_file[path]), name=name, lang=track["lang"]))
                except Exception as e:  # piste illisible : on continue sans
                    log.append(f"⚠ {name} : {str(e)[:200]}")
        a, b, sp = seg["start"], seg["end"], seg["speed"]
        for c in per_file[path]:
            s, e = max(c["start"], a), min(c["end"], b)
            if e - s < 0.05:
                continue
            os_, oe = t0 + (s - a) / sp, t0 + (e - a) / sp
            out.append({"start": os_, "end": oe, "text": c["text"],
                        "words": subs.estimate_word_times(c["text"], os_, oe)})
    return sorted(out, key=lambda c: c["start"])


def _translation_cues(p: dict, assembled: Path, T: float, work: Path, log: list, W: int, H: int) -> list[dict]:
    """Traduction calée sur la voix (FilCutPush Pro, voir core/traduction.py) : Whisper écoute la voix off (sinon le
    son du montage) dans sa langue, puis chaque phrase traduite est placée là où la phrase d'origine est dite."""
    from . import traduction

    st = p["subtitles"]
    if not subs.whisper_available():
        log.append(_("⚠ Whisper non installé (pip install faster-whisper) : sous-titres ignorés"))
        return []
    vo = p["voiceover"]
    if vo.get("path"):
        audio, off = str(vo["path"]), max(0.0, _f(vo.get("offset")))
    else:
        audio, off = str(work / "speech.wav"), 0.0
        extract_audio(str(assembled), audio)
    words = [(w, a + off, b + off) for w, a, b in
             subs.transcribe_words(audio, st.get("language") or None, st.get("whisper_model") or "small")]
    db = traduction.levels(audio)
    if off and len(db):
        db = np.concatenate([np.full(int(round(off * 100)), float(db.min())), db])
    style = {**DEFAULT_STYLE, **(st.get("style") or {})}
    report: dict = {}
    try:
        cues = traduction.align(words, st.get("translation") or "", traduction.screen_fits(style, W, H), db,
                                end_time=T, report=report)
    except ValueError:
        log.append(_("⚠ Traduction : aucune parole trouvée dans le son, sous-titres ignorés"))
        return []
    info = traduction.stats(cues)
    log.append(_("🌐 Traduction calée sur la voix : {n} sous-titres", n=info["n"]))
    if info["rapides"]:
        log.append(_("⚠ {n} sous-titres défilent vite (plus de 20 caractères par seconde) : raccourcis leur texte "
                     "si besoin", n=info["rapides"]))
    for text in report.get("ecartes", []):
        log.append(_("⚠ Texte non placé, absent de la voix : {text}", text=text[:160]))
    return cues


def _build_cues(p: dict, assembled: Path, T: float, work: Path, log: list,
                segs: list[dict] | None = None, starts: list[float] | None = None,
                W: int = 1080, H: int = 1920) -> list[dict]:
    st = p["subtitles"]
    src = st.get("source", "aucun")
    if src == "traduction" and (st.get("translation") or "").strip():
        return _translation_cues(p, assembled, T, work, log, W, H)
    vo = p["voiceover"]
    vo_off = _f(vo.get("offset"))
    mw = int(st.get("max_words") or 3)
    if src == "script" and (st.get("script") or "").strip():
        if vo.get("path"):
            start, end = vo_off, min(T, vo_off + ff.probe(vo["path"]).duration)
        else:
            start, end = _f(p.get("_intro")), T - _f(p.get("_outro"))
        return subs.from_script(st["script"], start + 0.05, end - 0.05, max_words=mw)
    if src == "liste":                 # écrits ou générés dans la timeline de l'éditeur
        return subs.shift(subs.from_list(p.get("captions")), _f(p.get("_intro")))
    if src == "srt" and st.get("srt_path"):
        return subs.shift(subs.parse_srt(st["srt_path"]), _f(p.get("_intro")))
    if src == "vidéo":
        return _embedded_cues(segs or [], starts or [], st.get("language"), log)
    if src == "whisper":
        if not subs.whisper_available():
            log.append(_("⚠ Whisper non installé (pip install faster-whisper) : sous-titres ignorés"))
            return []
        if vo.get("path"):
            cues = subs.transcribe(vo["path"], st.get("language"), st.get("whisper_model", "small"), mw)
            return subs.shift(cues, vo_off)
        wav = work / "speech.wav"
        extract_audio(str(assembled), str(wav))
        return subs.transcribe(str(wav), st.get("language"), st.get("whisper_model", "small"), mw)
    return []


def _subtitle_track(cues: list[dict], p: dict, W: int, H: int, T: float, work: Path,
                    fps: float = 30) -> Optional[Path]:
    st = p["subtitles"]
    style = {**DEFAULT_STYLE, **(st.get("style") or {})}
    karaoke = bool(st.get("karaoke"))
    kind = st.get("animation") if st.get("animation") in subanim.ANIMATIONS else "aucune"
    events = []  # (début, fin, png)
    n = 0
    for c in cues:
        if c["start"] >= T:
            continue
        if kind != "aucune":           # sous-titres animés : quelques images au début de chaque phrase ou mot
            if not c.get("words") and kind in ("machine à écrire", "mot par mot"):
                c = {**c, "words": subs.estimate_word_times(c["text"], c["start"], c["end"])}
            for s, e, text, opts in subanim.events(c, kind, karaoke, H, fps):
                png = work / f"sub_{n:05d}.png"
                sty = {**style, "size": style["size"] * opts["size"]} if opts.get("size") else style
                render_text(text, W, H, sty, png, highlight_index=opts["highlight_index"],
                            anim=opts["anim"] or None)
                events.append((s, e, png))
                n += 1
        elif karaoke and c.get("words"):
            text = " ".join(w for w, _, _ in c["words"])
            ws = c["words"]
            for j, (w, s, e) in enumerate(ws):
                end = ws[j + 1][1] if j + 1 < len(ws) else c["end"]
                png = work / f"sub_{n:05d}.png"
                render_text(text, W, H, style, png, highlight_index=j)
                events.append((s, end, png))
                n += 1
        else:
            png = work / f"sub_{n:05d}.png"
            render_text(c["text"], W, H, style, png)
            events.append((c["start"], c["end"], png))
            n += 1
    if not events:
        return None
    events.sort(key=lambda x: x[0])
    empty = work / "blank.png"
    blank(W, H, empty)
    lines = ["ffconcat version 1.0"]
    t = 0.0
    for s, e, png in events:
        s, e = max(s, t), min(e, T)
        if e - s < 0.02:
            continue
        if s - t > 0.01:
            lines += [f"file {_concat_path(empty)}", f"duration {s - t:.3f}"]
        lines += [f"file {_concat_path(png)}", f"duration {e - s:.3f}"]
        t = e
    lines += [f"file {_concat_path(empty)}", f"duration {max(0.1, T - t + 0.5):.3f}",
              f"file {_concat_path(empty)}"]
    track = work / "subs.ffconcat"
    track.write_text("\n".join(lines), encoding="utf-8")
    return track


# --------------------------------------------------------------------------- étape 3 : finition

def _finalize(p: dict, assembled: Path, T: float, W: int, H: int, fps: int, q: dict,
              sub_track: Optional[Path], work: Path, out: Path, log: list, on_p):
    # « -reinit_filter 0 » : la vidéo assemblée a partout la même taille, la même cadence et le même format de pixels,
    # mais ses balises de couleur peuvent changer d'un clip à l'autre (une mire balisée bt470bg après un clip sans
    # balise). FFmpeg reconstruisait alors le graphe de filtres en cours de route et attendait indéfiniment
    # l'image d'un calque déjà terminé (« -loop 1 -t ») : le rendu restait bloqué.
    args = ["-reinit_filter", "0", "-i", str(assembled)]
    idx = 1
    vf, af = [], []
    cur_v, cur_a = "0:v", "0:a"

    # Réglages couleur de toute la vidéo, puis filtre LUT : sur l'image seulement (calques, titre et sous-titres
    # gardent leurs couleurs)
    adj = colour.graph(p.get("adjust"), cur_v, "adj")
    if adj:
        vf.append(adj)
        cur_v = "adj"
        log.append(_("🎛 Réglages couleur de toute la vidéo"))
    grade = luts.filter_graph(p.get("lut"), cur_v, "lut")
    if grade:
        vf.append(grade)
        cur_v = "lut"
        log.append(_("🎨 Filtre couleur : {name}", name=_(p["lut"]["name"])))

    # Effets spéciaux sur la vidéo (sous les calques : stickers et textes restent nets et immobiles)
    e_args, e_vf, cur_v, idx = effects.build(p, W, H, fps, T, assembled, idx, cur_v, log)
    args += e_args
    vf += e_vf

    # Calques : incrustations image/vidéo et textes animés (sous le titre et les sous-titres)
    l_args, l_vf, cur_v, idx = layers.build(p, W, H, fps, T, work, idx, cur_v, log)
    args += l_args
    vf += l_vf

    # Titre
    title = p["title"]
    if (title.get("text") or "").strip():   # « or "" » : un titre None ne doit pas devenir le texte "None"
        png = work / "title.png"
        render_text(title["text"], W, H, {**DEFAULT_STYLE, **title.get("style", {})}, png)
        args += ["-i", str(png)]
        s, e = _f(title.get("start")), _f(title.get("end")) or 3.0
        vf.append(f"[{idx}:v]format=rgba[tt];[{cur_v}][tt]overlay=0:0:enable='between(t,{s:.3f},{e:.3f})'[vt]")
        cur_v, idx = "vt", idx + 1

    # Sous-titres
    if sub_track:
        args += ["-f", "concat", "-safe", "0", "-i", str(sub_track)]
        vf.append(f"[{idx}:v]format=rgba[st];[{cur_v}][st]overlay=0:0:eof_action=pass[vs]")
        cur_v, idx = "vs", idx + 1

    # Logo / filigrane
    logo = p["logo"]
    if logo.get("path"):
        args += ["-i", str(logo["path"])]
        lw = _even(W * _f(logo.get("size") or 0.14))
        m = int(min(W, H) * 0.04)
        pos = {
            "haut gauche": (f"{m}", f"{m}"), "haut droite": (f"W-w-{m}", f"{m}"),
            "bas gauche": (f"{m}", f"H-h-{m}"), "bas droite": (f"W-w-{m}", f"H-h-{m}"),
            "centre": ("(W-w)/2", "(H-h)/2"),
        }.get(logo.get("position", "haut droite"), (f"W-w-{m}", f"{m}"))
        op = _f(logo.get("opacity", 0.9)) or 0.9
        vf.append(f"[{idx}:v]format=rgba,scale={lw}:-1,colorchannelmixer=aa={op:.2f}[lg];"
                  f"[{cur_v}][lg]overlay={pos[0]}:{pos[1]}[vl]")
        cur_v, idx = "vl", idx + 1

    # Fondus globaux
    fi, fo = _f(p.get("fade_in")), _f(p.get("fade_out"))
    chain = []
    if fi > 0:
        chain.append(f"fade=t=in:st=0:d={fi:.2f}")
    if fo > 0:
        chain.append(f"fade=t=out:st={max(0, T - fo):.3f}:d={fo:.2f}")
    chain.append("format=yuv420p")
    vf.append(f"[{cur_v}]{','.join(chain)}[vout]")

    # Réduction du bruit : sur le son des clips assemblés (en continu, avant la voix off et la musique)
    dn = denoise.denoise_filter(p.get("denoise", "aucune"), highpass=False)
    if dn:
        af.append(f"[{cur_a}]{dn},aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo[dn]")
        cur_a = "dn"
        log.append(_("🔇 Réduction du bruit : {level}", level=_(p["denoise"])))

    # Voix off
    vo = p["voiceover"]
    if vo.get("path"):
        args += ["-i", str(vo["path"])]
        delay = int(_f(vo.get("offset")) * 1000)
        af.append(f"[{idx}:a]aresample=48000,aformat=channel_layouts=stereo,volume={_f(vo.get('volume', 1)):.2f},"
                  f"adelay={delay}:all=1,apad[vo];[{cur_a}][vo]amix=inputs=2:duration=first:normalize=0[sp]")
        cur_a, idx = "sp", idx + 1

    # Voix enregistrées au micro (avant la musique : elle baisse aussi pour elles)
    v_args, v_af, cur_a, idx = voices.build(p.get("voices"), T, idx, cur_a, log)
    args += v_args
    af += v_af

    # Musique avec ducking (la musique baisse quand quelqu'un parle)
    mu = p["music"]
    if mu.get("path"):
        args += ["-stream_loop", "-1", "-i", str(mu["path"])]
        fo_m = min(2.5, T / 4)
        af.append(f"[{idx}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{T:.3f},"
                  f"volume={_f(mu.get('volume', 0.18)):.3f},afade=t=in:d=1,"
                  f"afade=t=out:st={max(0, T - fo_m):.3f}:d={fo_m:.2f}[mus]")
        if mu.get("ducking", True):
            af.append(f"[{cur_a}]asplit=2[sp1][sp2];"
                      f"[mus][sp2]sidechaincompress=threshold=0.025:ratio=10:attack=20:release=450[mduck];"
                      f"[sp1][mduck]amix=inputs=2:duration=first:normalize=0[mx]")
        else:
            af.append(f"[{cur_a}][mus]amix=inputs=2:duration=first:normalize=0[mx]")
        cur_a, idx = "mx", idx + 1

    # Effets sonores (après le ducking : la musique ne baisse pas pour un whoosh)
    s_args, s_af, cur_a, idx = sfx.build(p.get("sfx"), T, idx, cur_a, log)
    args += s_args
    af += s_af

    achain = []
    loud = loudness.norm(p.get("loudness"))
    two_pass = bool(p.get("normalize_audio", True)) and loud["mode"] == "deux passes"
    if p.get("normalize_audio", True) and not two_pass:
        achain.append(f"loudnorm=I={loud['target']:g}:TP=-1.5:LRA=11")
    if fi > 0:
        achain.append(f"afade=t=in:d={fi:.2f}")
    if fo > 0:
        achain.append(f"afade=t=out:st={max(0, T - fo):.3f}:d={fo:.2f}")
    achain.append("aresample=48000")
    af.append(f"[{cur_a}]{','.join(achain)}[aout]")

    fc = ";".join(vf + af)
    enc = None if ff.is_pro() else ENCODERS.get(p.get("encoder", "cpu (x264)"))   # pro : choix automatique
    venc = enc if (enc and p.get("quality") != "aperçu") else _final_encoder(q)
    # deux passes : son gardé sans perte (PCM dans un MKV) le temps de le mesurer, puis normalisé dans le MP4 final
    final_out = out
    if two_pass:
        out = work / "avant_son.mkv"
        a_enc = ["-c:a", "pcm_s24le", "-ar", "48000", str(out)]
    else:
        a_enc = ["-c:a", "aac", "-b:a", q["abr"], "-ar", "48000", "-movflags", "+faststart", str(out)]
    tail = ["-filter_complex", fc, "-map", "[vout]", "-map", "[aout]", "-t", f"{T:.3f}", "-r", str(fps),
            "-pix_fmt", "yuv420p", *a_enc]
    try:
        ff.run_ffmpeg([*args, *venc, *tail], duration=T, on_progress=on_p, log=log)
    except ff.FFmpegError:
        if enc and venc is enc:
            log.append(_("⚠ Encodeur GPU indisponible, nouvel essai avec le CPU (x264)"))
            ff.run_ffmpeg([*args, *ff.x264_args(q["final"]), *tail], duration=T, on_progress=on_p, log=log)
        elif ff.is_pro() and venc[1] in ff._PRO_GPU:
            log.append(_("⚠ Encodeur de la carte graphique indisponible, nouvel essai avec le processeur"))
            ff.run_ffmpeg([*args, *ff.x264_args(q["final"], cpu=True), *tail], duration=T, on_progress=on_p,
                          log=log)
        else:
            raise
    if two_pass:
        loudness.master_video(out, final_out, loud["target"], q["abr"], log)


def _final_encoder(q: dict) -> list[str]:
    """Encodeur du fichier final : x264 (profil High) en édition libre, choix automatique sans GPL en pro."""
    venc = ff.x264_args(q["final"])
    return venc if ff.is_pro() else [*venc, "-profile:v", "high"]


# --------------------------------------------------------------------------- intro et fin

from .music import MOODS  # noqa: E402


def _add_scenes(p: dict, q: dict, fps: int, work: Path, log: list, prog) -> None:
    """Fabrique l'intro et la fin (scènes animées) au format du projet et les ajoute à la timeline.
    La voix off et le titre sont décalés de la durée de l'intro."""
    from .scenes import render_scene

    p["clips"] = list(p["clips"])   # copie : la timeline du projet d'origine ne change pas
    for key in ("intro", "outro"):
        sc = p.get(key) or {}
        if not sc.get("enabled"):
            continue
        prog(0.01, _("Scène animée : {kind}", kind=_(sc.get("scene") or "carte titre")))
        spec = {**sc, "format": p["format"], "fps": fps, "scale": q["scale"]}
        path = render_scene(spec, work / f"{key}.mp4")
        clip = {"path": path, "scene": key}
        dur = max(1.0, min(30.0, _f(sc.get("duration")) or 4.0))   # même règle que Scene.D
        if key == "intro":
            p["clips"].insert(0, clip)
            p["_intro"] = dur
            p["voiceover"]["offset"] = _f(p["voiceover"].get("offset")) + dur
            if (p["title"].get("text") or "").strip():
                p["title"]["start"] = _f(p["title"].get("start")) + dur
                p["title"]["end"] = (_f(p["title"].get("end")) or 3.0) + dur
        else:
            p["clips"].append(clip)
            p["_outro"] = dur
        log.append(_("🎬 {what} : {kind} ({dur:g} s)", what=_("Intro") if key == "intro" else _("Fin"),
                     kind=_(sc.get("scene") or "carte titre"), dur=dur))


# --------------------------------------------------------------------------- API publique

def pro_features(project: dict) -> list[str]:
    """Extras de FilCutPush Pro qu'un projet utilise (clés de core/licence.FEATURES)."""
    p = merge_defaults(project)
    out = []
    if p.get("quality") in PRO_QUALITY:
        out.append(PRO_QUALITY[p["quality"]])
    if (p.get("subtitles") or {}).get("source") == "traduction":
        out.append("traduction")
    if p.get("normalize_audio", True) and loudness.norm(p.get("loudness"))["mode"] == "deux passes":
        out.append("son")
    return out


def render_project(project: dict, out_path: str | Path, progress: Progress = None,
                   quality: str | None = None, keep_temp: bool = False) -> dict:
    """Rend un projet. Renvoie {"video", "srt", "duration", "seconds", "log"}."""
    t0 = time.time()
    p = merge_defaults(project)
    if quality:
        p["quality"] = quality
    for feature in pro_features(p):              # 4K, traduction calée, son en deux passes : édition pro + licence
        from .licence import require
        require(feature)
    q = QUALITY.get(p["quality"], QUALITY["haute"])
    W0, H0 = FORMATS.get(p["format"], (1080, 1920))
    W, H = _even(W0 * q["scale"]), _even(H0 * q["scale"])
    fps = int(p.get("fps") or 30)
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    log: list[str] = []

    def prog(frac, msg):
        if progress:
            progress(max(0.0, min(1.0, frac)), msg)

    cache = CACHE_DIR
    cache.mkdir(parents=True, exist_ok=True)
    work = Path(tempfile.mkdtemp(prefix="rendu_", dir=cache))
    try:
        prog(0.01, _("Analyse des médias"))
        _add_scenes(p, q, fps, work, log, prog)
        segs = _expand_clips(p, log)
        if not segs:
            raise ValueError(_("La timeline est vide : ajoute au moins une vidéo ou une image."))
        rhythm.snap_images(p, segs, log)

        parts, durs = [], []
        for i, s in enumerate(segs):
            prog(0.02 + 0.45 * i / len(segs), _("Préparation du segment {i}/{n}", i=i + 1, n=len(segs)))
            part = work / f"seg_{i:04d}.mkv"
            _render_segment(s, part, W, H, fps, q, s.get("fit") or p["fit"], log, p.get("background") or "#000000")
            parts.append(part)
            durs.append(s["dur"])

        msg_asm = _("Assemblage")
        prog(0.48, msg_asm)
        assembled = work / "assemble.mkv"
        _assemble(parts, durs, assembled, p["transition"]["type"], _f(p["transition"]["duration"]),
                  fps, q, log, lambda f: prog(0.48 + 0.12 * f, msg_asm))
        T = ff.probe(assembled).duration or sum(durs)
        mood = p["music"].get("auto")
        if not p["music"].get("path") and mood in MOODS:
            from .music import generate
            seed = sum(map(ord, str(p.get("name") or ""))) % 1000   # notes différentes d'une vidéo à l'autre
            p["music"]["path"] = generate(work / "musique.wav", T + 0.5, mood, seed)
            p["_music_generated"] = True
            log.append(_("🎵 Musique générée : {mood}, {dur:.0f} s", mood=_(mood), dur=T))

        starts = _segment_starts(p, durs)
        rhythm.cut_extras(p, segs, durs, starts, T, log)    # zoom alterné, whoosh… sur les coupes
        rhythm.beat_effects(p, T, log)                       # effets sur les temps de la musique

        prog(0.61, _("Sous-titres"))
        cues = _build_cues(p, assembled, T, work, log, segs, starts, W, H)
        sub_track = _subtitle_track(cues, p, W, H, T, work, fps) if cues else None
        srt_out = None
        if cues:
            srt_out = subs.write_srt(cues, out_path.with_suffix(".srt"))

        msg_fin = _("Rendu final")
        prog(0.65, msg_fin)
        _finalize(p, assembled, T, W, H, fps, q, sub_track, work, out_path, log,
                  lambda f: prog(0.65 + 0.35 * f, msg_fin))
        prog(1.0, _("Terminé"))
        exe = ff.ffmpeg_exe()
        msgs = [l for l in log if not l.lstrip('"').startswith(exe)]
        cmds = [l for l in log if l.lstrip('"').startswith(exe)]
        return {"video": str(out_path), "srt": srt_out, "duration": T,
                "seconds": time.time() - t0, "log": "\n".join(msgs), "commands": "\n".join(cmds)}
    finally:
        if not keep_temp:
            shutil.rmtree(work, ignore_errors=True)
