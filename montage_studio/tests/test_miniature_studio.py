"""Studio miniature (page /miniature/studio) : éditeur libre façon Canva. La page dessine avec Fabric.js ; le serveur
prépare les images, dessine le fond d'un modèle, enregistre l'export et les projets.

    .venv\\Scripts\\python.exe -m pytest tests/test_miniature_studio.py -v
"""
from __future__ import annotations

import base64
import io
import json
import sys
from pathlib import Path

import pytest
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from fastapi import FastAPI, HTTPException  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from core import editor, licence, miniature, paths  # noqa: E402
from core import miniature_studio as studio  # noqa: E402


@pytest.fixture(autouse=True)
def isole(tmp_path, monkeypatch):
    for name in ("MEDIA_DIR", "OUT_DIR", "PROJ_DIR"):
        d = tmp_path / name.lower()
        d.mkdir()
        monkeypatch.setattr(paths, name, d)
    monkeypatch.setattr(studio, "WORK_DIR", paths.PROJ_DIR / "studio_miniatures")
    monkeypatch.setattr(studio, "IMG_DIR", paths.PROJ_DIR / "studio_miniatures" / "images")
    monkeypatch.setattr(miniature, "FRAME_DIR", tmp_path / "images_video")
    monkeypatch.setattr(miniature, "faces", lambda im: [(100.0, 50.0, 80.0, 100.0)])   # détecteur simulé
    monkeypatch.setattr(licence, "LICENCE_FILE", tmp_path / "licence_pro.txt")
    monkeypatch.delenv("MSV_EDITION", raising=False)
    monkeypatch.setattr("core.edition.EDITION_FILE", tmp_path / "EDITION")
    miniature._sources.clear()


@pytest.fixture
def client():
    app = FastAPI()
    app.include_router(editor.router())
    app.include_router(studio.router())
    return TestClient(app, base_url="http://127.0.0.1:7860")


def _data_url(size=(640, 360), fmt="PNG", color=(200, 40, 40)) -> str:
    buf = io.BytesIO()
    Image.new("RGB", size, color).save(buf, fmt)
    mime = "png" if fmt == "PNG" else "jpeg"
    return f"data:image/{mime};base64," + base64.b64encode(buf.getvalue()).decode()


def test_noms_des_polices():
    assert studio.font_family("BebasNeue-Regular.ttf") == "Bebas Neue"
    assert studio.font_family("Anton-Regular.ttf") == "Anton"
    assert studio.font_family("PressStart2P-Regular.ttf") == "Press Start 2P"
    assert studio.font_family("UnifrakturMaguntia-Book.ttf") == "Unifraktur Maguntia"
    assert studio.font_family("Oswald[wght].ttf") == "Oswald"
    fams = {f["family"]: f for f in studio.fonts()}
    assert {"Anton", "Montserrat", "Bebas Neue", "Caveat", "Unifraktur Maguntia"} <= set(fams)
    assert fams["Anton"]["url"] == "/editeur/polices/Anton-Regular.ttf"


def test_polices_et_librairie_avec_leur_licence():
    """Chaque police ajoutée est livrée avec sa licence (OFL ou Apache), Fabric.js avec la sienne (MIT)."""
    fonts = ROOT / "fonts"
    for f in fonts.glob("*.ttf"):
        stem = f.stem.split("-")[0].split("[")[0]
        assert list(fonts.glob(f"*{stem}*.txt")), f"licence manquante pour {f.name}"
    lic = (ROOT / "editeur" / "fabric.LICENSE.txt").read_text(encoding="utf-8")
    assert "Permission is hereby granted" in lic                      # MIT : compatible avec FilCutPush Pro (pas de GPL)
    assert (ROOT / "editeur" / "fabric.min.js").stat().st_size > 100_000


def test_page_config_et_fichiers(client):
    assert "Studio" in client.get("/miniature/studio").text
    cfg = client.get("/api/miniature/studio/config").json()
    assert cfg["allowed"] is False and set(cfg["templates"]) == set(miniature.TEMPLATES)
    assert cfg["formats"]["16:9"][0] == [1280, 720] and [3840, 2160] in cfg["formats"]["16:9"]
    assert "4:5" in cfg["formats"] and cfg["templates"]["fait_divers"]["labels"]["label_b"] == "Nom du journal"
    for name in ("studio.js", "studio.css", "fabric.min.js"):
        assert client.get(f"/editeur/{name}").status_code == 200
    assert client.get("/editeur/polices/BebasNeue-Regular.ttf").status_code == 200


def test_image_preparee_avec_visages(client):
    src = paths.MEDIA_DIR / "photo.jpg"
    Image.new("RGB", (400, 300), (10, 120, 200)).save(src)
    r = client.post("/api/miniature/studio/image", json={"path": str(src)}).json()
    assert (r["width"], r["height"]) == (400, 300)
    assert r["faces"] == [[0.25, 0.1667, 0.2, 0.3333]]                 # en fractions de l'image
    assert client.get(r["url"]).status_code == 200                     # lisible par la page
    out = client.post("/api/miniature/studio/image", json={"path": str(ROOT / "app.py")})
    assert out.status_code == 403                                      # hors des dossiers de travail


def test_sticker_anime_qui_commence_vide(client):
    """La première image d'un autocollant animé est souvent transparente : on prend la plus remplie."""
    src = paths.MEDIA_DIR / "sticker.png"
    empty = Image.new("RGBA", (120, 60), (0, 0, 0, 0))
    full = Image.new("RGBA", (120, 60), (0, 0, 0, 0))
    full.paste((255, 0, 0, 255), (10, 10, 110, 50))
    empty.save(src, save_all=True, append_images=[full], duration=100, loop=0)       # APNG animé
    r = client.post("/api/miniature/studio/image", json={"path": str(src)}).json()
    with Image.open(Path(r["path"])) as im:
        assert im.convert("RGBA").getchannel("A").getextrema()[1] == 255


def test_fond_de_modele_sans_ses_textes(client):
    r = client.post("/api/miniature/studio/fond", json={"spec": {"modele": "choc", "titre": "IL A OSÉ"}, "textes": False})
    body = r.json()
    assert r.status_code == 200 and (body["width"], body["height"]) == (1280, 720)
    sans = Image.open(Path(body["path"])).convert("RGB")
    avec = client.post("/api/miniature/studio/fond", json={"spec": {"modele": "choc", "titre": "IL A OSÉ"}, "textes": True}).json()
    assert Image.open(Path(avec["path"])).convert("RGB").tobytes() != sans.tobytes()       # le titre n'y est pas


def test_export_refuse_sans_pro(client):
    r = client.post("/api/miniature/studio/exporter", json={"image": _data_url()})
    assert r.status_code == 403 and "FilCutPush Pro" in r.json()["detail"]
    r = client.post("/api/miniature/studio/detourer", json={"path": "x"})
    assert r.status_code == 403
    assert not list(paths.OUT_DIR.rglob("*.jpg"))


def test_export_avec_licence(client, monkeypatch):
    monkeypatch.setattr(licence, "allowed", lambda feature: True)
    r = client.post("/api/miniature/studio/exporter", json={"image": _data_url((1920, 1080)), "nom": "Ma vidéo / ../x"}).json()
    f = Path(r["path"])
    assert f.parent == paths.OUT_DIR / "miniatures" and f.suffix == ".jpg" and "Ma_vidéo_x" in f.name
    assert f.stat().st_size <= miniature.MAX_BYTES and Image.open(f).size == (1920, 1080)
    png = client.post("/api/miniature/studio/exporter", json={"image": _data_url(), "format": "png"}).json()
    assert png["name"].endswith(".png") and Image.open(png["path"]).format == "PNG"
    bad = client.post("/api/miniature/studio/exporter", json={"image": "data:text/html;base64,PGI+"})
    assert bad.status_code == 400
    big = client.post("/api/miniature/studio/exporter", json={"image": _data_url((4200, 100))})
    assert big.status_code == 400                                       # plus de 4096 px
    named = [client.post("/api/miniature/studio/exporter", json={"image": _data_url(), "nom": "Projet",
                                                                 "nom_fichier": "Ma miniature"}).json()["name"] for _ in range(2)]
    assert named == ["Ma miniature.jpg", "Ma miniature_1.jpg"]           # nom choisi à l'export, sans écraser


def test_projets_enregistrer_lister_ouvrir_supprimer(client):
    data = {"format": "16:9", "res": 1, "canvas": {"version": "6.9.1", "objects": [{"type": "Textbox", "text": "SALUT"}]}}
    r = client.post("/api/miniature/studio/projets", json={"nom": "Mon projet <script>", "studio": data,
                                                          "apercu": _data_url((360, 202), "JPEG")}).json()
    assert r["nom"] == "Mon projet script"
    liste = client.get("/api/miniature/studio/projets").json()
    assert [p["nom"] for p in liste] == ["Mon projet script"] and liste[0]["apercu"]
    p = client.get("/api/miniature/studio/projet", params={"nom": "Mon projet script"}).json()
    assert p["studio"] == data
    assert client.get("/api/miniature/studio/projet", params={"nom": "../../app"}).status_code == 404
    assert client.post("/api/miniature/studio/projets", json={"nom": "x", "studio": "pas un objet"}).status_code == 400
    assert client.delete("/api/miniature/studio/projet", params={"nom": "Mon projet script"}).status_code == 200
    assert client.get("/api/miniature/studio/projets").json() == []


def test_nom_sur():
    assert studio.safe_name("../../etc/passwd") == "etcpasswd"
    assert studio.safe_name("  Le   titre d'été  ") == "Le titre d'été"
    assert studio.safe_name("a" * 200) == "a" * 60
    with pytest.raises(HTTPException):
        studio._decode("pas une image")


def test_page_miniature_ouvre_le_studio():
    html = (ROOT / "editeur" / "miniature.html").read_text(encoding="utf-8")
    assert 'href="/miniature/studio"' in html and "msv-studio-modele" in html
    js = (ROOT / "editeur" / "studio.js").read_text(encoding="utf-8")
    assert "navigator.clipboard" not in js                              # copier / coller interne à la page
    assert "confirm(" not in js and "alert(" not in js                  # questions dans les fenêtres du studio
    html = (ROOT / "editeur" / "studio.html").read_text(encoding="utf-8")
    assert 'data-depart="importer"' in html and "/editeur/attente.js" in html


def test_ecran_d_attente_commun_a_toute_l_app(client):
    """Un seul écran d'attente (et une seule fenêtre de question) pour le studio, les miniatures, l'éditeur, la page
    Pro ; la même miniature animée remplace le logo de Gradio dans l'interface principale."""
    js = client.get("/editeur/attente.js")
    assert js.status_code == 200 and "M.attente" in js.text and "M.question" in js.text
    assert client.get("/editeur/attente.css").status_code == 200
    for page in ("studio.html", "miniature.html", "index.html"):
        html = (ROOT / "editeur" / page).read_text(encoding="utf-8")
        assert '<script src="/editeur/attente.js"></script>' in html, page
    for f in ("studio.js", "editeur.js", "miniature.html"):
        assert "confirm(" not in (ROOT / "editeur" / f).read_text(encoding="utf-8"), f
    from core import pro
    page = pro.page_html("fr")
    assert "/editeur/attente.js" in page and "MSV.question" in page and "confirm(" not in page
    assert 'svg[viewBox="-1200 -1200 3000 3000"]' in (ROOT / "app.py").read_text(encoding="utf-8")
    assert json.loads(json.dumps(studio.SYSTEM_FONTS))


def test_formes_de_texte_et_cadres_photo():
    """Studio : texte en arc, parabole, hyperbole, diagonale, vague ; cadres photo qui suivent le format."""
    js = (ROOT / "editeur" / "studio.js").read_text(encoding="utf-8")
    for forme in ("courbe", "parabole", "hyperbole", "diagonale", "vague"):
        assert f'["{forme}",' in js, forme
    assert '"warp", "cadre"' in js                                      # gardés dans les projets et le brouillon
    for grille in ("plein", "moities", "trois", "grande-2", "grille", "cote", "pip", "rond", "trio-rond"):
        assert f'id: "{grille}"' in js, grille
    assert "S.hideEmpty = true" in js                                   # cadres vides absents de l'export
    html = (ROOT / "editeur" / "studio.html").read_text(encoding="utf-8")
    assert 'data-onglet="cadres"' in html and 'id="formes-texte"' in html and 'data-depart="cadres"' in html


def test_formats_statut_whatsapp_instagram_x(client):
    """Destinations du studio : chaque format existe côté serveur, avec la résolution conseillée parmi les choix."""
    import re
    js = (ROOT / "editeur" / "studio.js").read_text(encoding="utf-8")
    dests = re.findall(r'\{ id: "([\w-]+)", app: "(\w+)",.*?fmt: "([\d:]+)", taille: \[(\d+), (\d+)\]', js)
    assert {d[0] for d in dests} >= {"youtube", "shorts", "wa-statut", "ig-carre", "ig-portrait", "ig-34", "ig-story", "tiktok",
                                     "x-post", "x-carre", "x-banniere"}
    formats = client.get("/api/miniature/studio/config").json()["formats"]
    line = js.split("const BASE = ", 1)[1].split("\n", 1)[0]
    base = {k: (int(w), int(h)) for k, w, h in re.findall(r'"([\d:]+)": \[(\d+), (\d+)\]', line)}
    assert set(base) == set(formats)
    for ident, _app, fmt, w, h in dests:
        assert [int(w), int(h)] in formats[fmt], ident
        bw, bh = base[fmt]
        assert abs(int(w) / int(h) - bw / bh) < 0.01, ident               # même proportion que la toile
    for fmt, sizes in formats.items():
        assert all(abs(sw / sh - base[fmt][0] / base[fmt][1]) < 0.01 for sw, sh in sizes), fmt


# --------------------------------------------------------------------------- langue des éditeurs
def test_traductions_des_editeurs_completes():
    """Chaque texte affiché par les éditeurs (HTML, JavaScript, messages du serveur, modèles) a sa traduction en
    anglais, italien et espagnol ; les morceaux variables {} sont gardés."""
    sys.path.insert(0, str(ROOT / "tests"))
    import textes_editeurs

    from core import i18n_editeurs
    from core.i18n_editeurs_textes import PAREILS, TEXTES
    manquants = i18n_editeurs.missing(textes_editeurs.candidates())
    assert not manquants, f"{len(manquants)} texte(s) sans traduction (python tests/textes_editeurs.py) : {manquants[:15]}"
    cles = [row[0] for row in TEXTES]
    assert len(cles) == len(set(cles)), "texte français en double dans TEXTES"
    assert not set(cles) & PAREILS
    for row in TEXTES:
        assert len(row) == 4 and all(row), row
        for tr in row[1:]:
            assert i18n_editeurs.placeholders_ok(row[0], tr), row
    assert i18n_editeurs.table("en")["Cadres"] == "Frames" and i18n_editeurs.table("fr") == {}


def test_releve_des_textes():
    """Le relevé lit les chaînes JavaScript (gabarits compris) sans prendre le code pour du texte."""
    sys.path.insert(0, str(ROOT / "tests"))
    import textes_editeurs as te
    src = 'const a = "Bonjour le monde"; const re = /a"b/g; msg(`Import de ${n} images…`); x = \'ok\';'
    assert te.js_strings(src) == ["Bonjour le monde", "Import de {} images…", "ok"]
    assert te.is_ui("Bonjour le monde") and not te.is_ui("cadre-vide") and not te.is_ui("font:400 22px Anton")


def test_pages_des_editeurs_dans_la_langue_choisie():
    from core import i18n_editeurs
    app = FastAPI()
    app.add_middleware(i18n_editeurs.LangueCookie)
    app.include_router(editor.router())
    app.include_router(miniature.router())
    app.include_router(studio.router())
    app.include_router(i18n_editeurs.router())
    c = TestClient(app, base_url="http://127.0.0.1:7860")
    r = c.get("/miniature/studio", headers={"Accept-Language": "fr-FR"})
    assert '<html lang="fr">' in r.text and 'window.MSV_LANGUE = {"lang": "fr"' in r.text
    assert '<html lang="en">' in c.get("/miniature", headers={"Accept-Language": "en-US,en;q=0.9"}).text
    assert '<html lang="fr">' in c.get("/miniature").text               # ni cookie ni navigateur : français
    r = c.post("/api/langue", json={"lang": "it"})                      # le menu des éditeurs
    assert r.status_code == 200 and "langue=it" in r.headers["set-cookie"]
    assert c.get("/api/langue").json()["lang"] == "it"
    for page in ("/miniature/studio", "/miniature", "/editeur"):
        assert '<html lang="it">' in c.get(page).text, page
    page = c.get("/miniature/studio").text
    assert '"Cadres": "Cornici"' in page and page.index("MSV_LANGUE") < page.index("/editeur/langue.js")
    assert '<html lang="es">' in c.get("/miniature?lang=es").text       # ?lang= l'emporte
    assert c.get("/api/miniature/studio/config").json()["pro_page"] == "/pro?lang=it"
    assert c.get("/api/langue/textes?lang=en").json()["textes"]["Calques"] == "Layers"
    assert c.post("/api/langue", json={"lang": "de"}).status_code == 400
    for f in ("studio.html", "miniature.html", "index.html"):
        html = (ROOT / "editeur" / f).read_text(encoding="utf-8")
        assert '<script src="/editeur/langue.js"></script>' in html and "data-msv-langue" in html, f
        assert "<option>${" not in html, f                              # valeur des choix gardée en traduisant
    js = c.get("/editeur/langue.js")
    assert js.status_code == 200 and "M.setLangue" in js.text and "MutationObserver" in js.text


def test_messages_des_api_dans_la_langue_choisie():
    """Les adresses /api/ répondent dans la langue du cookie (textes passés par _() de core/i18n.py)."""
    from core import i18n_editeurs
    from core.i18n import LANG, _
    app = FastAPI()
    app.add_middleware(i18n_editeurs.LangueCookie)

    @app.get("/api/essai")
    def essai():
        return {"lang": LANG.get(), "texte": _("Langue de l'interface")}

    c = TestClient(app, base_url="http://127.0.0.1:7860")
    assert c.get("/api/essai").json()["lang"] == "fr"
    c.cookies.set("langue", "es")
    assert c.get("/api/essai").json() == {"lang": "es", "texte": "Idioma de la interfaz"}


def test_projet_enregistre_avec_sa_carte_en_pleine_taille(client, monkeypatch):
    """💾 Enregistrer garde aussi la carte en pleine taille (pour Créer → Bande défilante), seulement là où l'export
    est permis ; ?projet=NOM ouvre directement le projet (lien ✏️ Modifier de la Bande défilante)."""
    data = {"format": "9:16", "res": 0, "canvas": {"version": "6.9.1", "objects": []}}
    body = {"nom": "Real1956 Shorts", "studio": data, "apercu": _data_url((202, 360), "JPEG"),
            "rendu": _data_url((1080, 1920))}
    r = client.post("/api/miniature/studio/projets", json=body).json()
    assert r == {"nom": "Real1956 Shorts", "carte": False}                    # édition libre : pas de carte
    assert not studio.card_path("Real1956 Shorts").exists()
    monkeypatch.setattr(licence, "allowed", lambda feature: True)
    assert client.post("/api/miniature/studio/projets", json=body).json()["carte"] is True
    carte = studio.card_path("Real1956 Shorts")
    assert carte.parent == studio.WORK_DIR and Image.open(carte).size == (1080, 1920)
    assert client.get("/api/miniature/studio/projets").json()[0]["carte"] is True
    trop = dict(body, nom="x", rendu=_data_url((4200, 100)))
    assert client.post("/api/miniature/studio/projets", json=trop).json()["carte"] is False
    client.delete("/api/miniature/studio/projet", params={"nom": "Real1956 Shorts"})
    assert not carte.exists()                                                  # supprimée avec le projet
    js = (ROOT / "editeur" / "studio.js").read_text(encoding="utf-8")
    assert 'q.get("projet")' in js and "openProject(projParam)" in js
    assert "rendu = canvas.toDataURL" in js and "if (S.cfg.allowed)" in js


def _carte(nom: str, texte_couleur, fond=(20, 30, 90)) -> str:
    """Image d'une carte 9:16 : un fond et un grand bandeau (une carte d'une série ne change que le bandeau)."""
    im = Image.new("RGB", (1080, 1920), fond)
    im.paste(Image.new("RGB", (1080, 500), texte_couleur), (0, 700))
    buf = io.BytesIO()
    im.save(buf, "PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def test_carte_exportee_garde_son_projet_et_se_rouvre_avec_ses_calques(client, monkeypatch):
    """L'image exportée (JPG ou PNG) garde le projet : réimportée, elle redevient modifiable, même si le projet a été
    supprimé ; un projet du même nom réutilisé depuis n'est pas écrasé ; les adresses extérieures sont retirées."""
    monkeypatch.setattr(licence, "allowed", lambda feature: True)
    data = {"format": "9:16", "res": 0, "canvas": {"version": "6.9.1", "objects": [
        {"type": "Textbox", "text": "Real Madrid 1957"},
        {"type": "Image", "src": "/api/editeur/fichier?path=x.png"},
        {"type": "Image", "src": "https://exemple.invalid/espion.png"},
        {"type": "Group", "objects": [{"type": "Image", "src": "javascript:alert(1)"}, {"type": "Rect"}]}]}}
    for fmt in ("jpg", "png"):
        r = client.post("/api/miniature/studio/exporter", json={"image": _data_url((1080, 1920)), "format": fmt,
                                                                "nom": "Real1957 Shorts", "studio": data}).json()
        f = Path(r["path"])
        assert Image.open(f).size == (1080, 1920)                                # image normale pour tout le monde
        if fmt == "jpg":
            assert f.stat().st_size <= miniature.MAX_BYTES
        c = client.post("/api/miniature/studio/carte", json={"path": r["path"]}).json()
        assert c["source"] == "image" and c["nom"] == c["nom_origine"] == "Real1957 Shorts"
        objs = c["studio"]["canvas"]["objects"]
        assert [o["type"] for o in objs] == ["Textbox", "Image", "Group"]           # image extérieure retirée
        assert objs[0]["text"] == "Real Madrid 1957" and objs[2]["objects"] == [{"type": "Rect"}]
    # projet du même nom réutilisé pour une autre carte : la carte se rouvre sous un autre nom
    studio.save_project("Real1957 Shorts", {"format": "9:16", "canvas": {"objects": [{"type": "Textbox", "text": "1959"}]}})
    c = client.post("/api/miniature/studio/carte", json={"path": r["path"]}).json()
    assert c["nom_origine"] == "Real1957 Shorts" and c["nom"] != "Real1957 Shorts"
    # sans projet rangé dedans : image ordinaire
    plain = paths.MEDIA_DIR / "photo.jpg"
    Image.new("RGB", (640, 360), (9, 9, 9)).save(plain)
    assert client.post("/api/miniature/studio/carte", json={"path": str(plain)}).json()["source"] == "aucun"
    js = (ROOT / "editeur" / "studio.js").read_text(encoding="utf-8")
    assert "studio: JSON.parse(snapshot())" in js and "importCard(m.path)" in js


def test_ancienne_carte_retrouve_son_projet_par_ressemblance(client, monkeypatch):
    """Cartes exportées avant (sans projet dedans) : le projet le plus ressemblant est proposé ; « la même carte »
    seulement s'il se détache des autres cartes de la série ; le nom conseillé vient du nom du fichier."""
    monkeypatch.setattr(licence, "allowed", lambda feature: True)
    vide = {"format": "9:16", "canvas": {"objects": []}}
    for nom, couleur in (("s1961 Shorts", (230, 200, 40)), ("s1962 Shorts", (40, 200, 230))):
        studio.save_project(nom, vide, _data_url((202, 360), "JPEG"), _carte(nom, couleur))
    old = paths.OUT_DIR / "miniature_s1961_Shorts_shorts_20261204_210626.jpg"
    with Image.open(io.BytesIO(studio._decode(_carte("x", (230, 200, 40))))) as im:
        im.save(old, "JPEG", quality=85)
    c = client.post("/api/miniature/studio/carte", json={"path": str(old)}).json()
    assert c["source"] == "ressemble" and c["nom"] == "s1961 Shorts"
    assert [p["nom"] for p in c["proches"]] == ["s1961 Shorts", "s1962 Shorts"]
    assert c["proches"][0]["identique"] and not c["proches"][1]["identique"]
    autre = paths.OUT_DIR / "miniature_s1964_Shorts_20261204_222128.jpg"
    with Image.open(io.BytesIO(studio._decode(_carte("x", (120, 120, 120))))) as im:
        im.save(autre, "JPEG", quality=85)
    c = client.post("/api/miniature/studio/carte", json={"path": str(autre)}).json()
    assert c["nom"] == "s1964 Shorts" and not any(p["identique"] for p in c["proches"])
    assert studio.name_from_file("miniature_Real1957_Shorts_shorts_20261202_182600.jpg") == "Real1957 Shorts"


def test_cadre_photo_bords_coupes_taille_et_proportions():
    """Cadre rempli : poignée du milieu d'un côté = couper ce bord sans bouger la photo (côté opposé fixe, échelle
    gardée), curseurs « Couper les bords », taille du cadre et proportions (dont « photo entière »)."""
    js = (ROOT / "editeur" / "studio.js").read_text(encoding="utf-8")
    for needle in ('canvas.on("before:transform"', "function edgeDrag(", "o.setPositionByOrigin(st.anchor, st.ox, st.oy)",
                   "function syncFrame(", "function frameCut(", "function frameResize(", "function frameRatio(",
                   'case "cadreCutL"', 'case "cadreW"', "cadreRatio: (o, v) => frameRatio(o, v)",
                   "S.pan || (S.edge && S.edge.live ? S.edge.o : null)"):
        assert needle in js, needle
    assert "clamp(c.z || 1, 1, 60)" in js                       # bords très coupés : zoom au-delà de ×8 gardé


def test_score_garde_les_noms_des_equipes_dans_le_fond(monkeypatch):
    """Modèle « Score » posé avec ses textes en calques : les noms des équipes restent dans le fond (logos)."""
    vus = []
    monkeypatch.setattr(miniature, "render", lambda s, **k: (vus.append(dict(s)), miniature.Image.new("RGB", (8, 8)))[1])
    assert studio.config()["templates"]["score"]["garder"] == ["label_a", "label_b"]
    studio.background({"modele": "score", "label_a": "Liverpool", "label_b": "Como", "titre": "3 - 0",
                       "badge": "Salah 12'"}, with_text=False)
    assert vus[-1]["label_a"] == "Liverpool" and vus[-1]["label_b"] == "Como"
    assert vus[-1]["titre"] == "" and vus[-1]["badge"] == ""                    # ceux-là deviennent des calques
    js = (ROOT / "editeur" / "studio.js").read_text(encoding="utf-8")
    assert ".garder || []" in js


# --------------------------------------------------------------------------- objets d'un modèle en calques

def _recompose(fond: Image.Image, objets: list[dict]) -> Image.Image:
    out = fond.convert("RGBA")
    for o in objets:
        im = o["im"] if "im" in o else Image.open(Path(o["path"])).convert("RGBA")
        miniature._alpha_at(out, im, o["x"], o["y"])
    return out.convert("RGB")


def _ecart(a: Image.Image, b: Image.Image) -> float:
    import numpy as np
    return float(np.abs(np.asarray(a, np.int16) - np.asarray(b, np.int16)).mean())


def _modele_essai(monkeypatch, dessin):
    """Modèle de test « _essai » dessiné par `dessin(canvas, W, H, u)`."""
    def rendu(s, W, H, u, srcs):
        c = Image.new("RGBA", (W, H), (30, 60, 120, 255))
        dessin(c, W, H, u)
        return c
    monkeypatch.setitem(miniature.TEMPLATES, "_essai", {"name": "Essai", "ico": "?", "images": 0})
    monkeypatch.setitem(miniature.RENDERERS, "_essai", rendu)
    return {"modele": "_essai", "format": "16:9"}


def test_objets_du_modele_en_calques_separes(client, monkeypatch):
    """« Poser le modèle (textes modifiables) » : flèches, étiquettes, emojis, photos encadrées… deviennent des calques
    (déplacer, rogner, retourner) ; posés sur le fond à leur place, ils redonnent la miniature d'origine."""
    monkeypatch.setattr(licence, "allowed", lambda feature: True)         # sans filigrane : comparaison exacte
    for modele in ("probleme_solution", "cercle_rouge"):
        spec = {"modele": modele}
        a_plat = client.post("/api/miniature/studio/fond", json={"spec": spec, "textes": False}).json()
        assert a_plat["objets"] == []                                     # sans « objets » : un seul dessin
        r = client.post("/api/miniature/studio/fond", json={"spec": spec, "textes": False, "objets": True}).json()
        assert r["objets"] and any(o["name"] == "Flèche" for o in r["objets"]), modele
        for o in r["objets"]:
            assert {"url", "path", "width", "height", "x", "y", "name"} <= set(o)
            assert client.get(o["url"]).status_code == 200
            with Image.open(Path(o["path"])) as im:
                assert (im.width, im.height) == (o["width"], o["height"])
        fond = Image.open(Path(r["path"])).convert("RGB")
        ref = Image.open(Path(a_plat["path"])).convert("RGB")
        assert _ecart(fond, ref) > 0.5                                    # les objets ne sont plus dans le fond
        assert _ecart(_recompose(fond, r["objets"]), ref) < 0.6           # … et reviennent à l'identique


def test_dessin_par_dessus_un_objet_repris_dans_son_calque(monkeypatch):
    """Ce que le modèle dessine sur un objet après l'avoir collé (trait, dégradé) suit l'objet ; le nom vient de
    l'élément (flèche, étiquette) ; deux objets de même nom sont numérotés."""
    from PIL import ImageDraw

    def dessin(c, W, H, u):
        carre = Image.new("RGBA", (int(W * 0.3), int(H * 0.4)), (220, 40, 40, 255))
        miniature._paste(c, carre, W * 0.1, H * 0.2, shadow=u * 6)
        ImageDraw.Draw(c).line((0, H * 0.35, W, H * 0.35), fill=(255, 255, 255), width=int(u * 6))   # fil
        miniature._paste(c, miniature._pill("UN", u * 50, "#FFD60A"), W * 0.6, H * 0.1, shadow=u * 4)
        miniature._paste(c, miniature._pill("DEUX", u * 50, "#FFD60A"), W * 0.6, H * 0.3)
        miniature._arrow_to(c, u, "#FF0000", (W * 0.7, H * 0.8), 20)
        miniature._shade(c, miniature._ramp(W, H, [(0, 0), (1, 0.5)], "x"))                         # dégradé
    spec = _modele_essai(monkeypatch, dessin)
    ref = miniature.render(spec)
    fond, objets = miniature.render_layers(spec)
    assert [o["name"] for o in objets] == ["Image", "Étiquette 1", "Étiquette 2", "Flèche"]
    assert _ecart(_recompose(fond, objets), ref) < 0.3
    carre = objets[0]
    px = carre["im"].getpixel((carre["im"].width // 2, round(ref.height * 0.35) - carre["y"]))
    assert min(px[:3]) > 150 and px[3] == 255                              # le fil est sur la photo déplaçable
    assert carre["im"].getpixel((5, 5))[3] < 255                           # ombre douce : bords transparents


def test_objet_transforme_ensuite_reste_dans_le_fond(monkeypatch):
    """Un modèle qui floute ou déforme le dessin après avoir collé un objet : impossible à séparer sans changer
    l'image, le modèle est posé d'un seul bloc comme avant."""
    from PIL import ImageFilter

    def dessin(c, W, H, u):
        miniature._paste(c, miniature._pill("FLOU", u * 60, "#FF0000"), W * 0.3, H * 0.4)
        c.paste(c.filter(ImageFilter.GaussianBlur(u * 8)))
    spec = _modele_essai(monkeypatch, dessin)
    fond, objets = miniature.render_layers(spec)
    assert objets == [] and fond.tobytes() == miniature.render(spec).tobytes()


def test_studio_pose_les_objets_du_modele():
    js = (ROOT / "editeur" / "studio.js").read_text(encoding="utf-8")
    for needle in ("objets: !withText", "templateObjects(img, res.objets", 'role: "modele-objet"',
                   'x.role === "modele-objet"'):
        assert needle in js, needle


def test_objets_avec_filigrane_sans_pro(client, monkeypatch):
    """Aperçu sans licence : les objets posés au-dessus du fond portent eux aussi le filigrane."""
    spec = {"spec": {"modele": "cercle_rouge"}, "textes": False, "objets": True}
    sans = client.post("/api/miniature/studio/fond", json=spec).json()["objets"]
    monkeypatch.setattr(licence, "allowed", lambda feature: True)
    avec = client.post("/api/miniature/studio/fond", json=spec).json()["objets"]
    assert len(sans) == len(avec) == 1 and sans[0]["path"] != avec[0]["path"]
    a, b = (Image.open(Path(o["path"])).convert("RGBA") for o in (sans[0], avec[0]))
    assert a.getchannel("A").tobytes() == b.getchannel("A").tobytes()          # même forme…
    assert _ecart(a.convert("RGB"), b.convert("RGB")) > 1                       # … marquée « APERÇU »
