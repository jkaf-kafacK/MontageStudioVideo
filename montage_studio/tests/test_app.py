"""Tests automatiques (lancés par GitHub Actions à chaque push).

    .venv\\Scripts\\python.exe -m pytest tests -v

Vérifie que le moteur rend une vraie vidéo, que les 4 pages de langue s'affichent,
que la garde de sécurité bloque les sites malveillants et que les traductions sont complètes.
"""
from __future__ import annotations

import string
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from core import ff  # noqa: E402
from core.render import render_project  # noqa: E402


# --------------------------------------------------------------------------- moteur

@pytest.fixture(scope="session")
def clip(tmp_path_factory) -> Path:
    """Petite vidéo de test (mire + bip de 3 s) fabriquée avec le FFmpeg fourni."""
    out = tmp_path_factory.mktemp("rushs") / "test.mp4"
    subprocess.run([ff.ffmpeg_exe(), "-y", "-loglevel", "error",
                    "-f", "lavfi", "-i", "testsrc=size=640x360:rate=30:duration=3",
                    "-f", "lavfi", "-i", "sine=frequency=440:duration=3", "-shortest",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", str(out)], check=True)
    return out


def test_rendu_short(clip, tmp_path):
    res = render_project({
        "format": "9:16",
        "clips": [{"path": str(clip), "end": 2}],
        "title": {"text": "Test"},
        "subtitles": {"source": "script", "script": "Bonjour tout le monde"},
    }, tmp_path / "short.mp4", quality="aperçu")
    info = ff.probe(res["video"])
    assert (info.width, info.height) == (540, 960)
    assert abs(info.duration - 2) < 0.25
    assert info.has_audio
    assert Path(res["srt"]).exists()


def test_rendu_transition_images(clip, tmp_path):
    img = tmp_path / "image.png"
    subprocess.run([ff.ffmpeg_exe(), "-y", "-loglevel", "error", "-f", "lavfi",
                    "-i", "color=c=purple:size=800x600", "-frames:v", "1", str(img)], check=True)
    res = render_project({
        "format": "16:9", "fit": "bandes",
        "clips": [{"path": str(clip)}, {"path": str(img), "duration": 1.5}],
        "transition": {"type": "fondu enchaîné", "duration": 0.4},
    }, tmp_path / "video.mp4", quality="aperçu")
    info = ff.probe(res["video"])
    assert (info.width, info.height) == (960, 540)
    assert abs(info.duration - (3 + 1.5 - 0.4)) < 0.3


# --------------------------------------------------------------------------- interface et sécurité

@pytest.fixture(scope="session")
def client():
    from fastapi.testclient import TestClient

    import app

    with TestClient(app.build_app(), base_url="http://127.0.0.1:7860") as c:
        yield c


@pytest.mark.parametrize("lang", ["fr", "en", "it", "es"])
def test_pages_langues(client, lang):
    assert client.get(f"/{lang}/").status_code == 200


def test_racine_suit_le_navigateur(client):
    r = client.get("/", headers={"accept-language": "it-IT,it;q=0.9"}, follow_redirects=False)
    assert r.headers["location"] == "/it/"


@pytest.mark.parametrize("headers", [
    {"host": "evil.example"},                   # DNS rebinding
    {"host": "localhost.evil.com"},
    {"origin": "https://evil.example"},         # site malveillant (CSRF)
    {"origin": "http://127.0.0.1.evil.com"},
    {"origin": "null"},
])
def test_garde_bloque_les_sites_externes(client, headers):
    assert client.get("/fr/", headers=headers).status_code == 403


def test_msv_ping(client):
    import app
    r = client.get("/msv-ping")
    assert r.status_code == 200 and r.json()["app"] == app.APP_ID


def test_msv_ping_refuse_les_sites_externes(client):
    assert client.get("/msv-ping", headers={"origin": "https://evil.example"}).status_code == 403


def test_protection_clickjacking(client):
    assert client.get("/fr/").headers["x-frame-options"] == "DENY"


def test_code_non_telechargeable(client):
    for f in ("app.py", ".venv/pyvenv.cfg", "core/render.py"):
        assert client.get(f"/fr/gradio_api/file={ROOT / f}").status_code == 403


# --------------------------------------------------------------------------- traductions

def _champs(texte: str) -> set[str]:
    return {nom for _, nom, _, _ in string.Formatter().parse(texte) if nom}


def test_traductions_completes():
    from core.i18n import HELP, LANGS, _STRINGS

    for ligne in _STRINGS:
        assert len(ligne) == 4 and all(ligne), ligne
        assert len({frozenset(_champs(t)) for t in ligne}) == 1, f"champs {{}} différents : {ligne[0]}"
    assert set(HELP) == set(LANGS)


def test_aide_en_liste_depliable():
    import app
    from core.i18n import LANG, LANGS, help_sections

    counts = {code: len(help_sections(code)) for code in LANGS}
    assert len(set(counts.values())) == 1, counts          # mêmes sections partout : les icônes restent alignées
    assert counts["fr"] == len(app._HELP_ICONS)
    token = LANG.set("it")
    try:
        page = app.help_html("Whisper : `ok`")
    finally:
        LANG.reset(token)
    assert page.count('<details class="aide-item"') == counts["it"] + 1
    assert "<summary>" in page and "Informazioni di sistema" in page and "<h3>" not in page
    assert "<code>sorties/screen_record</code>" in page


# --------------------------------------------------------------------------- recadrage et sous-titres intégrés

def test_recadrage_texte():
    from core.render import crop_text, parse_crop

    assert parse_crop("10/0/10/5") == {"left": 10, "top": 0, "right": 10, "bottom": 5}
    assert parse_crop("12,5;0;12,5;0")["left"] == 12.5          # virgule décimale (fr, it, es)
    assert parse_crop("") is None and parse_crop("0/0/0/0") is None
    assert parse_crop([90, 0, 0, 0])["left"] == 45               # jamais plus de 45 % par bord
    assert crop_text({"left": 10, "top": 0, "right": 10, "bottom": 5}) == "10/0/10/5"
    with pytest.raises(ValueError):
        parse_crop("10/20")


def test_rendu_recadre(clip, tmp_path):
    # mire 640x360 : on garde la moitié centrale (320x360), affichée en « bandes » dans du 16:9
    res = render_project({"format": "16:9", "fit": "rogner",
                          "clips": [{"path": str(clip), "crop": "25/0/25/0"}]},
                         tmp_path / "recadre.mp4", quality="aperçu")
    info = ff.probe(res["video"])
    assert (info.width, info.height) == (960, 540)


@pytest.fixture(scope="session")
def clip_sous_titres(tmp_path_factory) -> Path:
    """Vidéo de 5 s avec deux pistes de sous-titres intégrées : anglais et italien."""
    d = tmp_path_factory.mktemp("sous_titres")
    (d / "en.srt").write_text("1\n00:00:00,500 --> 00:00:02,000\nHello everyone\n", encoding="utf-8")
    (d / "it.srt").write_text("1\n00:00:00,500 --> 00:00:02,000\nCiao a tutti\n\n"
                              "2\n00:00:02,500 --> 00:00:04,500\nBenvenuti nel video\n", encoding="utf-8")
    out = d / "video.mp4"
    subprocess.run([ff.ffmpeg_exe(), "-y", "-loglevel", "error",
                    "-f", "lavfi", "-i", "testsrc=size=640x360:rate=30:duration=5",
                    "-f", "lavfi", "-i", "sine=duration=5", "-i", str(d / "en.srt"), "-i", str(d / "it.srt"),
                    "-map", "0", "-map", "1", "-map", "2", "-map", "3",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-c:s", "mov_text",
                    "-metadata:s:s:0", "language=eng", "-metadata:s:s:1", "language=ita", str(out)], check=True)
    return out


def test_pistes_detectees(clip_sous_titres):
    pistes = ff.probe(clip_sous_titres).subtitles
    assert [(p["lang"], p["text"]) for p in pistes] == [("eng", True), ("ita", True)]


def test_sous_titres_de_la_video_recales(clip_sous_titres, tmp_path):
    from core import subs

    # extrait de 1 s à 5 s, accéléré 2× : les sous-titres doivent suivre
    res = render_project({"format": "16:9",
                          "clips": [{"path": str(clip_sous_titres), "start": 1, "end": 5, "speed": 2}],
                          "subtitles": {"source": "vidéo", "language": "it"}},
                         tmp_path / "st.mp4", quality="aperçu")
    cues = subs.parse_srt(res["srt"])
    assert [c["text"] for c in cues] == ["Ciao a tutti", "Benvenuti nel video"]
    assert abs(cues[0]["start"] - 0.0) < 0.01 and abs(cues[0]["end"] - 0.5) < 0.01
    assert abs(cues[1]["start"] - 0.75) < 0.01 and abs(cues[1]["end"] - 1.75) < 0.01


def test_sous_titres_video_absents(clip, tmp_path):
    res = render_project({"clips": [{"path": str(clip)}], "subtitles": {"source": "vidéo"}},
                         tmp_path / "sans.mp4", quality="aperçu")
    assert res["srt"] is None and "⚠" in res["log"]


# --------------------------------------------------------------------------- champs vides (bug « 'NoneType' object has no attribute 'upper' »)

def test_champs_texte_vides_envoyes_comme_none(clip, tmp_path):
    """Le navigateur envoie None pour une zone de texte jamais remplie (titre, script…) : le rendu doit marcher."""
    res = render_project({"clips": [{"path": str(clip)}],
                          "title": {"text": None}, "subtitles": {"source": "script", "script": None}},
                         tmp_path / "vide.mp4", quality="aperçu")
    assert Path(res["video"]).exists()


def test_rappel_avant_l_enregistrement(monkeypatch):
    """« Démarrer » ouvre le rappel ; X le ferme sans rien lancer ; « Ok » le ferme puis lance l'enregistrement."""
    import app
    from core import screenrec
    from core.errors import UserError

    monkeypatch.setattr(screenrec.RECORDER, "state", "idle")
    assert app.sr_ask("screen:0,0,1920,1080").visible is True
    assert app.sr_close_popup().visible is False
    with pytest.raises(UserError):
        app.sr_ask("")                                         # aucune source : pas de rappel, une erreur claire
    monkeypatch.setattr(screenrec.RECORDER, "state", "recording")
    with pytest.raises(UserError):
        app.sr_ask("screen:0,0,1920,1080")                     # déjà en cours

    demo = app.build_ui("it")
    by_id = {getattr(b, "elem_id", None): b for b in demo.blocks.values()}
    assert by_id["sr-popup"].visible is False                  # caché au départ
    links = []
    for f in demo.fns.values():
        trig = {getattr(demo.blocks.get(t[0]), "elem_id", None) for t in f.targets}
        links.append((getattr(f.fn, "__name__", ""), trig, [getattr(o, "elem_id", None) for o in f.outputs]))
    assert ("sr_ask", {"sr-start"}, ["sr-popup"]) in links
    assert ("sr_close_popup", {"sr-popup-x"}, ["sr-popup"]) in links
    assert ("sr_close_popup", {"sr-popup-ok"}, ["sr-popup"]) in links
    assert not any(name == "sr_start" and "sr-start" in trig for name, trig, _o in links)   # plus de départ direct
    assert any(name == "sr_start" and outs[0] == "sr-status" for name, _t, outs in links)   # lancé après « Ok »


def test_barre_flottante_dans_l_onglet(monkeypatch, tmp_path):
    """Bouton « Afficher la barre sur le bureau », case « au démarrage », réglages repris par la barre."""
    import app
    from core import barapi, screenrec
    from core.i18n import LANG

    monkeypatch.setattr(barapi, "CONFIG", tmp_path / "barre.json")
    lances, infos = [], []
    monkeypatch.setattr(barapi, "launch", lambda lang: lances.append(lang) or len(lances) == 1)
    monkeypatch.setattr(app.gr, "Info", lambda msg, **k: infos.append(msg))
    token = LANG.set("it")
    try:
        app.bar_show()
        app.bar_show()
        assert lances == ["it", "it"] and "Barra aperta" in infos[0] and infos[1] == "La barra è già aperta."
        app.bar_auto(True)
        assert barapi.auto_open() and barapi.read_config()["lang"] == "it"
        app.bar_auto(False)
        assert not barapi.auto_open()
        # un enregistrement lancé depuis FilCutPush : ses réglages sont gardés pour la barre
        monkeypatch.setattr(screenrec, "LAST_OPTIONS", tmp_path / "opts.json")
        monkeypatch.setattr(screenrec.RECORDER, "start", lambda opts, lang: None)
        app.sr_start("screen:0,0,800,600", "micro", "", "", "bas droite", True, 1.8, True, False, 60,
                     screenrec.VERTICAL_LAYOUTS[0], "légère")
        o = screenrec.last_options("screen:0,0,100,100")
        assert (o.mic, o.fps, o.denoise) == ("micro", 60, "légère")
    finally:
        LANG.reset(token)

    demo = app.build_ui("it")
    links = []
    for f in demo.fns.values():
        trig = {getattr(demo.blocks.get(t[0]), "elem_id", None) for t in f.targets}
        links.append((getattr(f.fn, "__name__", ""), trig))
    assert ("bar_show", {"sr-bar-btn"}) in links and ("bar_auto", {"sr-bar-auto"}) in links
    # ⚙ de la barre : ouvre Vidéo → Enregistrer l'écran (entrée du menu, puis sous-onglet repéré par son id)
    assert "#screen-record" in app.PAGE_JS and 'data-key="Vidéo"' in app.PAGE_JS
    assert 'data-tab-id="vi-ecran"' in app.PAGE_JS
    assert any(c.get("type") == "tabitem" and c["props"].get("id") == "vi-ecran" for c in demo.config["components"])


def test_bouton_theme_a_cote_des_langues():
    """Un seul bouton clair / sombre dans l'en-tête, juste après les langues, traduit dans les 4 langues."""
    import app
    from core.i18n import LANG
    for lang, dark, light, tip in (("fr", "Sombre", "Clair", "Passer au thème sombre"),
                                   ("it", "Scuro", "Chiaro", "Passa al tema scuro"),
                                   ("en", "Dark", "Light", "Switch to dark theme")):
        token = LANG.set(lang)
        try:
            html = app.entete(lang)
        finally:
            LANG.reset(token)
        haut = html.split('class="reglages-haut"')[1].split('class="badges"')[0]
        assert haut.index('class="langues"') < haut.index('id="theme-btn"')        # accanto alle lingue
        assert html.count('id="theme-btn"') == 1 and f">{dark}<" in haut and f">{light}<" in haut
        assert f'data-t-dark="{tip}"' in haut
    assert "theme-btn" in app.PAGE_JS and "msv-theme" in app.PAGE_JS and "__theme" in app.PAGE_JS
    assert ".dark #entete .theme-btn .ic-soleil" in app.CSS


def test_bouton_editeur_selon_la_licence(monkeypatch):
    """Bouton « Éditeur » : ouvert avec FilCutPush Pro et sa licence, sinon cadenas et lien vers la page Pro."""
    import app
    from core import licence
    monkeypatch.setattr(licence, "allowed", lambda feature: False)
    monkeypatch.delenv("MSV_EDITION", raising=False)
    monkeypatch.setattr("core.edition.EDITION_FILE", Path("inexistant_EDITION"))
    ferme = app.editor_link("fr")
    assert 'class="editeur-lien verrouille"' in ferme and 'href="/pro?lang=fr"' in ferme and "🔒" in ferme
    assert "FilCutPush Pro" in ferme                                            # l'infobulle dit pourquoi
    monkeypatch.setattr(licence, "allowed", lambda feature: True)
    ouvert = app.editor_link("fr")
    assert 'class="editeur-lien"' in ouvert and 'href="/editeur"' in ouvert and "🎬" in ouvert
    assert "/api/editeur/acces" in app.PAGE_JS                           # remis à jour à chaque chargement


def test_decouper_en_scenes_grille_et_menu():
    """Grille des scènes : menu du clic droit complet ; les actions envoyées par la page modifient la liste."""
    import gradio as gr

    import app
    from core.i18n import LANG

    token = LANG.set("it")
    try:
        st = {**app.cut_empty_state(), "path": "x.mp4", "total": 6.0,
              "scenes": [{"start": 0.0, "end": 2.0, "keep": True}, {"start": 2.0, "end": 4.0, "keep": True},
                         {"start": 4.0, "end": 6.0, "keep": True}]}
        html = app.cut_html(st)
        for act, _ic, label in app.CUT_MENU:                    # toutes les options, traduites
            if act != "-":
                assert f"data-act='{act}'" in html and app._(label) in html
        assert "Unisci alla successiva" in html and html.count("class='cut-card") == 3
        assert "Le scene trovate" in app.cut_html(app.cut_empty_state())

        st2, grid, info, *_ = app.cut_command("toggle:1", st)
        assert [s["keep"] for s in st2["scenes"]] == [True, False, True] and "cut-card off" in grid
        assert "**3 scene** · 2 tenute" in info
        st3, *_ = app.cut_command("merge_next:0", st2)
        assert [(s["start"], s["end"]) for s in st3["scenes"]] == [(0, 4), (4, 6)]
        st4, *_ = app.cut_command("undo:0", st3)                # annuler : retour à l'état précédent
        assert st4["scenes"] == st2["scenes"]
        st5, *_ = app.cut_command("undo:0", st4)
        assert st5["scenes"] == st["scenes"]
        same = app.cut_command("n'importe quoi", st)            # commande inconnue : rien ne change
        assert same[0] is st
    finally:
        LANG.reset(token)

    demo = app.build_ui("it")
    links = []
    for f in demo.fns.values():
        trig = {getattr(demo.blocks.get(t[0]), "elem_id", None) for t in f.targets}
        links.append((getattr(f.fn, "__name__", ""), trig, [getattr(o, "elem_id", None) for o in f.outputs]))
    assert any(n == "cut_select" and "cut-grid" in t and o[1] == "cut-grid" for n, t, o in links)
    assert any(n == "cut_detect" and "cut-find" in t for n, t, _o in links)
    assert any(n == "cut_mode_changed" and "cut-mode" in t and o == ["cut-every-row", "cut-tune-row"]
               for n, t, o in links)
    every, tune = app.cut_mode_changed("toutes les N secondes")
    assert every.visible is True and tune.visible is False
    assert [c.visible for c in app.cut_mode_changed("pauses dans la parole")] == [False, True]
    assert any(n == "cut_export" and "cut-export" in t for n, t, _o in links)
    assert any(n == "ss_render" and "ss-export" in t for n, t, _o in links)
    grid = next(b for b in demo.blocks.values() if getattr(b, "elem_id", None) == "cut-grid")
    assert "contextmenu" in grid.js_on_load and "trigger('select'" in grid.js_on_load
    sel = gr.SelectData(None, {"index": 2, "value": "keep_only"})     # ce que la page envoie au clic droit
    assert [s["keep"] for s in app.cut_select(st, sel)[0]["scenes"]] == [False, False, True]


def test_interface_titre_jamais_rempli(clip):
    import app

    app.build_ui("it")
    vals = [None if k in app.FILE_FIELDS else app.default_value(k) for k in app.FIELDS]
    for k in ("title.text", "subtitles.script"):
        vals[list(app.FIELDS).index(k)] = None
    proj = app.collect(vals)
    assert proj["title"]["text"] == "" and proj["subtitles"]["script"] == ""
    assert app.style_preview(app.df_from_rows([[1, str(clip), 0, 2, 1, 1, 0.5, None, "", ""]]), *vals) is not None


# --------------------------------------------------------------------------- convertisseur de temps et logos

@pytest.mark.parametrize("texte, secondes", [
    ("90", 90), ("90,5", 90.5), ("1:30", 90), ("1:02:03.5", 3723.5), ("1h 2m 3s", 3723),
    ("2,5 min", 150), ("1 ora 20 minuti", 4800), ("45 segundos", 45), ("3 heures", 10800),
])
def test_convertisseur_de_temps(texte, secondes):
    from core.tools import format_time, parse_time

    assert parse_time(texte) == pytest.approx(secondes)
    assert parse_time(format_time(secondes)) == pytest.approx(secondes, abs=0.01)


@pytest.mark.parametrize("texte", ["", "abc", "1:2:3:4", "5 kg"])
def test_convertisseur_refuse(texte):
    from core.tools import parse_time

    with pytest.raises(ValueError):
        parse_time(texte)


def test_logo_msv_ajout_puis_retrait(clip, tmp_path):
    from core import tools

    avec = tools.add_msv_logo(str(clip), str(tmp_path / "avec.mp4"), "haut gauche", 0.2, 1.0)
    box = tools.read_msv_logo_box(avec)
    assert box is not None and box[2] == 128          # 20 % de 640 px
    sans, exact = tools.remove_msv_logo(avec, str(tmp_path / "sans.mp4"))
    assert exact and ff.probe(sans).has_audio
    assert abs(ff.probe(sans).duration - ff.probe(clip).duration) < 0.1


def test_effacer_logo_zone_au_bord(clip, tmp_path):
    """Une zone qui touche le bord de l'image ne doit pas faire échouer FFmpeg (delogo exige 1 px de marge)."""
    from core import tools

    box = tools.box_from_percent(640, 360, 80, 0, 20, 15)   # coin haut droit, collé aux bords
    for mode in ("effacer", "flouter"):
        assert Path(tools.preview_remove_logo(str(clip), 1, box, mode)).exists()
    out = tools.remove_logo(str(clip), str(tmp_path / "net.mp4"), box)
    assert ff.probe(out).has_audio


# --------------------------------------------------------------------------- calques et mouvement des photos

def _pixel(video, t: float, xy_frac: tuple[float, float], tmp_path) -> tuple[int, int, int]:
    from PIL import Image

    png = tmp_path / f"img_{t}.png"
    ff.run_ffmpeg(["-ss", str(t), "-i", str(video), "-frames:v", "1", str(png)])
    img = Image.open(png).convert("RGB")
    return img.getpixel((int(img.width * xy_frac[0]), int(img.height * xy_frac[1])))


@pytest.fixture(scope="session")
def fond_rouge(tmp_path_factory) -> Path:
    out = tmp_path_factory.mktemp("calques") / "rouge.mp4"
    subprocess.run([ff.ffmpeg_exe(), "-y", "-loglevel", "error", "-f", "lavfi", "-i",
                    "color=c=red:size=640x360:rate=30:duration=3", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                    str(out)], check=True)
    return out


@pytest.mark.parametrize("mouvement", ["zoom avant", "panoramique vers la droite", "panoramique vers la gauche",
                                       "Ken Burns"])
def test_mouvement_des_photos(tmp_path, mouvement):
    from PIL import Image, ImageDraw

    photo = tmp_path / "photo.png"
    grad = Image.linear_gradient("L").resize((800, 600))
    img = Image.merge("RGB", (grad, grad.transpose(Image.Transpose.ROTATE_90).resize((800, 600)),
                              Image.new("L", (800, 600), 90)))   # rouge selon la hauteur, vert selon la largeur
    ImageDraw.Draw(img).rectangle((300, 200, 500, 400), fill=(30, 200, 90))
    img.save(photo)
    res = render_project({"format": "16:9", "fit": "rogner", "clips": [{"path": str(photo), "duration": 2}],
                          "image_zoom": "aucun" if mouvement != "Ken Burns" else mouvement,
                          "normalize_audio": False}
                         | ({"clips": [{"path": str(photo), "duration": 2, "zoom": mouvement}]}
                            if mouvement != "Ken Burns" else {}),
                         tmp_path / "photo.mp4", quality="aperçu")
    assert abs(ff.probe(res["video"]).duration - 2) < 0.2
    debut, fin = (_pixel(res["video"], t, (0.3, 0.3), tmp_path) for t in (0.05, 1.9))
    assert debut != fin, "l'image doit bouger"


def test_calque_image_position_et_fondu(fond_rouge, tmp_path):
    from PIL import Image

    blanc = tmp_path / "blanc.png"
    Image.new("RGB", (400, 400), "white").save(blanc)
    calque = {"path": str(blanc), "start": 1, "end": 2.5, "x": 50, "y": 50, "width": 30}
    res = render_project({"format": "16:9", "fit": "bandes", "clips": [{"path": str(fond_rouge)}],
                          "normalize_audio": False,
                          "overlays": [{**calque, "animation": "fondu"}]},
                         tmp_path / "fondu.mp4", quality="aperçu")
    avant, entree, plein = (_pixel(res["video"], t, (0.5, 0.5), tmp_path) for t in (0.5, 1.15, 1.8))
    assert avant[1] < 40                       # rouge : pas encore de calque
    assert 60 < entree[1] < 220                # en plein fondu
    assert plein[1] > 230                      # blanc
    assert _pixel(res["video"], 1.8, (0.2, 0.5), tmp_path)[1] < 40   # hors du calque : toujours rouge


def test_calque_image_rogne(fond_rouge, tmp_path):
    """Rogner un calque image : les bords retirés ne s'affichent pas, les proportions suivent la partie gardée."""
    from PIL import Image

    from core import layers

    img = tmp_path / "moitie.png"
    im = Image.new("RGB", (400, 200), "white")
    im.paste((0, 0, 255), (0, 0, 200, 200))                     # moitié gauche bleue, moitié droite blanche
    im.save(img)
    o = layers.norm_overlay({"path": str(img), "width": 40, "crop": {"left": 45}})   # 45 % au plus par bord
    assert o["crop"] == {"left": 45.0, "top": 0.0, "right": 0.0, "bottom": 0.0}
    lay = layers.overlay_image(o, 1280, 720)
    assert abs(lay.width / lay.height - 1.1) < 0.02             # 220 × 200 gardés
    assert min(lay.convert("RGB").getpixel((lay.width // 2, lay.height // 2))) > 230   # plus de bleu
    assert layers.norm_overlay({"path": str(img), "crop": "0/0/0/0"})["crop"] is None
    res = render_project({"format": "16:9", "fit": "bandes", "clips": [{"path": str(fond_rouge)}], "normalize_audio": False,
                          "overlays": [{"path": str(img), "start": 0, "end": 3, "width": 40, "animation": "aucune",
                                        "crop": {"left": 45}}]}, tmp_path / "rogne.mp4", quality="aperçu")["video"]
    r, g, b = _pixel(res, 1.5, (0.5, 0.5), tmp_path)
    assert min(r, g, b) > 200                                    # blanc au centre : la moitié bleue est rognée


def test_revelation_douce_rotation_flash_et_aleatoire(fond_rouge, tmp_path):
    """Révélation douce : le calque se dévoile depuis son milieu ; flash : deux clignotements ; rotation et
    « aléatoire » (effet tiré, le même à chaque rendu) : rendus sans erreur, calque en place à la fin."""
    from PIL import Image

    from core import layers

    blanc = tmp_path / "blanc.png"
    Image.new("RGB", (400, 400), "white").save(blanc)
    base = {"path": str(blanc), "start": 0.5, "end": 2.8, "x": 50, "y": 50, "width": 40}
    projet = lambda anim: {"format": "16:9", "fit": "bandes", "clips": [{"path": str(fond_rouge)}],   # noqa: E731
                           "normalize_audio": False, "overlays": [{**base, "animation": anim}]}
    rev = render_project(projet("révélation douce"), tmp_path / "rev.mp4", quality="aperçu")["video"]
    haut = lambda t: _pixel(rev, t, (0.5, 0.2), tmp_path)[1]                                         # noqa: E731
    assert _pixel(rev, 0.75, (0.5, 0.5), tmp_path)[1] > 120     # le milieu apparaît d'abord…
    assert haut(0.75) < 60                                       # … le haut du calque est encore caché
    assert haut(1.8) > 220                                       # tout est dévoilé
    fl = render_project(projet("flash"), tmp_path / "flash.mp4", quality="aperçu")["video"]
    milieu = lambda t: _pixel(fl, t, (0.5, 0.5), tmp_path)[1]                                        # noqa: E731
    assert milieu(0.66) < milieu(0.74) - 80 and milieu(1.5) > 220    # éteint pendant le clignotement, puis là
    rot = render_project(projet("rotation"), tmp_path / "rot.mp4", quality="aperçu")["video"]
    assert _pixel(rot, 2.0, (0.5, 0.5), tmp_path)[1] > 220
    assert layers.random_fx(base) == layers.random_fx(dict(base)) in layers.RANDOM_FX
    assert {layers.random_fx({"text": f"carte {i}", "start": i * 1.27}) for i in range(12)} == set(layers.RANDOM_FX)
    alea = render_project(projet("aléatoire"), tmp_path / "alea.mp4", quality="aperçu")["video"]
    assert _pixel(alea, 2.0, (0.5, 0.5), tmp_path)[1] > 200


def test_calques_video_et_textes_animes(fond_rouge, clip, tmp_path):
    res = render_project({
        "format": "9:16", "clips": [{"path": str(fond_rouge)}],
        "overlays": [{"path": str(clip), "start": 0.5, "end": 2.5, "x": 50, "y": 30, "width": 60,
                      "animation": "zoom"}],
        "texts": [{"text": "Iscriviti!", "start": 0, "end": 1.5, "y": 80, "animation": "salita", "box": "sì"},
                  {"text": "Zoom", "start": 1, "animation": "zoom", "color": "#FBBF24"},
                  {"text": "ignoré", "start": 9, "animation": "fondu"}],
    }, tmp_path / "calques.mp4", quality="aperçu")
    assert abs(ff.probe(res["video"]).duration - 3) < 0.2
    assert "ignoré" in res["log"]
    assert _pixel(res["video"], 2.0, (0.5, 0.3), tmp_path)[1] > 60   # la vidéo incrustée couvre le fond rouge


def test_tableaux_des_calques_toutes_langues(clip):
    import app
    from core.i18n import LANG

    token = LANG.set("it")
    try:
        df = app.table_df("texts", [{"text": "Ciao", "animation": "montée", "box": True}])
        assert df.iloc[0].tolist()[7] == "salita"
        items = app.table_items("texts", df)
        assert items[0]["animation"] == "montée" and items[0]["box"] is True and items[0]["end"] is None
        ov = app.add_overlay(app.table_df("overlays", []), str(clip), 1, None, 50, 50, 40, 1, "dissolvenza")
        assert app.table_items("overlays", ov)[0]["animation"] == "fondu"
        rows = [[1, str(clip), 0, 2, 1, 1, 0.5, None, "", "panoramica a destra"],
                [2, str(clip), 0, 2, 1, 1, 0.5, None, "", ""]]
        clips = app.clips_from_df(app.df_from_rows(rows))
        assert clips[0]["zoom"] == "panoramique vers la droite" and "zoom" not in clips[1]
    finally:
        LANG.reset(token)


def test_apercu_au_moment_choisi_et_noms_de_couleurs(tmp_path):
    """L'aperçu instantané ne montre que les calques visibles au moment choisi ; les couleurs se tapent en lettres."""
    from PIL import Image

    from core import layers

    blanc = tmp_path / "blanc.png"
    Image.new("RGB", (200, 200), "white").save(blanc)
    fond = Image.new("RGB", (540, 960), (200, 0, 0))
    calques = [{"path": str(blanc), "start": 2, "end": 8, "width": 40, "animation": "aucune"}]
    centre = (270, 480)
    assert layers.draw_layers(fond, calques, [], at=1).getpixel(centre)[1] == 0      # pas encore là
    assert layers.draw_layers(fond, calques, [], at=5).getpixel(centre)[1] == 255    # visible
    assert layers.draw_layers(fond, calques, [], at=8).getpixel(centre)[1] == 0      # déjà parti
    assert layers.draw_layers(fond, calques, []).getpixel(centre)[1] == 255          # sans moment : tous
    for nom, attendu in (("rosso", "#EF4444"), ("red", "#FF0000"), ("ff0000", "#ff0000"), ("???", "#FFFFFF"),
                         ("rgba(255, 0, 0, 1)", "rgba(255, 0, 0, 1)")):
        assert layers.norm_color(nom) == attendu


# --------------------------------------------------------------------------- messages d'erreur (problème + que faire)

@pytest.fixture()
def journal(tmp_path, monkeypatch):
    from core import errors

    monkeypatch.setattr(errors, "LOG_FILE", tmp_path / "journal_erreurs.log")
    return errors.LOG_FILE


@pytest.mark.parametrize("exc, attendu", [
    ("json", "JSON"),
    ("ffmpeg_abime", "abîmé"),
    ("ffmpeg_gpu", "cpu (x264)"),
    ("introuvable", "introuvable"),
    ("module", "faster-whisper"),
    ("wave", "sherpa-onnx<2"),
    ("bug", "journal_erreurs.log"),
])
def test_explications_des_erreurs(exc, attendu, journal):
    import json
    import wave

    from core import errors, ff

    exceptions = {
        "json": lambda: json.loads("{\"clips\": [1, 2,]}"),
        "ffmpeg_abime": lambda: (_ for _ in ()).throw(ff.FFmpegError("x.mp4: Invalid data found when processing")),
        "ffmpeg_gpu": lambda: (_ for _ in ()).throw(ff.FFmpegError("Cannot load nvcuda.dll")),
        "introuvable": lambda: open("n_existe_pas.mp4"),
        "module": lambda: (_ for _ in ()).throw(ModuleNotFoundError("No module", name="faster_whisper")),
        "wave": lambda: (_ for _ in ()).throw(wave.Error("sampling rate not specified")),
        "bug": lambda: {}["clé"],
    }
    try:
        exceptions[exc]()
    except Exception as e:
        probleme, solution = errors.explain(e)
        assert probleme and solution
        assert attendu in probleme + solution
        msg = errors.user_message(e)
        assert "💡" in msg and "<b>❌" in msg
    assert journal.exists()   # le détail technique est gardé pour un rapport de bug


def test_erreurs_de_sens_dans_la_timeline(clip, tmp_path):
    import app
    from core.errors import UserError

    ligne = [1, str(clip), 0, 2, 1, 1, 0.5, None, "", ""]
    with pytest.raises(UserError, match="avant le début"):
        app.clips_from_df(app.df_from_rows([ligne[:2] + [2, 1] + ligne[4:]]))
    with pytest.raises(UserError, match="après la fin du fichier"):
        app.clips_from_df(app.df_from_rows([ligne[:2] + [99, None] + ligne[4:]]))
    with pytest.raises(UserError, match="introuvable"):
        app.clips_from_df(app.df_from_rows([[1, str(tmp_path / "parti.mp4")] + ligne[2:]]))
    with pytest.raises(UserError, match="recadrage|Recadrage"):
        app.clips_from_df(app.df_from_rows([ligne[:8] + ["10/0"] + ligne[9:]]))
    with pytest.raises(UserError, match="disparaîtrait"):
        app.add_text(app.table_df("texts", []), "Salut", 5, 2, 50, 50, 80, "#fff", False, "fondu")


def test_action_qui_plante_donne_un_message_clair(journal):
    import gradio as gr

    import app

    def action():
        raise KeyError("x")

    with pytest.raises(gr.Error) as err:
        app.bind(action, "it")()
    assert "Errore interno di FilCutPush (KeyError)" in err.value.message and "Cosa fare" in err.value.message


def test_piper_version_compatible():
    from core import voice

    if not voice.piper_available():
        pytest.skip("sherpa-onnx absent")
    assert voice.piper_problem() is None


# --------------------------------------------------------------------------- scènes animées

@pytest.mark.parametrize("fmt", ["9:16", "16:9", "1:1", "4:5"])
@pytest.mark.parametrize("scene", ["carte titre", "téléphone", "écran final", "liste", "chiffres clés",
                                   "avant / après", "question choc"])
def test_apercu_des_scenes(scene, fmt, clip):
    from core import scenes

    titre = "Un titre *très* long " * 6   # doit être réduit pour tenir dans l'image
    lignes = "\n".join(f"{i * 1250} € | ligne numéro {i}" for i in range(1, 8))
    img = scenes.preview({"scene": scene, "format": fmt, "title": titre, "subtitle": "Sous-titre", "chip": "Ep. 1",
                          "media": str(clip), "media2": str(clip), "items": lignes, "button": "S'abonner",
                          "button_done": "Abonné", "badge": "Lien en bio"}, 3.0)
    assert img.size == scenes.FORMATS[fmt]
    assert img.getbbox() is not None


def test_scene_video_puis_timeline(clip, tmp_path):
    import app
    from core import scenes

    out = scenes.render_scene({"scene": "téléphone", "format": "1:1", "duration": 1.5, "title": "Test",
                               "media": str(clip)}, tmp_path / "scene.mp4")
    info = ff.probe(out)
    assert (info.width, info.height) == (1080, 1080) and abs(info.duration - 1.5) < 0.1 and info.has_audio
    df, lib, _dd = app.scene_to_timeline(out, app.empty_df(), [])
    assert app.clips_from_df(df)[0]["path"] == out and lib == [out]


@pytest.mark.parametrize("texte, moitie", [("120 000 €", "105 000 €"), ("98,7 %", "86,4 %"), ("GPU", "GPU"),
                                           ("1.250.000 vues", "1.093.750 vues")])
def test_compteur_des_chiffres_cles(texte, moitie):
    from core.scenes import count_up

    assert count_up(texte, 0.5) == moitie and count_up(texte, 1) == texte


def test_serie_avec_intro_fin_et_musique_generee(clip, tmp_path):
    from core import batch

    csv_file = tmp_path / "serie.csv"
    csv_file.write_text("id;medias;intro;outro;musique;texte\n"
                        f"ep1;{clip};Le *secret* | épisode 1;Abonne-toi;auto:suspense;Un deux trois quatre\n",
                        encoding="utf-8")
    rows = batch.read_csv(csv_file)
    proj = batch.build_project({"format": "1:1"}, rows[0], tmp_path)
    assert proj["intro"]["title"] == "Le *secret*" and proj["intro"]["subtitle"] == "épisode 1"
    assert proj["outro"]["scene"] == "écran final" and proj["music"]["auto"] == "suspense"
    files, log = batch.run_batch({"format": "1:1"}, rows, tmp_path, tmp_path / "sortie", quality="aperçu")
    video = [f for f in files if f.endswith(".mp4")][0]
    assert abs(ff.probe(video).duration - (3 + 3 + 4)) < 0.3, log   # intro 3 s + clip 3 s + fin 4 s
    assert "Musique générée" in log and "Intro" in log
    srt = Path([f for f in files if f.endswith(".srt")][0]).read_text(encoding="utf-8")
    assert "00:00:03" in srt.split("-->")[0]   # les sous-titres commencent après l'intro


def test_musique_generee():
    from core import music

    for mood in music.MOODS:
        sig = music.synth(6, mood, seed=1)
        assert sig.shape == (6 * music.SR, 2) and 0.2 < abs(sig).max() <= 1


def test_ton_de_la_voix_off_remplit_les_reglages():
    import app
    from core import voice

    assert app.apply_tone("Grave, documentaire, passionné") == (1.07, 0.35, 0.85, 0.45, -1.5, "Documentaire passionné",
                                                                 "épique et mystérieuse", -24)
    assert app.apply_tone("Neutre")[0] == 1.0 and app.apply_tone("Neutre")[6] == "aucune"
    for t in voice.TONES.values():   # chaque ton désigne un style de Ma voix et une musique qui existent
        assert t["clone"] in voice.CLONE_PRESETS and t["music"] in ["aucune", *app.MOODS]


def test_choix_de_scene_dans_l_interface():
    import app
    from core.i18n import LANG

    token = LANG.set("it")
    try:
        info, _btn, lines, media2 = app.scene_kind_changed("chiffres clés", "")
        assert "numeri" in lines.value or "visualizzazioni" in lines.value
        _i, _b, lines2, _m = app.scene_kind_changed("liste", lines.value)   # l'exemple est remplacé
        assert lines2.value.startswith("Primo punto")
        _i, _b, lines3, _m = app.scene_kind_changed("liste", "Mon texte à moi")   # un texte personnel est gardé
        assert lines3.value == "Mon texte à moi"
    finally:
        LANG.reset(token)


def _lancer_sans_blocage(code: str, delai: float) -> subprocess.CompletedProcess:
    """Exécute `code` dans un autre processus ; au-delà de `delai`, tue tout l'arbre (FFmpeg compris) et échoue."""
    nouveau_groupe = {} if sys.platform == "win32" else {"start_new_session": True}
    proc = subprocess.Popen([sys.executable, "-c", code], cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                            text=True, encoding="utf-8", errors="replace", **nouveau_groupe)
    try:
        out, err = proc.communicate(timeout=delai)
    except subprocess.TimeoutExpired:
        if sys.platform == "win32":
            subprocess.run(["taskkill", "/T", "/F", "/PID", str(proc.pid)], capture_output=True)
        else:
            import os
            import signal
            os.killpg(proc.pid, signal.SIGKILL)
        proc.communicate()
        pytest.fail(f"le rendu est resté bloqué plus de {delai:.0f} s")
    return subprocess.CompletedProcess(proc.args, proc.returncode, out, err)


def test_calque_et_clips_aux_couleurs_differentes(tmp_path):
    """Un clip balisé bt470bg (mire smptehdbars) après un clip sans balise : la vidéo assemblée change de
    propriétés de couleur en cours de route. FFmpeg reconstruisait alors le graphe de filtres et attendait
    indéfiniment l'image d'un calque déjà terminée (« -loop 1 -t »)."""
    def clip(nom: str, source: str, freq: int) -> Path:
        out = tmp_path / nom
        subprocess.run([ff.ffmpeg_exe(), "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"{source}:rate=30:d=2",
                        "-f", "lavfi", "-i", f"sine=f={freq}:d=2", "-shortest", "-c:v", "libx264", "-pix_fmt",
                        "yuv420p", str(out)], check=True)
        return out

    neutre, barres = clip("neutre.mp4", "testsrc=size=320x180", 440), clip("barres.mp4", "smptehdbars=size=320x180", 660)
    logo = tmp_path / "logo.png"
    subprocess.run([ff.ffmpeg_exe(), "-y", "-loglevel", "error", "-f", "lavfi", "-i", "color=c=red:size=64x64",
                    "-frames:v", "1", str(logo)], check=True)
    projet = {"format": "9:16", "clips": [{"path": str(neutre)}, {"path": str(barres)}],
              "overlays": [{"path": str(logo), "start": 0, "end": 1, "width": 30, "animation": "aucune"}]}
    sortie = tmp_path / "couleurs.mp4"
    res = _lancer_sans_blocage("from core.render import render_project\n"
                               f"render_project({projet!r}, {str(sortie)!r}, quality='aperçu')", 60)
    assert res.returncode == 0, res.stderr[-1500:]
    assert abs(ff.probe(sortie).duration - 4) < 0.2


def test_pas_de_faux_plantage_winerror_10054(caplog):
    """Le navigateur qui coupe une connexion ne fait plus afficher « Exception in callback
    _ProactorBasePipeTransport._call_connection_lost » dans la fenêtre noire ; les vraies erreurs restent visibles."""
    import asyncio
    import logging
    from core.errors import quiet_connection_resets
    quiet_connection_resets()
    quiet_connection_resets()                                   # deux appels : un seul filtre
    assert len([f for f in logging.getLogger("asyncio").filters if type(f).__name__ == "_HarmlessResetFilter"]) == 1
    loop = asyncio.new_event_loop()
    try:
        with caplog.at_level(logging.ERROR, logger="asyncio"):
            loop.call_exception_handler({
                "message": "Exception in callback _ProactorBasePipeTransport._call_connection_lost(None)",
                "exception": ConnectionResetError(10054, "Connessione in corso interrotta forzatamente dall'host remoto")})
            assert "_call_connection_lost" not in caplog.text
            loop.call_exception_handler({"message": "Exception in callback autre_chose()",
                                         "exception": ValueError("vrai problème")})
            assert "vrai problème" in caplog.text
    finally:
        loop.close()


# --------------------------------------------------------------------------- pied de page et page /a-propos

def test_pied_de_page_du_site_et_plus_celui_de_gradio(client):
    import app
    from core.i18n import LANG

    cfg = client.get("/fr/config").json()
    assert cfg.get("footer_links") == []            # plus de « Use via API · Built with Gradio · Settings »
    token = LANG.set("en")
    try:
        pied = app.pied_html("en")
    finally:
        LANG.reset(token)
    assert pied.lstrip().startswith('<footer id="pied">')
    for lien in ('href="/editeur?lang=en"', 'href="/publier?lang=en"', 'href="/a-propos?lang=en#confidentialite"',
                 'href="/a-propos?lang=en#licence"', 'data-onglet="Aide"', "/issues"):
        assert lien in pied, lien
    assert "Privacy" in pied and "Report a problem" in pied and "©" in pied and app.__version__ in pied
    assert 'data-key="Aide"' in app.menu_html()      # le lien « Guide d'utilisation » ouvre cet onglet
    assert "data-onglet" in app.PIED_JS


def test_page_a_propos(client):
    r = client.get("/a-propos?lang=it")
    assert r.status_code == 200
    for ancre in ('id="confidentialite"', 'id="licence"', 'id="tiers"', 'id="contact"'):
        assert ancre in r.text
    assert "Privacy" in r.text and "ElevenLabs" in r.text and "<table>" in r.text   # TIERS.md en HTML
    assert "<script" not in r.text
    assert "avant de vendre" not in r.text and ".iss" not in r.text   # notes internes de TIERS.md : pas publiées
    lic = client.get("/a-propos/licence.txt")
    assert lic.status_code == 200 and "GNU GENERAL PUBLIC LICENSE" in lic.text
    assert client.get("/a-propos?lang=xx").status_code == 200       # langue inconnue : français
