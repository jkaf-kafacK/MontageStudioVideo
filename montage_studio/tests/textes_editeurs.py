"""Relevé des textes affichés par les éditeurs du navigateur (studio miniature, page Miniatures, éditeur vidéo,
écrans d'attente), pour vérifier qu'ils ont tous une traduction dans core/i18n_editeurs.py.

Sources lues :
  * HTML : textes et attributs title, placeholder, aria-label, alt ;
  * JavaScript : chaînes '…', "…" et `…` (les ${…} deviennent {}), y compris les morceaux de HTML qu'elles contiennent ;
  * Python : messages d'erreur renvoyés aux éditeurs (HTTPException) et noms, descriptions, libellés des modèles.

    python tests/textes_editeurs.py          # liste les textes sans traduction
"""
from __future__ import annotations

import ast
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "editeur"
HTML_FILES = ["studio.html", "index.html", "miniature.html", "publier.html"]
JS_FILES = ["studio.js", "editeur.js", "attente.js", "langue.js", "publier.js"]
PY_FILES = ["core/miniature_studio.py", "core/miniature.py", "core/editor.py"]
ATTRS = ("title", "placeholder", "aria-label", "alt")
PREFIX = re.compile(r"^[^\w«\"'(¿¡{]+", re.UNICODE)        # emoji, flèches, puces devant le texte


# --------------------------------------------------------------------------- JavaScript
def js_strings(src: str) -> list[str]:
    """Chaînes littérales d'un code JavaScript (les ${…} des gabarits deviennent {} ; leur contenu est lu aussi)."""
    out: list[str] = []
    _scan(src, 0, out, stop_at_brace=False)
    return out


def _scan(src: str, i: int, out: list[str], stop_at_brace: bool) -> int:
    n, depth, prev = len(src), 0, "("
    while i < n:
        c = src[i]
        if c in " \t\r\n":
            i += 1
            continue
        if src.startswith("//", i):
            j = src.find("\n", i)
            i = n if j < 0 else j
            continue
        if src.startswith("/*", i):
            j = src.find("*/", i + 2)
            i = n if j < 0 else j + 2
            continue
        if c in "'\"":
            j, buf = i + 1, []
            while j < n and src[j] != c and src[j] != "\n":
                if src[j] == "\\" and j + 1 < n:
                    buf.append({"n": " ", "t": " "}.get(src[j + 1], src[j + 1]))
                    j += 2
                    continue
                buf.append(src[j])
                j += 1
            out.append("".join(buf))
            i, prev = j + 1, "a"
            continue
        if c == "`":
            j, buf = i + 1, []
            while j < n and src[j] != "`":
                if src[j] == "\\" and j + 1 < n:
                    buf.append({"n": " ", "t": " "}.get(src[j + 1], src[j + 1]))
                    j += 2
                    continue
                if src.startswith("${", j):
                    buf.append("{}")
                    j = _scan(src, j + 2, out, stop_at_brace=True)
                    continue
                buf.append(src[j])
                j += 1
            out.append("".join(buf))
            i, prev = j + 1, "a"
            continue
        if c == "/" and (prev in "(,=:[!&|?{};+-*%<>~^" or prev == "return"):
            j, cls = i + 1, False                          # expression régulière : sautée
            while j < n and (cls or src[j] != "/") and src[j] != "\n":
                if src[j] == "\\":
                    j += 2
                    continue
                if src[j] == "[":
                    cls = True
                elif src[j] == "]":
                    cls = False
                j += 1
            j += 1
            while j < n and src[j].isalpha():
                j += 1
            i, prev = j, "a"
            continue
        if c == "{":
            depth += 1
        elif c == "}":
            if stop_at_brace and depth == 0:
                return i + 1
            depth -= 1
        m = re.match(r"[A-Za-z_$][\w$]*", src[i:i + 40])
        if m:
            prev = "return" if m.group() in ("return", "typeof", "case", "of", "in") else "a"
            i += len(m.group())
            continue
        prev = c
        i += 1
    return i


# --------------------------------------------------------------------------- HTML
class _Html(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.texts: list[str] = []
        self.scripts: list[str] = []
        self._skip = 0
        self._in_script = False

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self._skip += 1
            self._in_script = tag == "script"
        for k, v in attrs:
            if k in ATTRS and v:
                self.texts.append(v)

    def handle_endtag(self, tag):
        if tag in ("script", "style") and self._skip:
            self._skip -= 1
            self._in_script = False

    def handle_data(self, data):
        if self._skip:
            if self._in_script:
                self.scripts.append(data)
            return
        self.texts.append(data)


def html_texts(src: str) -> tuple[list[str], list[str]]:
    """(textes, scripts en ligne) d'un morceau de HTML."""
    p = _Html()
    p.feed(src)
    p.close()
    return p.texts, p.scripts


# --------------------------------------------------------------------------- Python
def _py_text(node) -> str | None:
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    if isinstance(node, ast.JoinedStr):
        return "".join(v.value if isinstance(v, ast.Constant) else "{}" for v in node.values)
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
        a, b = _py_text(node.left), _py_text(node.right)
        return None if a is None or b is None else a + b
    return None


def py_messages(src: str) -> list[str]:
    """Messages des HTTPException (ce que les éditeurs affichent quand une action échoue)."""
    out = []
    for node in ast.walk(ast.parse(src)):
        if isinstance(node, ast.Call) and getattr(node.func, "id", getattr(node.func, "attr", "")) == "HTTPException":
            for a in list(node.args[1:]) + [k.value for k in node.keywords if k.arg == "detail"]:
                t = _py_text(a)
                if t:
                    out.append(t)
    return out


def template_texts() -> list[str]:
    sys.path.insert(0, str(ROOT))
    from core import miniature
    out = list(miniature.STYLE_NAMES.values())
    for t in miniature.TEMPLATES.values():
        out += [t.get("name", ""), t.get("desc", "")] + list((t.get("labels") or {}).values())
    return out


def option_texts() -> list[str]:
    """Choix des listes déroulantes envoyés par le serveur (cadrages, transitions, filtres, animations…)."""
    sys.path.insert(0, str(ROOT))
    from core import layers, luts, miniature, speedcurve, stickers, subanim
    from core.render import FITS, TRANSITIONS
    return [*FITS, *TRANSITIONS, *subanim.ANIMATIONS, *layers.ANIMATIONS, *luts.names(),
            *speedcurve.PRESETS, *stickers.SHAPES, *stickers.CORNERS, *miniature.LOGO_POS]


# --------------------------------------------------------------------------- tri
CODE = re.compile(r"[;=<>\\]|=>|^[.#\[/]|://|\.(js|css|png|jpe?g|json|html|py|svg|ttf|webp|mp4)\b|\d+px|rgba?\(|"
                  r"var\(--|gradient\(|^#[0-9a-fA-F]{3,8}$|^\w+\(|\bdata-|\bfunction\b|\bconst\b|\breturn\b")


# chaînes techniques qui passent le tri (méthodes HTTP, touches, sélecteurs, sonde de police)
IGNORE = {"use strict", "POST", "DELETE", "GET", "Content-Type", "Not Found", "NFD", "SELECT", "Delete", "Backspace", "Escape",
          "mmmmmmmmmwwwwwwwlli 0123", "AbortError", "Enter", "ArrowLeft", "ArrowRight", "ArrowUp", "ArrowDown", "Home", "End",
          "Tab", "Shift", "Control", "Alt", "Meta", "INPUT", "TEXTAREA", "BUTTON", "LABEL", "OPTION", "DIALOG", "Files"}
SVG_PATH = re.compile(r"^[MLHVQCSTAZmlhvqcstaz0-9 {}.,\-]+$")
SELECTOR = re.compile(r"\b(button|details|section|label|input|span)\b(\s|$|[.,\[])")


def clean(t: str) -> str:
    t = re.sub(r"\s+", " ", t).strip()
    t = PREFIX.sub("", t).strip()
    return t


def is_ui(t: str) -> bool:
    if len(t) < 2 or not re.search(r"[^\W\d_]", t) or CODE.search(t) or t in IGNORE or SVG_PATH.match(t):
        return False
    if re.fullmatch(r"[0-9A-Fa-f]{6,8}", t) or (SELECTOR.search(t) and re.fullmatch(r"[\w\-., \[\]#]+", t) and t == t.lower()):
        return False
    if re.fullmatch(r"[a-z0-9_\-:.{}]+", t):              # identifiant, valeur interne
        return False
    if re.fullmatch(r"[\w\-]+(\s[\w\-]+)*", t) and re.fullmatch(r"[a-z0-9 _\-]+", t) and " " not in t:
        return False
    if not (" " in t or re.search(r"[^\x00-\x7f]", t) or t[0].isupper()):
        return False
    return not re.fullmatch(r"[A-Z][a-z]+[A-Z]\w*", t)    # nomDeVariable


def candidates() -> list[str]:
    """Textes affichés, sans doublons, dans l'ordre où ils apparaissent."""
    raw: list[str] = []
    shown: list[str] = []                                   # textes de HTML : affichés tels quels, tri léger
    for name in HTML_FILES:
        texts, scripts = html_texts((WEB / name).read_text(encoding="utf-8"))
        shown += texts
        for sc in scripts:
            raw += _expand(js_strings(sc), shown)
    for name in JS_FILES:
        f = WEB / name
        if f.is_file():
            raw += _expand(js_strings(f.read_text(encoding="utf-8")), shown)
    for name in PY_FILES:
        raw += py_messages((ROOT / name).read_text(encoding="utf-8"))
    raw += template_texts()
    seen: dict[str, None] = {}
    for t in raw:
        t = clean(t)
        if is_ui(t):
            seen.setdefault(t, None)
    for t in shown:
        t = clean(t)
        if len(t) >= 2 and re.search(r"[^\W\d_]", t) and t not in IGNORE and not SVG_PATH.match(t):
            seen.setdefault(t, None)
    for t in option_texts():
        seen.setdefault(clean(t), None)
    return list(seen)


def _expand(strings: list[str], shown: list[str]) -> list[str]:
    """Chaînes de JavaScript ; le texte des morceaux de HTML qu'elles contiennent va dans `shown`."""
    out = []
    for s in strings:
        if re.search(r"<[a-zA-Z/!]", s):
            texts, _ = html_texts(s)
            shown += texts
        else:
            out.append(s)
    return out


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.path.insert(0, str(ROOT))
    try:
        from core.i18n_editeurs import missing
        todo = missing(candidates())
    except ImportError:
        todo = candidates()
    for t in todo:
        print(t)
    print(f"--- {len(todo)} texte(s)", file=sys.stderr)
