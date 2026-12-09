"""Musique de fond générée (libre de droits, 100 % locale) : nappes, basse, arpèges et rythme synthétisés.

Cinq ambiances. La musique est fabriquée à la durée exacte de la vidéo (pas de raccord audible en boucle) ;
`seed` fait varier les notes d'une vidéo à l'autre dans une série.
"""
from __future__ import annotations

import wave
from pathlib import Path

import numpy as np

SR = 44100
# ambiance -> tempo, accords (notes MIDI), division des arpèges (0 = aucun), temps de la grosse caisse,
#             charleston sur les contretemps, battement de cœur (suspense)
MOODS = {
    "calme": {"bpm": 76, "chords": [[60, 64, 67], [55, 59, 62], [57, 60, 64], [53, 57, 60]], "arp": 4,
              "kick": [], "hat": False, "heart": False, "pad": 0.06},
    "inspirant": {"bpm": 96, "chords": [[60, 64, 67], [57, 60, 64], [53, 57, 60], [55, 59, 62]], "arp": 8,
                  "kick": [0, 2], "hat": False, "heart": False, "pad": 0.05},
    "énergique": {"bpm": 120, "chords": [[57, 60, 64], [53, 57, 60], [48, 55, 60, 64], [55, 59, 62]], "arp": 16,
                  "kick": [0, 1, 2, 3], "hat": True, "heart": False, "pad": 0.04},
    "suspense": {"bpm": 70, "chords": [[50, 53, 57], [46, 50, 53], [43, 46, 50], [45, 49, 52]], "arp": 0,
                 "kick": [], "hat": False, "heart": True, "pad": 0.06},
    # mineur grave (ré mineur → si bémol → do → la majeur), ostinato de cordes dans le bas, timbales, bourdon
    # et montée de cymbale toutes les quatre mesures
    "épique et mystérieuse": {"bpm": 84, "chords": [[50, 53, 57, 64], [46, 50, 53, 60], [48, 52, 55, 62],
                                                    [45, 49, 52, 59]], "arp": 8, "arp_oct": 0,
                              "kick": [], "hat": False, "heart": False, "pad": 0.06, "timpani": [0, 1.5, 2],
                              "drone": True, "swell": True},
}


def _hz(m: float) -> float:
    return 440 * 2 ** ((m - 69) / 12)


def _add(out: np.ndarray, start: float, sig: np.ndarray) -> None:
    i0 = int(start * SR)
    if i0 >= len(out) or i0 < 0:
        return
    n = min(len(sig), len(out) - i0)
    out[i0:i0 + n] += sig[:n]


def _tone(freq: float, dur: float, decay: float, amp: float) -> np.ndarray:
    t = np.arange(int(dur * SR)) / SR
    return amp * np.exp(-t * decay) * np.sin(2 * np.pi * freq * t)


def _kick(amp: float = 0.16) -> np.ndarray:
    t = np.arange(int(0.25 * SR)) / SR
    return amp * np.exp(-t * 22) * np.sin(2 * np.pi * (55 + 60 * np.exp(-t * 30)) * t)


def _timpani(amp: float = 0.22) -> np.ndarray:
    """Coup de timbale : fondamentale grave qui descend un peu, longue tenue, attaque bruitée."""
    t = np.arange(int(0.9 * SR)) / SR
    body = np.sin(2 * np.pi * (62 + 18 * np.exp(-t * 12)) * t) + 0.35 * np.sin(2 * np.pi * 2.7 * 62 * t)
    hit = np.random.default_rng(7).standard_normal(len(t)) * np.exp(-t * 60) * 0.3
    return amp * np.exp(-t * 4.5) * (body + hit)


def _swell(dur: float, amp: float = 0.05) -> np.ndarray:
    """Montée de cymbale (bruit filtré qui enfle) qui annonce la mesure suivante."""
    n = int(dur * SR)
    noise = np.diff(np.random.default_rng(11).standard_normal(n + 1))
    return amp * (np.arange(n) / n) ** 2.5 * noise


def synth(duration: float, mood: str = "inspirant", seed: int = 0) -> np.ndarray:
    """Signal stéréo (n, 2) entre -1 et 1."""
    cfg = MOODS.get(mood, MOODS["inspirant"])
    rng = np.random.default_rng(seed)
    n = int(duration * SR)
    out = np.zeros(n)
    beat = 60 / cfg["bpm"]
    bar = beat * 4
    chords = cfg["chords"]
    shift = int(rng.integers(0, len(chords)))   # chaque vidéo commence sur un accord différent
    kick = _kick()
    for k in range(int(duration / bar) + 1):
        start, ch = k * bar, chords[(k + shift) % len(chords)]
        # nappe : deux voix légèrement désaccordées + octave, attaque douce
        tt = np.arange(int((bar + 0.8) * SR)) / SR
        env = np.minimum(1, tt / 0.5) * np.exp(-np.maximum(0, tt - bar) * 3)
        pad = sum(np.sin(2 * np.pi * _hz(m) * tt) + np.sin(2 * np.pi * _hz(m) * 1.004 * tt)
                  + 0.3 * np.sin(2 * np.pi * 2 * _hz(m) * tt) for m in ch)
        _add(out, start, cfg["pad"] * env * pad)
        _add(out, start, 0.07 * env * np.sin(2 * np.pi * _hz(ch[0] - 12) * tt))   # basse
        if cfg.get("drone"):   # bourdon une octave sous la basse, sur la tonique : le fond reste sombre
            _add(out, start, 0.05 * env * np.sin(2 * np.pi * _hz(chords[0][0] - 24) * tt))
        intro = k == 0 and duration > bar * 3   # première mesure : nappe seule
        if cfg["arp"] and not intro:
            step = bar / cfg["arp"]
            for j in range(cfg["arp"]):
                note = ch[(j + int(rng.integers(0, 2))) % len(ch)] + cfg.get("arp_oct", 12)
                _add(out, start + j * step, _tone(_hz(note), min(0.5, step * 2), 9, 0.045))
        if not intro:
            for b in cfg["kick"]:
                _add(out, start + b * beat, kick)
            for b in cfg.get("timpani", []):
                _add(out, start + b * beat, _timpani())
            if cfg.get("swell") and k % 4 == 3:
                _add(out, start + bar - beat * 2, _swell(beat * 2))
            if cfg["hat"]:
                for b in range(4):
                    noise = rng.standard_normal(int(0.05 * SR)) * np.exp(-np.arange(int(0.05 * SR)) / SR * 80)
                    _add(out, start + (b + 0.5) * beat, 0.025 * np.diff(noise, prepend=0))
        if cfg["heart"]:   # battement de cœur : deux coups sourds, et une note aiguë de temps en temps
            for b in (0, 2):
                _add(out, start + b * beat, _kick(0.2))
                _add(out, start + b * beat + 0.28, _kick(0.12))
            if rng.random() < 0.6:
                _add(out, start + beat * int(rng.integers(1, 4)), _tone(_hz(ch[-1] + 24), 1.6, 2.5, 0.03))
    t = np.arange(n) / SR
    fade = np.minimum(1, t / 1.0) * np.minimum(1, np.maximum(0, duration - t) / 2.5)
    out = np.tanh(out * fade * 1.4)
    return np.stack([out, np.roll(out, int(0.011 * SR))], axis=1)   # léger élargissement stéréo


def generate(path: str | Path, duration: float, mood: str = "inspirant", seed: int = 0) -> str:
    """Écrit la musique en WAV (16 bits, 44,1 kHz, stéréo) et renvoie son chemin."""
    duration = max(2.0, min(1800.0, float(duration)))
    stereo = synth(duration, mood, seed)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((stereo * 0.8 * 32767).astype(np.int16).tobytes())
    return str(path)


# --------------------------------------------------------------------------- boucle sans coupure

def _envelope(mono: np.ndarray, hop: int) -> np.ndarray:
    """Volume (RMS) par tranche de `hop` échantillons."""
    n = len(mono) // hop
    return np.sqrt((mono[:n * hop].reshape(n, hop) ** 2).mean(axis=1) + 1e-12)


def _pearson(a: np.ndarray, b: np.ndarray) -> float:
    a, b = a - a.mean(), b - b.mean()
    return float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-9))


def loop_points(x: np.ndarray, rate: int) -> tuple[int, int]:
    """Points de boucle (début, fin) en échantillons : après la fin, la musique repart du début de boucle.

    La boucle dure un nombre entier de mesures (période estimée sur le volume de la musique), puis ses deux bouts
    sont calés juste avant un temps fort (attaque) : la fin coupe avant la dernière attaque et la reprise repart
    juste avant l'attaque correspondante, sans trou ni saut de tempo. Le silence de fin est ignoré et la montée du
    début (intro) n'est jouée qu'une fois."""
    mono = x.mean(axis=1) if x.ndim == 2 else x
    hop = max(1, rate // 100)                                   # 10 ms
    env = _envelope(mono, hop)
    if len(env) < 300 or env.max() <= 1e-6:                     # moins de 3 s : boucle entière
        return 0, len(mono)
    loud = np.nonzero(env > env.max() * 0.02)[0]
    last = int(loud[-1]) + 1                                    # fin, sans le silence final
    lisse = np.convolve(env[:last], np.ones(50) / 50, "same")      # volume moyen sur 0,5 s
    intro = int(np.argmax(lisse > np.median(lisse) * 0.7))       # fin de la montée du début
    f = np.log(env[:last] + 1e-4)
    span = last - intro
    lags = range(100, min(450, span // 2) + 1)                  # mesure de 1 à 4,5 s, vue au moins deux fois
    if len(lags) == 0:
        return intro * hop, last * hop
    bar = max(lags, key=lambda L: _pearson(f[intro:last - L], f[intro + L:last]))
    length = (span // bar) * bar                                # le plus de mesures possible
    e = min(len(mono), last * hop)
    s = e - length * hop
    # calage sur les attaques (pas de 1 ms) : la fin juste avant le temps fort le plus net de sa dernière
    # demi-mesure, puis la reprise juste avant le temps fort le plus proche de « fin − n mesures »
    fine = max(1, rate // 1000)
    le = np.log(_envelope(mono, fine) + 1e-4)
    att = np.maximum(0, np.convolve(np.diff(le, prepend=le[0]), np.ones(5) / 5, "same"))
    b = bar * hop // fine
    pre = 3                                                     # coupe 3 ms avant l'attaque
    i_end = min(len(att), last * hop // fine)
    lo = max(0, i_end - b // 2)
    ie = lo + int(np.argmax(att[lo:i_end])) if i_end > lo else i_end
    target = ie - length * hop // fine
    q = max(1, b // 8)
    lo, hi = max(intro * hop // fine, target - q), min(ie - b, target + q + 1)
    if hi > lo:
        idx = np.arange(lo, hi)
        is_ = int(idx[np.argmax(att[lo:hi] * (1 - np.abs(idx - target) / (q + 1)))])
    else:
        is_ = target
    s, e = max(0, (is_ - pre) * fine), max(1, (ie - pre) * fine)
    return int(s), int(e)


def seamless_loop(x: np.ndarray, rate: int, n_out: int, xfade: float = 0.04) -> np.ndarray:
    """Allonge la musique `x` (échantillons × canaux) à `n_out` échantillons en la bouclant sans coupure audible :
    raccord sur la grille des temps (loop_points) et court fondu enchaîné au raccord."""
    if len(x) >= n_out or len(x) == 0:
        return x[:n_out]
    s, e = loop_points(x, rate)
    c = max(1, min(int(xfade * rate), s, (e - s) // 4))
    fade = np.linspace(0, 1, c, dtype=np.float32)
    fade = fade[:, None] if x.ndim == 2 else fade
    out = [x[:e]]
    total = e
    while total < n_out:
        tail = out[-1][-c:]
        out[-1] = out[-1][:-c]
        out.append(tail * (1 - fade) + x[s - c:s] * fade)   # fin de boucle qui s'efface, reprise qui arrive
        out.append(x[s:e])
        total += e - s
    return np.concatenate(out)[:n_out].astype(x.dtype, copy=False)
