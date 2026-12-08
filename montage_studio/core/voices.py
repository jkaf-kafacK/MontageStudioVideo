"""Voix posées dans la timeline de l'éditeur vidéo : enregistrements au micro ou fichiers audio, autant que l'on veut.

Dans le projet :
  "voices": [{"path", "start", "end", "skip", "volume"}]
      start, end  moments du montage où la voix commence et s'arrête (s)
      skip        secondes sautées au début du fichier (bord gauche raccourci dans la timeline)
      volume      0 à 3 (1 = tel quel)

Les voix sont mélangées comme la voix off : avant la musique, qui baisse donc quand elles parlent (ducking).
"""
from __future__ import annotations

from .i18n import _


def norm_voice(v) -> dict | None:
    """Voix aux valeurs sûres, ou None si elle ne joue rien."""
    from .layers import _f

    if not isinstance(v, dict):
        return None
    path = str(v.get("path") or "").strip()
    if not path:
        return None
    start = max(0.0, _f(v.get("start")))
    end = _f(v.get("end"))
    skip = max(0.0, _f(v.get("skip")))
    if end - start < 0.05:
        return None
    return {"path": path, "start": start, "end": end, "skip": skip,
            "volume": min(3.0, max(0.0, _f(v.get("volume"), 1.0)))}


def build(items: list[dict], T: float, idx: int, cur_a: str, log: list) -> tuple[list[str], list[str], str, int]:
    """Entrées et filtres FFmpeg qui ajoutent les voix au son (une entrée par voix)."""
    vs = [v for v in filter(None, map(norm_voice, items or [])) if v["start"] < T and v["volume"] > 0]
    if not vs:
        return [], [], cur_a, idx
    args, af, mix = [], [], []
    for k, v in enumerate(vs):
        args += ["-i", v["path"]]
        lb = f"vx{k}"
        af.append(f"[{idx}:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,"
                  f"atrim=start={v['skip']:.3f}:duration={v['end'] - v['start']:.3f},asetpts=PTS-STARTPTS,"
                  f"volume={v['volume']:.2f},adelay={int(v['start'] * 1000)}:all=1[{lb}]")
        mix.append(f"[{lb}]")
        idx += 1
    af.append(f"[{cur_a}]{''.join(mix)}amix=inputs={len(mix) + 1}:duration=first:normalize=0[vxmix]")
    log.append(_("🎙 Voix enregistrées : {n}", n=len(vs)))
    return args, af, "vxmix", idx
