"""Clips à l'envers, arrêt sur image, rotation et miroir (core/clipops.py), jusqu'à la vidéo rendue."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from core import clipops, ff, paths  # noqa: E402
from core.render import render_project  # noqa: E402

RED, BLUE = (255, 0, 0), (0, 0, 255)


@pytest.fixture()
def cache(tmp_path, monkeypatch):
    monkeypatch.setattr(paths, "CACHE_DIR", tmp_path / "cache")
    return tmp_path


def _two_colors(path: Path, w: int = 320, h: int = 180) -> Path:
    """2 s rouges puis 2 s bleues (le son suit : 440 Hz puis silence), pour savoir dans quel sens on lit."""
    subprocess.run([ff.ffmpeg_exe(), "-y", "-loglevel", "error",
                    "-f", "lavfi", "-i", f"color=c=red:s={w}x{h}:d=2:r=30",
                    "-f", "lavfi", "-i", f"color=c=blue:s={w}x{h}:d=2:r=30",
                    "-f", "lavfi", "-i", "sine=f=440:d=2", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono:d=2",
                    "-filter_complex", "[0:v][2:a][1:v][3:a]concat=n=2:v=1:a=1[v][a]",
                    "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-t", "4", str(path)],
                   check=True)
    return path


def _frame(path: Path, t: float) -> np.ndarray:
    info = ff.probe(str(path))
    raw = subprocess.run([ff.ffmpeg_exe(), "-loglevel", "error", "-ss", f"{t:.3f}", "-i", str(path), "-frames:v", "1",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(info.height, info.width, 3).astype(float)


def _near(px, rgb, tol=60) -> bool:
    return bool(np.abs(np.asarray(px, float) - rgb).max() < tol)


def test_orientation_valeurs_sures():
    assert clipops.orientation({}) == {"rotate": 0, "flip_h": False, "flip_v": False}
    assert clipops.orientation({"rotate": "-90", "flip_h": 1})["rotate"] == 270
    assert clipops.orientation({"rotate": 450})["rotate"] == 90 and clipops.orientation({"rotate": "x"})["rotate"] == 0
    assert clipops.orient_filter({"rotate": 90, "flip_h": True}) == ",transpose=1,hflip"
    assert clipops.orient_filter({"rotate": 0}) == ""


def test_passage_inverse_par_morceaux(cache, monkeypatch):
    monkeypatch.setattr(clipops, "CHUNK", 1.5)                  # plusieurs morceaux, recollés dans le bon ordre
    src = _two_colors(cache / "src.mp4")
    rev = clipops.reversed_source(str(src), 0.5, 3.5, True)
    assert ff.probe(str(rev)).duration == pytest.approx(3.0, abs=0.1) and ff.probe(str(rev)).has_audio
    assert _near(_frame(rev, 0.3)[90, 160], BLUE) and _near(_frame(rev, 2.7)[90, 160], RED)
    assert clipops.reversed_source(str(src), 0.5, 3.5, True) == rev            # gardé en cache
    assert not list(rev.parent.glob("*.part*")) and not list(rev.parent.glob("*.parts"))


def test_rendu_envers_arret_rotation(cache):
    src = _two_colors(cache / "src.mp4")
    proj = {"format": "16:9", "fit": "bandes", "background": "#000000",
            "clips": [{"path": str(src), "reverse": True},                                    # 4 s : bleu puis rouge
                      {"path": str(src), "freeze": True, "start": 3.0, "duration": 1.5},    # 1,5 s de bleu figé
                      {"path": str(src), "start": 0, "end": 1, "rotate": 90}]}             # 1 s rouge, debout
    out = cache / "rendu.mp4"
    render_project(proj, str(out), quality="aperçu")
    assert ff.probe(str(out)).duration == pytest.approx(6.5, abs=0.3)
    mid = lambda f: f[f.shape[0] // 2, f.shape[1] // 2]                        # noqa: E731
    assert _near(mid(_frame(out, 0.5)), BLUE) and _near(mid(_frame(out, 3.5)), RED)
    assert _near(mid(_frame(out, 4.6)), BLUE) and _near(mid(_frame(out, 5.3)), BLUE)
    tourne = _frame(out, 6.0)
    h, w = tourne.shape[:2]
    assert _near(mid(tourne), RED) and _near(tourne[h // 2, w // 10], (0, 0, 0))  # image debout : bandes sur les côtés


def test_photo_tournee_et_miroir(cache):
    from PIL import Image
    from core.render import fit_image
    im = Image.new("RGB", (200, 100), RED)
    im.paste(BLUE, (0, 0, 100, 100))                             # moitié gauche bleue
    p = cache / "photo.png"
    im.save(p)
    out = np.asarray(fit_image(str(p), 100, 200, "rogner", orient={"rotate": 90, "flip_h": False}), float)
    assert _near(out[20, 50], BLUE) and _near(out[180, 50], RED)  # quart de tour horaire : la gauche monte en haut
    out = np.asarray(fit_image(str(p), 200, 100, "rogner", orient={"flip_h": True}), float)
    assert _near(out[50, 20], RED) and _near(out[50, 180], BLUE)
