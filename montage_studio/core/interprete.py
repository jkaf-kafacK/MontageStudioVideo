"""Voix d'interprète : une voix off traduite posée sur une vidéo, comme à la télévision.

On donne une vidéo et ses sous-titres traduits (.srt, calés sur la voix d'origine, par exemple ceux du mode
« traduction ») :
  1. les sous-titres sont regroupés en phrases ;
  2. chaque phrase est lue par une voix locale (Kokoro ou Piper, édition libre) ou ElevenLabs (les deux éditions),
     un peu après le début de la phrase d'origine (décalage d'interprète), et accélérée si besoin pour finir avant
     la phrase suivante : voix locale relue plus vite ; ElevenLabs lue une seule fois puis resserrée (atempo),
     pour ne pas dépenser de crédits deux fois ;
  3. la voix d'origine reste audible, baissée pendant que l'interprète parle, puis remonte dans les silences ;
  4. l'image est copiée sans réencodage, et le son est normalisé en deux passes (-14 LUFS).

La voix de l'interprète est une voix de synthèse neutre : elle ne cherche pas à imiter la personne filmée.
"""
from __future__ import annotations

import re
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Callable, Optional

import numpy as np

from . import ff, loudness, speech, subs, voice
from .errors import UserError
from .i18n import _

SR = 48000
LAG = 0.40          # décalage de l'interprète après le début de la phrase d'origine (s)
GAP = 0.12          # silence minimal entre deux phrases traduites (s)
MAX_SPEED = 1.30    # accélération maximale de la voix
DUCK = 0.20         # niveau de la voix d'origine pendant l'interprétation (≈ -14 dB)
RAMP = 0.30         # fondu de la voix d'origine avant et après l'interprète (s)
CTRL = 200          # fréquence de l'enveloppe de volume (Hz)
SUFFIX = "_voix_interprete"
DEFAULT_VOICE = "George — homme, anglais UK · Kokoro ★"
LOCAL, ELEVEN = "locale", "elevenlabs"   # moteurs de la voix d'interprète
VIDEO_EXT = {".mp4", ".mov", ".mkv", ".webm", ".avi", ".m4v"}
SRT_EXT = {".srt"}

Progress = Optional[Callable[[float, str], None]]


def sentences(cues: list[dict]) -> list[tuple[float, str]]:
    """Sous-titres -> phrases : (début de la phrase d'origine, texte). Une phrase finit par . ! ? ou …"""
    out, buf, t0 = [], [], None
    for c in cues:
        text = " ".join(str(c.get("text", "")).split())
        if not text:
            continue
        if t0 is None:
            t0 = float(c["start"])
        buf.append(text)
        if re.search(r"[.!?…][\"»”’')]?$", text):
            out.append((t0, " ".join(buf)))
            buf, t0 = [], None
    if buf:
        out.append((t0, " ".join(buf)))
    return out


def pair_files(paths: list[str]) -> list[tuple[str, str]]:
    """Associe chaque vidéo à son .srt : même nom (« clip.srt », « clip.en.srt »…), sinon s'il n'y a qu'une vidéo
    et qu'un .srt. -> [(vidéo, srt)] ; erreur claire si une vidéo n'a pas de sous-titres."""
    vids = [p for p in paths if Path(p).suffix.lower() in VIDEO_EXT]
    srts = [p for p in paths if Path(p).suffix.lower() in SRT_EXT]
    if not vids:
        raise UserError(_("Ajoute au moins une vidéo."))
    if not srts:
        raise UserError(_("Ajoute les sous-titres traduits (.srt) de la vidéo."),
                        _("Ils doivent être calés sur la voix d'origine, par exemple ceux du mode « traduction »."))
    if len(vids) == 1 and len(srts) == 1:
        return [(vids[0], srts[0])]
    out, missing = [], []
    for v in vids:
        stem = Path(v).stem.lower()
        match = [s for s in srts if Path(s).stem.lower() == stem or Path(s).stem.lower().startswith(stem + ".")]
        if match:
            out.append((v, match[0]))
        else:
            missing.append(Path(v).name)
    if missing:
        raise UserError(_("Aucun .srt du même nom pour : {names}", names=", ".join(missing)),
                        _("Donne à chaque .srt le nom de sa vidéo (clip.mp4 → clip.srt)."))
    return out


def _decode(path: str | Path, channels: int, af: str = "") -> np.ndarray:
    cmd = [ff.ffmpeg_exe(), "-v", "error", "-i", str(path), "-vn", *(["-af", af] if af else []),
           "-ac", str(channels), "-ar", str(SR), "-f", "f32le", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True,
                         creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)).stdout
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, channels).copy()


def _trim(x: np.ndarray, thr: float = 0.01) -> np.ndarray:
    """Retire les silences au début et à la fin d'une phrase lue."""
    idx = np.flatnonzero(np.abs(x) > thr)
    if not len(idx):
        return x
    return x[max(0, idx[0] - int(0.02 * SR)):min(len(x), idx[-1] + int(0.06 * SR))]


def envelope(spans: list[tuple[float, float]], duration: float, duck: float = DUCK) -> np.ndarray:
    """Volume de la voix d'origine, un point par échantillon : 1 hors interprétation, `duck` pendant (avec RAMP
    secondes de marge et de fondu). Calculé à CTRL Hz puis interpolé (rapide même sur une longue vidéo)."""
    n = int(duration * CTRL) + 2
    active = np.zeros(n, dtype=bool)
    for a, b in spans:
        active[max(0, int((a - RAMP) * CTRL)):min(n, int((b + RAMP) * CTRL) + 1)] = True
    env = np.where(active, duck, 1.0)
    k = max(1, int(RAMP * CTRL))
    padded = np.pad(env, (k // 2, k - 1 - k // 2), mode="edge")
    c = np.cumsum(np.insert(padded, 0, 0.0))
    env = (c[k:] - c[:-k]) / k                                   # moyenne glissante = fondus de RAMP s
    t = np.arange(int(round(duration * SR))) / SR
    return np.interp(t, np.arange(n) / CTRL, env).astype(np.float32)


def check_engine(engine: str, el_voice: str | None = None) -> None:
    """Erreur claire avant tout calcul si le moteur choisi ne peut pas parler."""
    if engine == ELEVEN:
        if not el_voice:
            raise UserError(_("Choisis une voix ElevenLabs."),
                            _("Clique sur « Charger mes voix », puis choisis-en une."))
        return
    problem = voice.piper_problem()
    if problem:
        raise UserError(problem, _("Ou choisis le moteur ElevenLabs (seul moteur de l'édition Pro, sans module "
                                   "GPL).") if ff.is_pro() else "")


def dub(video: str | Path, srt: str | Path, out: str | Path, voice_label: str = DEFAULT_VOICE, lag: float = LAG,
        duck: float = DUCK, max_speed: float = MAX_SPEED, lexicon: str = "", target: float = -14.0,
        progress: Progress = None, engine: str = LOCAL, el_voice: str | None = None, el_key: str | None = None,
        el_model: str = "eleven_multilingual_v2") -> dict:
    """Pose la voix d'interprète sur `video`. engine : LOCAL (voice_label) ou ELEVEN (el_voice, el_key, el_model).
    -> {"video", "srt", "sentences", "fast" (phrases accélérées), "late" (phrases qui débordent),
    "level" (mesure du son final)}."""
    check_engine(engine, el_voice)
    video, out = Path(video), Path(out)
    cues = subs.parse_srt(str(srt))
    sents = sentences(cues)
    if not sents:
        raise UserError(_("Le fichier de sous-titres est vide : {name}", name=Path(srt).name))
    say = progress or (lambda f, m: None)
    orig = _decode(video, 2)
    if not len(orig):
        raise UserError(_("Cette vidéo n'a pas de son : {name}", name=video.name))
    dur = len(orig) / SR
    track = np.zeros(len(orig), dtype=np.float32)
    spans: list[tuple[float, float]] = []
    tmp = Path(tempfile.mkdtemp(prefix="interprete_"))
    cursor, fast, late = 0.0, 0, 0
    rules = speech.parse_lexicon(lexicon)
    try:
        def read(text: str, speed: float) -> np.ndarray:     # voix locale : relue à la vitesse demandée
            wav = tmp / "phrase.wav"
            voice.piper_tts(text, voice_label, wav, speed=speed, lexicon=lexicon or "")
            return _trim(_decode(wav, 1)[:, 0])

        def read_eleven(i: int) -> Path:                      # ElevenLabs : une seule requête par phrase
            text = sents[i][1]
            for pat, rule in rules:
                text = pat.sub(rule, text)
            mp3 = tmp / f"phrase{i}.mp3"
            voice.eleven_tts(text, el_voice, mp3, el_key or None, el_model,
                             previous_text=sents[i - 1][1] if i else "",
                             next_text=sents[i + 1][1] if i + 1 < len(sents) else "")
            return mp3

        for i, (start, text) in enumerate(sents):
            say(0.9 * i / len(sents), _("Phrase {i} sur {n}", i=i + 1, n=len(sents)))
            last = i + 1 == len(sents)
            nxt = sents[i + 1][0] + lag if not last else dur - 0.25
            at = max(start + lag, cursor)
            room = nxt - at - GAP
            top = max_speed + (0.1 if last else 0.0)    # la dernière phrase ne doit pas être coupée par la fin
            speed = 1.0
            if engine == ELEVEN:
                mp3 = read_eleven(i)
                x = _trim(_decode(mp3, 1)[:, 0])
                if len(x) / SR > room:                    # resserrée sans changer la hauteur de la voix
                    speed = min(top, len(x) / SR / max(room, 0.1) * 1.02)
                    x = _trim(_decode(mp3, 1, f"atempo={speed:.4f}")[:, 0])
            else:
                x = read(text, speed)
                for _try in range(3):   # la durée n'est pas exactement inversement proportionnelle à la vitesse
                    if len(x) / SR <= room or speed >= top:
                        break
                    speed = min(top, speed * len(x) / SR / max(room, 0.1) * 1.02)
                    x = read(text, speed)
            fast += speed > 1.0
            late += len(x) / SR > room + 0.05
            a = int(at * SR)
            b = min(len(track), a + len(x))
            if b > a:
                track[a:b] += x[:b - a]
                spans.append((a / SR, b / SR))
            cursor = at + len(x) / SR + GAP
        say(0.9, _("Mixage et normalisation du son"))
        mix = orig * envelope(spans, dur, duck)[:len(orig), None] + track[:, None]
        peak = float(np.max(np.abs(mix)))
        if peak > 0.98:
            mix *= 0.98 / peak
        raw = tmp / "mix.f32"
        mix.astype(np.float32).tofile(raw)
        mixed = tmp / "mix.mp4"
        ff.run_ffmpeg(["-i", str(video), "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", str(raw),
                       "-map", "0:v:0", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                       "-shortest", "-movflags", "+faststart", str(mixed)])
        out.parent.mkdir(parents=True, exist_ok=True)
        level = loudness.master_video(mixed, out, target)
        srt_out = out.with_suffix(".srt")
        if Path(srt).resolve() != srt_out.resolve():
            shutil.copyfile(srt, srt_out)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    say(1.0, _("Terminé"))
    return {"video": str(out), "srt": str(srt_out), "sentences": len(sents), "fast": int(fast), "late": int(late),
            "level": level}


def output_path(video: str | Path, out_dir: str | Path) -> Path:
    return Path(out_dir) / f"{Path(video).stem}{SUFFIX}.mp4"
