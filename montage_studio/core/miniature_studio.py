"""Studio miniature (page /miniature/studio) : éditeur libre de miniatures, façon Canva.

La page (editeur/studio.html, editeur/studio.js) dessine tout dans le navigateur avec Fabric.js (licence MIT,
editeur/fabric.min.js) : calques d'images, de textes et de formes que l'on déplace, tourne et redimensionne à la
souris ; cadrage, réglages de couleur, ombres, lueurs, dégradés, bandeaux, styles, format et résolution.
Ce module ne fait que ce que le navigateur ne sait pas faire :
  * image d'un média (photo, ou image d'une vidéo à un moment donné), réduite et avec les visages trouvés ;
  * détourage de la personne (MODNet, core/modnet.py) en PNG transparent, pour la profondeur (sujet devant le texte) ;
  * fond d'un modèle de la page /miniature, avec ou sans ses textes et ses objets (qui deviennent des calques) ;
  * export : l'image dessinée par la page est enregistrée dans les sorties (JPG de 2 Mo au plus, ou PNG) ;
  * projets : le contenu du studio enregistré pour être repris plus tard.

Extra de FilCutPush Pro (licence « miniature »), comme la page /miniature : sans lui, l'aperçu porte un filigrane, le
détourage et l'export sont refusés.
"""
from __future__ import annotations

import base64
import binascii
import hashlib
import io
import json
import re
import struct
import time
import zlib
from pathlib import Path

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import HTMLResponse
from PIL import Image, ImageChops, ImageStat
from PIL.PngImagePlugin import PngInfo

from . import edition, i18n_editeurs, licence, miniature, paths
from .i18n import LANG

WEB_FILE = paths.APP_DIR / "editeur" / "studio.html"
WORK_DIR = paths.PROJ_DIR / "studio_miniatures"          # projets (.json + vignette .jpg)
IMG_DIR = WORK_DIR / "images"                           # images préparées pour la page (dans un dossier de travail)
FONTS_DIR = paths.APP_DIR / "fonts"
MAX_SIDE = 3840                                         # plus grand côté d'une image envoyée à la page
MAX_EXPORT = 4096                                       # plus grand côté accepté à l'export
MAX_UPLOAD = 60 * 1024 * 1024                           # image exportée (base64 décodé) ou projet
FORMATS = {"16:9": [(1280, 720), (1920, 1080), (2560, 1440), (3840, 2160)],
           "9:16": [(1080, 1920), (1440, 2560), (2160, 3840)],
           "1:1": [(1080, 1080), (2048, 2048)],
           "4:5": [(1080, 1350), (2160, 2700)],
           "3:4": [(1080, 1440), (2160, 2880)],                 # publication Instagram (format de la grille du profil)
           "3:1": [(1500, 500), (3000, 1000)]}                  # bannière de profil X
# polices installées sur la plupart des ordinateurs : la page garde celles qu'elle trouve
SYSTEM_FONTS = ["Impact", "Arial Black", "Arial", "Georgia", "Times New Roman", "Verdana", "Trebuchet MS",
                "Comic Sans MS", "Courier New", "Segoe UI", "Old English Text MT", "Helvetica Neue"]


# --------------------------------------------------------------------------- polices

def font_family(name: str) -> str:
    """Nom de famille affiché pour un fichier de police : « BebasNeue-Regular.ttf » -> « Bebas Neue »."""
    stem = re.sub(r"\[.*?\]", "", Path(name).stem)
    stem = re.sub(r"-(Regular|Book|Variable)$", "", stem, flags=re.IGNORECASE).replace("-", " ").replace("_", " ")
    stem = re.sub(r"(?<=[a-z])(?=[A-Z])|(?<=[A-Za-z])(?=\d)", " ", stem)
    return re.sub(r"\s+", " ", stem).strip() or "Police"


def fonts() -> list[dict]:
    """Polices du dossier fonts/ (servies par /editeur/polices/…), pour les @font-face de la page."""
    out = []
    for f in sorted(FONTS_DIR.glob("*")):
        if f.suffix.lower() in (".ttf", ".otf"):
            out.append({"file": f.name, "family": font_family(f.name), "url": f"/editeur/polices/{f.name}"})
    return out


# --------------------------------------------------------------------------- images

def _url(p: Path) -> str:
    from .editor import _q
    return f"/api/editeur/fichier?path={_q(p)}"


def _store(im: Image.Image, key: str) -> dict:
    """Enregistre l'image préparée (PNG si transparente, sinon JPG) ; renvoie son adresse et sa taille."""
    alpha = im.mode == "RGBA" and im.getchannel("A").getextrema()[0] < 255
    if max(im.size) > MAX_SIDE:
        im = im.copy()
        im.thumbnail((MAX_SIDE, MAX_SIDE), Image.LANCZOS)
    out = IMG_DIR / f"{key}.{'png' if alpha else 'jpg'}"
    if not out.is_file():
        IMG_DIR.mkdir(parents=True, exist_ok=True)
        tmp = out.with_name(out.stem + ".part" + out.suffix)
        if alpha:
            im.save(tmp, "PNG", optimize=False)
        else:
            im.convert("RGB").save(tmp, "JPEG", quality=94, subsampling=0)
        tmp.replace(out)
    with Image.open(out) as done:
        w, h = done.size
    return {"url": _url(out), "path": str(out), "width": w, "height": h}


def _key(path: Path, t: float, tag: str) -> str:
    st = path.stat()
    return hashlib.sha1(f"{path}|{st.st_mtime_ns}|{st.st_size}|{t:.2f}|{tag}".encode()).hexdigest()[:20]


def image(path: str, t: float = 0.0) -> dict:
    """Image d'un média (ou d'une vidéo au temps t) prête pour la page, avec les visages (x, y, l, h en 0..1)."""
    from .editor import allowed
    p = allowed(path)
    im, found = miniature._source(str(p), max(0.0, float(t)))
    if im.mode == "RGBA" and im.getchannel("A").getextrema()[1] == 0:
        im = _fullest_frame(p) or im                     # sticker animé qui commence vide
    res = _store(im, _key(p, t, "img2"))
    W, H = im.size
    res["faces"] = [[round(x / W, 4), round(y / H, 4), round(w / W, 4), round(h / H, 4)] for x, y, w, h in found]
    return res


def _fullest_frame(p: Path) -> Image.Image | None:
    """Image la plus remplie d'un GIF / WebP animé (la première est souvent vide : l'animation part de rien)."""
    try:
        with Image.open(p) as im:
            n = getattr(im, "n_frames", 1)
            best, score = None, 0
            for i in range(0, n, max(1, n // 16)):
                im.seek(i)
                fr = im.convert("RGBA")
                s = fr.getchannel("A").point(lambda a: 255 if a > 8 else 0).histogram()[255]
                if s > score:
                    best, score = fr, s
            return best
    except (OSError, ValueError, EOFError):
        return None


def cutout(path: str, t: float = 0.0) -> dict:
    """La personne détourée (PNG transparent), à poser devant le texte pour donner de la profondeur."""
    from .editor import allowed
    p = allowed(path)
    cut, _faces, _orig = miniature._cut_source(str(p), max(0.0, float(t)))
    return _store(cut, _key(p, t, "detoure"))


def background(spec: dict, with_text: bool, objects: bool = False) -> dict:
    """Le modèle de la page /miniature en grand, sans ses textes (with_text=False) : la page les pose en calques.
    objects : les éléments du modèle (flèches, étiquettes, emojis, personnes détourées, photos encadrées…) sont
    rendus à part (« objets » : image, place x, y en pixels du fond, nom) pour être déplacés, rognés ou retournés."""
    s = miniature._check_images(spec)
    if not s["images"]:                                 # sans image choisie : les illustrations de FilCutPush
        from . import miniature_samples
        s["images"] = miniature_samples.images_for(s["modele"])
    if not with_text:
        keep = set(miniature.TEMPLATES[s["modele"]].get("garder", []))   # champs qui font partie du dessin
        for f in miniature.FIELDS:
            if f not in keep:
                s[f] = ""
        s["calques"] = []
    img, layers = miniature.render_layers(s) if objects else (miniature.render(s), [])
    if not licence.allowed("miniature"):
        wm = miniature.watermark_layer(*img.size)
        img = miniature._watermark(img)
        for lay in layers:                                 # les objets posés sur le fond portent aussi le filigrane
            im = lay["im"].convert("RGBA")
            alpha = im.getchannel("A")
            miniature._alpha_at(im, wm, -lay["x"], -lay["y"])
            im.putalpha(alpha)
            lay["im"] = im
    key = hashlib.sha1(json.dumps(s, sort_keys=True, default=str).encode() + str(bool(objects)).encode()
                       + str(licence.allowed("miniature")).encode()).hexdigest()[:20]
    res = _store(img, "modele_" + key)
    res["objets"] = []
    for i, lay in enumerate(layers):
        o = _store(lay["im"], f"modele_{key}_objet{i}")
        o.update({"x": lay["x"], "y": lay["y"], "name": lay["name"]})
        res["objets"].append(o)
    return res


# --------------------------------------------------------------------------- export et projets

def _decode(data_url: str) -> bytes:
    m = re.match(r"^data:image/(png|jpeg|webp);base64,(.+)$", data_url or "", re.DOTALL)
    if not m:
        raise HTTPException(400, "image attendue (data:image/png;base64,…)")
    if len(m.group(2)) > MAX_UPLOAD * 4 // 3 + 4:
        raise HTTPException(413, "image trop grande")
    try:
        return base64.b64decode(m.group(2), validate=True)
    except (binascii.Error, ValueError):
        raise HTTPException(400, "image illisible")


# --------------------------------------------------------------------------- projet rangé dans l'image exportée
# Une image exportée garde son projet (calques, textes, réglages) : réimportée dans le studio, elle redevient
# modifiable, même si le projet a été supprimé ou réutilisé pour une autre carte. PNG : bloc de texte compressé ;
# JPG : segments de commentaire (COM, 64 Ko au plus chacun), ignorés par les visionneuses et par YouTube.
CARD_KEY = "FilCutPush-studio"
_COM_TAG = b"FCPSTUDIO1 "
_COM_MAX = 65000


def _project_blob(name: str, data: dict) -> bytes:
    raw = json.dumps({"nom": safe_name(name) or "Sans titre", "version": 1, "studio": data}, ensure_ascii=False)
    return base64.b64encode(zlib.compress(raw.encode("utf-8"), 9))


def _com_segments(blob: bytes) -> bytes:
    parts = [blob[i:i + _COM_MAX] for i in range(0, len(blob), _COM_MAX)] or [b""]
    out = b""
    for i, part in enumerate(parts):
        payload = _COM_TAG + f"{i + 1}/{len(parts)} ".encode() + part
        out += b"\xff\xfe" + struct.pack(">H", len(payload) + 2) + payload
    return out


def _jpeg_insert(path: Path, segments: bytes) -> None:
    """Ajoute les segments après les en-têtes APPn du JPG (JFIF, Exif), avant l'image : fichier remplacé d'un coup."""
    data = path.read_bytes()
    if data[:2] != b"\xff\xd8":
        return
    pos = 2
    while pos + 4 <= len(data) and data[pos] == 0xFF and 0xE0 <= data[pos + 1] <= 0xEF:
        pos += 2 + struct.unpack(">H", data[pos + 2:pos + 4])[0]
    tmp = path.with_name(path.stem + ".part" + path.suffix)
    tmp.write_bytes(data[:pos] + segments + data[pos:])
    tmp.replace(path)


def _jpeg_blob(data: bytes) -> bytes:
    """Projet rangé dans les segments COM d'un JPG (lus jusqu'au début de l'image)."""
    parts: dict[int, bytes] = {}
    pos = 2
    while pos + 4 <= len(data) and data[pos] == 0xFF:
        marker = data[pos + 1]
        if marker == 0xDA or marker == 0xD9:                # début de l'image : plus d'en-tête après
            break
        if marker == 0x01 or 0xD0 <= marker <= 0xD7:
            pos += 2
            continue
        size = struct.unpack(">H", data[pos + 2:pos + 4])[0]
        body = data[pos + 4:pos + 2 + size]
        if marker == 0xFE and body.startswith(_COM_TAG):
            head, _, part = body[len(_COM_TAG):].partition(b" ")
            try:
                i, _n = (int(x) for x in head.split(b"/"))
                parts[i] = part
            except ValueError:
                pass
        pos += 2 + size
    return b"".join(parts[k] for k in sorted(parts))


def _clean_studio(d: object) -> dict:
    """Le projet lu dans une image venue d'ailleurs : seules les images de FilCutPush (adresse locale) ou intégrées
    (data:image) sont gardées, pour que la page ne charge rien d'extérieur."""
    if not isinstance(d, dict) or not isinstance(d.get("canvas"), dict):
        raise ValueError("projet illisible")

    def ok(o: object) -> bool:
        if not isinstance(o, dict):
            return False
        src = o.get("src")
        if src is not None and not (isinstance(src, str) and (src.startswith("/api/") or src.startswith("data:image/"))):
            return False
        if isinstance(o.get("objects"), list):
            o["objects"] = [x for x in o["objects"] if ok(x)]
        return True

    objs = d["canvas"].get("objects")
    d["canvas"]["objects"] = [o for o in objs if ok(o)] if isinstance(objs, list) else []
    return d


def read_card(path: Path) -> dict | None:
    """Projet du studio rangé dans une image exportée par FilCutPush ; None si l'image n'en contient pas."""
    blob = b""
    try:
        if path.stat().st_size > MAX_UPLOAD:
            return None
        data = path.read_bytes()
        if data[:2] == b"\xff\xd8":
            blob = _jpeg_blob(data)
        else:
            with Image.open(io.BytesIO(data)) as im:
                blob = str(getattr(im, "text", {}).get(CARD_KEY, "") or im.info.get(CARD_KEY, "")).encode("ascii")
        if not blob:
            return None
        raw = zlib.decompressobj().decompress(base64.b64decode(blob, validate=True), MAX_UPLOAD)
        p = json.loads(raw.decode("utf-8"))
        return {"nom": safe_name(p.get("nom")) or "Sans titre", "studio": _clean_studio(p.get("studio"))}
    except (OSError, ValueError, UnicodeError, binascii.Error, zlib.error, AttributeError):
        return None


def _signature(im: Image.Image, size: tuple[int, int] | None = None) -> Image.Image:
    """Image réduite en gris (96 px de grand côté) pour comparer deux cartes."""
    g = im.convert("L")
    if size is None:
        k = 96 / max(g.size)
        size = (max(1, round(g.width * k)), max(1, round(g.height * k)))
    return g.resize(size, Image.BOX)


def similar_projects(path: Path, limit: int = 4) -> list[dict]:
    """Projets dont l'image ressemble à celle-ci (même format, même mise en page), du plus proche au plus éloigné.
    Pour les cartes exportées avant que l'image garde son projet. ecart : différence moyenne (0 = identique) ;
    identique : la plus proche, nettement devant les autres (deux cartes d'une série ne diffèrent que d'un texte)."""
    with Image.open(path) as im:
        ratio, sig = im.width / im.height, _signature(im)
    found = []
    for f in WORK_DIR.glob("*.json"):
        ref = card_path(f.stem) if card_path(f.stem).is_file() else f.with_suffix(".jpg")
        if not ref.is_file():
            continue
        try:
            with Image.open(ref) as r:
                if abs(r.width / r.height - ratio) > 0.03 * ratio:
                    continue
                other = _signature(r, sig.size)
        except OSError:
            continue
        ecart = ImageStat.Stat(ImageChops.difference(sig, other)).mean[0]
        if ecart <= 40:
            thumb = f.with_suffix(".jpg")
            found.append({"nom": f.stem, "ecart": round(ecart, 1), "identique": False,
                          "apercu": _url(thumb) if thumb.is_file() else ""})
    found.sort(key=lambda p: p["ecart"])
    if found and found[0]["ecart"] <= 8 and (len(found) == 1 or found[1]["ecart"] >= found[0]["ecart"] * 1.5):
        found[0]["identique"] = True
    return found[:limit]


def name_from_file(file_name: str) -> str:
    """Nom de projet tiré du nom d'une image exportée : « miniature_Real1957_Shorts_shorts_20261202_182600.jpg »
    -> « Real1957 Shorts »."""
    stem = re.sub(r"^miniature_", "", Path(file_name).stem)
    stem = re.sub(r"_\d{8}_\d{6}(_\d+)?$", "", stem).replace("_", " ")
    words: list[str] = []
    for w in stem.split():
        if not words or w.lower() != words[-1].lower():
            words.append(w)
    return safe_name(" ".join(words))


def open_card(path: str) -> dict:
    """Ce que le studio peut faire d'une image importée : la rouvrir avec ses calques (projet rangé dedans), proposer
    les projets qui lui ressemblent, ou rien (l'image reste une photo). nom : nom conseillé pour l'enregistrer sans
    écraser un autre projet."""
    from .editor import allowed
    p = allowed(path)
    guess = name_from_file(p.name)
    card = read_card(p)
    if card:
        nom = card["nom"]
        same = WORK_DIR / f"{nom}.json"
        if same.is_file():
            try:
                kept = json.loads(same.read_text(encoding="utf-8")).get("studio")
            except (OSError, ValueError):
                kept = None
            if kept != card["studio"]:                        # projet réutilisé depuis : ne pas l'écraser
                nom = guess if guess and guess.lower() != nom.lower() else safe_name(nom + " (importée)")
        return {"source": "image", "nom": nom, "nom_origine": card["nom"], "studio": card["studio"]}
    try:
        proches = similar_projects(p)
    except OSError:
        proches = []
    return {"source": "ressemble" if proches else "aucun", "nom": guess, "proches": proches}


def export(data_url: str, fmt: str = "jpg", name: str = "", file_name: str = "", studio: dict | None = None) -> Path:
    """Enregistre l'image dessinée par la page dans sorties/miniatures (JPG de 2 Mo au plus, ou PNG). file_name : nom
    choisi dans la fenêtre d'export, gardé tel quel (sans écraser) ; sinon miniature_<projet>_<date>. studio : contenu
    du studio, rangé dans l'image pour pouvoir la réimporter avec ses calques."""
    from .editor import export_path
    raw = _decode(data_url)
    blob = _project_blob(name, studio) if isinstance(studio, dict) else b""
    if len(blob) > MAX_UPLOAD:
        blob = b""
    try:
        with Image.open(io.BytesIO(raw)) as src:
            if max(src.size) > MAX_EXPORT:
                raise HTTPException(400, f"image trop grande ({src.width} × {src.height})")
            im = src.convert("RGBA" if fmt == "png" else "RGB")
    except (OSError, ValueError) as e:
        raise HTTPException(400, f"image illisible : {e}"[:200])
    named = export_path(paths.OUT_DIR / "miniatures", file_name, "." + fmt)
    if named:
        out = named[0]
    else:
        slug = safe_name(name).replace(" ", "_") or "studio"
        out = paths.OUT_DIR / "miniatures" / f"miniature_{slug}_{time.strftime('%Y%m%d_%H%M%S')}"
    if fmt == "png":
        out = out.with_suffix(".png")
        out.parent.mkdir(parents=True, exist_ok=True)
        info = PngInfo()
        if blob:
            info.add_text(CARD_KEY, blob.decode("ascii"))
        im.save(out, "PNG", optimize=True, pnginfo=info)
        return out
    segments = _com_segments(blob) if blob else b""
    done = miniature.save(im, out.with_suffix(".jpg"), reserve=len(segments))
    if segments:
        _jpeg_insert(done, segments)
    return done


def safe_name(name: str) -> str:
    """Nom de projet sans caractère dangereux pour un nom de fichier."""
    clean = re.sub(r"[^\w\- ']", "", str(name or "")).strip(" .'")
    return re.sub(r"\s+", " ", clean)[:60]


def card_path(name: str) -> Path:
    """Image du projet en pleine taille (enregistrée avec le projet) : la « carte » utilisée par Créer -> Bande
    défilante. Faite seulement là où l'export des miniatures est permis (FilCutPush Pro)."""
    return WORK_DIR / f"{safe_name(name) or 'Sans titre'}.png"


def _save_card(n: str, data_url: str) -> bool:
    if not data_url or not licence.allowed("miniature"):
        return False
    try:
        with Image.open(io.BytesIO(_decode(data_url))) as src:
            if max(src.size) > MAX_EXPORT:
                return False
            im = src.convert("RGB")
    except (OSError, ValueError, HTTPException):
        return False
    tmp = card_path(n).with_suffix(".tmp.png")
    im.save(tmp, "PNG", compress_level=3)
    tmp.replace(card_path(n))                          # remplacée d'un coup : jamais de carte à moitié écrite
    return True


def save_project(name: str, data: dict, thumb: str = "", card: str = "") -> dict:
    n = safe_name(name) or "Sans titre"
    raw = json.dumps({"nom": n, "version": 1, "studio": data}, ensure_ascii=False)
    if len(raw) > MAX_UPLOAD:
        raise HTTPException(413, "projet trop grand")
    WORK_DIR.mkdir(parents=True, exist_ok=True)
    (WORK_DIR / f"{n}.json").write_text(raw, encoding="utf-8")
    if thumb:
        try:
            with Image.open(io.BytesIO(_decode(thumb))) as im:
                small = im.convert("RGB")
                small.thumbnail((360, 360), Image.LANCZOS)
                small.save(WORK_DIR / f"{n}.jpg", "JPEG", quality=82)
        except (OSError, ValueError, HTTPException):
            pass
    return {"nom": n, "carte": _save_card(n, card)}


def projects() -> list[dict]:
    out = []
    for f in sorted(WORK_DIR.glob("*.json"), key=lambda p: p.stat().st_mtime, reverse=True):
        thumb = f.with_suffix(".jpg")
        out.append({"nom": f.stem, "modifie": time.strftime("%d/%m/%Y %H:%M", time.localtime(f.stat().st_mtime)),
                    "apercu": _url(thumb) if thumb.is_file() else "", "carte": card_path(f.stem).is_file()})
    return out


def _project_file(name: str) -> Path:
    n = safe_name(name)
    f = WORK_DIR / f"{n}.json"
    if not n or not f.is_file():
        raise HTTPException(404, "projet introuvable")
    return f


def config() -> dict:
    t = {k: {"name": v["name"], "ico": v["ico"], "images": v.get("images", 1), "fields": v.get("fields", []),
             "style": v.get("style", ""), "example": v.get("example", {}), "labels": v.get("labels", {}),
             "garder": v.get("garder", [])} for k, v in miniature.TEMPLATES.items()}
    return {"formats": {k: [list(r) for r in v] for k, v in FORMATS.items()}, "fonts": fonts(),
            "system_fonts": SYSTEM_FONTS, "allowed": licence.allowed("miniature"), "charte": miniature.load_charte(),
            "palettes": miniature.PALETTES, "templates": t, "edition": edition.edition(),
            "pro_page": f"/pro?lang={LANG.get()}"}


# --------------------------------------------------------------------------- adresses

def router() -> APIRouter:
    r = APIRouter(include_in_schema=False)

    @r.get("/miniature/studio")
    def page(request: Request, lang: str | None = None):
        html = i18n_editeurs.page(WEB_FILE.read_text(encoding="utf-8"), i18n_editeurs.lang_of(request, lang))
        return HTMLResponse(html, headers={"Cache-Control": "no-cache"})

    @r.get("/api/miniature/studio/config")
    def cfg():
        return config()

    @r.post("/api/miniature/studio/image")
    def img(body: dict):
        try:
            return image(str(body.get("path") or ""), float(body.get("t") or 0))
        except (OSError, ValueError) as e:
            raise HTTPException(400, f"Image illisible : {e}"[:300])

    @r.post("/api/miniature/studio/detourer")
    def detourer(body: dict):
        from .editor import _need
        _need("miniature")
        try:
            return cutout(str(body.get("path") or ""), float(body.get("t") or 0))
        except RuntimeError as e:                              # modèle à télécharger, ONNX Runtime absent…
            raise HTTPException(400, str(e)[:400])
        except (OSError, ValueError) as e:
            raise HTTPException(400, f"Image illisible : {e}"[:300])

    @r.post("/api/miniature/studio/fond")
    def fond(body: dict):
        try:
            return background(body.get("spec") or {}, bool(body.get("textes")), bool(body.get("objets")))
        except RuntimeError as e:
            raise HTTPException(400, str(e)[:400])
        except (OSError, ValueError) as e:
            raise HTTPException(400, f"Image illisible : {e}"[:300])

    @r.post("/api/miniature/studio/exporter")
    def exporter(body: dict):
        from .editor import _need
        _need("miniature")
        fmt = "png" if body.get("format") == "png" else "jpg"
        studio = body.get("studio")
        f = export(str(body.get("image") or ""), fmt, str(body.get("nom") or ""), str(body.get("nom_fichier") or ""),
                   studio if isinstance(studio, dict) else None)
        return {"path": str(f), "name": f.name, "url": _url(f), "size": f.stat().st_size, "dossier": str(f.parent)}

    @r.post("/api/miniature/studio/carte")
    def carte(body: dict):
        try:
            return open_card(str(body.get("path") or ""))
        except (OSError, ValueError) as e:
            raise HTTPException(400, f"Image illisible : {e}"[:300])

    @r.get("/api/miniature/studio/projets")
    def liste():
        return projects()

    @r.post("/api/miniature/studio/projets")
    def enregistrer(body: dict):
        data = body.get("studio")
        if not isinstance(data, dict):
            raise HTTPException(400, "contenu du studio attendu")
        return save_project(str(body.get("nom") or ""), data, str(body.get("apercu") or ""),
                            str(body.get("rendu") or ""))

    @r.get("/api/miniature/studio/projet")
    def ouvrir(nom: str):
        return json.loads(_project_file(nom).read_text(encoding="utf-8"))

    @r.delete("/api/miniature/studio/projet")
    def supprimer(nom: str):
        f = _project_file(nom)
        f.unlink(missing_ok=True)
        f.with_suffix(".jpg").unlink(missing_ok=True)
        card_path(f.stem).unlink(missing_ok=True)
        return {}

    return r
