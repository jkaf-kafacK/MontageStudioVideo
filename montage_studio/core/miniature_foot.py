"""Modèles de miniatures pour le football : « Matchs du jour » (liste des rencontres) et « Score » (résultat + image).

Les logos des clubs sont cherchés dans la médiathèque d'après le nom de l'équipe (ex. « psv.png » pour « PSV
Eindhoven », « porto.png » pour « FC Porto ») : dossier medias/logos d'abord, puis medias. Sans logo trouvé, un
disque coloré avec les initiales du club. Les logos (marques des clubs) sont fournis par l'utilisateur.
"""
from __future__ import annotations

import hashlib
import re
import unicodedata
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps

from . import paths

NAVY_TOP, NAVY_BOTTOM = (12, 26, 74), (4, 9, 32)
ROW_FILL, ROW_EDGE, VS_FILL = (13, 36, 96), (70, 120, 230), (6, 16, 52)
MAX_ROWS = 12
LOGO_EXT = {".png", ".webp", ".jpg", ".jpeg"}
_IGNORED = {"fc", "cf", "ac", "as", "sc", "sv", "afc", "ssc", "club", "de", "the", "real", "calcio", "logo"}
# surnoms courants dans les noms de fichiers -> mots du nom officiel
ALIASES = {"real": "real madrid", "barca": "barcelona", "psg": "paris", "juve": "juventus", "atleti": "atletico", "spurs": "tottenham",
           "gunners": "arsenal", "bvb": "dortmund", "om": "marseille", "ol": "lyon",
           "manu": "manchester united", "mancity": "manchester city"}

TEMPLATES = {
    "matchs": {"name": "Matchs du jour · liste", "ico": "⚽", "images": 1,
               "sources": ["Image d'en-tête (coupe, stade…)"],
               "desc": "Le programme des matchs : un grand titre, la date, puis une ligne par rencontre avec les "
                       "logos des deux clubs (trouvés dans la médiathèque d'après leur nom).",
               "fields": ["titre", "bandeau", "liste"],
               "labels": {"bandeau": "Date (sous le titre)",
                          "liste": "Matchs (un par ligne : Équipe 1 vs Équipe 2)"},
               "example": {"titre": "Today's *matches*", "bandeau": "Wednesday · 09.12.2026",
                           "liste": "Real Betis vs Como\nBratislava vs Shakhtar\nLiverpool vs FC Porto\n"
                                    "Arsenal vs Real Madrid\nDortmund vs Inter\nPSV Eindhoven vs Atlético"}},
    "score": {"name": "Score · résultat", "ico": "🥅", "images": 1,
              "sources": ["L'image sous le score (action, réaction, mème…)"],
              "desc": "Le résultat en haut (logos des deux clubs, score, buteurs) et ton image en dessous : "
                      "réaction après un match, résumé, mème.",
              "fields": ["label_a", "label_b", "titre", "badge", "bandeau"],
              "garder": ["label_a", "label_b"],     # noms des équipes : servent à trouver les logos, restent dans le fond
              "labels": {"label_a": "Équipe 1", "label_b": "Équipe 2", "titre": "Score",
                         "badge": "Buteurs équipe 1 (· pour aller à la ligne)",
                         "bandeau": "Buteurs équipe 2 (· pour aller à la ligne)"},
              "example": {"label_a": "Paris SG", "label_b": "Bratislava", "titre": "3 - 0",
                          "badge": "Dembélé 17', 23' · Ferran 31'", "bandeau": ""}},
}


# --------------------------------------------------------------------------- logos des clubs

def _norm(text: str) -> str:
    t = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9 ]+", " ", t)


def _stem(p: Path) -> str:
    s = re.sub(r"(_?\d+)+$", "", _norm(p.stem).replace(" ", "_").strip("_"))
    return re.sub(r"_?logo$|^logo_?", "", s).replace("_", "")


def _logo_files() -> list[tuple[str, Path]]:
    out = []
    for d in (paths.MEDIA_DIR / "logos", paths.MEDIA_DIR):
        if d.is_dir():
            for p in sorted(d.iterdir()):
                st = _stem(p)
                if p.suffix.lower() in LOGO_EXT and len(st) >= 3 and not st.startswith(("screenshot", "chatgpt")):
                    out.append((st, p))
    return out


def find_logo(team: str, files: list[tuple[str, Path]] | None = None) -> Path | None:
    """Fichier du logo d'une équipe, d'après son nom (le plus ressemblant), ou None."""
    words = [w for w in _norm(team).split() if w]
    full = "".join(words)
    keys = [w for w in words if w not in _IGNORED and len(w) >= 3]
    if not full:
        return None
    best, score = None, 0
    for st, p in (files if files is not None else _logo_files()):
        alias = ALIASES.get(st, "").split()
        alias_ok = bool(alias) and all(a in words for a in alias)
        if st in _IGNORED:                     # mot trop courant (« real ») : seulement par son surnom exact
            s = 80 if alias_ok else 0
        else:
            s = 100 if st == full else 85 if st in keys else 80 if alias_ok else \
                70 if len(full) >= 4 and full in st else 60 if len(st) >= 4 and st in full else \
                50 if any(len(k) >= 4 and st.startswith(k) for k in keys) else 0
        if s > score:
            best, score = p, s
    return best


def _initials(team: str) -> str:
    words = [w for w in _norm(team).split() if w not in _IGNORED] or _norm(team).split() or ["?"]
    return (words[0][:3] if len(words) == 1 else "".join(w[0] for w in words[:2])).upper()


def _badge_logo(team: str, d: float, files, ring=(20, 34, 80)) -> Image.Image:
    """Logo rond du club (disque blanc, logo entier dedans) ; sans fichier : initiales sur un disque coloré."""
    d = max(8, int(d))
    disc = Image.new("RGBA", (d, d), (0, 0, 0, 0))
    dr = ImageDraw.Draw(disc)
    p = find_logo(team, files)
    if p is not None:
        try:
            im = ImageOps.exif_transpose(Image.open(p)).convert("RGBA")
        except OSError:
            p = None
    if p is None:
        h = int(hashlib.md5(team.encode()).hexdigest()[:6], 16)
        col = tuple(60 + (h >> s & 0xFF) * 150 // 255 for s in (16, 8, 0))
        dr.ellipse((0, 0, d - 1, d - 1), fill=col + (255,), outline=(255, 255, 255, 255), width=max(1, d // 22))
        txt = _initials(team)
        f = L._fit_font(txt, d * 0.7, d * 0.42)
        dr.text((d / 2, d / 2), txt, font=f, fill="#FFFFFF", anchor="mm")
        return disc
    dr.ellipse((0, 0, d - 1, d - 1), fill=(255, 255, 255, 255), outline=ring + (255,), width=max(1, d // 26))
    inner = int(d * 0.72)
    im.thumbnail((inner, inner), Image.LANCZOS)
    disc.alpha_composite(im, ((d - im.width) // 2, (d - im.height) // 2))
    return disc


# --------------------------------------------------------------------------- petits outils

def _italic(c: Image.Image, draw, box, k: float = 0.2) -> None:
    """Dessine (draw(layer)) sur un calque transparent puis le penche (faux italique) autour de box."""
    layer = Image.new("RGBA", c.size, (0, 0, 0, 0))
    draw(layer)
    x0, y0, x1, y1 = (int(v) for v in box)
    pad = int((y1 - y0) * k) + 2
    x0, x1 = max(0, x0 - pad), min(c.width, x1 + pad)
    part = layer.crop((x0, y0, x1, y1))
    h = part.height
    part = part.transform(part.size, Image.AFFINE, (1, k, -k * h / 2, 0, 1, 0), Image.BICUBIC)
    c.alpha_composite(part, (x0, y0))


def _glow(c: Image.Image, cx, cy, r, color, alpha=150) -> None:
    g = Image.new("L", c.size, 0)
    ImageDraw.Draw(g).ellipse((cx - r, cy - r, cx + r, cy + r), fill=alpha)
    M._shade(c, g.filter(ImageFilter.GaussianBlur(r * 0.45)), color)


def _matches(text: str) -> list[tuple[str, str]]:
    out = []
    for line in (text or "").splitlines():
        line = line.strip(" •-–·\t")
        if not line:
            continue
        parts = re.split(r"\s+(?:vs\.?|v\.?|contre|–|-)\s+", line, maxsplit=1, flags=re.IGNORECASE)
        out.append((parts[0].strip(), parts[1].strip() if len(parts) > 1 else ""))
    return out[:MAX_ROWS]


def _hex(dr, box, fill, edge, w) -> None:
    x0, y0, x1, y1 = box
    k = (y1 - y0) * 0.32
    pts = [(x0 + k, y0), (x1 - k, y0), (x1, (y0 + y1) / 2), (x1 - k, y1), (x0 + k, y1), (x0, (y0 + y1) / 2)]
    dr.polygon(pts, fill=fill, outline=edge, width=w)


def _name_zone(box) -> float:
    """Largeur disponible pour le nom d'une équipe dans une ligne (entre le logo et la case « VS »)."""
    x0, y0, x1, y1 = box
    h = y1 - y0
    return max(10.0, ((x1 - x0) / 2 - h * 0.75) - h * 0.98 * 1.08 - h * 0.12)


def _lines(name: str, f, w: float) -> list[str]:
    """Le nom sur une ligne, ou sur deux (coupé au mot le plus proche du milieu) s'il est trop large."""
    if f.getlength(name) <= w or " " not in name:
        return [name]
    words = name.split()
    cut = min(range(1, len(words)), key=lambda i: abs(len(" ".join(words[:i])) - len(" ".join(words[i:]))))
    return [" ".join(words[:cut]), " ".join(words[cut:])]


def _name_font(names: list[str], w: float, h: float):
    """Même taille pour tous les noms : la plus grande où chacun tient (sur deux lignes au besoin)."""
    size = h * 0.36
    while size > h * 0.16:
        f = L._font(size, None, 800)
        if all(max(f.getlength(x) for x in _lines(n, f, w)) <= w and
               (len(_lines(n, f, w)) == 1 or size * 2.1 <= h * 0.86) for n in names):
            return f
        size *= 0.94
    return L._font(size, None, 800)


def _row(c, box, a, b, u, files, accent, f=None) -> None:
    """Une rencontre : barre arrondie, logo + nom de chaque équipe, « VS » au centre."""
    x0, y0, x1, y1 = box
    h = y1 - y0
    d = h * 0.98
    bar = Image.new("RGBA", c.size, (0, 0, 0, 0))
    dr = ImageDraw.Draw(bar)
    bx0, bx1 = x0 + d * 0.5, x1 - d * 0.5
    dr.rounded_rectangle((bx0, y0 + h * 0.06, bx1, y1 - h * 0.06), radius=h * 0.16, fill=ROW_FILL + (235,),
                         outline=ROW_EDGE + (255,), width=max(1, int(u * 2)))
    vw = h * 1.5
    cx = (x0 + x1) / 2
    _hex(dr, (cx - vw / 2, y0 + h * 0.02, cx + vw / 2, y1 - h * 0.02), VS_FILL + (255,), ROW_EDGE + (255,),
         max(1, int(u * 2)))
    c.alpha_composite(bar)
    vf = L._font(h * 0.42, "Poppins-Black.ttf", 900)
    _italic(c, lambda lay: ImageDraw.Draw(lay).text((cx, (y0 + y1) / 2), "VS", font=vf, fill="#FFFFFF", anchor="mm"),
            (cx - vw / 2, y0, cx + vw / 2, y1), 0.22)
    for team, side in ((a, -1), (b, 1)):
        if not team:
            continue
        logo = _badge_logo(team, d, files)
        lx = x0 if side < 0 else x1 - d
        M._paste(c, logo, lx, (y0 + y1) / 2 - d / 2, shadow=u * 3)
        zone = ((x0 + d * 1.08, cx - vw / 2 - h * 0.12) if side < 0 else (cx + vw / 2 + h * 0.12, x1 - d * 1.08))
        name = team.upper()
        w = max(10, zone[1] - zone[0])
        ff = f or _name_font([name], w, h)
        lines = _lines(name, ff, w)
        if max(ff.getlength(x) for x in lines) > w:          # nom très long : réduit pour lui seul
            ff = L._fit_w(max(lines, key=ff.getlength), w, ff.size, 800)
        step = ff.size * 1.05
        y = (y0 + y1) / 2 - step * (len(lines) - 1) / 2
        for line in lines:
            ImageDraw.Draw(c).text(((zone[0] + zone[1]) / 2, y), line, font=ff, fill="#FFFFFF", anchor="mm")
            y += step


def _background(W, H, im, face, header_h) -> Image.Image:
    c = L._gradient(W, H, NAVY_TOP, NAVY_BOTTOM)
    if im is not None and header_h > 0:
        head = L._faded(im, face, W, header_h, 0.5, 0.4, 0.4)
        a = np.asarray(head.getchannel("A"), np.float32) / 255
        a *= np.clip(np.linspace(1.6, 0, header_h), 0, 1)[:, None]          # le bas de l'image s'efface
        head.putalpha(Image.fromarray((a * 255).astype(np.uint8), "L"))
        c.alpha_composite(head)
    return c


# --------------------------------------------------------------------------- modèles

def _matchs(s, W, H, u, srcs):
    v = L._v(W, H)
    rows = _matches(s["liste"]) or [("Équipe 1", "Équipe 2")]
    files = _logo_files()
    im, face = M._pick(srcs, 0) if srcs else (None, None)
    wide = W > H * 1.2
    head_h = int(H * (0.34 if v else 0.42 if wide else 0.36))
    c = _background(W, H, im, face, head_h)
    _glow(c, W * 0.5, head_h * 0.95, min(W, H) * 0.5, (40, 90, 230), 110)
    # titre penché, mots *entre étoiles* en couleur d'accent, puis la date en petites capitales espacées
    ty0, ty1 = head_h * (0.56 if v else 0.46), head_h * (0.86 if v else 0.82)
    tb = (W * 0.04, ty0, W * 0.96, ty1)
    _italic(c, lambda lay: M._text(lay, s["titre"], tb, font="Poppins-Black.ttf", start=u * 120, accent=s["accent"],
                                   max_lines=1, shadow=u * 6, pitch_k=1.05), (0, ty0, W, ty1), 0.16)
    date = s["bandeau"].strip().upper()
    if date:
        f = L._fit_w(date, W * 0.8, u * (26 if v else 24), 700, 0.18)
        L._spaced(ImageDraw.Draw(c), W / 2, ty1 + f.size * 1.25, date, f, (190, 205, 235), f.size * 0.18)
    top = ty1 + u * (60 if date else 30)
    cols = 2 if wide and len(rows) > 5 else 1
    per = -(-len(rows) // cols)
    gap = u * (10 if v else 8)
    rh = min((H * 0.975 - top - gap * (per - 1)) / per, u * (96 if v else 84))
    cw = (W * (0.92 if cols == 1 else 0.95)) / cols - (u * 16 if cols > 1 else 0)
    total_h = per * rh + gap * (per - 1)
    y_start = top + max(0, (H * 0.975 - top - total_h) / 2)
    names = [n.upper() for ab in rows for n in ab if n]
    font = _name_font(names, _name_zone((0, 0, cw, rh)), rh) if names else None
    for i, (a, b) in enumerate(rows):
        col, r = divmod(i, per)
        x0 = (W - cols * cw - (cols - 1) * u * 32) / 2 + col * (cw + u * 32)
        y0 = y_start + r * (rh + gap)
        _row(c, (x0, y0, x0 + cw, y0 + rh), a, b, u, files, s["accent"], font)
    return c


def _score(s, W, H, u, srcs):
    v = L._v(W, H)
    im, face = M._pick(srcs, 0)
    files = _logo_files()
    panel_h = int(H * (0.36 if v else 0.42))
    c = Image.new("RGBA", (W, H), (20, 20, 24, 255))
    c.paste(L._photo(im, face, W, H - panel_h, 0, 0.5, 0.42, 0.34), (0, panel_h))
    panel = L._gradient(W, panel_h, (66, 69, 76), (44, 46, 52))
    c.alpha_composite(panel, (0, 0))
    ImageDraw.Draw(c).rectangle((0, panel_h - max(2, int(u * 3)), W, panel_h), fill=(20, 20, 24, 255))
    d = min(panel_h * (0.56 if v else 0.62), W * (0.3 if v else 0.2))
    cy = panel_h * (0.36 if s["badge"].strip() or s["bandeau"].strip() else 0.5)
    margin = W * (0.04 if v else 0.08)
    for team, x in ((s["label_a"] or "Équipe 1", margin), (s["label_b"] or "Équipe 2", W - margin - d)):
        M._paste(c, _badge_logo(team, d, files, ring=(30, 30, 36)), x, cy - d / 2, shadow=u * 6)
    score = s["titre"].strip() or "0 - 0"
    zone_w = W - 2 * (margin + d) - W * 0.04
    f = L._fit_font(score, zone_w, d * 0.95, "PlayfairDisplay.ttf", max_h=d * 0.62)
    ImageDraw.Draw(c).text((W / 2, cy), score, font=f, fill="#FFFFFF", anchor="mm",
                           stroke_width=max(1, int(u * 1.5)), stroke_fill=(30, 30, 36))
    # buteurs : sous le logo de leur équipe, une ligne par « · »
    fs = L._font(u * (24 if v else 22), None, 700)
    for txt, x, anchor in ((s["badge"], margin + d * 0.5, "ma"), (s["bandeau"], W - margin - d * 0.5, "ma")):
        lines = [t.strip() for t in txt.split("·") if t.strip()][:3]
        y = cy + d / 2 + u * 14
        for line in lines:
            ImageDraw.Draw(c).text((x, y), line, font=fs, fill="#FFFFFF", anchor=anchor)
            y += fs.size * 1.25
    return c


RENDERERS = {"matchs": _matchs, "score": _score}

# en bas du fichier (comme miniature_library) : miniature importe ce module pendant son propre chargement
from . import miniature as M  # noqa: E402
from . import miniature_library as L  # noqa: E402
