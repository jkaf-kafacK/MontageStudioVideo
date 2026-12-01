"""Traductions des éditeurs du navigateur : studio miniature, page Miniatures, éditeur vidéo, écrans d'attente.

Comme core/i18n.py, le texte français sert de clé (table TEXTES de core/i18n_editeurs_textes.py). La page est servie
dans la langue choisie : `page()` écrit <html lang> et ajoute la table pour editeur/langue.js, qui traduit tout ce
que la page affiche. La langue est celle de l'interface principale (cookie « langue ») ; le menu de langue des
éditeurs la change pour les deux (POST /api/langue).

Motifs : « {} » remplace un nombre ou un nom (« {} modèles » -> « {} templates ») ; une traduction peut écrire
« {2} » pour prendre le 2e morceau ailleurs dans la phrase, ou en laisser un de côté (pluriels).
"""
from __future__ import annotations

import json
import re

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import JSONResponse

from .i18n import DEFAULT_LANG, LANG, LANGS, pick_lang
from .i18n_editeurs_textes import PAREILS, TEXTES

_COLUMN = {"en": 1, "it": 2, "es": 3}
_COOKIE_AGE = 365 * 24 * 3600
_TABLES: dict[str, dict[str, str]] = {}


def table(lang: str) -> dict[str, str]:
    """{texte français: traduction} pour une langue ({} en français)."""
    col = _COLUMN.get(lang)
    if not col:
        return {}
    if lang not in _TABLES:
        _TABLES[lang] = {row[0]: row[col] for row in TEXTES}
    return _TABLES[lang]


def missing(texts: list[str]) -> list[str]:
    """Textes sans traduction (ni dans TEXTES, ni parmi ceux qui restent tels quels)."""
    known = {row[0] for row in TEXTES} | PAREILS
    return [t for t in texts if t not in known]


def placeholders_ok(fr: str, tr: str) -> bool:
    """Une traduction garde les morceaux variables : autant de {} que le français, ou des {n} qui existent."""
    n = fr.count("{}")
    numbered = [int(x) for x in re.findall(r"\{(\d+)\}", tr)]
    if numbered:
        return "{}" not in tr and all(1 <= k <= n for k in numbered)
    return tr.count("{}") == n


def lang_of(request: Request, asked: str | None = None) -> str:
    """Langue d'une page : demandée (?lang=), sinon celle choisie dans FilCutPush (cookie), sinon celle du navigateur ;
    le français si rien ne l'indique (pas d'en-tête Accept-Language)."""
    if asked in LANGS:
        return asked
    cookie = request.cookies.get("langue")
    if cookie in LANGS:
        return cookie
    accept = request.headers.get("accept-language")
    return pick_lang(accept) if accept else DEFAULT_LANG


def page(html: str, lang: str) -> str:
    """Une page d'éditeur dans la langue `lang` : <html lang> et table de traduction pour editeur/langue.js."""
    lang = lang if lang in LANGS else DEFAULT_LANG
    data = json.dumps({"lang": lang, "langs": LANGS, "textes": table(lang)}, ensure_ascii=False).replace("</", "<\\/")
    html = re.sub(r'<html lang="\w+">', f'<html lang="{lang}">', html, count=1)
    tag = '<script src="/editeur/langue.js"></script>'
    return html.replace(tag, f"<script>window.MSV_LANGUE = {data};</script>\n{tag}", 1)


class LangueCookie:
    """Messages des adresses /api/ dans la langue choisie (les textes passés par _() de core/i18n.py)."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http" or not scope.get("path", "").startswith("/api/"):
            await self.app(scope, receive, send)
            return
        lang = DEFAULT_LANG
        for k, v in scope.get("headers", []):
            if k == b"cookie":
                m = re.search(r"(?:^|;\s*)langue=(\w+)", v.decode("latin-1"))
                if m and m.group(1) in LANGS:
                    lang = m.group(1)
        token = LANG.set(lang)
        try:
            await self.app(scope, receive, send)
        finally:
            LANG.reset(token)


def router() -> APIRouter:
    r = APIRouter(include_in_schema=False)

    @r.get("/api/langue")
    def current(request: Request):
        return {"lang": lang_of(request), "langs": LANGS}

    @r.get("/api/langue/textes")
    def texts(lang: str = DEFAULT_LANG):
        lang = lang if lang in LANGS else DEFAULT_LANG
        return {"lang": lang, "langs": LANGS, "textes": table(lang)}

    @r.post("/api/langue")
    def choose(body: dict):
        code = str((body or {}).get("lang", ""))
        if code not in LANGS:
            raise HTTPException(400, "langue inconnue")
        resp = JSONResponse({"lang": code})
        resp.set_cookie("langue", code, max_age=_COOKIE_AGE, samesite="strict", httponly=True)
        return resp

    return r
