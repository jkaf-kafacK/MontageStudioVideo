"""Éditeur vidéo : bibliothèque (musiques, effets sonores, styles de texte), modes de fusion des calques et
réglages couleur (core/colour.py), du projet jusqu'à la vidéo rendue et à l'export Premiere / DaVinci.

    .venv\\Scripts\\python.exe -m pytest tests/test_bibliotheque_couleur.py -v
"""
from __future__ import annotations

import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from fastapi import FastAPI  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from core import colour, editor, ff, layers, licence, luts, paths, sfx, textstyles  # noqa: E402

FIX = ["-c:v", "libx264"] if ff.is_gpl_build(ff._find_ffmpeg()) else ["-c:v", "mpeg4", "-q:v", "2"]


@pytest.fixture
def dossiers(tmp_path, monkeypatch):
    for name in ("MEDIA_DIR", "OUT_DIR", "PROJ_DIR"):
        d = tmp_path / name.lower()
        d.mkdir()
        monkeypatch.setattr(paths, name, d)
    monkeypatch.setattr(paths, "CACHE_DIR", tmp_path / "cache")
    monkeypatch.setattr(colour, "CACHE", tmp_path / "cache" / "luts")
    monkeypatch.setattr(sfx, "SFX_DIR", tmp_path / "media_dir" / "sons")
    monkeypatch.setattr(editor, "PROXY_DIR", tmp_path / "proxies")
    monkeypatch.setattr(editor, "LIB_DIR", tmp_path / "cache" / "bibliotheque")
    monkeypatch.setattr(editor, "_prepare_animated", lambda: None)
    monkeypatch.setattr(licence, "allowed", lambda feature: True)
    return tmp_path


@pytest.fixture
def client(dossiers):
    app = FastAPI()
    app.include_router(editor.router())
    return TestClient(app, base_url="http://127.0.0.1:7860")


def _clip(path: Path, color: str = "gray", d: float = 2.0) -> Path:
    subprocess.run([ff._find_ffmpeg(), "-y", "-v", "error", "-f", "lavfi", "-i", f"color=c={color}:s=320x180:d={d}:r=30",
                    *FIX, "-pix_fmt", "yuv420p", "-t", str(d), str(path)], check=True)
    return path


def _pixel(video: Path, t: float, fx: float = 0.5, fy: float = 0.5) -> np.ndarray:
    """Couleur RVB moyenne d'un petit carré de l'image au temps t (fx, fy : position en fraction de l'image)."""
    info = ff.probe(video)
    raw = subprocess.run([ff._find_ffmpeg(), "-v", "error", "-ss", str(t), "-i", str(video), "-frames:v", "1",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    img = np.frombuffer(raw, np.uint8).reshape(info.height, info.width, 3).astype(float)
    x, y = int(info.width * fx), int(info.height * fy)
    return img[y - 3:y + 4, x - 3:x + 4].reshape(-1, 3).mean(axis=0)


def _render(dossiers, project: dict, name: str = "rendu.mp4") -> Path:
    from core.render import render_project
    out = dossiers / name
    render_project({"format": "16:9", "normalize_audio": False, "fit": "rogner", **project}, str(out), quality="aperçu")
    return out


# --------------------------------------------------------------------------- réglages couleur

def test_reglages_valeurs_sures():
    assert colour.norm(None) is None and colour.norm({"brightness": 0.001}) is None
    assert colour.norm({"brightness": 3, "vignette": -1, "contrast": "-0.5", "inconnu": 1}) == {"brightness": 1.0,
                                                                                               "contrast": -0.5}
    grid = luts._grid(5)
    assert np.allclose(colour.transform(grid, {}), grid)                       # rien : couleurs inchangées
    assert colour.transform(np.array([[0.5, 0.5, 0.5]]), {"brightness": 1})[0, 0] == pytest.approx(0.75)
    grey = colour.transform(np.array([[0.9, 0.2, 0.1]]), {"saturation": -1})[0]
    assert np.ptp(grey) < 1e-6                                                 # désaturé : gris
    warm = colour.transform(np.array([[0.5, 0.5, 0.5]]), {"temperature": 1})[0]
    assert warm[0] > 0.5 > warm[2]                                             # plus chaud : plus rouge, moins bleu
    ch = colour.chain({"contrast": 0.3, "vignette": 0.5})
    assert ch.startswith("lut3d=") and "vignette=angle=" in ch and ch.endswith(",")
    assert colour.chain({"vignette": 0.5}).startswith("vignette=") and colour.chain({}) == ""


def test_rendu_reglages_clip_et_projet(dossiers):
    """Clip éclairci (luminosité du clip), puis vidéo entière désaturée (réglage du projet) : comme transform."""
    rouge = _clip(dossiers / "rouge.mp4", "0xC83232")
    brut = _pixel(_render(dossiers, {"clips": [{"path": str(rouge)}]}, "brut.mp4"), 1.0)
    clair = _pixel(_render(dossiers, {"clips": [{"path": str(rouge), "adjust": {"brightness": 0.4}}]}, "clair.mp4"), 1.0)
    attendu = colour.transform((brut / 255)[None], {"brightness": 0.4})[0] * 255
    assert np.abs(clair - attendu).max() < 10 and clair.mean() > brut.mean() + 20
    gris = _pixel(_render(dossiers, {"clips": [{"path": str(rouge)}], "adjust": {"saturation": -1}}, "gris.mp4"), 1.0)
    assert np.ptp(gris) < 8


def test_rendu_vignette_assombrit_les_coins(dossiers):
    blanc = _clip(dossiers / "blanc.mp4", "white")
    out = _render(dossiers, {"clips": [{"path": str(blanc), "adjust": {"vignette": 1}}]})
    assert _pixel(out, 1.0).mean() > 230 and _pixel(out, 1.0, 0.03, 0.05).mean() < 120


# --------------------------------------------------------------------------- modes de fusion

def test_rendu_calque_en_mode_produit(dossiers):
    gris = _clip(dossiers / "gris.mp4", "0x808080")
    png = dossiers / "carre.png"
    Image.new("RGB", (100, 100), (200, 50, 50)).save(png)
    lay = {"path": str(png), "start": 0, "end": 2, "x": 50, "y": 50, "width": 40, "animation": "aucune"}
    normal = _pixel(_render(dossiers, {"clips": [{"path": str(gris)}], "overlays": [lay]}, "normal.mp4"), 1.0)
    produit = _render(dossiers, {"clips": [{"path": str(gris)}], "overlays": [{**lay, "blend": "produit"}]}, "produit.mp4")
    ecran = _pixel(_render(dossiers, {"clips": [{"path": str(gris)}], "overlays": [{**lay, "blend": "écran"}]},
                           "ecran.mp4"), 1.0)
    assert np.abs(normal - [200, 50, 50]).max() < 12
    assert np.abs(_pixel(produit, 1.0) - [100, 25, 25]).max() < 12           # 128 × couleur / 255
    assert np.abs(_pixel(produit, 1.0, 0.1, 0.1) - [128, 128, 128]).max() < 8  # hors du calque : vidéo intacte
    assert np.abs(ecran - [228, 153, 153]).max() < 12                          # 255 - (255-128)(255-c)/255
    assert layers.norm_overlay({"path": "a.png", "blend": "inconnu"})["blend"] == "normal"


# --------------------------------------------------------------------------- styles de texte

def test_styles_de_texte():
    t = layers.norm_text({"text": "salut"})
    assert (t["font"], t["stroke_width"], t["shadow"], t["uppercase"]) == ("Montserrat.ttf", 6.0, True, False)
    assert layers.norm_text({"text": "x", "font": "../../secret.ttf"})["font"] == "Montserrat.ttf"
    for st in textstyles.presets():          # chaque style a une police présente et une animation connue
        assert (ROOT / "fonts" / st["font"]).is_file()
        assert st["animation"] in layers.ANIMATIONS and st["label"]
    base = layers.text_image(layers.norm_text({"text": "salut", "size": 80}), 1080, 1920)
    choc = layers.text_image(layers.norm_text({"text": "salut", "size": 80, **textstyles.style("titre choc")}), 1080, 1920)
    up = np.asarray(choc.convert("RGBA"))
    assert choc.size != base.size and (up[..., 0] > 200).any() and (up[..., 2] < 60).any()   # jaune vif


# --------------------------------------------------------------------------- bibliothèque (adresses)

def test_config_bibliotheque(client):
    cfg = client.get("/api/editeur/config").json()
    assert cfg["api"] == editor.API_VERSION and "produit" in cfg["blends"]
    lib = cfg["library"]
    assert {m["id"] for m in lib["music"]} >= {"calme", "énergique"}
    assert any(s["id"] == "montée" and s["lead"] == 2.0 for s in lib["sounds"])
    assert any(s["id"] == "néon" for s in lib["text_styles"])


def test_son_de_la_bibliotheque(client):
    r = client.post("/api/editeur/bibliotheque/son", json={"nom": "whoosh"}).json()
    assert r["kind"] == "audio" and r["lead"] == 0.25 and Path(r["path"]).is_file()
    assert client.get("/api/editeur/fichier", params={"path": r["path"]}).status_code == 200
    assert client.post("/api/editeur/bibliotheque/son", json={"nom": "inconnu"}).status_code == 404


def test_musique_de_la_bibliotheque(client):
    ex = client.post("/api/editeur/bibliotheque/musique", json={"ambiance": "calme", "apercu": True}).json()
    assert abs(ex["duration"] - editor.LIB_PREVIEW) < 0.1
    assert client.get("/api/editeur/fichier", params={"path": ex["path"]}).status_code == 200   # écoute possible
    m = client.post("/api/editeur/bibliotheque/musique", json={"ambiance": "calme", "duree": 12.3}).json()
    assert Path(m["path"]).parent == paths.MEDIA_DIR / "musiques" and abs(m["duration"] - 13) < 0.1
    assert client.post("/api/editeur/bibliotheque/musique", json={"ambiance": "calme", "duree": 12.3}).json()["path"] == m["path"]
    assert client.post("/api/editeur/bibliotheque/musique", json={"ambiance": "?"}).status_code == 404
    assert client.post("/api/editeur/bibliotheque/musique", json={"ambiance": "calme", "duree": "x"}).status_code == 400


def test_export_premiere_effets_sonores_et_notes(client, dossiers):
    clip = _clip(paths.MEDIA_DIR / "plan.mp4", d=3)
    son = sfx.sound_path("pop")
    proj = {"name": "fx", "format": "16:9", "fps": 30, "fit": "rogner",
            "clips": [{"path": str(clip), "adjust": {"contrast": 0.2}}],
            "overlays": [{"path": str(clip), "blend": "écran", "start": 0, "end": 1}],
            "sfx": [{"path": str(son), "start": 0.5}, {"path": str(son), "start": 0.52}, {"path": str(son), "start": 2}]}
    r = client.post("/api/editeur/export-nle", json=proj).json()
    tracks = ET.parse(r["xml"]).getroot().find("sequence").findall("media/audio/track")
    fx = [t for t in tracks if t.find("clipitem") is not None and t.find("clipitem").findtext("name") == son.name]
    assert len(fx) == 2 and sum(len(t.findall("clipitem")) for t in fx) == 3   # deux qui se chevauchent : deux pistes
    assert fx[0].findall("clipitem")[0].findtext("start") == "15"
    assert any("Réglages couleur" in n for n in r["notes"]) and any("fusion" in n for n in r["notes"])
