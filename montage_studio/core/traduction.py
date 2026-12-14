"""Calage d'une traduction sur la voix (FilCutPush Pro).

On donne le texte traduit (par exemple l'anglais d'un discours prononcé en français) : FilCutPush écoute la voix avec
Whisper, puis place chaque phrase traduite au moment où la phrase d'origine est dite.

Comment :
  1. la transcription Whisper (mots minutés) est découpée en morceaux aux pauses de la voix ;
  2. la traduction est découpée en phrases (et les phrases longues à la ponctuation) ;
  3. les deux suites sont alignées par programmation dynamique, comme les traductions d'un même texte
     (méthode de Gale et Church) : un morceau traduit dure à peu près en proportion de sa longueur, ses limites
     tombent de préférence sur les pauses et les fins de phrase, et les nombres et les noms propres
     (« 1983 », « Burkina Faso ») servent de points d'ancrage ;
  4. chaque phrase placée est coupée en sous-titres qui tiennent à l'écran (fonction `fits`), minutés sur les mots
     d'origine, puis le début de chacun est recalé sur l'attaque réelle de la voix (niveaux du son, si fournis) ;
  5. les sous-titres trop rapides à lire sont réunis à leur voisin ou empruntent un peu de son temps.

Un « | » dans la traduction impose une coupure de sous-titre à cet endroit. La mise en forme Markdown d'un texte collé
(titres #, gras **, séparateurs ---) est retirée.
"""
from __future__ import annotations

import math
import re
import subprocess
import unicodedata
from typing import Callable, Optional, Sequence

import numpy as np

Word = tuple[str, float, float]

PAUSE = 0.30            # pause (s) qui sépare deux morceaux de la transcription
MAX_SRC = 14            # morceaux d'origine au plus pour un morceau traduit
MAX_TGT = 3             # morceaux traduits au plus pour un même passage
SKIP = 1.2              # coût d'un morceau d'origine laissé sans traduction (hésitation, mot isolé)
DROP = 4.0              # coût d'un morceau traduit écarté au début ou à la fin (phrase d'introduction non prononcée)
SIGMA = 0.24            # écart type du rapport des longueurs (log) entre un passage et sa traduction
READ_CPS = 19.0         # vitesse de lecture visée (caractères par seconde)
WEAK = {"and", "the", "of", "to", "a", "an", "so", "that", "our", "their", "his", "her", "in", "for", "with", "by",
        "on", "at", "or", "these", "this", "we", "who", "more", "be", "is", "are", "from", "have", "us", "through",
        "were", "own", "which", "when", "as", "but", "not", "can", "will", "would", "has", "had", "been", "my",
        "its", "it", "than", "where", "into", "toward", "against", "them", "they", "you", "i", "there", "those",
        "every", "all", "your",
        "et", "le", "la", "les", "de", "des", "du", "un", "une", "à", "au", "aux", "en", "pour", "par", "sur", "avec",
        "que", "qui", "ou", "nos", "notre", "vos", "votre", "leur", "leurs", "ce", "cette", "ces", "son", "sa", "ses",
        "il", "elle", "ils", "elles", "nous", "vous", "je", "tu", "on", "ne", "pas", "est", "sont", "dans",
        "y", "el", "los", "las", "del", "il", "lo", "gli", "di", "che", "e", "per", "con", "da"}

_END = ".?!…"
_CLAUSE = ",;:—–"


# --------------------------------------------------------------------------- texte traduit

_SEP = re.compile(r"^\s*(?:[-*_=~]{3,}|#{1,6}\s.*)\s*$")


def strip_wrapper(text: str) -> tuple[str, list[str]]:
    """Retire le texte d'accompagnement d'une traduction collée depuis un assistant (« Here is the English
    translation… », « Let me know if… ») : ce qui précède le premier séparateur (--- ou titre #) et ce qui suit le
    dernier, quand c'est court (2 paragraphes, 600 caractères au plus) et que le reste est bien plus long.
    -> (texte gardé, [paragraphes retirés])"""
    lines = str(text or "").replace("\r", "").split("\n")
    seps = [k for k, ln in enumerate(lines) if _SEP.match(ln)]
    if not seps:
        return text, []

    def paras(chunk: list[str]) -> list[str]:
        blocks = re.split(r"\n\s*\n", "\n".join(chunk))
        return [" ".join(b.split()) for b in blocks
                if b.strip() and not all(_SEP.match(x) or not x.strip() for x in b.split("\n"))]

    total = sum(len(x) for x in lines)
    dropped: list[str] = []
    head, tail = paras(lines[:seps[0]]), paras(lines[seps[-1] + 1:])
    lo, hi = 0, len(lines)
    if head and len(head) <= 2 and sum(map(len, head)) <= 600 and sum(map(len, head)) < 0.25 * total:
        dropped += head
        lo = seps[0]
    if seps[-1] > lo and tail and len(tail) <= 2 and sum(map(len, tail)) <= 600 and sum(map(len, tail)) < 0.25 * total:
        dropped += tail
        hi = seps[-1]
    return "\n".join(lines[lo:hi]), dropped


def paragraphs(text: str) -> list[str]:
    """Paragraphes du texte collé, sans mise en forme Markdown : les titres (# …) et les séparateurs (---) sont
    retirés, le gras (**) et les puces aussi ; les « | » sont gardés."""
    out = []
    for line in str(text or "").replace("\r", "").split("\n"):
        s = line.strip()
        if not s or re.fullmatch(r"[-*_=#~\s]{3,}", s) or re.match(r"#{1,6}\s", s):
            continue
        s = re.sub(r"^[-•]\s+", "", s)
        s = re.sub(r"\*{2,}|_{2,}", "", s)
        s = re.sub(r"[ \t]+", " ", s).strip()
        if s:
            out.append(s)
    return out


def clean(text: str) -> str:
    """Texte collé d'un seul tenant, sans mise en forme (voir paragraphs)."""
    return " ".join(paragraphs(text))


def sentences(text: str) -> list[str]:
    """Phrases du texte (après . ? ! … suivis d'une majuscule, d'un chiffre ou d'un guillemet) ; une fin de
    paragraphe finit toujours une phrase."""
    out = []
    for para in paragraphs(text):
        parts = re.split(r"(?<=[.?!…])[\"»”’)]?\s+(?=[\"«“¿¡(]?[A-ZÀ-ÖØ-Þ0-9])", para)
        out += [p.strip() for p in parts if p.strip()]
    return out


def target_units(text: str, long: int = 130, short: int = 25) -> list[str]:
    """Morceaux traduits à aligner : les phrases, et les phrases longues coupées à leur ponctuation."""
    units = []
    for s in sentences(text):
        if len(s.replace("|", "")) <= long:
            units.append(s)
            continue
        bits = [b for b in re.split(r"(?<=[,;:—–])\s*", s) if b.strip()]
        merged: list[str] = []
        for b in bits:
            b = b.strip()
            if merged and (len(merged[-1].replace("|", "")) < short or len(b.replace("|", "")) < short):
                sep = "" if merged[-1].endswith(("—", "–")) else " "
                merged[-1] = merged[-1] + sep + b
            else:
                merged.append(b)
        units += merged
    return units


# --------------------------------------------------------------------------- ancres (nombres, noms propres)

def _fold(s: str) -> str:
    s = unicodedata.normalize("NFD", s.lower())
    return "".join(c for c in s if unicodedata.category(c) != "Mn")


def _numbers(text: str) -> set[str]:
    t = re.sub(r"(?<=\d)[   ,.](?=\d{3}\b)", "", text)     # 15,000 / 15 000 -> 15000
    return set(re.findall(r"\d+", t))


def _names(text: str, all_words: bool = False) -> set[str]:
    """Noms propres probables (mot à majuscule qui n'ouvre pas une phrase), réduits à leurs 5 premières lettres."""
    out = set()
    toks = re.findall(r"[\wÀ-ÿ'’-]+|[.?!…]", text)
    start = True
    for tok in toks:
        if tok in _END:
            start = True
            continue
        if len(tok) >= 4 and (all_words or (tok[0].isupper() and not start)):
            out.add(_fold(tok)[:5])
        start = False
    return out


# --------------------------------------------------------------------------- transcription

def source_units(words: Sequence[Word], pause: float = PAUSE) -> list[dict]:
    """Morceaux de la transcription : coupés aux pauses et après la ponctuation de Whisper.
    -> [{"i0", "i1" (mots i0..i1 inclus), "start", "end", "chars", "end_sentence", "pause_after", "text"}]"""
    units: list[dict] = []
    i0 = 0
    for i, (w, a, b) in enumerate(words):
        last = i == len(words) - 1
        gap = (words[i + 1][1] - b) if not last else 9.0
        if last or gap >= pause or w[-1:] in _END + _CLAUSE:
            txt = " ".join(x[0] for x in words[i0:i + 1])
            units.append({"i0": i0, "i1": i, "start": words[i0][1], "end": b, "chars": len(txt) + 1,
                          "end_sentence": w[-1:] in _END, "pause_after": max(0.0, gap), "text": txt})
            i0 = i + 1
    return units


# --------------------------------------------------------------------------- alignement

def align_units(tgt: list[str], src: list[dict], words: Sequence[Word]) -> list[tuple[int, int, int, int]]:
    """Alignement des morceaux traduits sur les morceaux d'origine.
    -> [(t0, t1, s0, s1)] : morceaux traduits t0..t1-1 placés sur les morceaux d'origine s0..s1-1. Les morceaux
    traduits absents (texte d'introduction ou de conclusion qui n'est pas dit) ont été écartés."""
    nt, ns = len(tgt), len(src)
    if not nt or not ns:
        return []
    tl = [len(t.replace("|", "")) + 1 for t in tgt]
    sl = [u["chars"] for u in src]
    ratio = sum(tl) / max(1, sum(sl))
    tcum = np.concatenate([[0], np.cumsum(tl)])
    scum = np.concatenate([[0], np.cumsum(sl)])
    t_num = [_numbers(t) for t in tgt]
    t_name = [_names(t) for t in tgt]
    s_num = [_numbers(u["text"]) for u in src]
    s_name = [_names(u["text"], all_words=True) for u in src]
    t_end = [t.rstrip("\"»”’) |")[-1:] in _END for t in tgt]
    band = max(40, int(0.18 * ns) + MAX_SRC)
    INF = float("inf")
    cost = np.full((nt + 1, ns + 1), INF)
    back: dict[tuple[int, int], tuple[int, int]] = {}
    cost[0, 0] = 0.0
    for j in range(1, ns + 1):                     # morceaux d'origine sautés avant la première phrase
        cost[0, j] = cost[0, j - 1] + SKIP + 0.02 * sl[j - 1]
        back[(0, j)] = (0, j - 1)

    def drop(i: int) -> float:                     # morceau traduit i écarté (début ou fin du texte)
        return DROP + 0.01 * tl[i] + 0.6 * len(t_num[i])

    for i in range(1, nt + 1):                     # morceaux traduits écartés avant la première parole
        cost[i, 0] = cost[i - 1, 0] + drop(i - 1)
        back[(i, 0)] = (i - 1, 0)
    for i in range(1, nt + 1):
        centre = i * ns / nt
        jlo, jhi = max(1, int(centre - band)), min(ns, int(centre + band))
        for j in range(jlo, jhi + 1):
            best, arg = INF, None
            c = cost[i, j - 1]                     # morceau d'origine sans traduction
            if c < INF:
                best, arg = c + SKIP + 0.02 * sl[j - 1], (i, j - 1)
            for a in range(1, min(MAX_TGT, i) + 1):
                ti = i - a
                lt = tcum[i] - tcum[ti]
                tn = set().union(*t_num[ti:i]) if any(t_num[ti:i]) else set()
                tm = set().union(*t_name[ti:i]) if any(t_name[ti:i]) else set()
                for b in range(1, min(MAX_SRC, j) + 1):
                    sj = j - b
                    prev = cost[ti, sj]
                    if prev == INF:
                        continue
                    if src[j - 1]["end"] - src[sj]["start"] > 45.0:
                        break
                    ls = scum[j] - scum[sj]
                    d = math.log((lt + 10) / (ratio * ls + 10)) / SIGMA
                    c = prev + 0.5 * d * d + 0.35 * (a - 1)
                    # limite de fin : sur une pause, et sur une fin de phrase si la traduction finit une phrase
                    gap = src[j - 1]["pause_after"]
                    c -= 0.9 * min(gap, 1.2)
                    if t_end[i - 1]:
                        c -= 0.5 if src[j - 1]["end_sentence"] else 0.0
                    if tn or tm:
                        sn = set().union(*s_num[sj:j])
                        sm = set().union(*s_name[sj:j])
                        c -= 1.2 * len(tn & sn) + 0.6 * len(tm & sm)
                        c += 0.6 * len(tn - sn)
                    if c < best:
                        best, arg = c, (ti, sj)
            if arg is not None:
                cost[i, j] = best
                back[(i, j)] = arg
    # fin : morceaux d'origine sautés après la dernière phrase, morceaux traduits écartés après la dernière parole
    tail_t = np.concatenate([np.cumsum([drop(i) for i in range(nt)][::-1])[::-1], [0.0]])
    tail_s = np.array([sum(SKIP + 0.02 * sl[k] for k in range(j, ns)) for j in range(ns + 1)])
    total = cost + tail_t[:, None] + tail_s[None, :]
    total[0, :] = INF                              # au moins un morceau traduit placé
    iend, jend = np.unravel_index(int(np.argmin(total)), total.shape)
    if total[iend, jend] == INF:
        raise ValueError("alignement impossible")
    out = []
    i, j = int(iend), int(jend)
    while i > 0 or j > 0:
        pi, pj = back[(i, j)]
        if pi < i and pj < j:
            out.append((pi, i, pj, j))
        i, j = pi, pj
    return out[::-1]


# --------------------------------------------------------------------------- découpe en sous-titres

def _bare(w: str) -> str:
    return re.sub(r"[\W_]+", "", w.lower())


def split_text(text: str, fits: Callable[[str], bool]) -> list[str]:
    """Coupe un texte en sous-titres qui tiennent à l'écran : aux « | » d'abord, puis en deux parts équilibrées,
    de préférence après une ponctuation et jamais après un petit mot (« and », « the », « de »…)."""
    if "|" in text:
        return [q for part in text.split("|") if part.strip() for q in split_text(part.strip(), fits)]
    if fits(text):
        return [text]
    words = text.replace("—", "— ").replace("–", "– ").split()
    if len(words) < 2:
        return [text]
    tot = len(text)
    best, cut = None, 1
    for k in range(1, len(words)):
        left = len(" ".join(words[:k]))
        score = abs(left - (tot - left)) / tot + (0.0 if words[k - 1][-1] in _CLAUSE + _END else 0.35)
        if _bare(words[k - 1]) in WEAK:
            score += 1.0
        if min(left, tot - left) < 12:
            score += 1.0
        if best is None or score < best:
            best, cut = score, k
    join = lambda ws: " ".join(ws).replace("— ", "—").replace("– ", "–")    # noqa: E731
    return split_text(join(words[:cut]), fits) + split_text(join(words[cut:]), fits)


def _place(parts: list[str], fw: Sequence[Word]) -> list[tuple[int, int]]:
    """Mots d'origine (indices dans fw) de chaque sous-titre : proportion du texte traduit, coupure déplacée sur la
    frontière de mots la plus proche (de préférence une pause)."""
    if len(parts) == 1 or len(fw) < 2:
        return [(0, len(fw) - 1)] * len(parts) if len(parts) == 1 else _even_split(len(parts), len(fw))
    flen = np.cumsum([len(w[0]) + 1 for w in fw]).astype(float)
    flen /= flen[-1]
    elen = np.cumsum([len(p) + 1 for p in parts]).astype(float)
    elen /= elen[-1]
    bounds = [0]
    for k, f in enumerate(elen[:-1]):
        j = int(np.searchsorted(flen, f))
        lo = bounds[-1] + 1
        hi = len(fw) - (len(parts) - 1 - k)        # laisse au moins un mot à chaque sous-titre suivant
        cands = list(range(max(lo, j - 2), min(hi, j + 3)))
        if not cands:
            bounds.append(min(max(lo, j), max(lo, hi - 1)))
            continue
        bounds.append(min(cands, key=lambda c: abs(flen[c - 1] - f) * 4 - min(fw[c][1] - fw[c - 1][2], 0.6)))
    bounds.append(len(fw))
    out = []
    for a, b in zip(bounds, bounds[1:]):
        b = max(b, a + 1)
        out.append((min(a, len(fw) - 1), min(b, len(fw)) - 1))
    return out


def _even_split(n: int, m: int) -> list[tuple[int, int]]:
    return [(min(m - 1, k * m // n), min(m - 1, max(k * m // n, (k + 1) * m // n - 1))) for k in range(n)]


# --------------------------------------------------------------------------- niveaux du son (attaques de la voix)

def levels(path: str, ffmpeg: Optional[str] = None) -> np.ndarray:
    """Niveau du son (dB) toutes les 10 ms, pour recaler les débuts de sous-titres sur l'attaque de la voix."""
    from . import ff
    raw = subprocess.run([ffmpeg or ff.ffmpeg_exe(), "-v", "error", "-i", str(path), "-vn", "-ac", "1", "-ar", "16000",
                          "-f", "f32le", "-"], capture_output=True).stdout
    return _db(np.frombuffer(raw, np.float32))


def _db(x: np.ndarray) -> np.ndarray:
    n = len(x) // 160
    if not n:
        return np.zeros(0)
    return 20 * np.log10(np.sqrt((x[:n * 160].reshape(n, 160).astype(np.float64) ** 2).mean(1)) + 1e-9)


def onset(db: Optional[np.ndarray], t: float, win: float = 0.35) -> Optional[float]:
    """Attaque de la voix la plus proche de t : après au moins 150 ms de silence, le son repasse au-dessus du fond.
    Les seuils suivent le niveau du fichier (voix forte ou faible)."""
    if db is None or not len(db):
        return None
    loud = float(np.percentile(db, 90))
    on, quiet = loud - 22, loud - 32
    i0, i1 = int((t - win) * 100), int((t + win) * 100)
    best = None
    for i in range(max(20, i0), min(len(db) - 1, i1)):
        if db[i] > on and (db[i - 20:i - 4] < quiet).all():
            if best is None or abs(i / 100 - t) < abs(best - t):
                best = i / 100
    return best


# --------------------------------------------------------------------------- calage complet

def align(words: Sequence[Word], text: str, fits: Optional[Callable[[str], bool]] = None,
          db: Optional[np.ndarray] = None, end_time: Optional[float] = None,
          report: Optional[dict] = None) -> list[dict]:
    """Sous-titres de la traduction `text` calés sur les mots `words` [(mot, début, fin)] de la voix d'origine.

    fits(texte) : le sous-titre tient-il à l'écran ? (par défaut : 84 caractères au plus)
    db : niveaux du son toutes les 10 ms (même temps que words), pour recaler les débuts sur l'attaque de la voix.
    end_time : fin de la vidéo (le dernier sous-titre ne la dépasse pas).
    report : rempli avec {"ecartes": [textes traduits non placés (introduction, conclusion non dites)]}.
    -> [{"start", "end", "text"}] triés.
    """
    fits = fits or (lambda s: len(s) <= 84)
    words = [(str(w).strip(), float(a), float(b)) for w, a, b in words if str(w).strip()]
    text, wrapper = strip_wrapper(text)
    tgt = target_units(text)
    if not tgt:
        raise ValueError("traduction vide")
    if not words:
        raise ValueError("aucune parole")
    src = source_units(words)
    blocks = align_units(tgt, src, words)
    if report is not None:
        kept = {i for t0, t1, _s0, _s1 in blocks for i in range(t0, t1)}
        report["ecartes"] = wrapper + [t.replace("|", "") for i, t in enumerate(tgt) if i not in kept]

    cues: list[dict] = []
    for t0, t1, s0, s1 in blocks:
        w0, w1 = src[s0]["i0"], src[s1 - 1]["i1"]
        fw = words[w0:w1 + 1]
        txt = " ".join(tgt[t0:t1]).replace("—|", "|—")
        parts = split_text(txt, fits)
        for p, (a, b) in zip(parts, _place(parts, fw)):
            cues.append({"text": p, "w0": w0 + a, "w1": w0 + b})

    # minutage : début sur l'attaque de la voix (sinon 0,1 s avant le mot), fin 0,3 s après le dernier mot
    for c in cues:
        s = words[c["w0"]][1]
        o = onset(db, s)
        c["start"] = max(0.0, (o - 0.06) if o is not None else s - 0.1)
        c["end"] = words[c["w1"]][2] + 0.3
    cues.sort(key=lambda c: c["start"])
    _tidy(cues)

    def cps(c):
        return len(c["text"]) / max(0.05, c["end"] - c["start"])

    # trop rapide à lire : réuni avec son voisin si le tout tient à l'écran
    merged = True
    while merged:
        merged = False
        for k, c in enumerate(cues):
            if cps(c) <= READ_CPS + 1:
                continue
            opts = []
            for j in (k - 1, k + 1):
                if 0 <= j < len(cues):
                    a, b = (cues[j], c) if j < k else (c, cues[j])
                    txt = a["text"] + " " + b["text"]
                    if fits(txt) and b["start"] - a["end"] < 0.6:
                        opts.append((len(txt) / (b["end"] - a["start"]), a, b, txt))
            if opts:
                _, a, b, txt = min(opts, key=lambda o: o[0])
                a.update(text=txt, end=b["end"], w1=b["w1"])
                cues.remove(b)
                merged = True
                break
    # encore trop rapide : emprunte jusqu'à 0,7 s au voisin qui a de la marge
    for _ in range(3):
        for k, c in enumerate(cues):
            need = len(c["text"]) / READ_CPS - (c["end"] - c["start"])
            for j in (k + 1, k - 1):
                if need <= 0 or not 0 <= j < len(cues):
                    continue
                nb = cues[j]
                room = (nb["end"] - nb["start"]) - len(nb["text"]) / 16
                d = max(0.0, min(need, 0.7, room))
                if j > k and d and nb["start"] - c["end"] < 0.1:
                    c["end"] += d
                    nb["start"] += d
                    need -= d
                elif j < k and d and c["start"] - nb["end"] < 0.1:
                    c["start"] -= d
                    nb["end"] -= d
                    need -= d
    if end_time is not None:
        cues = [c for c in cues if c["start"] < end_time - 0.2]
        if cues:
            cues[-1]["end"] = min(max(cues[-1]["end"], cues[-1]["start"] + 1.0), end_time)
    return [{"start": round(c["start"], 3), "end": round(c["end"], 3), "text": c["text"]} for c in cues]


def _tidy(cues: list[dict]) -> None:
    """Pas de chevauchement ; un petit trou (< 0,45 s) est comblé ; au moins 1 s à l'écran quand c'est possible."""
    for a, b in zip(cues, cues[1:]):
        if b["start"] - a["end"] < 0.45:
            a["end"] = b["start"] - 0.04
    for c in cues:
        c["end"] = max(c["end"], c["start"] + 1.0)
    for a, b in zip(cues, cues[1:]):
        a["end"] = max(a["start"] + 0.2, min(a["end"], b["start"] - 0.04))


def stats(cues: list[dict]) -> dict:
    """Nombre de sous-titres et ceux qui défilent vite (plus de 20 caractères par seconde)."""
    fast = [c for c in cues if len(c["text"]) / max(0.05, c["end"] - c["start"]) > 20]
    return {"n": len(cues), "rapides": len(fast)}


# --------------------------------------------------------------------------- mesure du texte à l'écran

def screen_fits(style: dict, W: int, H: int) -> Callable[[str], bool]:
    """fits() pour un style de sous-titres (core/textimg.py) : une ligne en image large, deux lignes au plus en
    vertical ou carré (la seconde pas trop courte, pour éviter un mot seul sur sa ligne)."""
    from .textimg import DEFAULT_STYLE, _wrap, load_font

    st = {**DEFAULT_STYLE, **(style or {})}
    k = min(W, H) / 1080
    font = load_font(st.get("font", ""), max(8, int(st["size"] * k)), int(st.get("weight", 700)))
    stroke = int(round(st.get("stroke_width", 0) * k))
    max_w = W * float(st["max_width"])
    lines_max = 1 if W > H else 2

    def fits(text: str) -> bool:
        t = text.upper() if st.get("uppercase") else text
        words = t.split()
        lines = _wrap(words, font, max_w * 0.97, stroke)
        if len(lines) > lines_max:
            return False
        if len(lines) == 2:
            w = [font.getlength(" ".join(words[i] for i in ln)) for ln in lines]
            return w[1] >= 0.35 * w[0]
        return True
    return fits
