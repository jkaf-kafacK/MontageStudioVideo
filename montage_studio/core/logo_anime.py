"""Logo FilCutPush animé : la page d'accueil (SVG + CSS) et un logo vidéo transparent pour le Montage.

Animation de la maquette « logo verticale » : la grille de points apparaît, les traits du symbole se dessinent l'un
après l'autre, le point « REC » surgit et clignote deux fois, puis le nom glisse et le slogan arrive mot par mot.
La maquette tourne en boucle (7 s, dont 1 s de disparition) ; ici elle se joue une fois (6 s) et reste affichée :
sur la page d'accueil, un clic sur le logo la rejoue ; dans une vidéo, la dernière image reste à l'écran.

Le symbole a la géométrie de assets/make_logo.py (grille 512) ; la maquette l'écrit sur une grille 600
(x' = 0,75·x + 31, y' = 0,75·y + 31).
"""
from __future__ import annotations

import subprocess
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from . import ff, paths

DUR = 6.0                    # durée de l'animation jouée une fois (la maquette : 7 s en boucle, fondu final compris)
FPS = 30
VERSION = 1                  # à augmenter si l'animation change : les vidéos déjà faites sont alors recréées
NAME, TAGLINE = "FilCutPush", "Capture, cut and push"
WORDS = ("Capture,", "cut", "and push")
FONT = paths.APP_DIR / "fonts" / "Inter.ttf"

# --- symbole (grille 512, comme assets/make_logo.py) ------------------------------------------------------
STROKE = 18.5
P = {"A": (76, 121), "B": (256, 121), "C": (76, 211), "D": (436, 211), "E": (166, 121), "F": (166, 211),
     "G": (436, 120), "H": (436, 391), "I": (76, 391), "J": (166, 391), "K": (256, 211), "L": (256, 391)}
DOT = (436, 120, 26.5)
GRID_X, GRID_Y = (76, 166, 256, 346, 436), (121, 211, 301, 391)   # points de la grille (maquette : pas de 120)

# Tracés de la maquette, dans l'ordre où ils se dessinent : (points, début, fin) en part de DUR.
# Minutage de la maquette (7 s, 86 % visibles) ramené à une seule lecture : t' = t / 0,86.
PATHS = [
    ("BACDB", 0.070, 0.279),     # k  : haut, gauche et bas du cadre, puis la diagonale vers le haut
    ("AD", 0.163, 0.349),        # k2 : diagonale du cadre
    ("AEFKJA", 0.279, 0.488),    # b  : petit montant, diagonale du milieu, retour en V
    ("IHGL", 0.395, 0.628),      # r  : bas, montant droit, grande diagonale
    ("IB", 0.465, 0.651),        # r2 : diagonale de gauche
]
GRID_IN = (0.0, 0.093)           # apparition de la grille de points
GRID_OUT = (0.70, 0.80)          # vidéo seulement : la grille (repères de construction) s'efface ensuite
# point « REC » : (temps, échelle, opacité)
REC = [(0.628, 0.0, 0.0), (0.674, 1.15, 1.0), (0.709, 1.0, 1.0), (0.767, 1.0, 0.2), (0.826, 1.0, 1.0),
       (0.884, 1.0, 0.2), (0.942, 1.0, 1.0)]
NAME_IN = (0.605, 0.721)
WORDS_IN = ((0.721, 0.791), (0.767, 0.837), (0.814, 0.884))

DRAW_EASE = (0.65, 0.0, 0.35, 1.0)    # tracés
TEXT_EASE = (0.2, 0.7, 0.2, 1.0)      # nom et slogan
EASE = (0.25, 0.1, 0.25, 1.0)         # CSS « ease » (grille, point)


def bezier(t: float, curve: tuple[float, float, float, float]) -> float:
    """Courbe d'accélération CSS cubic-bezier(x1, y1, x2, y2) en t (0 à 1)."""
    if t <= 0:
        return 0.0
    if t >= 1:
        return 1.0
    x1, y1, x2, y2 = curve
    lo, hi, u = 0.0, 1.0, t
    for _ in range(40):                 # x(u) = t par dichotomie (x croît toujours entre 0 et 1)
        u = (lo + hi) / 2
        x = 3 * (1 - u) ** 2 * u * x1 + 3 * (1 - u) * u ** 2 * x2 + u ** 3
        lo, hi = (u, hi) if x < t else (lo, u)
    return 3 * (1 - u) ** 2 * u * y1 + 3 * (1 - u) * u ** 2 * y2 + u ** 3


def phase(f: float, span: tuple[float, float], curve=EASE) -> float:
    a, b = span
    return bezier((f - a) / (b - a), curve)


def rec_state(f: float) -> tuple[float, float]:
    """(échelle, opacité) du point « REC » à l'instant f (0 à 1)."""
    if f <= REC[0][0]:
        return 0.0, 0.0
    for (t0, s0, o0), (t1, s1, o1) in zip(REC, REC[1:]):
        if f <= t1:
            k = bezier((f - t0) / (t1 - t0), EASE)
            return s0 + (s1 - s0) * k, o0 + (o1 - o0) * k
    return 1.0, 1.0


# --- page d'accueil -------------------------------------------------------------------------------------------
def _design(pt: str) -> str:
    """Point du symbole sur la grille de la maquette (pas de 120, x de 60 à 540, y de 120 à 480)."""
    x, y = ((v - 31) / 0.75 for v in P[pt])
    return f"{round((x - 60) / 120) * 120 + 60} {round(y / 120) * 120}"


def home_html() -> str:
    """Bloc de l'accueil : symbole animé (valeurs de la maquette, grille 600), nom et slogan. Couleurs en CSS."""
    dots = "".join(f'<circle class="fcp-pt" cx="{(x - 31) / 0.75:g}" cy="{(y - 31) / 0.75:g}" r="5"/>'
                   for y in GRID_Y for x in GRID_X)
    lines = "".join(f'<path class="fcp-ln fcp-l{i}" pathLength="1" d="M{_design(pts[0])} '
                    + " ".join(f"L{_design(p)}" for p in pts[1:]) + '"/>'
                    for i, (pts, _a, _b) in enumerate(PATHS))
    words = "".join(f'<span class="fcp-w fcp-w{i}">{w}</span>' for i, w in enumerate(WORDS))
    return (f'<div class="fcp-anim" title="{NAME}">'
            f'<svg viewBox="20 70 560 430" role="img" aria-label="Logo {NAME}">{dots}'
            f'<g class="fcp-traits">{lines}</g><circle class="fcp-rec" cx="540" cy="120" r="36"/></svg>'
            f'<div class="fcp-nom">{NAME}</div><div class="fcp-slogan">{words}</div></div>')


# --- logo vidéo (Montage) ---------------------------------------------------------------------------------------
VARIANTS = {"logo complet": "complet", "icône": "icone"}
# logo complet : positions du texte dans le cadre 1720 × 512 (valeurs de assets/make_logo.py, vérifiées par un test)
LOCKUP = {"x": 600.0, "name_size": 218.03, "name_base": 270.57, "tag_size": 63.23, "tag_base": 381.95}
INK_VIDEO, TAG_VIDEO, GRID_VIDEO = (250, 250, 250), (212, 212, 216), (255, 255, 255, 90)
INK_ICON, DOT_ICON, GRID_ICON = (10, 10, 10), (79, 79, 79), (207, 207, 207, 255)
TILE, TILE_EDGE, TILE_RADIUS = (255, 255, 255), (226, 226, 226), 112


@lru_cache(maxsize=8)
def _font(size: int, weight: int, opsz: float) -> ImageFont.FreeTypeFont:
    f = ImageFont.truetype(str(FONT), max(1, size))
    f.set_variation_by_axes([opsz, weight])
    return f


def _text(text: str, size: int, weight: int, opsz: float, color) -> Image.Image:
    f = _font(size, weight, opsz)
    l, t, r, b = f.getbbox(text, anchor="ls")
    img = Image.new("RGBA", (r - l + 4, b - t + 4), (0, 0, 0, 0))
    ImageDraw.Draw(img).text((2 - l, 2 - t), text, font=f, fill=color, anchor="ls")
    img.info["base"], img.info["ox"] = 2 - t, 2 - l     # origine du texte (ligne de base) dans l'image
    return img


def _polyline(d: ImageDraw.ImageDraw, pts: list[tuple[float, float]], progress: float, width: float, color) -> None:
    """Dessine la part `progress` (0 à 1) d'une ligne brisée, bouts et angles arrondis."""
    if progress <= 0:
        return
    seg = [(a, b, ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5) for a, b in zip(pts, pts[1:])]
    left = sum(s[2] for s in seg) * min(1.0, progress)
    r = width / 2
    d.ellipse([pts[0][0] - r, pts[0][1] - r, pts[0][0] + r, pts[0][1] + r], fill=color)
    for a, b, n in seg:
        if left <= 0:
            break
        k = min(1.0, left / n) if n else 1.0
        end = (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)
        d.line([a, end], fill=color, width=round(width))
        d.ellipse([end[0] - r, end[1] - r, end[0] + r, end[1] + r], fill=color)
        left -= n


def _mark(img: Image.Image, f: float, k: float, ox: float, oy: float, ink, dot, grid) -> None:
    """Symbole à l'instant f : grille, tracés, point « REC » (k : pixels par unité de la grille 512)."""
    d = ImageDraw.Draw(img)
    g = phase(f, GRID_IN) * (1 - phase(f, GRID_OUT))
    if g > 0:
        r = 5 * 0.75 * k
        fill = (*grid[:3], round(grid[3] * g))
        layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        for y in GRID_Y:
            for x in GRID_X:
                cx, cy = ox + x * k, oy + y * k
                ld.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill)
        img.alpha_composite(layer)
    for pts, a, b in PATHS:
        _polyline(d, [(ox + P[p][0] * k, oy + P[p][1] * k) for p in pts], phase(f, (a, b), DRAW_EASE),
                  STROKE * k, ink)
    s, o = rec_state(f)
    if s > 0 and o > 0:
        cx, cy, r = DOT
        r *= s * k
        layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(layer).ellipse([ox + cx * k - r, oy + cy * k - r, ox + cx * k + r, oy + cy * k + r],
                                      fill=(*dot, round(255 * o)))
        img.alpha_composite(layer)


def _shadow(img: Image.Image, radius: float) -> Image.Image:
    """Ombre douce sous le logo blanc : lisible même sur une vidéo claire."""
    a = img.getchannel("A").filter(ImageFilter.GaussianBlur(radius)).point(lambda v: v * 0.45)
    out = Image.new("RGBA", img.size, (0, 0, 0, 0))
    out.putalpha(a)
    out.alpha_composite(img)
    return out


class _Complet:
    """Symbole + nom + slogan, en blanc (même disposition que assets/logo_dark.png : cadre 1720 × 512)."""

    def __init__(self, height: int):
        self.k = height / 512
        self.size = (round(1720 * self.k), height)
        self.pad = round(24 * self.k)
        # disposition de assets/make_logo.py (_lockup_layout, cadre 512) : la dernière image = logo_dark.png
        name_size, tag_size = LOCKUP["name_size"] * self.k, LOCKUP["tag_size"] * self.k
        self.name = _text(NAME, round(name_size), 600, 32, INK_VIDEO)
        self.words = [_text(w, round(tag_size), 400, 18, TAG_VIDEO) for w in WORDS]
        tf = _font(round(tag_size), 400, 18)
        self.x = LOCKUP["x"] * self.k
        self.word_x = [self.x + tf.getlength(" ".join(WORDS[:i]) + (" " if i else "")) for i in range(len(WORDS))]
        self.name_base, self.tag_base = LOCKUP["name_base"] * self.k, LOCKUP["tag_base"] * self.k

    def frame(self, f: float) -> Image.Image:
        W, H = self.size
        img = Image.new("RGBA", (W + 2 * self.pad, H + 2 * self.pad), (0, 0, 0, 0))
        _mark(img, f, self.k, self.pad, self.pad, INK_VIDEO, INK_VIDEO, GRID_VIDEO)
        n = phase(f, NAME_IN, TEXT_EASE)
        if n > 0:
            self._paste(img, self.name, self.x - 18 * self.k * (1 - n), self.name_base, n)
        for w, x, span in zip(self.words, self.word_x, WORDS_IN):
            p = phase(f, span, TEXT_EASE)
            if p > 0:
                self._paste(img, w, x, self.tag_base + 9 * self.k * (1 - p), p)
        return _shadow(img, 6 * self.k)

    def _paste(self, img: Image.Image, txt: Image.Image, x: float, base: float, alpha: float) -> None:
        t = txt if alpha >= 1 else txt.copy()
        if alpha < 1:
            t.putalpha(t.getchannel("A").point(lambda v: round(v * alpha)))
        img.alpha_composite(t, (round(self.pad + x - txt.info["ox"]), round(self.pad + base - txt.info["base"])))


class _Icone:
    """Icône animée : carré blanc arrondi (comme assets/logo_icon.png), symbole noir, point gris."""

    def __init__(self, height: int):
        self.k = height / 512
        self.size = (height, height)

    def frame(self, f: float) -> Image.Image:
        W, H = self.size
        img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        t = phase(f, (0.0, 0.08))
        if t > 0:
            s = 0.85 + 0.15 * t
            tile = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            m, e = W * (1 - s) / 2, max(1.0, 2 * self.k)
            ImageDraw.Draw(tile).rounded_rectangle([m + e / 2, m + e / 2, W - m - e / 2, H - m - e / 2],
                                                   radius=TILE_RADIUS * self.k * s, fill=TILE, outline=TILE_EDGE,
                                                   width=round(e))
            tile.putalpha(tile.getchannel("A").point(lambda v: round(v * t)))
            img.alpha_composite(tile)
        _mark(img, f, self.k, 0, 0, INK_ICON, DOT_ICON, GRID_ICON)
        return img


SS = 2                       # images dessinées deux fois plus grandes, puis réduites : bords lisses


def frames(variant: str, height: int):
    """Images RGBA de l'animation (FPS images par seconde, DUR secondes)."""
    maker = _Icone(height * SS) if VARIANTS.get(variant, variant) == "icone" else _Complet(height * SS)
    n = round(DUR * FPS)
    for i in range(n + 1):
        im = maker.frame(i / n)
        yield im.resize((im.width // SS, im.height // SS), Image.LANCZOS)


def video_path(variant: str) -> Path:
    return paths.MEDIA_DIR / "logos" / f"filcutpush_anime_{VARIANTS.get(variant, variant)}_v{VERSION}.mov"


def ensure(variant: str = "logo complet", height: int = 0) -> str:
    """Vidéo transparente du logo animé (MOV, codec PNG), créée au premier usage puis réutilisée."""
    key = VARIANTS.get(variant, variant)
    if key not in VARIANTS.values():
        raise ValueError(f"variante inconnue : {variant}")
    out = video_path(key)
    if out.exists():
        return str(out)
    height = height or (512 if key == "icone" else 360)
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix(".part.mov")
    it = frames(key, height)
    first = next(it)
    W, H = first.size
    proc = subprocess.Popen([ff.ffmpeg_exe(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba",
                             "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "png", "-pix_fmt", "rgba",
                             "-f", "mov", str(tmp)], stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    try:
        proc.stdin.write(first.tobytes())
        for im in it:
            proc.stdin.write(im.tobytes())
        proc.stdin.close()
        err = proc.stderr.read().decode("utf-8", "replace")
        if proc.wait() != 0:
            raise RuntimeError(f"FFmpeg n'a pas pu écrire le logo animé : {err[-400:]}")
    except BaseException:
        proc.kill()
        tmp.unlink(missing_ok=True)
        raise
    tmp.replace(out)
    return str(out)
