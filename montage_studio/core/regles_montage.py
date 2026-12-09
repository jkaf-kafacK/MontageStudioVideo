"""Règles de montage réutilisables (JSON) : « cartes qui apparaissent en cascade, puis bande qui défile ».

Un fichier de règles décrit tout le montage : format, fond, bande d'images (une longue image faite de cartes côte à
côte), apparition de chaque carte, effets d'entrée, défilement, fin, effet sonore et musique. On le garde, on le
modifie à la main, on le réutilise pour un autre épisode en changeant seulement « bande.image ». Valeurs par défaut :
celles mesurées image par image dans la vidéo de référence video111 (voir DEFAUT) ; les options ajoutées ensuite
(fond vidéo qui joue, second fond, zoom d'entrée, effets des cartes, musique…) sont éteintes par défaut.

Utilisation :
    python cli.py regles templates/regles/cartes_defilement.json --bande medias/episode2.png -o sorties/ep2.mp4
    python cli.py regles --exemple mes_regles.json          # écrit un fichier de règles à compléter

Les chemins des images peuvent être absolus ou relatifs au dossier des médias. Les clés absentes du fichier prennent
la valeur par défaut : un fichier peut ne contenir que ce qui change.
"""
from __future__ import annotations

import copy
import json
import random
import re
import subprocess
import wave
from io import BytesIO
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

from . import ff, music, paths, sfx

DIR = paths.USER_TEMPLATES / "regles"
VERSION = 1
RATE = 48000                                             # son de la vidéo : stéréo 48 kHz

EFFETS = ("glissement", "zoom", "rebond", "rotation", "flash")   # effets d'entrée des cartes
CHOIX_EFFET = ("aucun", *EFFETS, "aléatoire")
COTES = ("gauche", "droite")
ORDRES = ("numero", "nom", "tel_quel")

DEFAUT: dict = {
    "version": VERSION,
    "nom": "Cartes en cascade puis défilement",
    "description": "Les cartes apparaissent une à une (bandeau du milieu, dévoilement vers le haut, éléments du bas "
                   "en cascade, année en dernier), restent un instant, puis la bande défile vers la gauche jusqu'au "
                   "dernier panneau. Valeurs mesurées sur video111.",
    "format": {"largeur": 1920, "hauteur": 1080, "images_par_seconde": 30},
    "fond": {
        "image": "",                                  # image de fond (vide : couleur ou vidéo)
        "depuis_video": {"fichier": "", "temps": 1.0, "garder_hauteur": 0.90},   # haut de l'image seulement
        "couleur": "#0B0D1E",
        "video_animee": False,                        # True : la vidéo de fond joue (à partir de « temps »)
        "boucle": True,                               # vidéo de fond trop courte : elle recommence
        "changement": {"image": "", "a": 0.0, "fondu": 0.6},   # second fond (image ou vidéo) à partir de … s
        "zoom_lent": 0.0,                             # 0.08 : le fond grossit de 8 % du début à la fin
        "assombrir": 0.0,                             # 0 à 0.9 : fond plus sombre, cartes plus lisibles
        "flou": 0,                                    # px
    },
    "bande": {
        "image": "",                                  # longue image : les cartes côte à côte
        "cartes": [],                                 # ou des cartes séparées, assemblées en une bande
        "projets": [],                                # et/ou des projets de l'éditeur de miniatures (modifiables)
        "ordre": "numero",                            # "numero" (1er nombre du nom : l'année), "nom" ou "tel_quel"
        "espace": 12,                                 # px entre deux cartes (pour une vidéo de 1080 de haut)
        "couleur_espace": "#0B0D1E",
        "decoupe": "auto",                            # "auto" (bandes de fond entre les cartes) ou liste de x en px
        "premier_panneau_intro": True,                # 1er panneau : bandeau du haut plus grand, bas d'un seul bloc
    },
    "apparition": {
        "debut": 4.47,                                # 1re carte (s) ; avant : le fond seul
        "intervalle": 1.27,                           # une carte toutes les … s
        "duree": 1.05,
        "bandeau_milieu": {"zone": [0.415, 0.535], "duree": 0.15, "glissement": 0.22, "flou_px": 28,
                           "depuis": "gauche"},       # côté d'où arrive le bandeau : "gauche" ou "droite"
        "devoilement_haut": {"debut": 0.10, "duree": 0.50, "bord_adouci": 0.07},
        "cascade_bas": [{"zone": [0.535, 0.645], "debut": 0.20}, {"zone": [0.645, 0.80], "debut": 0.35},
                        {"zone": [0.80, 0.86], "debut": 0.50}],
        "fondu_cascade": 0.25,
        "bas": {"depuis": 0.86, "debut": 0.77, "duree": 0.15},
        "bandeau_haut": {"hauteur": 0.115, "debut": 0.88, "duree": 0.17},
        "panneau_intro": {"bandeau_haut": 0.135, "bas_depuis": 0.80},
        "zoom_premiere": {"actif": False, "echelle": 1.6, "duree": 0.8},   # 1re carte : arrive en grand, se pose
        "effet_cartes": {"effet": "aucun", "liste": list(EFFETS), "duree": 0.5, "force": 1.0, "graine": 7},
    },
    "pause_avant_defilement": 2.17,
    "defilement": {"vitesse_px_s": 98.0, "mise_en_route": 0.3, "ralenti_fin": 1.5},
    "ouverture": {"fondu_depuis_noir": 0.0},
    "fin": {"pause": 2.5, "fondu_au_noir": 0.8},
    "son": {"effet": "whoosh", "volume": 0.55, "avance": 0.17,
            "musique": {"fichier": "", "volume": 0.8, "depart": 0.0, "debut": 0.0,
                        "fondu_entree": 2.0, "fondu_sortie": 1.5,
                        "boucle": True}},   # musique plus courte que la vidéo : rejouée sans coupure audible
}


# --------------------------------------------------------------------------- fichiers de règles

def merge(base: dict, over: dict) -> dict:
    """Règles complètes : les valeurs du fichier remplacent celles par défaut (dictionnaires fusionnés)."""
    out = copy.deepcopy(base)
    for k, v in (over or {}).items():
        out[k] = merge(out[k], v) if isinstance(v, dict) and isinstance(out.get(k), dict) else copy.deepcopy(v)
    return out


def load(path: str | Path) -> dict:
    data = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    if not isinstance(data, dict):
        raise ValueError("fichier de règles invalide : un objet JSON est attendu")
    return check(merge(DEFAUT, data))


def save(rules: dict, path: str | Path) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(rules, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return path


def check(r: dict) -> dict:
    """Vérifie les valeurs (message clair si l'une est impossible) ; renvoie les règles."""
    f = r["format"]
    if not (160 <= int(f["largeur"]) <= 7680 and 160 <= int(f["hauteur"]) <= 4320
            and 1 <= int(f["images_par_seconde"]) <= 120):
        raise ValueError("format : largeur, hauteur ou images par seconde hors limites")
    a = r["apparition"]
    if float(a["intervalle"]) <= 0 or float(a["duree"]) <= 0:
        raise ValueError("apparition : l'intervalle et la durée doivent être positifs")
    z = a["bandeau_milieu"]["zone"]
    if not (0 <= z[0] < z[1] <= 1):
        raise ValueError("apparition.bandeau_milieu.zone : deux nombres entre 0 et 1, le premier plus petit")
    if a["bandeau_milieu"].get("depuis", "gauche") not in COTES:
        raise ValueError("apparition.bandeau_milieu.depuis : « gauche » ou « droite »")
    e = a["effet_cartes"]
    if e["effet"] not in CHOIX_EFFET or any(x not in EFFETS for x in e["liste"]):
        raise ValueError(f"apparition.effet_cartes : effets possibles {', '.join(CHOIX_EFFET)}")
    if float(a["zoom_premiere"]["echelle"]) <= 0:
        raise ValueError("apparition.zoom_premiere.echelle doit être positive")
    if float(r["defilement"]["vitesse_px_s"]) <= 0:
        raise ValueError("defilement.vitesse_px_s doit être positive")
    if r["bande"].get("ordre", "numero") not in ORDRES:
        raise ValueError(f"bande.ordre : {', '.join(ORDRES)}")
    if r["son"].get("effet") and r["son"]["effet"] not in sfx.SOUNDS:
        raise ValueError(f"son.effet : sons possibles {', '.join(sfx.SOUNDS)} (vide : aucun)")
    return r


def apercu(r: dict, hauteur: int = 360, fps: int = 15) -> dict:
    """Mêmes règles en petit (aperçu rapide) : tailles en pixels et vitesse ramenées à la nouvelle hauteur."""
    r = merge(DEFAUT, r)
    k = min(1.0, hauteur / int(r["format"]["hauteur"]))
    f = r["format"]
    f["largeur"], f["hauteur"] = max(160, round(f["largeur"] * k / 2) * 2), max(160, round(f["hauteur"] * k / 2) * 2)
    f["images_par_seconde"] = min(int(f["images_par_seconde"]), fps)
    r["defilement"]["vitesse_px_s"] = float(r["defilement"]["vitesse_px_s"]) * k
    r["apparition"]["bandeau_milieu"]["flou_px"] = float(r["apparition"]["bandeau_milieu"]["flou_px"]) * k
    r["fond"]["flou"] = float(r["fond"]["flou"]) * k
    return r


def media(p: str) -> Path:
    q = Path(p)
    return q if q.is_absolute() else paths.MEDIA_DIR / q


# --------------------------------------------------------------------------- courbes

def clamp01(x: float) -> float:
    return min(1.0, max(0.0, x))


def ease_out(x: float) -> float:
    return 1 - (1 - clamp01(x)) ** 3


def smooth(x: float) -> float:
    x = clamp01(x)
    return x * x * (3 - 2 * x)


def bounce(x: float) -> float:
    """0 -> 1 avec rebonds à l'arrivée (comme une balle)."""
    x, n, d = clamp01(x), 7.5625, 2.75
    if x < 1 / d:
        return n * x * x
    if x < 2 / d:
        x -= 1.5 / d
        return n * x * x + 0.75
    if x < 2.5 / d:
        x -= 2.25 / d
        return n * x * x + 0.9375
    x -= 2.625 / d
    return n * x * x + 0.984375


# --------------------------------------------------------------------------- cartes

def detect_cuts(img: Image.Image) -> list[int]:
    """Coupures entre les cartes d'une bande : milieu de chaque bande verticale de couleur de fond (≥ 3 px)."""
    a = np.asarray(img.convert("RGB")).astype(int)
    bg = a[a.shape[0] // 2, min(5, a.shape[1] - 1)]
    gap = (np.abs(a - bg).sum(axis=2) < 30).mean(axis=0) > 0.97
    runs, start = [], None
    for x, g in enumerate(gap):
        if g and start is None:
            start = x
        if not g and start is not None:
            runs.append((start, x - 1))
            start = None
    if start is not None:
        runs.append((start, len(gap) - 1))
    inner = [(s, e) for s, e in runs if e - s >= 2 and s > 0 and e < len(gap) - 1]
    merged: list[list[int]] = []
    for s, e in inner:                                 # bandes séparées par un trait fin : une seule coupure
        if merged and s - merged[-1][1] <= 6:
            merged[-1][1] = e
        else:
            merged.append([s, e])
    return [0] + [(s + e) // 2 for s, e in merged] + [len(gap)]


def card_order(files: list[str], ordre: str = "numero") -> list[str]:
    """Ordre des cartes séparées : par le 1er nombre du nom (l'année), par nom, ou tel quel."""
    if ordre == "tel_quel":
        return list(files)
    if ordre == "nom":
        return sorted(files, key=lambda f: Path(f).name.casefold())

    def key(f):
        m = re.search(r"\d+", Path(f).stem)
        return (0, int(m.group()), Path(f).name.casefold()) if m else (1, 0, Path(f).name.casefold())
    return sorted(files, key=key)


def project_cards(names: list[str]) -> list[str]:
    """Cartes en pleine taille des projets de l'éditeur de miniatures (la dernière version enregistrée)."""
    from .miniature_studio import card_path
    files = [card_path(n) for n in names]
    missing = [n for n, f in zip(names, files) if not f.is_file()]
    if missing:
        raise ValueError("carte pas encore créée pour : " + ", ".join(missing) + ". Ouvre le projet dans l'éditeur "
                         "de miniatures (✏️ Modifier) et clique 💾 Enregistrer (FilCutPush Pro).")
    return [str(f) for f in files]


def build_strip(b: dict, H: int) -> tuple[np.ndarray, list[int]]:
    """Bande à la hauteur H à partir des cartes séparées et des projets de l'éditeur de miniatures, et coupures (au
    milieu des espaces entre les cartes)."""
    gap = max(0, round(float(b.get("espace", 12)) * H / 1080))
    col = [int(b.get("couleur_espace", "#000000").lstrip("#")[i:i + 2] or "0", 16) for i in (0, 2, 4)]
    imgs = []
    files = list(b.get("cartes") or []) + project_cards(list(b.get("projets") or []))
    for f in card_order(files, b.get("ordre", "numero")):
        im = Image.open(media(f)).convert("RGB")
        imgs.append(im.resize((max(1, round(im.width * H / im.height)), H), Image.LANCZOS))
    W = sum(im.width for im in imgs) + gap * len(imgs)
    strip = Image.new("RGB", (W, H), tuple(col))
    x, cuts = gap // 2, [0]
    for im in imgs:
        strip.paste(im, (x, 0))
        x += im.width + gap
        cuts.append(min(W, x - gap // 2))
    cuts[-1] = W
    return np.asarray(strip).astype(np.float32), cuts


def hblur(img: np.ndarray, r: int) -> np.ndarray:
    if r < 1:
        return img
    pad = np.pad(img, ((0, 0), (r, r), (0, 0)), mode="edge")
    c = np.cumsum(pad, axis=1, dtype=np.float64)
    c = np.concatenate([np.zeros_like(c[:, :1]), c], axis=1)
    return ((c[:, 2 * r + 1:] - c[:, :-2 * r - 1]) / (2 * r + 1)).astype(np.float32)


def entry_layer(panel: np.ndarray, s: float, a: dict, intro: bool = False):
    """(image, transparence) d'une carte s secondes après le début de son apparition, ou None avant."""
    if s <= 0:
        return None
    ph, pw, _ = panel.shape
    img = np.zeros_like(panel)
    alpha = np.zeros((ph, pw), np.float32)
    Y = lambda f: int(round(f * ph))                                       # noqa: E731
    bm, dv = a["bandeau_milieu"], a["devoilement_haut"]
    head = a["panneau_intro"]["bandeau_haut"] if intro else a["bandeau_haut"]["hauteur"]
    foot = a["panneau_intro"]["bas_depuis"] if intro else a["bas"]["depuis"]
    lower = [c for c in a["cascade_bas"] if not intro or c["zone"][1] <= foot + 1e-6]
    b0, b1, hh, ft = Y(bm["zone"][0]), Y(bm["zone"][1]), Y(head), Y(foot)
    # 1. bandeau du milieu : arrive par la gauche (ou la droite), flou de mouvement, en fondu
    p = ease_out(s / bm["duree"])
    dx = int(round(bm["glissement"] * pw * (1 - p)))
    band = hblur(panel[b0:b1], int(round(bm["flou_px"] * (1 - p))))
    if dx > 0 and bm.get("depuis", "gauche") == "droite":
        img[b0:b1, dx:] = band[:, :pw - dx]
        alpha[b0:b1, dx:] = p
    elif dx > 0:
        img[b0:b1, :pw - dx] = band[:, dx:]
        alpha[b0:b1, :pw - dx] = p
    else:
        img[b0:b1] = band
        alpha[b0:b1] = p
    # 2. au-dessus : dévoilement vers le haut depuis le bandeau, bord adouci
    r = smooth((s - dv["debut"]) / dv["duree"])
    if r > 0 and b0 > hh:
        feather = max(1.0, dv["bord_adouci"] * ph)
        edge = b0 - r * (b0 - hh + feather)
        ys = np.arange(hh, b0, dtype=np.float32)
        img[hh:b0] = panel[hh:b0]
        fondu = ease_out((s - dv["debut"]) / (dv["duree"] * 0.6))
        alpha[hh:b0] = (np.clip((ys - edge) / feather, 0, 1) * fondu)[:, None]
    # 3. en dessous : les éléments en fondu, l'un après l'autre
    for c in lower:
        k = ease_out((s - c["debut"]) / a["fondu_cascade"])
        if k > 0:
            y0, y1 = Y(c["zone"][0]), Y(c["zone"][1])
            img[y0:y1] = panel[y0:y1]
            alpha[y0:y1] = k
    # 4. bas en fondu, puis le bandeau du haut descend
    k = ease_out((s - a["bas"]["debut"]) / a["bas"]["duree"])
    if k > 0:
        img[ft:] = panel[ft:]
        alpha[ft:] = k
    h = ease_out((s - a["bandeau_haut"]["debut"]) / a["bandeau_haut"]["duree"])
    if h > 0:
        shift = int(round((1 - h) * hh))
        img[0:hh - shift] = panel[shift:hh]
        alpha[0:hh - shift] = h
    return img, alpha


def card_effects(r: dict, n_cards: int) -> list[str]:
    """Effet d'entrée de chaque carte qui apparaît (« aucun », un effet, ou tiré au hasard, toujours le même)."""
    e = r["apparition"]["effet_cartes"]
    if e["effet"] != "aléatoire":
        return [e["effet"]] * n_cards
    choix = list(e["liste"]) or list(EFFETS)
    rng = random.Random(int(e["graine"]))
    return [rng.choice(choix) for _ in range(n_cards)]


def motion(effet: str, s: float, r: dict, first: bool, W: int, H: int) -> dict:
    """Mouvement de la carte entière s secondes après son départ : échelle, angle (°), décalage (px), flash (0-1)."""
    m = {"echelle": 1.0, "angle": 0.0, "dx": 0.0, "dy": 0.0, "flash": 0.0}
    a = r["apparition"]
    z = a["zoom_premiere"]
    if first and z["actif"]:                            # 1re carte : arrive en grand puis se pose à sa place
        m["echelle"] = 1 + (float(z["echelle"]) - 1) * (1 - ease_out(s / max(0.01, float(z["duree"]))))
        return m
    e = a["effet_cartes"]
    p, f = s / max(0.01, float(e["duree"])), float(e["force"])
    reste = 1 - ease_out(p)
    if effet == "glissement":                           # glisse horizontalement (position X par images clés)
        sens = -1 if a["bandeau_milieu"].get("depuis", "gauche") == "gauche" else 1
        m["dx"] = sens * 0.5 * W * f * reste
    elif effet == "zoom":
        m["echelle"] = 1 + 0.35 * f * reste
    elif effet == "rebond":
        m["dy"] = -0.35 * H * f * (1 - bounce(p))
    elif effet == "rotation":
        m["angle"] = 20 * f * reste
        m["echelle"] = 1 + 0.15 * f * reste
    elif effet == "flash":
        m["flash"] = min(1.0, 0.9 * f) * max(0.0, 1 - p / 0.6)
    return m


def transform(img: np.ndarray, al: np.ndarray, echelle: float, angle: float):
    """Carte agrandie et tournée (transparence comprise) ; renvoie (image, transparence)."""
    if abs(echelle - 1) < 1e-3 and abs(angle) < 1e-2:
        return img, al
    h, w = al.shape
    nw, nh = max(1, round(w * echelle)), max(1, round(h * echelle))
    out = []
    for ch in (img[..., 0], img[..., 1], img[..., 2], al):
        im = Image.fromarray(np.ascontiguousarray(ch, np.float32), mode="F").resize((nw, nh), Image.BILINEAR)
        if abs(angle) >= 1e-2:
            im = im.rotate(angle, resample=Image.BILINEAR, expand=True)
        out.append(np.asarray(im))
    return np.stack(out[:3], axis=2), out[3]


def blend(frame: np.ndarray, img: np.ndarray, al: np.ndarray, x: int, y: int) -> None:
    """Pose img (transparence al) en (x, y) sur frame, coupée aux bords de l'image."""
    H, W = frame.shape[:2]
    h, w = al.shape
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x0 >= x1 or y0 >= y1:
        return
    zone = frame[y0:y1, x0:x1]
    zone += (img[y0 - y:y1 - y, x0 - x:x1 - x] - zone) * al[y0 - y:y1 - y, x0 - x:x1 - x, None]


def scroll_offset(t: float, D: float, d: dict) -> float:
    """Décalage de la bande (px) t secondes après le début du défilement."""
    v, ri, ro = d["vitesse_px_s"], d["mise_en_route"], d["ralenti_fin"]
    T = D / v + (ri + ro) / 2
    if t <= 0:
        return 0.0
    if t >= T:
        return D
    if t < ri:
        return v * t * t / (2 * ri)
    if t < T - ro:
        return v * ri / 2 + v * (t - ri)
    return D - v * (T - t) ** 2 / (2 * ro)


# --------------------------------------------------------------------------- fond

def _cover(im: Image.Image, W: int, H: int) -> Image.Image:
    """Remplit W x H (coupé au centre)."""
    k = max(W / im.width, H / im.height)
    im = im.resize((max(W, round(im.width * k)), max(H, round(im.height * k))), Image.LANCZOS)
    x0, y0 = (im.width - W) // 2, (im.height - H) // 2
    return im.crop((x0, y0, x0 + W, y0 + H))


class _VideoReader:
    """Images d'une vidéo qui joue, déjà à la taille W x H (lues dans l'ordre, une par image de la sortie)."""

    def __init__(self, path: Path, start: float, keep_h: float, W: int, H: int, fps: int, loop: bool):
        self.W, self.H, self.n, self.last = W, H, -1, None
        vf = (f"crop=iw:trunc(ih*{max(0.05, min(1.0, keep_h)):.4f}/2)*2:0:0,"
              f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={fps}")
        cmd = [ff.ffmpeg_exe(), "-loglevel", "error", *(["-stream_loop", "-1"] if loop else []),
               "-ss", f"{max(0.0, start):.3f}", "-i", str(path), "-vf", vf, "-an",
               "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
        self.proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)

    def frame(self, i: int) -> Image.Image:
        size = self.W * self.H * 3
        while self.n < i:
            raw = self.proc.stdout.read(size)
            if len(raw) < size:                         # fin de la vidéo : la dernière image reste
                break
            self.last, self.n = raw, self.n + 1
        if self.last is None:
            return Image.new("RGB", (self.W, self.H))
        return Image.frombytes("RGB", (self.W, self.H), self.last)

    def close(self) -> None:
        if self.proc.poll() is None:
            self.proc.kill()
        self.proc.wait()


class Fond:
    """Fond à l'instant t : couleur, image, image tirée d'une vidéo ou vidéo qui joue ; second fond en fondu,
    zoom lent, flou et assombrissement."""

    def __init__(self, r: dict, W: int, H: int, total: float):
        fd, fps = r["fond"], int(r["format"]["images_par_seconde"])
        self.W, self.H, self.fps, self.total = W, H, fps, max(0.01, total)
        self.zoom, self.dark, self.blur = float(fd["zoom_lent"]), float(fd["assombrir"]), float(fd["flou"])
        dv = fd["depuis_video"]
        anim, loop = bool(fd["video_animee"]), bool(fd["boucle"])
        self.color = np.full((H, W, 3), [int(fd.get("couleur", "#000000").lstrip("#")[i:i + 2] or "0", 16)
                                         for i in (0, 2, 4)], np.float32)
        self.src = self._source(fd.get("image") or dv.get("fichier"), float(dv.get("temps", 1.0)),
                                float(dv.get("garder_hauteur", 1.0)), anim, loop)
        ch = fd["changement"]
        self.src2 = self._source(ch["image"], 0.0, float(dv.get("garder_hauteur", 1.0)), anim, loop) \
            if ch.get("image") else None
        self.t2, self.fade2 = float(ch["a"]), float(ch["fondu"])
        videos = [s for s in (self.src, self.src2) if isinstance(s, _VideoReader)]
        self.static = not videos and self.zoom == 0 and self.src2 is None
        self._cache: dict = {}

    def _source(self, p: str, temps: float, keep_h: float, anim: bool, loop: bool):
        """None (couleur), image PIL déjà à la taille, ou lecteur de vidéo qui joue."""
        if not p:
            return None
        path = media(p)
        if ff.media_kind(str(path)) != "video":
            return _cover(Image.open(path).convert("RGB"), self.W, self.H)
        if anim:
            return _VideoReader(path, temps, keep_h, self.W, self.H, self.fps, loop)
        raw = subprocess.run([ff.ffmpeg_exe(), "-loglevel", "error", "-ss", str(temps), "-i", str(path),
                              "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-"],
                             capture_output=True, check=True).stdout
        im = Image.open(BytesIO(raw)).convert("RGB")
        im = im.crop((0, 0, im.width, max(1, int(im.height * keep_h))))
        return _cover(im, self.W, self.H)

    def _one(self, src, t: float) -> np.ndarray:
        if src is None and not self.dark:
            return self.color
        if src is None:
            return self.color * (1 - self.dark)
        im = src.frame(int(round(t * self.fps))) if isinstance(src, _VideoReader) else src
        if self.zoom:
            k = 1 + self.zoom * clamp01(t / self.total)
            w, h = self.W / k, self.H / k
            x0, y0 = (self.W - w) / 2, (self.H - h) / 2
            im = im.resize((self.W, self.H), Image.BILINEAR, box=(x0, y0, x0 + w, y0 + h))
        if self.blur >= 0.5:
            im = im.filter(ImageFilter.GaussianBlur(self.blur))
        a = np.asarray(im).astype(np.float32)
        return a * (1 - self.dark) if self.dark else a

    def at(self, t: float) -> np.ndarray:
        if self.static:
            if "img" not in self._cache:
                self._cache["img"] = self._one(self.src, 0.0)
            return self._cache["img"]
        a = self._one(self.src, t)
        if self.src2 is None or t < self.t2:
            return a
        k = smooth((t - self.t2) / self.fade2) if self.fade2 > 0 else 1.0
        b = self._one(self.src2, t - self.t2)
        return b if k >= 1 else a + (b - a) * k

    def close(self) -> None:
        for s in (self.src, self.src2):
            if isinstance(s, _VideoReader):
                s.close()


def _background(r: dict, W: int, H: int) -> np.ndarray:
    """Fond fixe (première image du fond)."""
    f = Fond(merge(DEFAUT, r), W, H, 1.0)
    try:
        return f.at(0.0).copy()
    finally:
        f.close()


# --------------------------------------------------------------------------- son

def _music(m: dict, total: float) -> np.ndarray:
    """Musique de fond (stéréo) placée dans la vidéo, avec fondu d'entrée et de sortie."""
    out = np.zeros((int(total * RATE) + RATE, 2), np.float32)
    debut = max(0.0, float(m.get("debut", 0.0)))
    if not m.get("fichier") or debut >= total:
        return out
    raw = subprocess.run([ff.ffmpeg_exe(), "-loglevel", "error", "-ss", str(max(0.0, float(m.get("depart", 0.0)))),
                          "-i", str(media(m["fichier"])), "-t", f"{total - debut:.3f}", "-vn", "-f", "f32le",
                          "-ac", "2", "-ar", str(RATE), "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).reshape(-1, 2) * float(m.get("volume", 0.8))
    need = int((total - debut) * RATE)
    if m.get("boucle", True) and 0 < len(x) < need:     # raccord calé sur les temps forts (core/music.py)
        x = music.seamless_loop(x, RATE, need)
    n = len(x)
    env = np.ones(n, np.float32)
    fi, fo = int(float(m.get("fondu_entree", 0)) * RATE), int(float(m.get("fondu_sortie", 0)) * RATE)
    if fi > 0:
        env[:min(fi, n)] *= np.linspace(0, 1, fi, dtype=np.float32)[:min(fi, n)]
    end = int((total - debut) * RATE)                  # fondu de sortie calé sur la fin de la vidéo
    if fo > 0:
        lo = max(0, end - fo)
        seg = np.arange(lo, min(end, n))
        env[seg] *= ((end - seg) / fo).astype(np.float32)
        env[min(end, n):] = 0
    i0 = int(debut * RATE)
    out[i0:i0 + n] += x * env[:, None]
    return out


def soundtrack(r: dict, starts: list[float], total: float) -> np.ndarray:
    """Son de la vidéo : musique de fond + effet sonore à chaque carte qui apparaît (stéréo, RATE)."""
    son = r["son"]
    audio = _music(son["musique"], total)
    if son.get("effet"):
        with wave.open(str(sfx.sound_path(son["effet"]))) as w:
            sr = w.getframerate()
            fx = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
        if sr != RATE:
            fx = np.interp(np.arange(int(len(fx) * RATE / sr)) * sr / RATE, np.arange(len(fx)), fx).astype(np.float32)
        for s in starts:
            i0 = max(0, int((s - float(son.get("avance", 0))) * RATE))
            seg = fx[:max(0, len(audio) - i0)]
            audio[i0:i0 + len(seg)] += float(son.get("volume", 0.5)) * seg[:, None]
    return audio


# --------------------------------------------------------------------------- montage

def plan(r: dict, strip_w: int, cuts: list[int]) -> dict:
    """Minutage du montage : départs des cartes qui apparaissent, début et fin du défilement, durée totale."""
    W = int(r["format"]["largeur"])
    a = r["apparition"]
    first = [i for i in range(len(cuts) - 1) if cuts[i] < W]
    starts = [a["debut"] + a["intervalle"] * n for n in range(len(first))]
    t_scroll = starts[-1] + a["duree"] + r["pause_avant_defilement"]
    D = max(0, strip_w - W)
    d = r["defilement"]
    t_end = t_scroll + (D / d["vitesse_px_s"] + (d["mise_en_route"] + d["ralenti_fin"]) / 2 if D else 0)
    return {"first": first, "starts": starts, "t_scroll": t_scroll, "D": D, "t_end": t_end,
            "total": t_end + r["fin"]["pause"]}


def render(r: dict, out: str | Path, progress=None) -> dict:
    """Fabrique la vidéo décrite par les règles. Renvoie {"video", "duree", "cartes", "log"}."""
    r = check(merge(DEFAUT, r))
    if not r["bande"].get("image") and not r["bande"].get("cartes") and not r["bande"].get("projets"):
        raise ValueError("règles : ni « bande.image » (la longue image des cartes), ni « bande.cartes », "
                         "ni « bande.projets »")
    W, H, FPS = int(r["format"]["largeur"]), int(r["format"]["hauteur"]), int(r["format"]["images_par_seconde"])
    Image.MAX_IMAGE_PIXELS = None
    if r["bande"].get("cartes") or r["bande"].get("projets"):   # cartes séparées : assemblées ici
        strip, cuts = build_strip(r["bande"], H)
    else:
        src = Image.open(media(r["bande"]["image"])).convert("RGB")
        raw_cuts = detect_cuts(src) if r["bande"].get("decoupe", "auto") == "auto" else \
            sorted({0, src.width, *map(int, r["bande"]["decoupe"])})
        k = H / src.height
        strip = np.asarray(src.resize((round(src.width * k), H), Image.LANCZOS)).astype(np.float32)
        cuts = [round(c * k) for c in raw_cuts]
        cuts[-1] = strip.shape[1]
    pl = plan(r, strip.shape[1], cuts)
    a, intro0 = r["apparition"], bool(r["bande"].get("premier_panneau_intro", True))
    panels = [(cuts[i], strip[:, cuts[i]:cuts[i + 1]]) for i in range(len(cuts) - 1)]
    effets = card_effects(r, len(pl["first"]))
    t_move = max(float(a["zoom_premiere"]["duree"]) if a["zoom_premiere"]["actif"] else 0.0,
                 float(a["effet_cartes"]["duree"]) if a["effet_cartes"]["effet"] != "aucun" else 0.0)
    t_card = max(float(a["duree"]), t_move)              # une carte est « posée » quand tout est fini
    total, n_frames = pl["total"], int(round(pl["total"] * FPS))
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)

    wav = out.with_suffix(".son.wav")
    audio = soundtrack(r, pl["starts"], total)
    with wave.open(str(wav), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes((np.clip(audio, -1, 1) * 32767).astype(np.int16).tobytes())

    fond = Fond(r, W, H, total)
    cmd = [ff.ffmpeg_exe(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-i", str(wav), *ff.video_args(18, "medium"), "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.3f}", "-movflags", "+faststart", str(out)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    fade, fade_in = float(r["fin"]["fondu_au_noir"]), float(r["ouverture"]["fondu_depuis_noir"])
    frame = np.empty((H, W, 3), np.float32)               # tampons réutilisés : pas d'allocation par image
    tmp = np.empty((H, W, 3), np.float32)
    last_key, last_bytes = None, b""
    try:
        for f in range(n_frames):
            t = f / FPS
            k_fade = (total - t) / fade if fade > 0 and total - t < fade else 1.0
            if fade_in > 0 and t < fade_in:
                k_fade *= t / fade_in
            if t < pl["t_scroll"]:                          # fond, puis apparition des premières cartes
                done = all(t - s >= t_card for s in pl["starts"])
                key = ("pose", k_fade) if done and fond.static else None   # tout est posé : image identique
                if key is None or key != last_key:
                    np.copyto(frame, fond.at(t))
                    for n, i in enumerate(pl["first"]):
                        x, p = panels[i]
                        w_vis = min(p.shape[1], W - x)
                        s = t - pl["starts"][n]
                        if s >= t_card:                     # carte déjà entrée : copiée telle quelle
                            frame[:, x:x + w_vis] = p[:, :w_vis]
                            continue
                        lay = entry_layer(p, s, a, intro=intro0 and i == 0) if s < a["duree"] else \
                            (p, np.ones(p.shape[:2], np.float32))   # apparition finie, mouvement pas encore
                        if lay is None:
                            continue
                        mv = motion(effets[n], s, r, n == 0, W, H)
                        img, al = transform(*lay, mv["echelle"], mv["angle"])
                        ph, pw = p.shape[:2]
                        cx, cy = x + pw / 2 + mv["dx"], ph / 2 + mv["dy"]
                        blend(frame, img, al, int(round(cx - al.shape[1] / 2)), int(round(cy - al.shape[0] / 2)))
                        if mv["flash"] > 0:                 # flash blanc sur la carte
                            zone = frame[:, max(0, x):x + w_vis]
                            zone += (255 - zone) * mv["flash"]
            else:                                           # défilement continu, au demi-pixel près
                off = scroll_offset(t - pl["t_scroll"], pl["D"], r["defilement"])
                narrow = strip.shape[1] - int(off) < W      # bande moins large que l'image : posée sur le fond
                key = ("fin", k_fade) if off >= pl["D"] and (fond.static or not narrow) else None
                if key is None or key != last_key:
                    o, fr = int(off), off - int(off)
                    o2 = min(o + 1, pl["D"])
                    a_, b_ = strip[:, o:o + W], strip[:, o2:o2 + W]
                    w_s = min(a_.shape[1], b_.shape[1])
                    if w_s < W:
                        np.copyto(frame, fond.at(t))
                    np.subtract(b_[:, :w_s], a_[:, :w_s], out=tmp[:, :w_s])
                    tmp[:, :w_s] *= fr
                    np.add(a_[:, :w_s], tmp[:, :w_s], out=frame[:, :w_s])
            if key is not None and key == last_key:
                data = last_bytes
            else:
                if k_fade < 1:
                    frame *= k_fade
                np.clip(frame, 0, 255, out=frame)
                frame += 0.5
                data = frame.astype(np.uint8).tobytes()
                last_key, last_bytes = key, data
            proc.stdin.write(data)
            if progress and f % FPS == 0:
                progress(f / n_frames, "montage")
        proc.stdin.close()
        err = proc.stderr.read().decode("utf-8", "replace")
        if proc.wait() != 0:
            raise RuntimeError(f"FFmpeg n'a pas pu écrire la vidéo : {err[-400:]}")
    except BaseException:
        proc.kill()
        raise
    finally:
        fond.close()
        wav.unlink(missing_ok=True)
    extra = [x for x in (f"effets {', '.join(effets)}" if any(e != "aucun" for e in effets) else "",
                         "musique" if r["son"]["musique"].get("fichier") else "") if x]
    log = (f"{len(panels)} cartes, {len(pl['first'])} apparaissent ({', '.join(f'{s:.2f}' for s in pl['starts'])} s), "
           f"défilement de {pl['t_scroll']:.2f} à {pl['t_end']:.2f} s, durée {total:.1f} s"
           + (f" ; {' ; '.join(extra)}" if extra else ""))
    return {"video": str(out), "duree": total, "cartes": len(panels), "log": log}
