"""Normalisation du son en deux passes, sans pompage (FilCutPush Pro).

La normalisation simple du rendu (filtre loudnorm en une passe) corrige le volume en continu : sur une voix, on
entend le niveau monter dans les pauses et redescendre sur les mots (« pompage »). Ici :

  passe 1 : mesure du niveau réel (LUFS intégrés, norme EBU R128) ;
  passe 2 : compression douce réglée sur cette mesure (elle rapproche les syllabes fortes et faibles, sans toucher
            aux pauses), puis nouvelle mesure ;
  enfin   : un seul gain fixe pour atteindre la cible, et un limiteur à anticipation qui ne retient que les rares
            crêtes (−1,5 dBTP visés après l'encodage AAC).

Le gain ne varie pas pendant la vidéo : le son garde sa respiration. Cibles : −14 LUFS (YouTube, réseaux sociaux) ou
−16 LUFS (parole, podcast : moins de crêtes à limiter sur une voix très dynamique).
"""
from __future__ import annotations

import math
import re
import subprocess
from pathlib import Path
from typing import Optional

from . import ff
from .i18n import _

TARGETS = (-14.0, -16.0)
MODES = ("simple", "deux passes")
LIMIT_DB = -2.0                 # plafond du limiteur (crêtes d'échantillon) : environ −1,5 dBTP après l'AAC


def norm(settings: Optional[dict]) -> dict:
    """{"mode": "simple" | "deux passes", "target": -14 | -16} à partir des réglages d'un projet."""
    s = settings if isinstance(settings, dict) else {}
    mode = s.get("mode") if s.get("mode") in MODES else "simple"
    try:
        target = float(s.get("target", -14))
    except (TypeError, ValueError):
        target = -14.0
    return {"mode": mode, "target": min(TARGETS, key=lambda t: abs(t - target))}


def measure(path: str | Path, af: str = "") -> dict:
    """Niveau d'un son (ou du son d'une vidéo) : {"I" (LUFS intégrés), "TP" (crête vraie, dBTP), "LRA" (LU)}.
    af : filtres appliqués avant la mesure."""
    chain = (af + "," if af else "") + "ebur128=peak=true"
    r = subprocess.run([ff.ffmpeg_exe(), "-hide_banner", "-nostats", "-i", str(path), "-vn", "-af", chain,
                        "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace")
    summary = r.stderr[r.stderr.rfind("Summary:"):] if "Summary:" in r.stderr else ""

    def grab(pat: str) -> float:
        m = re.search(pat, summary)
        try:
            return float(m.group(1)) if m else -math.inf
        except ValueError:
            return -math.inf
    return {"I": grab(r"I:\s+(-?[\d.]+|-inf) LUFS"), "TP": grab(r"Peak:\s+(-?[\d.]+|-inf) dBFS"),
            "LRA": max(0.0, grab(r"LRA:\s+(-?[\d.]+) LU"))}


def compressor(level: float) -> str:
    """Compression douce réglée sur le niveau mesuré : seuil juste au-dessus du niveau moyen, rapport 2,5,
    détection RMS et retour lent (pas de pompage dans les pauses)."""
    thr = max(-50.0, min(-6.0, level + 4.0))
    return f"acompressor=threshold={thr:.1f}dB:ratio=2.5:attack=8:release=250:knee=6:detection=rms:makeup=1"


def plan(path: str | Path, target: float = -14.0) -> dict:
    """Les deux passes de mesure : {"filter" (chaîne à appliquer), "before", "gain", "skip" (son muet)}."""
    m1 = measure(path)
    if not math.isfinite(m1["I"]) or m1["I"] < -70:
        return {"filter": "", "before": m1, "gain": 0.0, "skip": True}
    comp = compressor(m1["I"])
    m2 = measure(path, comp)
    gain = target - (m2["I"] if math.isfinite(m2["I"]) else m1["I"])
    lim = 10 ** (LIMIT_DB / 20)
    chain = f"{comp},volume={gain:.2f}dB,alimiter=limit={lim:.4f}:attack=5:release=80:level=disabled"
    return {"filter": chain, "before": m1, "gain": gain, "skip": False}


def master_video(src: str | Path, out: str | Path, target: float = -14.0, abr: str = "192k",
                 log: Optional[list] = None) -> dict:
    """Normalise le son d'une vidéo en deux passes ; l'image est copiée sans être réencodée.
    -> {"I", "TP", "LRA"} du résultat."""
    log = log if log is not None else []
    p = plan(src, target)
    if p["skip"]:
        Path(out).write_bytes(Path(src).read_bytes())
        log.append(_("🔊 Son muet : rien à normaliser"))
        return p["before"]
    ff.run_ffmpeg(["-i", str(src), "-map", "0:v:0", "-map", "0:a:0", "-c:v", "copy", "-af",
                   p["filter"] + ",aresample=48000", "-c:a", "aac", "-b:a", abr, "-ar", "48000",
                   "-movflags", "+faststart", str(out)], duration=ff.probe(src).duration)
    res = measure(out)
    log.append(_("🔊 Son normalisé en deux passes : {i:.1f} LUFS (cible {t:g}), crête {tp:.1f} dBTP",
                 i=res["I"], t=target, tp=res["TP"]))
    return res


def master_audio(src: str | Path, out: str | Path, target: float = -14.0) -> dict:
    """Même traitement pour un fichier son (WAV 24 bits en sortie)."""
    p = plan(src, target)
    af = (p["filter"] + ",") if not p["skip"] else ""
    ff.run_ffmpeg(["-i", str(src), "-vn", "-af", af + "aresample=48000", "-c:a", "pcm_s24le", str(out)])
    return measure(out)
