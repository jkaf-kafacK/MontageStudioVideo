"""Éditeur vidéo : voix enregistrées au micro (core/voices.py) et piste Sous-titres modifiable (core/autocaptions.py,
subs.from_list), du projet jusqu'à la vidéo rendue et à l'export Premiere / DaVinci.

    .venv\\Scripts\\python.exe -m pytest tests/test_voix_soustitres.py -v
"""
from __future__ import annotations

import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from fastapi import FastAPI  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from core import autocaptions, editor, ff, licence, paths, subs, voices  # noqa: E402

FIX = ["-c:v", "libx264"] if ff.is_gpl_build(ff._find_ffmpeg()) else ["-c:v", "mpeg4", "-q:v", "2"]


@pytest.fixture
def dossiers(tmp_path, monkeypatch):
    for name in ("MEDIA_DIR", "OUT_DIR", "PROJ_DIR"):
        d = tmp_path / name.lower()
        d.mkdir()
        monkeypatch.setattr(paths, name, d)
    monkeypatch.setattr(paths, "CACHE_DIR", tmp_path / "cache")
    monkeypatch.setattr(editor, "PROXY_DIR", tmp_path / "proxies")
    monkeypatch.setattr(editor, "_prepare_animated", lambda: None)
    monkeypatch.setattr(licence, "allowed", lambda feature: True)
    return tmp_path


@pytest.fixture
def client(dossiers):
    app = FastAPI()
    app.include_router(editor.router())
    return TestClient(app, base_url="http://127.0.0.1:7860")


def _clip(path: Path, d: float = 3.0, sound: bool = True) -> Path:
    audio = ["-f", "lavfi", "-i", f"sine=d={d}", "-c:a", "aac"] if sound else []
    subprocess.run([ff._find_ffmpeg(), "-y", "-v", "error", "-f", "lavfi", "-i", f"color=c=gray:s=320x180:d={d}:r=30",
                    *audio, *FIX, "-pix_fmt", "yuv420p", "-t", str(d), str(path)], check=True)
    return path


def _tone(path: Path, d: float = 2.0, extra: list[str] | None = None) -> Path:
    subprocess.run([ff._find_ffmpeg(), "-y", "-v", "error", "-f", "lavfi", "-i", f"sine=f=600:d={d}", *(extra or []),
                    str(path)], check=True)
    return path


def _loudness(path: Path, a: float, b: float) -> float:
    raw = subprocess.run([ff._find_ffmpeg(), "-v", "error", "-ss", f"{a}", "-t", f"{b - a}", "-i", str(path), "-vn",
                          "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32)
    return float(np.sqrt(np.mean(x ** 2))) if len(x) else 0.0


# --------------------------------------------------------------------------- sous-titres de la piste

def test_liste_de_sous_titres_sure():
    cues = subs.from_list([
        {"start": 2, "end": 3, "text": "deux  trois", "words": [["deux", 2.0, 2.4], ["trois", 2.5, 3.0]]},
        {"start": 0, "end": 1.5, "text": "un mot corrigé", "words": [["un", 0, 0.5], ["mto", 0.5, 1.5]]},
        {"start": 4, "end": 4.01, "text": "trop court"}, {"start": 5, "end": 6, "text": "   "},
        {"start": "x", "end": 2, "text": "illisible"}, "pas un dict"])
    assert [c["text"] for c in cues] == ["un mot corrigé", "deux trois"]            # triés, vides et invalides retirés
    assert cues[1]["words"] == [("deux", 2.0, 2.4), ("trois", 2.5, 3.0)]            # mots de Whisper gardés
    w = cues[0]["words"]                                                              # texte changé : minutage estimé
    assert [x[0] for x in w] == ["un", "mot", "corrigé"] and w[0][1] == 0 and w[-1][2] == pytest.approx(1.5)


def test_sources_recalees_comme_au_rendu(dossiers):
    """Un mot dit au temps w du fichier tombe au temps t0 + (w - a) / vitesse du montage."""
    a = _clip(dossiers / "a.mp4", 4)
    muet = _clip(dossiers / "muet.mp4", 2, sound=False)
    vo = _tone(dossiers / "vo.wav", 3)
    rec = _tone(dossiers / "rec.wav", 5)
    proj = {"clips": [{"path": str(a), "start": 1, "end": 3, "speed": 2},     # 1 s dans le montage
                      {"path": str(muet)},                                     # pas de son : ignoré
                      {"path": str(a), "mute": True},                          # coupé : ignoré
                      {"path": str(a), "reverse": True, "start": 0, "end": 1},  # à l'envers : ignoré
                      {"path": str(a), "start": 0, "end": 2}],
            "voiceover": {"path": str(vo), "offset": 1.5},
            "voices": [{"path": str(rec), "start": 6, "end": 7, "skip": 2}]}
    src = autocaptions.sources(proj, [])
    assert [(Path(s["path"]).name, s["a"], s["b"], s["t0"], s["speed"]) for s in src] == [
        ("a.mp4", 1.0, 3.0, 0.0, 2.0), ("a.mp4", 0.0, 2.0, pytest.approx(8.0, abs=0.05), 1.0),
        ("vo.wav", 0.0, pytest.approx(3.0, abs=0.05), 1.5, 1.0), ("rec.wav", 2.0, 3.0, 6.0, 1.0)]


def test_generation_regroupe_les_mots(dossiers, monkeypatch):
    a = _clip(dossiers / "a.mp4", 4)
    heard = {"a.mp4": [("Bonjour", 1.2, 1.6), ("à", 1.7, 1.8), ("tous.", 1.9, 2.4), ("hors", 3.5, 3.9)]}
    monkeypatch.setattr(subs, "whisper_available", lambda: True)
    monkeypatch.setattr(autocaptions, "_range_words",
                        lambda path, a_, b_, lang, model: [w for w in heard[Path(path).name] if w[2] > a_ and w[1] < b_])
    steps = []
    cues = autocaptions.generate({"clips": [{"path": str(a), "start": 1, "end": 3, "speed": 2}],
                                  "subtitles": {"max_words": 2}}, progress=lambda f, m: steps.append(f))
    assert [c["text"] for c in cues] == ["Bonjour à", "tous."]                      # « hors » est coupé du clip
    assert cues[0]["start"] == pytest.approx(0.1) and cues[1]["end"] == pytest.approx(0.7)
    assert cues[0]["words"][0] == ["Bonjour", 0.1, 0.3] and steps[-1] == 1.0
    with pytest.raises(ValueError):
        autocaptions.generate({"clips": [{"path": str(_clip(dossiers / "m.mp4", 1, sound=False))}]})


# --------------------------------------------------------------------------- voix au micro

def test_voix_valeurs_sures_et_filtre():
    assert voices.norm_voice({"path": "v.wav", "start": -1, "end": 2, "skip": -3, "volume": 9}) == \
        {"path": "v.wav", "start": 0.0, "end": 2.0, "skip": 0.0, "volume": 3.0}
    assert voices.norm_voice({"path": "", "start": 0, "end": 2}) is None
    assert voices.norm_voice({"path": "v.wav", "start": 2, "end": 2}) is None
    args, af, out, idx = voices.build([{"path": "v.wav", "start": 1.5, "end": 3, "skip": 0.25},
                                       {"path": "w.wav", "start": 99, "end": 100}], 10, 3, "sp", [])
    assert args == ["-i", "v.wav"] and out == "vxmix" and idx == 4
    assert "atrim=start=0.250:duration=1.500" in af[0] and "adelay=1500" in af[0] and af[1].startswith("[sp][vx0]amix")


def test_rendu_voix_et_sous_titres(dossiers):
    """La voix joue de 1 à 2 s (à partir de 0,5 s dans le fichier) ; les sous-titres de la piste vont dans le .srt."""
    from core.render import render_project
    clip = _clip(dossiers / "muet.mp4", 3, sound=False)
    voix = _tone(dossiers / "voix.wav", 3)
    out = dossiers / "rendu.mp4"
    res = render_project({"format": "16:9", "clips": [{"path": str(clip)}], "normalize_audio": False,
                          "voices": [{"path": str(voix), "start": 1, "end": 2, "skip": 0.5, "volume": 1}],
                          "subtitles": {"source": "liste"},
                          "captions": [{"start": 0.2, "end": 1.0, "text": "Bonjour"},
                                       {"start": 1.2, "end": 2.5, "text": "tout le monde"}]},
                         str(out), quality="aperçu")
    assert _loudness(out, 0.1, 0.9) < 0.01 and _loudness(out, 1.1, 1.9) > 0.05 and _loudness(out, 2.2, 2.9) < 0.01
    srt = Path(res["srt"]).read_text(encoding="utf-8")
    assert "Bonjour" in srt and "tout le monde" in srt and "00:00:01,200 --> 00:00:02,500" in srt


# --------------------------------------------------------------------------- adresses de l'éditeur

def test_enregistrement_converti_en_wav(client, dossiers):
    encs = subprocess.run([ff._find_ffmpeg(), "-hide_banner", "-encoders"], capture_output=True, text=True).stdout
    codec = next((c for c in ("libopus", "opus", "libvorbis") if f" {c} " in encs), None)
    webm = _tone(dossiers / "micro.webm", 1.5, ["-c:a", codec, "-strict", "-2"] if codec else ["-f", "wav"])
    r = client.post("/api/editeur/enregistrement", files={"fichier": ("micro.webm", webm.read_bytes(), "audio/webm")},
                    data={"nom": "Intro voix"})
    assert r.status_code == 200, r.text
    m = r.json()
    assert Path(m["path"]) == paths.MEDIA_DIR / "enregistrements" / "Intro voix.wav"
    assert m["kind"] == "audio" and m["duration"] == pytest.approx(1.5, abs=0.1)
    r2 = client.post("/api/editeur/enregistrement", files={"fichier": ("micro.webm", webm.read_bytes(), "audio/webm")},
                     data={"nom": "Intro voix"})
    assert Path(r2.json()["path"]).name == "Intro voix_1.wav"                        # jamais d'écrasement
    auto = client.post("/api/editeur/enregistrement", files={"fichier": ("micro.webm", webm.read_bytes(), "audio/webm")})
    assert Path(auto.json()["path"]).name.startswith("Voix ")                        # sans nom : date et heure
    bad = client.post("/api/editeur/enregistrement", files={"fichier": ("micro.webm", b"pas du son", "audio/webm")})
    assert bad.status_code == 400
    assert not list(paths.CACHE_DIR.glob("micro_*")) and not list((paths.MEDIA_DIR / "enregistrements").glob("*.part*"))


def test_route_sous_titres(client, monkeypatch):
    monkeypatch.setattr(subs, "whisper_available", lambda: True)
    monkeypatch.setattr(autocaptions, "generate",
                        lambda project, log, progress: [{"start": 0, "end": 1, "text": "ok", "words": [["ok", 0, 1]]}])
    jid = client.post("/api/editeur/sous-titres", json={"clips": []}).json()["id"]
    for _ in range(50):
        st = client.get(f"/api/editeur/rendu/{jid}").json()
        if st["state"] != "en cours":
            break
        time.sleep(0.05)
    assert st["state"] == "fini" and st["captions"][0]["text"] == "ok"
    monkeypatch.setattr(subs, "whisper_available", lambda: False)
    r = client.post("/api/editeur/sous-titres", json={"clips": []})
    assert r.status_code == 400 and "faster-whisper" in r.json()["detail"]


def test_export_premiere_voix_et_srt(client, dossiers):
    clip = _clip(paths.MEDIA_DIR / "plan.mp4", 3)
    voix = _tone(paths.MEDIA_DIR / "voix.wav", 4)
    proj = {"name": "voix", "format": "16:9", "fps": 30, "fit": "rogner", "clips": [{"path": str(clip)}],
            "voices": [{"path": str(voix), "start": 1, "end": 2, "skip": 0.5}],
            "subtitles": {"source": "liste"}, "captions": [{"start": 0.5, "end": 1.5, "text": "Salut"}]}
    r = client.post("/api/editeur/export-nle", json=proj).json()
    assert Path(r["srt"]).is_file() and "Salut" in Path(r["srt"]).read_text(encoding="utf-8")
    assert any(Path(r["srt"]).name in n for n in r["notes"])
    seq = ET.parse(r["xml"]).getroot().find("sequence")
    vx = seq.findall("media/audio/track")[-1].find("clipitem")
    assert [vx.findtext(k) for k in ("start", "end", "in", "out")] == ["30", "60", "15", "45"]
