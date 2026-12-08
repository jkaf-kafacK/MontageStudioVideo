"""Accueil (« Que veux-tu faire ? », dernières créations) et mode Simple / Avancé.

    .venv\\Scripts\\python.exe -m pytest tests/test_accueil.py -v
"""
from __future__ import annotations

import os
import re
import sys
import time
from html import unescape
from pathlib import Path

import gradio as gr
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import app  # noqa: E402
from core.i18n import LANG, LANGS, _  # noqa: E402


@pytest.fixture(scope="module")
def demo_fr():
    return app.build_ui("fr")


def _cfg_ids(demo, key):
    return {c["props"].get(key) for c in demo.config["components"]}


def _fichier(path: Path, age: float) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"x")
    t = time.time() - age
    os.utime(path, (t, t))
    return path


# --------------------------------------------------------------------------- accueil

def test_accueil_ouvert_au_demarrage(demo_fr):
    token = LANG.set("fr")
    try:
        titres = [c["props"].get("label") for c in demo_fr.config["components"] if c.get("type") == "tabitem"]
        assert titres[0] == app.tab_label("Accueil")             # premier onglet = celui affiché au démarrage
        assert app.MAIN_TABS[0][0] == "Accueil"
        assert 'data-key="Accueil"' in app.menu_html().split("</button>")[0]
    finally:
        LANG.reset(token)


def test_chaque_carte_mene_a_un_vrai_outil(demo_fr):
    """Espace existant, sous-onglet existant (id Gradio), élément à faire défiler existant."""
    espaces = {k for k, _p, _i in app.MAIN_TABS}
    tab_ids, elem_ids = _cfg_ids(demo_fr, "id"), _cfg_ids(demo_fr, "elem_id")
    sous_titres = dict((i, lbl) for lbl, i in app.HOME_SUBTABS)
    assert len(app.HOME_CARDS) == 9
    for icon, titre, desc, espace, tab, focus in app.HOME_CARDS:
        assert espace in espaces, titre
        assert not tab or tab in tab_ids, (titre, tab)
        assert not tab or tab in sous_titres, (titre, tab)    # nom affiché sous la carte
        assert not focus or focus in elem_ids, (titre, focus)
    assert "mode-viral" in elem_ids


@pytest.mark.parametrize("lang", list(LANGS))
def test_cartes_traduites(lang):
    token = LANG.set(lang)
    try:
        html = app.home_html()
        textes = [_(c[1]) for c in app.HOME_CARDS] + [_(c[2]) for c in app.HOME_CARDS]
        if lang != "fr":
            assert all(_(c[1]) != c[1] for c in app.HOME_CARDS)
            assert all(_(c[2]) != c[2] for c in app.HOME_CARDS)
        assert unescape(html).count('class="acc-carte"') == 9
        for t in textes:
            assert t in unescape(html), t
        assert _("Que veux-tu faire ?") in html
        # sous chaque carte : « Audio → Voix off » dans la langue de la page
        assert f"{_('Audio')} → {_('Voix off')}" in unescape(html)
    finally:
        LANG.reset(token)


def test_dernieres_creations(tmp_path, monkeypatch):
    root = tmp_path / "sorties"
    fichiers = [_fichier(root / f"video_{k}.mp4", age=(k + 1) * 10) for k in range(8)]
    _fichier(root / "audio" / "decoupes" / "l'été & co.mp3", age=1)
    monkeypatch.setattr(app, "OUT_DIR", root)
    token = LANG.set("fr")
    try:
        html = app.home_html()
    finally:
        LANG.reset(token)
    chemins = [unescape(x) for x in re.findall(r'data-path="([^"]*)"', html)]
    assert len(chemins) == app.HOME_RECENT
    assert chemins[0].endswith("l'été & co.mp3")                   # le plus récent d'abord
    assert chemins[1:] == [str(f) for f in fichiers[:app.HOME_RECENT - 1]]
    assert "& co" not in html and "&amp; co" in html                # nom échappé dans le HTML
    assert "audio/decoupes" in html and 'data-space="Mes fichiers"' in html


def test_aucune_creation(tmp_path):
    token = LANG.set("fr")
    try:
        html = app.home_html(tmp_path / "vide")
    finally:
        LANG.reset(token)
    assert "data-path" not in html and "tes créations apparaîtront ici" in unescape(html)


def test_derniere_creation_ouvre_mes_fichiers(tmp_path, monkeypatch):
    root = tmp_path / "sorties"
    a = _fichier(root / "a.mp4", age=1)
    b = _fichier(root / "voix" / "b.wav", age=5)
    monkeypatch.setattr(app, "OUT_DIR", root)
    token = LANG.set("fr")
    try:
        kind, query, dd, folders, count = app.home_open_file(str(b))
    finally:
        LANG.reset(token)
    assert kind == app.FILE_KINDS[0] and query == ""                # filtres remis à zéro pour voir le fichier
    assert dd.value == str(b) and [c[1] for c in dd.choices] == [str(a), str(b)]
    assert folders.value == app.ALL_FOLDERS and count == "2 fichier(s) sur 2"


def test_accueil_relie(demo_fr):
    home = next(b for b in demo_fr.blocks.values() if getattr(b, "elem_id", None) == "accueil")
    assert isinstance(home, gr.HTML) and "trigger('select'" in app.HOME_JS and "data-tab-id" in app.HOME_JS
    pick = next(b for b in demo_fr.blocks.values() if getattr(b, "elem_id", None) == "fl-pick")
    sel = [f for f in demo_fr.fns.values() if getattr(f.fn, "__name__", "") == "home_pick"]
    assert len(sel) == 1 and pick in sel[0].outputs
    maj = [f for f in demo_fr.fns.values() if getattr(f.fn, "__name__", "") == "home_html"]
    assert len(maj) == 2                                          # au chargement de la page et à chaque ouverture
    assert all(home in f.outputs for f in maj)


# --------------------------------------------------------------------------- tous les réglages affichés

def _classes(comp):
    c = getattr(comp, "elem_classes", None) or []
    return [c] if isinstance(c, str) else list(c)


def test_plus_de_mode_simple_tous_les_reglages_affiches(demo_fr):
    # plus de bouton Simple / Avancé, ni dans l'en-tête ni sur l'accueil
    for lang in LANGS:
        token = LANG.set(lang)
        try:
            assert 'id="mode-btn"' not in app.entete(lang)
            h = app.home_html()
            assert "data-mode-toggle" not in h and "acc-mode" not in h and "si-simple" not in h
        finally:
            LANG.reset(token)
    # aucun style ne cache plus de réglage ; l'ancien choix « simple » du navigateur est oublié
    assert ".mode-simple" not in app.CSS and ".si-simple" not in app.CSS
    assert "removeItem('msv-mode')" in app.MODE_JS and "classList.remove('mode-simple')" in app.MODE_JS
    assert "classList.toggle('mode-simple'" not in app.MODE_JS and "[data-fcp-rejouer]" in app.MODE_JS
    assert f"({app.MODE_JS})()" in app.PAGE_JS
    # plus aucun réglage marqué « avancé » (ils étaient cachés en mode simple)
    assert not [b for b in demo_fr.blocks.values() if "avance" in _classes(b)]
    for key in ("fps", "encoder", "voiceover.offset", "normalize_audio"):
        assert "avance" not in _classes(app.FIELDS[key]), key
