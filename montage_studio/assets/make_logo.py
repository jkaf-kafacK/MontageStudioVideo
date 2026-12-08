"""Génère le logo FilCutPush (SVG, PNG, ICO, icônes de l'application de bureau) à partir d'une seule géométrie.

Lancer (fontTools sert à écrire le nom en tracés dans les SVG, pour qu'ils ne dépendent d'aucune police installée) :
    uv run --no-project --with fonttools --with pillow --with numpy python assets/make_logo.py
Sans fontTools, le script marche aussi : le nom des SVG est alors un texte en police Inter.

Le symbole est fait de traits droits d'épaisseur constante (bouts arrondis) et d'un point, sur une grille de
512 × 512 : il est donc net à toutes les tailles et se décline en noir (fond clair) ou en blanc (fond sombre).
  * icône (logo_icon, favicon, .ico, application de bureau) : symbole noir sur un carré blanc arrondi,
    point gris foncé, comme l'icône d'application fournie ;
  * logo complet (logo, logo_dark) : symbole + « FilCutPush » + « Capture, cut and push » (police Inter).
Les tailles restent celles de l'ancien logo (icône carrée, logo complet 1720 × 512) : les vidéos où le
« Logo FilCutPush » a déjà été ajouté peuvent toujours être nettoyées.
"""
from __future__ import annotations

import shutil
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
FONT = HERE.parent / "fonts" / "Inter.ttf"
DOCS_LOGO = HERE.parent.parent / "docs" / "img" / "logo.svg"            # logo du site (GitHub Pages)
DESKTOP_ICONS = HERE.parent.parent / "desktop" / "src-tauri" / "icons"   # application de bureau (Tauri)

NAME, TAGLINE = "FilCutPush", "Capture, cut and push"
INK = "#0A0A0A"            # traits et nom, fond clair
INK_DARK = "#FAFAFA"       # traits et nom, fond sombre
TAG_DARK = "#D4D4D8"       # slogan, fond sombre
DOT_ICON = "#4F4F4F"       # point de l'icône (gris foncé)
TILE, TILE_EDGE = "#FFFFFF", "#E2E2E2"
TILE_RADIUS, TILE_EDGE_W = 112, 2

# --- géométrie du symbole (grille 512) : sommets, traits, point -----------------------------------------
STROKE = 18.5
P = {"A": (76, 121), "B": (256, 121), "C": (76, 211), "D": (436, 211), "E": (166, 121), "F": (166, 211),
     "G": (436, 120), "H": (436, 391), "I": (76, 391), "J": (166, 391), "K": (256, 211), "L": (256, 391)}
SEGMENTS = ["AB", "AC", "CD", "EF", "GH", "IH", "IB", "AJ", "JK", "LG", "AD", "BD"]
DOT = (436, 120, 26.5)     # centre x, centre y, rayon
MARK_BOX = (57, 93, 463, 401)   # emprise du symbole (traits et point compris)


def _rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


# --- SVG -------------------------------------------------------------------------------------------------
def _mark_svg(ink: str, dot: str, x: float = 0, y: float = 0, scale: float = 1) -> str:
    d = " ".join(f"M{P[a][0]} {P[a][1]}L{P[b][0]} {P[b][1]}" for a, b in SEGMENTS)
    cx, cy, r = DOT
    tr = f' transform="translate({x:g} {y:g}) scale({scale:g})"' if (x, y, scale) != (0, 0, 1) else ""
    return (f'<g{tr}><circle cx="{cx}" cy="{cy}" r="{r}" fill="{dot}"/>'
            f'<path d="{d}" fill="none" stroke="{ink}" stroke-width="{STROKE}" stroke-linecap="round" '
            f'stroke-linejoin="round"/></g>')


def _tile_svg() -> str:
    e = TILE_EDGE_W
    return (f'<rect x="{e / 2}" y="{e / 2}" width="{512 - e}" height="{512 - e}" rx="{TILE_RADIUS}" '
            f'fill="{TILE}" stroke="{TILE_EDGE}" stroke-width="{e}"/>')


def icon_svg() -> str:
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" role="img" aria-label="FilCutPush">'
            f'{_tile_svg()}{_mark_svg(INK, DOT_ICON)}</svg>\n')


def symbol_svg() -> str:
    """Symbole seul, sans carré, à la couleur du texte (currentColor) : en-tête de l'application, clair ou sombre."""
    x0, y0, x1, y1 = MARK_BOX
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0} {y0} {x1 - x0} {y1 - y0}" role="img" '
            f'aria-label="FilCutPush">{_mark_svg("currentColor", "currentColor")}</svg>\n')


def _font(size: float, weight: int, opsz: float) -> ImageFont.FreeTypeFont:
    f = ImageFont.truetype(str(FONT), max(1, round(size)))
    f.set_variation_by_axes([opsz, weight])
    return f


# nom : Inter demi-gras, grand corps optique (lettres plus serrées) ; slogan : Inter normal
NAME_STYLE = {"weight": 600, "opsz": 32, "track": 0.0}
TAG_STYLE = {"weight": 400, "opsz": 18, "track": 0.0}


def _text_path(text: str, size: float, style: dict, x: float, baseline: float) -> str | None:
    """Le texte en tracés SVG (fontTools), ou None si fontTools n'est pas installé."""
    try:
        from fontTools.pens.svgPathPen import SVGPathPen
        from fontTools.pens.transformPen import TransformPen
        from fontTools.ttLib import TTFont
        from fontTools.varLib.instancer import instantiateVariableFont
    except ImportError:
        return None
    font = instantiateVariableFont(TTFont(str(FONT)), {"wght": style["weight"], "opsz": style["opsz"]})
    cmap, glyphs, hmtx = font.getBestCmap(), font.getGlyphSet(), font["hmtx"]
    k = size / font["head"].unitsPerEm
    pen = SVGPathPen(glyphs)
    pos = x
    for ch in text:
        name = cmap[ord(ch)]
        glyphs[name].draw(TransformPen(pen, (k, 0, 0, -k, pos, baseline)))
        pos += hmtx[name][0] * k + style["track"] * size
    return pen.getCommands()


def _lockup_layout(height: int = 512) -> dict:
    """Place le symbole et les deux lignes de texte dans un cadre 1720 × 512 (mis à l'échelle de `height`)."""
    k = height / 512
    x0 = 600 * k                                   # début du texte, après le symbole
    name_size = 300 * k
    for _ in range(3):                             # le nom occupe la largeur disponible
        w = _text_width(NAME, name_size, NAME_STYLE)
        name_size *= (1720 * k - 40 * k - x0) / w
    tag_size = name_size * 0.29
    cap = name_size * 0.727                        # hauteur des capitales d'Inter
    gap = name_size * 0.30
    block = cap + gap + tag_size * 0.727
    mid = (MARK_BOX[1] + MARK_BOX[3]) / 2 * k      # texte centré sur le symbole
    name_base = mid - block / 2 + cap
    return {"k": k, "x": x0, "name_size": name_size, "name_base": name_base, "tag_size": tag_size,
            "tag_base": name_base + gap + tag_size * 0.727}


def _text_width(text: str, size: float, style: dict) -> float:
    f = _font(size, style["weight"], style["opsz"])
    return sum(f.getlength(ch) + style["track"] * size for ch in text) - style["track"] * size


def lockup_svg(dark: bool = False) -> str:
    ink, tag = (INK_DARK, TAG_DARK) if dark else (INK, INK)
    L = _lockup_layout(512)
    parts = []
    for text, size, style, base, fill in ((NAME, L["name_size"], NAME_STYLE, L["name_base"], ink),
                                          (TAGLINE, L["tag_size"], TAG_STYLE, L["tag_base"], tag)):
        d = _text_path(text, size, style, L["x"], base)
        if d:
            parts.append(f'<path d="{d}" fill="{fill}"/>')
        else:   # sans fontTools : texte (police Inter si elle est installée)
            parts.append(f'<text x="{L["x"]:.1f}" y="{base:.1f}" font-family="Inter, Segoe UI, Helvetica, Arial, '
                         f'sans-serif" font-size="{size:.1f}" font-weight="{style["weight"]}" '
                         f'letter-spacing="{style["track"] * size:.2f}" fill="{fill}">{text}</text>')
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1720 512" role="img" aria-label="FilCutPush">'
            f'{_mark_svg(ink, ink)}{"".join(parts)}</svg>\n')


# --- raster (dessiné 4 fois plus grand, puis réduit : bords lisses) ---------------------------------------
SS = 4


def _draw_mark(d: ImageDraw.ImageDraw, ink, dot, k: float) -> None:
    cx, cy, r = DOT
    d.ellipse([(cx - r) * k, (cy - r) * k, (cx + r) * k, (cy + r) * k], fill=dot)
    w = STROKE * k
    for a, b in SEGMENTS:
        (x1, y1), (x2, y2) = P[a], P[b]
        d.line([(x1 * k, y1 * k), (x2 * k, y2 * k)], fill=ink, width=round(w))
        for x, y in ((x1, y1), (x2, y2)):          # bouts et angles arrondis
            d.ellipse([x * k - w / 2, y * k - w / 2, x * k + w / 2, y * k + w / 2], fill=ink)


def mark_png(px: int, ink: str = INK, dot: str | None = None, tile: bool = False) -> Image.Image:
    """Symbole seul (fond transparent) ou icône (tile=True : carré blanc arrondi), carré de px pixels."""
    big = px * SS
    k = big / 512
    img = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if tile:
        e = max(1.0, TILE_EDGE_W * k)
        d.rounded_rectangle([e / 2, e / 2, big - 1 - e / 2, big - 1 - e / 2], radius=TILE_RADIUS * k,
                            fill=_rgb(TILE), outline=_rgb(TILE_EDGE), width=round(e))
    _draw_mark(d, _rgb(ink), _rgb(dot or ink), k)
    return img.resize((px, px), Image.LANCZOS)


def icon_png(px: int) -> Image.Image:
    return mark_png(px, INK, DOT_ICON, tile=True)


def lockup_png(height: int = 256, dark: bool = False) -> Image.Image:
    ink, tag = (INK_DARK, TAG_DARK) if dark else (INK, INK)
    H = height * SS
    W = round(H * 1720 / 512)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    _draw_mark(d, _rgb(ink), _rgb(ink), H / 512)
    L = _lockup_layout(H)
    for text, size, style, base, fill in ((NAME, L["name_size"], NAME_STYLE, L["name_base"], ink),
                                          (TAGLINE, L["tag_size"], TAG_STYLE, L["tag_base"], tag)):
        f = _font(size, style["weight"], style["opsz"])
        x = L["x"]
        for ch in text:                            # espacement des lettres manuel
            d.text((x, base), ch, font=f, fill=_rgb(fill), anchor="ls")
            x += f.getlength(ch) + style["track"] * size
    return img.resize((W // SS, height), Image.LANCZOS)


def desktop_icons() -> None:
    """Icônes de l'application de bureau (mêmes fichiers et tailles que `tauri icon`)."""
    if not DESKTOP_ICONS.exists():
        return
    sizes = {"32x32.png": 32, "64x64.png": 64, "128x128.png": 128, "128x128@2x.png": 256, "icon.png": 512,
             "StoreLogo.png": 50, **{f"Square{n}x{n}Logo.png": n for n in (30, 44, 71, 89, 107, 142, 150, 284, 310)}}
    for name, px in sizes.items():
        icon_png(px).save(DESKTOP_ICONS / name, optimize=True)
    icon_png(256).save(DESKTOP_ICONS / "icon.ico", sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64),
                                                          (256, 256)])
    icon_png(1024).save(DESKTOP_ICONS / "icon.icns")


def main() -> None:
    (HERE / "logo_icon.svg").write_text(icon_svg(), encoding="utf-8")
    (HERE / "logo_symbole.svg").write_text(symbol_svg(), encoding="utf-8")
    (HERE / "logo.svg").write_text(lockup_svg(), encoding="utf-8")
    (HERE / "logo_dark.svg").write_text(lockup_svg(dark=True), encoding="utf-8")
    icon_png(512).save(HERE / "logo_icon.png", optimize=True)
    icon_png(64).save(HERE / "favicon.png", optimize=True)
    icon_png(256).save(HERE / "montage_studio.ico", sizes=[(16, 16), (24, 24), (32, 32), (48, 48),
                                                           (64, 64), (128, 128), (256, 256)])
    lockup_png(256).save(HERE / "logo.png", optimize=True)
    lockup_png(256, dark=True).save(HERE / "logo_dark.png", optimize=True)
    if DOCS_LOGO.parent.exists():
        shutil.copyfile(HERE / "logo_icon.svg", DOCS_LOGO)
    desktop_icons()
    print("Logo généré dans", HERE)


if __name__ == "__main__":
    main()
