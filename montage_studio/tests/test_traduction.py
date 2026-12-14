"""Traduction calée sur la voix (core/traduction.py) et son normalisé en deux passes (core/loudness.py) : deux extras
de FilCutPush Pro.

    .venv\\Scripts\\python.exe -m pytest tests/test_traduction.py -v
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from core import ff, licence, loudness, render, subs, traduction  # noqa: E402
from core.errors import UserError  # noqa: E402

FIX = ["-c:v", "libx264"] if ff.is_gpl_build(ff._find_ffmpeg()) else ["-c:v", "mpeg4", "-q:v", "2"]

# Voix d'origine (français) : trois phrases séparées par des pauses nettes
PHRASES = [
    (0.5, "Bonjour à tous et merci d'être venus si nombreux ce soir."),
    (5.0, "Nous avons construit quinze mille écoles en dix ans."),
    (9.5, "Le pays avance quand chacun travaille pour tous."),
]
TRADUCTION = ("Hello everyone, and thank you for coming in such numbers tonight.\n\n"
              "We have built 15,000 schools in ten years.\n\n"
              "The country moves forward when everyone works for all.")


def _mots(phrases=PHRASES, pas: float = 0.32) -> list[tuple[str, float, float]]:
    out = []
    for t, texte in phrases:
        for k, m in enumerate(texte.split()):
            out.append((m, t + k * pas, t + k * pas + pas * 0.85))
    return out


def _sans_chevauchement(cues):
    assert cues == sorted(cues, key=lambda c: c["start"])
    for a, b in zip(cues, cues[1:]):
        assert a["end"] <= b["start"] + 1e-6, (a, b)
    assert all(c["end"] > c["start"] for c in cues)


# --------------------------------------------------------------------------- calage

def test_chaque_phrase_tombe_sur_sa_voix():
    cues = traduction.align(_mots(), TRADUCTION)
    _sans_chevauchement(cues)
    for (t, _texte), mot_cle in zip(PHRASES, ["Hello", "15,000", "country"]):
        c = next(c for c in cues if mot_cle in c["text"])
        assert abs(c["start"] - t) < 0.25, (mot_cle, c)
    assert " ".join(c["text"] for c in cues).split() == TRADUCTION.split()     # tout le texte, dans l'ordre


def test_introduction_hors_voix_ecartee():
    """Texte d'accompagnement (avant le premier « --- », après le dernier) : signalé, jamais affiché."""
    texte = "Voici la traduction demandée :\n---\n" + TRADUCTION + "\n---\nN'hésitez pas si besoin."
    rapport: dict = {}
    cues = traduction.align(_mots(), texte, report=rapport)
    tout = " ".join(c["text"] for c in cues)
    assert "Voici" not in tout and "hésitez" not in tout
    assert any("Voici" in x for x in rapport["ecartes"]) and any("hésitez" in x for x in rapport["ecartes"])
    assert tout.startswith("Hello")


def test_coupure_manuelle():
    texte = TRADUCTION.replace("thank you", "| thank you")
    cues = traduction.align(_mots(), texte)
    assert any(c["text"].startswith("thank you") for c in cues)
    assert not any("|" in c["text"] for c in cues)


def test_largeur_ecran_respectee():
    fits = traduction.screen_fits({}, 1920, 1080)
    assert fits("Hello everyone.") and not fits(" ".join(["word"] * 60))
    for c in traduction.align(_mots(), TRADUCTION, fits):
        assert fits(c["text"]), c


def test_fin_de_video_respectee():
    cues = traduction.align(_mots(), TRADUCTION, end_time=12.0)
    assert cues and cues[-1]["end"] <= 12.0


def test_sans_parole_ou_sans_texte():
    with pytest.raises(ValueError):
        traduction.align([], TRADUCTION)
    with pytest.raises(ValueError):
        traduction.align(_mots(), "   ")


# --------------------------------------------------------------------------- verrou FilCutPush Pro

def test_extras_pro_d_un_projet():
    base = {"subtitles": {"source": "traduction", "translation": "Hello."}}
    assert "traduction" in render.pro_features(base)
    assert "son" not in render.pro_features(base)                              # une passe : libre
    assert "son" in render.pro_features({"loudness": {"mode": "deux passes"}})
    assert render.pro_features({"loudness": {"mode": "deux passes"}, "normalize_audio": False}) == []
    assert render.pro_features({}) == []


def test_edition_libre_refusee(monkeypatch):
    from core import autocaptions
    monkeypatch.setattr(licence, "allowed", lambda feature: False)
    proj = {"clips": [{"path": "x.mp4"}], "subtitles": {"source": "traduction", "translation": TRADUCTION}}
    with pytest.raises(UserError):
        autocaptions.translate(proj)
    with pytest.raises(UserError):
        render.render_project(proj, ROOT / "inexistant.mp4")
    with pytest.raises(UserError):
        render.render_project({"clips": [{"path": "x.mp4"}], "loudness": {"mode": "deux passes"}},
                              ROOT / "inexistant.mp4")


def test_route_editeur(monkeypatch, tmp_path):
    from fastapi import FastAPI
    from fastapi.testclient import TestClient

    from core import editor
    monkeypatch.setattr(editor, "_prepare_animated", lambda: None)
    app = FastAPI()
    app.include_router(editor.router())
    client = TestClient(app, base_url="http://127.0.0.1:7860")
    proj = {"clips": [], "subtitles": {"translation": TRADUCTION}}
    monkeypatch.setattr(licence, "allowed", lambda feature: feature == "editeur")
    assert client.post("/api/editeur/traduction", json=proj).status_code == 403
    monkeypatch.setattr(licence, "allowed", lambda feature: True)
    monkeypatch.setattr(subs, "whisper_available", lambda: True)
    r = client.post("/api/editeur/traduction", json={"clips": [], "subtitles": {"translation": " "}})
    assert r.status_code == 400


def test_traduction_dans_l_editeur(monkeypatch):
    """Piste Sous-titres de l'éditeur : texte traduit, minutage de la voix, pas de mots (pas de karaoké faux)."""
    from core import autocaptions
    monkeypatch.setattr(licence, "allowed", lambda feature: True)
    monkeypatch.setattr(subs, "whisper_available", lambda: True)
    monkeypatch.setattr(autocaptions, "sources", lambda p, log: [
        {"path": "voix.wav", "a": 0.0, "b": 14.0, "t0": 2.0, "speed": 1.0, "name": "voix.wav"}])
    monkeypatch.setattr(autocaptions, "_range_words", lambda *a: _mots())
    monkeypatch.setattr(autocaptions, "_montage_levels", lambda srcs: None)
    log: list = []
    cues = autocaptions.translate({"subtitles": {"translation": TRADUCTION, "language": "fr"}}, log)
    assert cues and all(c["words"] == [] for c in cues)
    first = next(c for c in cues if "Hello" in c["text"])
    assert abs(first["start"] - 2.5) < 0.25                                    # décalage de la voix dans le montage
    assert any("🌐" in line for line in log)


# --------------------------------------------------------------------------- son en deux passes

def _parole(path: Path, d: float = 12.0):
    """Son qui ressemble à de la parole : syllabes de niveaux très différents, silences entre les phrases."""
    expr = ("0.5*sin(2*PI*180*t)*(0.15+0.85*gt(sin(2*PI*0.7*t),0.2))*abs(sin(2*PI*3.5*t))"
            "*(0.3+0.7*gt(sin(2*PI*0.13*t),0))")
    subprocess.run([ff._find_ffmpeg(), "-y", "-v", "error", "-f", "lavfi", "-i",
                    f"aevalsrc='{expr}':s=48000:d={d}", "-ac", "2", str(path)], check=True)
    return path


@pytest.mark.parametrize("cible", [-14.0, -16.0])
def test_niveau_exact_sans_depasser(tmp_path, cible):
    src = _parole(tmp_path / "voix.wav")
    out = tmp_path / "voix_master.wav"
    loudness.master_audio(src, out, cible)
    m = loudness.measure(out)
    assert abs(m["I"] - cible) <= 1.0, m
    assert m["TP"] <= -1.0, m


def test_reglages_normalises():
    assert loudness.norm(None) == {"mode": "simple", "target": -14.0}
    assert loudness.norm({"mode": "deux passes", "target": "-16"}) == {"mode": "deux passes", "target": -16.0}
    assert loudness.norm({"mode": "n'importe", "target": 3})["mode"] == "simple"


def test_rendu_traduction_et_deux_passes(monkeypatch, tmp_path):
    """Rendu complet : sous-titres traduits calés sur la voix du clip, son normalisé en deux passes."""
    monkeypatch.setattr(licence, "allowed", lambda feature: True)
    monkeypatch.setattr(subs, "whisper_available", lambda: True)
    monkeypatch.setattr(subs, "transcribe_words", lambda *a, **k: _mots([(0.3, "Bonjour à tous."),
                                                                          (2.2, "Merci beaucoup.")], 0.3))
    son = _parole(tmp_path / "son.wav", 4.0)
    clip = tmp_path / "clip.mp4"
    subprocess.run([ff._find_ffmpeg(), "-y", "-v", "error", "-f", "lavfi", "-i", "testsrc2=s=640x360:d=4:r=30",
                    "-i", str(son), *FIX, "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", str(clip)], check=True)
    proj = {"clips": [{"path": str(clip)}], "format": "16:9", "quality": "aperçu",
            "subtitles": {"source": "traduction", "translation": "Hello everyone.\n\nThank you very much."},
            "loudness": {"mode": "deux passes", "target": -16}}
    res = render.render_project(proj, tmp_path / "sortie.mp4")
    assert Path(res["video"]).exists()
    assert "🌐" in res["log"] and "deux passes" in res["log"]
    info = ff.probe(res["video"])
    assert info.has_audio and abs((info.duration or 0) - 4.0) < 0.3
    srt = Path(res["srt"]).read_text(encoding="utf-8") if res.get("srt") else ""
    assert "Hello everyone." in srt and "Thank you very much." in srt
