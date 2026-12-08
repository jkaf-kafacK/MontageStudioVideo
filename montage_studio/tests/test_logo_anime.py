"""Logo FilCutPush animé (core/logo_anime.py) : accueil, vidéo transparente et logo du Montage."""
from __future__ import annotations

import importlib.util
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from core import ff  # noqa: E402
from core import logo_anime as la


def _make_logo():
    spec = importlib.util.spec_from_file_location("make_logo", ROOT / "assets" / "make_logo.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_meme_symbole_et_meme_disposition_que_le_logo_fixe():
    ml = _make_logo()
    assert la.P == ml.P and la.STROKE == ml.STROKE and la.DOT == ml.DOT
    # chaque morceau dessiné par l'animation est posé sur un trait du logo fixe (le reste : test des images)
    def sur(pt, seg):
        (x, y), (x1, y1), (x2, y2) = la.P[pt], ml.P[seg[0]], ml.P[seg[1]]
        return abs((x2 - x1) * (y - y1) - (y2 - y1) * (x - x1)) < 400 and             min(x1, x2) - 1 <= x <= max(x1, x2) + 1 and min(y1, y2) - 1 <= y <= max(y1, y2) + 1
    for pts, _a, _b in la.PATHS:
        for a, b in zip(pts, pts[1:]):
            assert any(sur(a, s) and sur(b, s) for s in ml.SEGMENTS), a + b
    layout = ml._lockup_layout(512)
    # la largeur du nom est mesurée par Pillow/FreeType : les avances des lettres varient un peu selon leur version
    # (0,3 % entre Pillow 12 et 13). Une tolérance de 1 % reste invisible et attrape un vrai changement de disposition.
    for k, v in la.LOCKUP.items():
        assert v == pytest.approx(layout[k], rel=0.01), k


def test_courbes_et_minutage():
    assert la.bezier(0, la.DRAW_EASE) == 0 and la.bezier(1, la.DRAW_EASE) == 1
    assert la.bezier(0.5, la.DRAW_EASE) == pytest.approx(0.5, abs=0.01)           # courbe symétrique
    assert la.bezier(0.25, la.TEXT_EASE) > 0.5                                    # le texte arrive vite, puis ralentit
    assert la.rec_state(0.5) == (0.0, 0.0) and la.rec_state(1.0) == (1.0, 1.0)
    assert la.rec_state(0.674)[0] == pytest.approx(1.15, abs=0.01)               # le point « REC » surgit
    assert all(a < b <= 1 for _p, a, b in la.PATHS) and la.WORDS_IN[-1][1] < 1     # tout est en place avant la fin


def test_accueil_reprend_les_traces_de_la_maquette():
    html = la.home_html()
    assert html.count('class="fcp-pt"') == 20 and html.count("fcp-ln ") == 5 and 'class="fcp-rec"' in html
    # coordonnées de la maquette (grille 600) : le cadre part du haut, au milieu
    assert 'd="M300 120 L60 120 L60 240 L540 240 L300 120"' in html
    assert 'd="M60 480 L540 480 L540 120 L300 480"' in html
    assert "FilCutPush" in html and "and push" in html


def test_page_accueil_avec_le_logo_anime():
    import app
    page = app.home_html()
    assert page.index("fcp-anim") < page.index("acc-cartes") and "data-fcp-rejouer" in page
    assert "@keyframes fcp-rec" in app.CSS and "prefers-reduced-motion" in app.CSS


@pytest.mark.parametrize("variante", ["icône", "logo complet"])
def test_images_de_l_animation(variante):
    images = list(la.frames(variante, 96))
    assert len(images) == round(la.DUR * la.FPS) + 1
    # encre : pixels opaques et sombres (icône : traits noirs sur le carré blanc) ou opaques (logo blanc)
    def encre(im):
        a = np.asarray(im.convert("RGBA")).astype(float)
        sombre = a[..., :3].mean(axis=2) < 128 if variante == "icône" else True
        return float(((a[..., 3] > 128) & sombre).mean())
    debut, tiers, fin = encre(images[0]), encre(images[len(images) // 3]), encre(images[-1])
    assert debut < 0.001 and 0 < tiers < fin                                       # rien, puis il se construit
    if variante == "icône":
        from PIL import Image

        def sur_gris(im):
            fond = Image.new("RGBA", im.size, (128, 128, 128, 255))
            fond.alpha_composite(im)
            return np.asarray(fond.convert("RGB")).astype(float)
        ecart = np.abs(sur_gris(images[-1]) - sur_gris(_make_logo().icon_png(96))).mean()
        assert ecart < 8, ecart                                                     # dernière image = icône fixe


def test_video_transparente_puis_logo_du_montage(tmp_path, monkeypatch):
    monkeypatch.setattr(la.paths, "MEDIA_DIR", tmp_path / "medias")
    mov = Path(la.ensure("icône", height=96))
    assert mov.parent == tmp_path / "medias" / "logos" and la.ensure("icône") == str(mov)   # réutilisée
    entete = subprocess.run([ff.ffmpeg_exe(), "-hide_banner", "-i", str(mov)], capture_output=True, text=True).stderr
    assert re.search(r"Video: png.*rgba", entete), entete                         # images PNG avec transparence
    assert ff.probe(str(mov)).duration == pytest.approx(la.DUR, abs=0.1)
    assert not list(mov.parent.glob("*.part.mov"))

    clip = tmp_path / "clip.mp4"
    subprocess.run([ff.ffmpeg_exe(), "-y", "-loglevel", "error", "-f", "lavfi", "-i", "color=c=0x203040:s=640x360:d=8",
                    "-f", "lavfi", "-i", "sine=d=8", "-shortest", "-c:v", "libx264", "-pix_fmt", "yuv420p", str(clip)],
                   check=True)
    projet = {"format": "16:9", "clips": [{"path": str(clip)}],
              "logo": {"path": str(mov), "position": "haut droite", "size": 0.2, "opacity": 1}}
    sortie = tmp_path / "avec_logo.mp4"
    res = subprocess.run([sys.executable, "-c", "from core.render import render_project\n"
                          f"render_project({projet!r}, {str(sortie)!r}, quality='aperçu')"],
                         cwd=ROOT, capture_output=True, text=True, timeout=180)
    assert res.returncode == 0, res.stderr[-1500:]
    assert ff.probe(str(sortie)).duration == pytest.approx(8, abs=0.3)            # la vidéo garde sa durée

    def coin(t: float) -> float:                                                  # luminosité du coin haut droit
        raw = subprocess.run([ff.ffmpeg_exe(), "-loglevel", "error", "-ss", str(t), "-i", str(sortie), "-frames:v",
                              "1", "-vf", "crop=iw/4:ih/3:iw*3/4:0,format=gray", "-f", "rawvideo", "-"],
                             capture_output=True, check=True).stdout
        return float(np.frombuffer(raw, np.uint8).mean())
    fond = coin(0.0)
    assert coin(7.5) > fond + 20                         # après l'animation (6 s), le logo reste affiché
    assert re.search(r"\d", str(fond))


def test_variante_inconnue(tmp_path, monkeypatch):
    monkeypatch.setattr(la.paths, "MEDIA_DIR", tmp_path)
    with pytest.raises(ValueError):
        la.ensure("arc-en-ciel")


def test_bouton_du_montage(tmp_path, monkeypatch):
    import app
    monkeypatch.setattr(la.paths, "MEDIA_DIR", tmp_path)
    monkeypatch.setattr(la, "ensure", lambda kind: str(tmp_path / f"{la.VARIANTS[kind]}.mov"))
    chemin, taille = app.use_animated_logo("icône", progress=lambda *a, **k: None)
    assert chemin.endswith("icone.mov") and taille == 0.12                      # icône : petite, dans un coin
    assert app.use_animated_logo("logo complet", progress=lambda *a, **k: None)[1] == 0.3   # logo large
