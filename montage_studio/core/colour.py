"""Réglages de couleur d'un clip ou de tout le projet, comme le panneau « Ajuster » des applis de montage.

Dans le projet (sur un clip, ou à la racine pour toute la vidéo) :
  "adjust": {"brightness", "contrast", "saturation", "temperature", "tint", "shadows", "highlights", "vignette"}
      de -1 à 1 (vignette de 0 à 1), 0 = inchangé ; une clé absente vaut 0.

Le rendu calcule une table de couleurs 3D (.cube, comme les LUT de core/luts.py) appliquée par le filtre lut3d,
puis le filtre vignette. L'aperçu de l'éditeur fait le même calcul dans son shader WebGL (editeur.js, ADJ_GLSL) :
les formules de `transform` et du shader doivent rester identiques.

Ordre : réglages du clip (au rendu de chaque morceau), puis réglages du projet, puis filtre LUT du projet
(correction d'abord, « look » ensuite, comme en étalonnage).
"""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path

import numpy as np

from . import luts, paths

KEYS = ("brightness", "contrast", "saturation", "temperature", "tint", "shadows", "highlights", "vignette")
CACHE = paths.CACHE_DIR / "luts"
VERSION = 1                     # à changer si les formules changent (nom des tables en cache)
VIGNETTE_MAX = math.pi / 3      # angle du filtre vignette pour un réglage de 1


def norm(adj) -> dict | None:
    """Réglages aux valeurs sûres (arrondies, bornées), sans les réglages nuls ; None si rien ne change."""
    from .layers import _f

    if not isinstance(adj, dict):
        return None
    out = {}
    for k in KEYS:
        v = min(1.0, max(0.0 if k == "vignette" else -1.0, _f(adj.get(k))))
        if abs(v) >= 0.005:
            out[k] = round(v, 3)
    return out or None


def _luma(c: np.ndarray) -> np.ndarray:
    return (0.2126 * c[:, 0] + 0.7152 * c[:, 1] + 0.0722 * c[:, 2])[:, None]


def transform(c: np.ndarray, adj: dict) -> np.ndarray:
    """Couleurs (N × 3, de 0 à 1) après les réglages (sans la vignette, qui dépend de la position)."""
    a = {k: float(adj.get(k, 0.0)) for k in KEYS}
    c = c + a["brightness"] * 0.25
    c = c + np.array([0.08, 0.0, -0.08]) * a["temperature"] + np.array([0.04, -0.08, 0.04]) * a["tint"]
    lum = np.clip(_luma(c), 0.0, 1.0)
    c = c + a["shadows"] * 0.35 * (1.0 - lum) ** 2 + a["highlights"] * 0.35 * lum ** 2
    c = (c - 0.5) * (1.0 + 0.9 * a["contrast"]) + 0.5
    lum = _luma(c)
    c = lum + (c - lum) * (1.0 + a["saturation"])
    return np.clip(c, 0.0, 1.0)


def _tone(adj: dict) -> bool:
    return any(k != "vignette" for k in adj)


def cube_path(adj: dict) -> Path:
    """Table .cube des réglages (écrite au premier usage, gardée en cache)."""
    key = hashlib.sha1(json.dumps({k: adj[k] for k in sorted(adj) if k != "vignette"}).encode()).hexdigest()[:12]
    out = CACHE / f"reglages_v{VERSION}_{key}.cube"
    if not out.is_file():
        table = transform(luts._grid(), adj)
        out.parent.mkdir(parents=True, exist_ok=True)
        lines = ["TITLE \"FilCutPush réglages\"", f"LUT_3D_SIZE {luts.SIZE}", "DOMAIN_MIN 0 0 0", "DOMAIN_MAX 1 1 1"]
        lines += [f"{r:.6f} {g:.6f} {b:.6f}" for r, g, b in table]
        tmp = out.with_suffix(".part")
        tmp.write_text("\n".join(lines) + "\n", encoding="utf-8")
        tmp.replace(out)
    return out


def chain(adj) -> str:
    """Filtres FFmpeg des réglages, suivis d'une virgule (à insérer dans une chaîne), ou "" si rien ne change."""
    from .stabilize import filter_path

    a = norm(adj)
    if not a:
        return ""
    parts = []
    if _tone(a):
        parts.append(f"lut3d=file='{filter_path(cube_path(a))}':interp=tetrahedral")
    if a.get("vignette"):
        parts.append(f"vignette=angle={a['vignette'] * VIGNETTE_MAX:.4f}")
    return ",".join(parts) + ","


def graph(adj, inp: str, out: str) -> str:
    """Filtre [inp] -> [out] des réglages, ou "" si rien ne change."""
    ch = chain(adj)
    return f"[{inp}]{ch[:-1]}[{out}]" if ch else ""


def apply_image(img, adj):
    """Aperçu Pillow (RGB) : mêmes réglages, vignette comprise (approchée comme dans l'éditeur)."""
    from PIL import Image

    a = norm(adj)
    if not a:
        return img
    arr = np.asarray(img.convert("RGB"), dtype=np.float32) / 255.0
    h, w, _ = arr.shape
    out = transform(arr.reshape(-1, 3), a).reshape(h, w, 3) if _tone(a) else arr
    if a.get("vignette"):
        yy, xx = np.mgrid[0:h, 0:w]
        d = np.hypot(xx - w / 2, yy - h / 2) / math.hypot(w / 2, h / 2)
        out = out * (np.cos(np.minimum(d * a["vignette"] * VIGNETTE_MAX, math.pi / 2)) ** 4)[..., None]
    return Image.fromarray((np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8))
