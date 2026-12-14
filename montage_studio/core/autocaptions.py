"""Sous-titres automatiques de la timeline de l'éditeur vidéo, modifiables avant l'export.

Whisper écoute ce qui se dit dans le montage : le son des clips vidéo (coupés, accélérés, dans l'ordre de la timeline),
la voix off et les voix enregistrées au micro. Les mots trouvés sont recalés sur le temps du montage avec le même
calcul que le rendu (core/render.py), puis regroupés en phrases courtes. Le résultat va dans le projet :

  "captions": [{"start", "end", "text", "words": [[mot, début, fin], ...]}]      temps du montage, en secondes
  "subtitles": {"source": "liste", ...}                                         le rendu utilise cette liste

Chaque phrase reste modifiable dans la timeline (texte, début, fin) ; les mots minutés servent au karaoké tant que le
texte n'a pas été changé (sinon le minutage des mots est estimé, voir subs.from_list).

Les transcriptions sont gardées en cache : couper ou déplacer un clip puis relancer ne réécoute pas tout.
"""
from __future__ import annotations

import hashlib
import json
import tempfile
from pathlib import Path
from typing import Callable, Optional

from . import autoshorts, ff, paths, subs, voices
from .i18n import _

WHOLE_FILE = 600.0          # fichier plus court (s) : transcrit en entier une fois (resservira après une coupe)
CACHE = paths.CACHE_DIR / "transcriptions"


def _range_words(path: str, a: float, b: float, language: str, model: str) -> list[tuple[str, float, float]]:
    """Mots d'un passage [a, b] d'un fichier, temps depuis le début du fichier."""
    p = Path(path)
    dur = ff.probe(path).duration or 0.0
    if dur and dur <= WHOLE_FILE:
        return [w for w in autoshorts.transcript(path, language, model) if w[2] > a and w[1] < b]
    st = p.stat()
    key = hashlib.sha1(f"{p.resolve()}|{st.st_mtime_ns}|{st.st_size}|{a:.2f}|{b:.2f}|{language}|{model}".encode()
                       ).hexdigest()[:24]
    cache = CACHE / f"passage_{key}.json"
    if cache.exists():
        return [tuple(w) for w in json.loads(cache.read_text(encoding="utf-8"))]
    CACHE.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=paths.CACHE_DIR) as tmp:
        wav = Path(tmp) / "passage.wav"
        ff.run_ffmpeg(["-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", path, "-vn", "-ac", "1", "-ar", "16000", str(wav)])
        words = autoshorts._join_apostrophes(subs.transcribe_words(str(wav), language or None, model))
    words = [(w, s + a, e + a) for w, s, e in words]
    cache.write_text(json.dumps(words, ensure_ascii=False), encoding="utf-8")
    return words


def sources(project: dict, log: list) -> list[dict]:
    """Ce qui parle dans le montage : [{"path", "a", "b", "t0", "speed", "name"}], un passage par morceau de son.
    Un mot dit au temps w du fichier (a <= w <= b) tombe au temps t0 + (w - a) / speed du montage."""
    from . import render, rhythm

    p = render.merge_defaults(project)
    segs = render._expand_clips(p, log)
    rhythm.snap_images(p, segs, log)
    starts = render._segment_starts(p, [s["dur"] for s in segs])
    out = []
    for seg, t0 in zip(segs, starts):
        if (seg["type"] != "video" or not seg.get("has_audio") or seg.get("mute") or seg.get("reversed")
                or seg.get("scene") or float(seg.get("volume", 1.0)) <= 0):
            continue
        out.append({"path": seg["path"], "a": seg["start"], "b": seg["end"], "t0": t0,
                    "speed": seg.get("speed") or 1.0, "name": Path(seg["path"]).name})
    vo = p["voiceover"]
    if vo.get("path"):
        d = ff.probe(vo["path"]).duration or 0.0
        out.append({"path": vo["path"], "a": 0.0, "b": d, "t0": render._f(vo.get("offset")), "speed": 1.0,
                    "name": Path(vo["path"]).name})
    for v in filter(None, map(voices.norm_voice, p.get("voices") or [])):
        out.append({"path": v["path"], "a": v["skip"], "b": v["skip"] + v["end"] - v["start"], "t0": v["start"],
                    "speed": 1.0, "name": Path(v["path"]).name})
    return out


def montage_words(project: dict, log: list, progress: Optional[Callable[[float, str], None]] = None,
                  srcs: Optional[list[dict]] = None) -> list[tuple[str, float, float]]:
    """Mots dits dans le montage (Whisper, langue subtitles.language), temps du montage, triés."""
    if not subs.whisper_available():
        raise RuntimeError(_("Whisper n'est pas installé. Lance : pip install faster-whisper"))
    st = project.get("subtitles") or {}
    language = str(st.get("language") or "fr")
    model = str(st.get("whisper_model") or "small")
    srcs = sources(project, log) if srcs is None else srcs
    if not srcs:
        raise ValueError(_("Rien à écouter : ajoute un clip avec du son, une voix off ou un enregistrement au micro."))
    words: list[tuple[str, float, float]] = []
    for k, s in enumerate(srcs):
        if progress:
            progress(k / len(srcs), _("Écoute de {name} ({i}/{n})", name=s["name"], i=k + 1, n=len(srcs)))
        for w, ws, we in _range_words(s["path"], s["a"], s["b"], language, model):
            ws, we = max(ws, s["a"]), min(we, s["b"])
            if we - ws < 0.01:
                continue
            words.append((w, s["t0"] + (ws - s["a"]) / s["speed"], s["t0"] + (we - s["a"]) / s["speed"]))
    words.sort(key=lambda w: w[1])
    return words


def _montage_levels(srcs: list[dict]):
    """Niveau sonore (dB toutes les 10 ms, temps du montage) quand une seule source parle à vitesse normale (voix off,
    clip unique) : il sert à caler le début des sous-titres sur l'attaque de la voix. None sinon."""
    import numpy as np

    from . import traduction

    if len(srcs) != 1 or abs(float(srcs[0]["speed"]) - 1.0) > 1e-6:
        return None
    s = srcs[0]
    try:
        db = traduction.levels(s["path"])
    except Exception:
        return None
    if not len(db):
        return None
    db = db[int(round(s["a"] * 100)):int(round(s["b"] * 100))]
    pad = int(round(max(0.0, float(s["t0"])) * 100))
    return np.concatenate([np.full(pad, float(db.min()) if len(db) else -90.0), db]) if pad else db


def translate(project: dict, log: Optional[list] = None,
              progress: Optional[Callable[[float, str], None]] = None) -> list[dict]:
    """Traduction calée sur la voix (FilCutPush Pro, voir core/traduction.py) : sous-titres « captions » dont le
    texte vient de subtitles.translation et le minutage de ce qui est dit dans le montage."""
    from . import render, traduction
    from .licence import require

    require("traduction")
    log = log if log is not None else []
    p = render.merge_defaults(project)
    text = str(p["subtitles"].get("translation") or "")
    if not text.strip():
        raise ValueError(_("Colle d'abord le texte traduit."))
    srcs = sources(p, log)
    words = montage_words(p, log, (lambda f, m: progress(f * 0.9, m)) if progress else None, srcs)
    if progress:
        progress(0.92, _("Calage de la traduction sur la voix"))
    style = {**render.DEFAULT_STYLE, **(p["subtitles"].get("style") or {})}
    W, H = render.FORMATS.get(p.get("format"), render.FORMATS["9:16"])
    report: dict = {}
    try:
        cues = traduction.align(words, text, traduction.screen_fits(style, W, H), _montage_levels(srcs),
                                report=report)
    except ValueError:
        raise ValueError(_("Aucune parole trouvée dans le son : vérifie la langue parlée choisie."))
    info = traduction.stats(cues)
    log.append(_("🌐 Traduction calée sur la voix : {n} sous-titres", n=info["n"]))
    if info["rapides"]:
        log.append(_("⚠ {n} sous-titres défilent vite (plus de 20 caractères par seconde) : raccourcis leur texte "
                     "si besoin", n=info["rapides"]))
    for dropped in report.get("ecartes", []):
        log.append(_("⚠ Texte non placé, absent de la voix : {text}", text=dropped[:160]))
    if progress:
        progress(1.0, _("Terminé"))
    return [{"start": round(c["start"], 3), "end": round(c["end"], 3), "text": c["text"], "words": []}
            for c in cues]


def generate(project: dict, log: Optional[list] = None,
             progress: Optional[Callable[[float, str], None]] = None) -> list[dict]:
    """Sous-titres du montage (liste « captions »), triés dans le temps."""
    log = log if log is not None else []
    st = project.get("subtitles") or {}
    max_words = max(1, min(10, int(st.get("max_words") or 3)))
    words = montage_words(project, log, progress)
    cues = subs.group_words(words, max_words=max_words)
    if progress:
        progress(1.0, _("Terminé"))
    log.append(_("💬 {n} sous-titres trouvés", n=len(cues)))
    return [{"start": round(c["start"], 3), "end": round(c["end"], 3), "text": c["text"],
             "words": [[w, round(a, 3), round(b, 3)] for w, a, b in c["words"]]} for c in cues]
