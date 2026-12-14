"""Audio → Voix d'interprète (core/interprete.py) : phrases, association vidéo / .srt, volume, doublage complet.

La synthèse vocale est remplacée par un son de test (rapide, sans modèle) : on vérifie le calage et le mixage.
"""
from __future__ import annotations

import subprocess
import wave
from pathlib import Path

import numpy as np
import pytest

from core import ff, interprete, voice
from core.errors import UserError


def test_phrases_regroupees():
    cues = [{"start": 0.1, "text": "Then the cycle"}, {"start": 1.5, "text": "returned."},
            {"start": 3.0, "text": "Our army was dismantled!"}, {"start": 5.0, "text": "  "},
            {"start": 6.0, "text": "Homeland or death"}]
    assert interprete.sentences(cues) == [(0.1, "Then the cycle returned."), (3.0, "Our army was dismantled!"),
                                          (6.0, "Homeland or death")]


def test_association_video_srt():
    assert interprete.pair_files(["a/x.mp4", "b/autre.srt"]) == [("a/x.mp4", "b/autre.srt")]
    pairs = interprete.pair_files(["d/s1.mp4", "d/s2.MP4", "d/s2.en.srt", "d/s1.srt"])
    assert pairs == [("d/s1.mp4", "d/s1.srt"), ("d/s2.MP4", "d/s2.en.srt")]
    with pytest.raises(UserError):
        interprete.pair_files(["d/s1.mp4"])                       # pas de sous-titres
    with pytest.raises(UserError):
        interprete.pair_files(["d/s1.srt"])                       # pas de vidéo
    with pytest.raises(UserError, match="s3.mp4"):
        interprete.pair_files(["d/s1.mp4", "d/s3.mp4", "d/s1.srt", "d/x.srt"])


def test_enveloppe_baisse_pendant_la_voix():
    env = interprete.envelope([(2.0, 3.0)], 6.0, duck=0.2)
    assert len(env) == 6 * interprete.SR
    at = lambda t: env[int(t * interprete.SR)]                    # noqa: E731
    assert at(0.5) == pytest.approx(1.0) and at(5.5) == pytest.approx(1.0)
    assert at(2.5) == pytest.approx(0.2)
    assert 0.2 < at(1.6) < 1.0                                    # fondu avant l'interprète


@pytest.fixture()
def video(tmp_path) -> Path:
    """Vidéo de 8 s (mire + son à 440 Hz)."""
    out = tmp_path / "discours.mp4"
    subprocess.run([ff.ffmpeg_exe(), "-y", "-loglevel", "error", "-f", "lavfi", "-i",
                    "testsrc=size=320x568:rate=30:duration=8", "-f", "lavfi", "-i", "sine=frequency=440:duration=8",
                    "-shortest", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", str(out)], check=True)
    return out


@pytest.fixture()
def fausse_voix(monkeypatch):
    """Remplace la voix : un son à 1 kHz de 0,08 s par caractère, plus court quand on accélère."""
    calls = []

    def fake(text, label, out, speed=1.0, lexicon=None, **_kw):
        calls.append((text, label, round(speed, 3), lexicon))
        n = int(0.08 * len(text) / speed * 48000)
        x = (0.3 * np.sin(2 * np.pi * 1000 * np.arange(n) / 48000) * 32767).astype(np.int16)
        with wave.open(str(out), "wb") as w:
            w.setnchannels(1), w.setsampwidth(2), w.setframerate(48000), w.writeframes(x.tobytes())
        return []

    monkeypatch.setattr(voice, "piper_tts", fake)
    monkeypatch.setattr(voice, "piper_problem", lambda: None)   # édition Pro : pas de module de voix locale
    return calls


def _bip(path, seconds: float) -> None:
    n = int(seconds * 48000)
    x = (0.3 * np.sin(2 * np.pi * 800 * np.arange(n) / 48000) * 32767).astype(np.int16)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(48000), w.writeframes(x.tobytes())


def test_doublage_complet(video, fausse_voix, tmp_path):
    srt = tmp_path / "discours.srt"
    srt.write_text("1\n00:00:00,200 --> 00:00:02,000\nShort one.\n\n"
                   "2\n00:00:02,500 --> 00:00:04,000\nThis sentence is much too long for its slot.\n\n"
                   "3\n00:00:06,000 --> 00:00:07,500\nThe end, at last.\n", encoding="utf-8")
    out = interprete.output_path(video, tmp_path / "sortie")
    steps = []
    r = interprete.dub(video, srt, out, "Voix test", lag=0.4, lexicon="Faso = Fasso",
                       progress=lambda f, m: steps.append(f))
    assert Path(r["video"]).name == "discours_voix_interprete.mp4"
    assert Path(r["srt"]).read_text(encoding="utf-8") == srt.read_text(encoding="utf-8")
    assert r["sentences"] == 3 and r["fast"] >= 1               # la 2e phrase (3,6 s) doit tenir en ≈ 3,4 s
    assert all(c[1] == "Voix test" and c[3] == "Faso = Fasso" for c in fausse_voix)
    assert steps[-1] == 1.0
    info = ff.probe(r["video"])
    assert info.duration == pytest.approx(8.0, abs=0.15) and (info.width, info.height) == (320, 568)
    assert r["level"]["I"] == pytest.approx(-14.0, abs=1.0)


def test_doublage_erreurs(video, fausse_voix, tmp_path):
    vide = tmp_path / "vide.srt"
    vide.write_text("", encoding="utf-8")
    with pytest.raises(UserError):
        interprete.dub(video, vide, tmp_path / "x.mp4")


def test_doublage_elevenlabs_une_requete_par_phrase(video, monkeypatch, tmp_path):
    """ElevenLabs : une seule requête par phrase (crédits), resserrée ensuite si elle est trop longue."""
    calls = []

    def fake(text, voice_id, out, key=None, model="", previous_text="", next_text="", **_kw):
        calls.append((text, voice_id, key, model, previous_text, next_text))
        _bip(out, 0.08 * len(text))
        return []

    monkeypatch.setattr(voice, "eleven_tts", fake)
    srt = tmp_path / "discours.srt"
    srt.write_text("1\n00:00:00,200 --> 00:00:02,000\nBurkina Faso.\n\n"
                   "2\n00:00:02,500 --> 00:00:04,000\nThis sentence is much too long for its slot.\n\n"
                   "3\n00:00:04,500 --> 00:00:06,000\nThe end.\n", encoding="utf-8")
    r = interprete.dub(video, srt, tmp_path / "el.mp4", engine=interprete.ELEVEN, el_voice="v1", el_key="k",
                       el_model="m", lexicon="Faso = Fasso")
    assert len(calls) == 3 and r["fast"] == 1                    # pas de deuxième requête pour accélérer
    assert calls[0][:4] == ("Burkina Fasso.", "v1", "k", "m")
    assert calls[1][4] == "Burkina Faso." and calls[0][5].startswith("This sentence")
    assert ff.probe(r["video"]).duration == pytest.approx(8.0, abs=0.15)


def test_moteur_indisponible(monkeypatch):
    with pytest.raises(UserError):
        interprete.check_engine(interprete.ELEVEN, None)
    monkeypatch.setattr(voice, "piper_problem", lambda: "Piper n'est pas installé.")
    with pytest.raises(UserError, match="Piper"):
        interprete.check_engine(interprete.LOCAL)
    interprete.check_engine(interprete.ELEVEN, "v1")
