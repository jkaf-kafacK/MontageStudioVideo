"""Publication directe sur YouTube (API YouTube Data v3), dans les deux éditions.

Connexion : OAuth 2.0 « application de bureau » avec PKCE. Le navigateur ouvre la page de Google ; Google renvoie vers
un petit serveur temporaire sur 127.0.0.1 (port libre, fermé juste après). FilCutPush ne voit jamais le mot de passe :
il garde seulement le jeton de renouvellement, chiffré par Windows (DPAPI, lisible par ce compte Windows seulement ;
fichier en droits 600 ailleurs) dans le dossier interne (jamais téléchargeable, jamais dans le dépôt Git).

Identifiants du client OAuth (fichier JSON « application de bureau » de la Google Cloud Console) :
  1. celui que l'utilisateur importe dans la page Publier (PRIVATE_DIR/youtube_client.json) ;
  2. sinon celui fourni avec l'application (assets/youtube_client.json, à déposer par le vendeur une fois le projet
     Google validé).
Tant que le projet Google n'a pas passé l'audit de YouTube, Google rend privées toutes les vidéos envoyées par l'API.

Envoi : protocole « reprenable » de YouTube, par morceaux de 8 Mo ; une coupure réseau ou une erreur 5xx reprend
là où l'envoi s'était arrêté. Puis la miniature (2 Mo au plus ; chaîne validée par téléphone).
"""
from __future__ import annotations

import base64
import hashlib
import json
import mimetypes
import os
import secrets
import sys
import threading
import time
import urllib.error
import urllib.request
import uuid
from datetime import datetime, timezone
from html import escape
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlencode, urlparse

from fastapi import APIRouter, HTTPException, Query, Request
from fastapi.responses import FileResponse, HTMLResponse

from . import ff, paths
from .errors import UserError
from .i18n import LANG, _

SCOPES = ("https://www.googleapis.com/auth/youtube.upload "      # envoyer la vidéo et sa miniature
          "https://www.googleapis.com/auth/youtube.readonly")    # nom de la chaîne connectée
AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
TOKEN_URL = "https://oauth2.googleapis.com/token"
REVOKE_URL = "https://oauth2.googleapis.com/revoke"
CHANNELS_URL = "https://www.googleapis.com/youtube/v3/channels"
UPLOAD_URL = "https://www.googleapis.com/upload/youtube/v3/videos"
THUMB_URL = "https://www.googleapis.com/upload/youtube/v3/thumbnails/set"

CLIENT_FILE = paths.PRIVATE_DIR / "youtube_client.json"       # importé par l'utilisateur
SHIPPED_CLIENT = paths.APP_DIR / "assets" / "youtube_client.json"   # fourni avec l'application (projet validé)
TOKEN_FILE = paths.PRIVATE_DIR / "youtube_jeton.json"
HISTORY_FILE = paths.PRIVATE_DIR / "youtube_publications.json"

CHUNK = 8 * 1024 * 1024          # multiple de 256 Kio, comme l'exige YouTube
RETRIES = 8                      # essais de suite après une coupure (attente 2, 4, 8… 60 s)
LOGIN_TIMEOUT = 600              # la page de Google reste valable 10 min
THUMB_MAX = 2 * 1024 * 1024
TITLE_MAX, DESC_MAX, TAGS_MAX = 100, 5000, 500
PRIVACY = ("private", "unlisted", "public")
VIDEO_LANGS = ("fr", "en", "it", "es", "de", "pt", "ar", "")
CATEGORIES = [("22", "Personnes et blogs"), ("24", "Divertissement"), ("27", "Éducation"), ("26", "Vie pratique et style"),
              ("28", "Science et technologie"), ("20", "Jeux vidéo"), ("10", "Musique"), ("23", "Humour"),
              ("1", "Films et animations"), ("17", "Sport"), ("19", "Voyages et événements"), ("15", "Animaux"),
              ("2", "Auto et véhicules"), ("25", "Actualités et politique"), ("29", "Associations et militantisme")]
VIDEO_EXT = ff.VIDEO_EXT - {".gif"}   # formats acceptés par YouTube (un GIF n'est pas une vidéo ici)
SHORT_MAX = 180                  # YouTube classe en Short une vidéo verticale ou carrée de 3 min au plus

_lock = threading.Lock()
_login: dict = {}                # connexion en cours : état, serveur temporaire, résultat
_jobs: dict[str, dict] = {}
_token_cache: dict = {}


# --------------------------------------------------------------------------- petits outils

def _b64url(b: bytes) -> str:
    return base64.urlsafe_b64encode(b).decode("ascii").rstrip("=")


class _Http:
    """Réponse HTTP : code, en-têtes (clés en minuscules), corps."""

    def __init__(self, status: int, headers: dict[str, str], body: bytes):
        self.status, self.headers, self.body = status, headers, body

    def json(self) -> dict:
        try:
            return json.loads(self.body.decode("utf-8") or "{}")
        except (ValueError, UnicodeDecodeError):
            return {}


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    """Le code 308 « Resume Incomplete » de YouTube n'est pas une redirection : on le lit tel quel."""

    def redirect_request(self, *args, **kwargs):
        return None


_opener = urllib.request.build_opener(_NoRedirect)


def _http(method: str, url: str, data: bytes | None = None, headers: dict | None = None, timeout: float = 60) -> _Http:
    """Requête HTTPS ; les codes d'erreur sont renvoyés (pas d'exception). OSError si le réseau est coupé."""
    req = urllib.request.Request(url, data=data, method=method, headers=headers or {})
    try:
        with _opener.open(req, timeout=timeout) as r:
            return _Http(r.status, {k.lower(): v for k, v in r.headers.items()}, r.read())
    except urllib.error.HTTPError as e:
        return _Http(e.code, {k.lower(): v for k, v in (e.headers or {}).items()}, e.read() or b"")


def _form(url: str, fields: dict) -> _Http:
    return _http("POST", url, urlencode(fields).encode("ascii"),
                 {"Content-Type": "application/x-www-form-urlencoded"}, timeout=30)


def _offline() -> UserError:
    return UserError(_("Impossible de joindre YouTube."), _("Vérifie la connexion Internet, puis réessaie."))


def _api_error(r: _Http, what: str = "") -> UserError:
    """Message clair pour une erreur de l'API YouTube (raisons les plus courantes), sinon le message de Google."""
    err = r.json().get("error") or {}
    if isinstance(err, str):                       # erreurs OAuth : {"error": "invalid_grant", ...}
        return UserError(_("Google a refusé la demande ({code}).", code=err), _("Reconnecte-toi à YouTube."))
    reasons = {e.get("reason") for e in err.get("errors") or [] if isinstance(e, dict)}
    msg = str(err.get("message") or f"HTTP {r.status}")[:300]
    if reasons & {"quotaExceeded", "dailyLimitExceeded", "rateLimitExceeded"}:
        return UserError(_("Le quota du jour de l'API YouTube est épuisé."),
                         _("Réessaie demain (remise à zéro à 9 h, heure de Paris) ou demande plus de quota à Google."))
    if "uploadLimitExceeded" in reasons:
        return UserError(_("YouTube refuse d'autres envois aujourd'hui pour cette chaîne."), _("Réessaie demain."))
    if reasons & {"youtubeSignupRequired", "channelNotFound"}:
        return UserError(_("Ce compte Google n'a pas encore de chaîne YouTube."),
                         _("Crée ta chaîne sur youtube.com, puis reconnecte-toi."))
    if reasons & {"invalidTitle", "invalidDescription", "invalidTags", "invalidCategoryId", "invalidPublishAt"}:
        return UserError(_("YouTube refuse les informations de la vidéo : {msg}", msg=msg),
                         _("Corrige le titre, la description, les tags ou la date, puis réessaie."))
    if r.status == 401:
        return UserError(_("La connexion à YouTube a expiré."), _("Reconnecte-toi à YouTube."))
    if r.status == 403 and what == "thumbnail":
        return UserError(_("YouTube refuse la miniature personnalisée."),
                         _("Les miniatures personnalisées demandent une chaîne validée par téléphone : "
                           "youtube.com/verify"))
    if r.status == 403 and reasons & {"accessNotConfigured", "SERVICE_DISABLED"}:
        return UserError(_("L'API YouTube Data v3 n'est pas activée dans ton projet Google Cloud."),
                         _("Active « YouTube Data API v3 » dans la Google Cloud Console, puis réessaie."))
    return UserError(_("YouTube a répondu : {msg}", msg=msg), "")


# --------------------------------------------------------------------------- jeton chiffré (Windows : DPAPI)

def _dpapi(data: bytes, protect: bool) -> bytes:
    import ctypes
    from ctypes import wintypes

    class Blob(ctypes.Structure):
        _fields_ = [("cbData", wintypes.DWORD), ("pbData", ctypes.POINTER(ctypes.c_char))]

    crypt32, kernel32 = ctypes.windll.crypt32, ctypes.windll.kernel32
    buf = ctypes.create_string_buffer(data, len(data))
    src, out = Blob(len(data), ctypes.cast(buf, ctypes.POINTER(ctypes.c_char))), Blob()
    fn = crypt32.CryptProtectData if protect else crypt32.CryptUnprotectData
    desc = ctypes.c_wchar_p("FilCutPush YouTube") if protect else None
    if not fn(ctypes.byref(src), desc, None, None, None, 0x1, ctypes.byref(out)):   # 0x1 : aucune fenêtre
        raise OSError("DPAPI")
    try:
        return ctypes.string_at(out.pbData, out.cbData)
    finally:
        kernel32.LocalFree(ctypes.cast(out.pbData, ctypes.c_void_p))


def _write_private(path: Path, data: dict, protect: bool = False) -> None:
    raw = json.dumps(data, ensure_ascii=False).encode("utf-8")
    if protect and sys.platform == "win32":
        doc = {"v": 1, "dpapi": True, "donnees": base64.b64encode(_dpapi(raw, True)).decode("ascii")}
    else:
        doc = {"v": 1, "dpapi": False, "donnees": data}
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
    if sys.platform != "win32":
        os.chmod(tmp, 0o600)
    os.replace(tmp, path)


def _read_private(path: Path) -> dict | None:
    try:
        doc = json.loads(path.read_text(encoding="utf-8"))
        if doc.get("dpapi"):
            return json.loads(_dpapi(base64.b64decode(doc["donnees"]), False).decode("utf-8"))
        data = doc.get("donnees", doc)
        return data if isinstance(data, dict) else None
    except (OSError, ValueError, KeyError, TypeError):
        return None


# --------------------------------------------------------------------------- client OAuth

def parse_client(doc: dict) -> dict:
    """Identifiants d'un fichier client OAuth de Google ; UserError si ce n'est pas un client « application de bureau »."""
    if not isinstance(doc, dict):
        raise UserError(_("Ce fichier n'est pas un fichier client OAuth de Google."), "")
    if "web" in doc and "installed" not in doc:
        raise UserError(_("Ce client OAuth est de type « Application Web »."),
                        _("Dans la Google Cloud Console, crée un identifiant client OAuth de type « Application de "
                          "bureau », puis télécharge son fichier JSON."))
    c = doc.get("installed") if isinstance(doc.get("installed"), dict) else doc
    cid, secret = str(c.get("client_id") or "").strip(), str(c.get("client_secret") or "").strip()
    if not cid.endswith(".apps.googleusercontent.com") or not secret:
        raise UserError(_("Ce fichier n'est pas un fichier client OAuth de Google."),
                        _("Télécharge le fichier JSON de l'identifiant client (bouton ⬇ dans la Google Cloud Console)."))
    return {"client_id": cid, "client_secret": secret}


def load_client() -> tuple[dict | None, str]:
    """(identifiants, origine) : « perso » (importé), « fourni » (avec l'application) ou (None, "")."""
    for path, source in ((CLIENT_FILE, "perso"), (SHIPPED_CLIENT, "fourni")):
        try:
            return parse_client(json.loads(path.read_text(encoding="utf-8"))), source
        except (OSError, ValueError, UserError):
            continue
    return None, ""


def save_client(doc: dict) -> dict:
    client = parse_client(doc)
    old, _src = load_client()
    CLIENT_FILE.parent.mkdir(parents=True, exist_ok=True)
    CLIENT_FILE.write_text(json.dumps({"installed": client}, indent=1), encoding="utf-8")
    if old and old["client_id"] != client["client_id"]:
        disconnect()                               # un jeton n'est valable qu'avec le client qui l'a obtenu
    return client


def remove_client() -> None:
    disconnect()
    CLIENT_FILE.unlink(missing_ok=True)


# --------------------------------------------------------------------------- connexion

def _token() -> dict | None:
    if "data" not in _token_cache:
        _token_cache["data"] = _read_private(TOKEN_FILE)
    return _token_cache["data"]


def _save_token(tok: dict) -> None:
    _write_private(TOKEN_FILE, tok, protect=True)
    _token_cache["data"] = tok


def disconnect() -> None:
    """Oublie le jeton (et le révoque chez Google si possible)."""
    tok = _token()
    if tok and tok.get("refresh_token"):
        try:
            _form(REVOKE_URL, {"token": tok["refresh_token"]})
        except OSError:
            pass
    TOKEN_FILE.unlink(missing_ok=True)
    _token_cache["data"] = None


def access_token() -> str:
    """Jeton d'accès valide (renouvelé une minute avant son expiration)."""
    with _lock:
        tok = _token()
        if not tok or not tok.get("refresh_token"):
            raise UserError(_("FilCutPush n'est pas connecté à YouTube."), _("Clique sur « Se connecter à YouTube »."))
        if tok.get("access_token") and tok.get("expires_at", 0) > time.time() + 60:
            return tok["access_token"]
        client, _src = load_client()
        if not client:
            raise UserError(_("Aucun fichier client OAuth n'est installé."), _("Importe ton fichier client OAuth."))
        try:
            r = _form(TOKEN_URL, {"client_id": client["client_id"], "client_secret": client["client_secret"],
                                  "refresh_token": tok["refresh_token"], "grant_type": "refresh_token"})
        except OSError:
            raise _offline()
        data = r.json()
        if r.status != 200 or "access_token" not in data:
            if data.get("error") in ("invalid_grant", "unauthorized_client", "invalid_client"):
                TOKEN_FILE.unlink(missing_ok=True)
                _token_cache["data"] = None
                raise UserError(_("La connexion à YouTube a expiré ou a été retirée."),
                                _("Reconnecte-toi à YouTube. (Projet Google en mode « test » : la connexion dure "
                                  "7 jours.)"))
            raise _api_error(r)
        tok = {**tok, "access_token": data["access_token"], "expires_at": time.time() + int(data.get("expires_in", 3600))}
        _save_token(tok)
        return tok["access_token"]


def _channel(access: str) -> dict:
    try:
        r = _http("GET", CHANNELS_URL + "?part=snippet&mine=true", headers={"Authorization": f"Bearer {access}"})
    except OSError:
        return {}
    items = r.json().get("items") or [] if r.status == 200 else []
    if not items:
        return {}
    sn = items[0].get("snippet") or {}
    thumb = ((sn.get("thumbnails") or {}).get("default") or {}).get("url", "")
    return {"id": items[0].get("id", ""), "title": sn.get("title", ""), "image": thumb}


def _callback_page(ok: bool, text: str) -> bytes:
    color = "#16a34a" if ok else "#dc2626"
    return f"""<!doctype html><html><head><meta charset="utf-8"><title>FilCutPush</title>
<style>body{{font:16px/1.5 "Segoe UI",system-ui,sans-serif;background:#0f1115;color:#e8eaef;display:grid;
place-items:center;height:100vh;margin:0}}div{{max-width:460px;text-align:center;padding:24px}}
b{{display:block;font-size:44px;color:{color}}}</style></head><body><div><b>{"✓" if ok else "✕"}</b>
<p>{escape(text)}</p></div></body></html>""".encode("utf-8")


def _finish_login(params: dict, lang: str) -> tuple[bool, str]:
    """Code renvoyé par Google -> jeton enregistré. (réussi, texte pour la page affichée dans le navigateur)."""
    token = LANG.set(lang)
    try:
        if params.get("state") != _login.get("state"):
            return False, _("Demande inconnue : relance la connexion depuis FilCutPush.")
        if params.get("error"):
            _login.update(status="erreur", error=_("Connexion annulée ({code}).", code=params["error"]))
            return False, _login["error"]
        client, _src = load_client()
        if not client:                             # fichier client retiré pendant la connexion
            _login.update(status="erreur", error=_("Aucun fichier client OAuth n'est installé."))
            return False, _login["error"]
        try:
            r = _form(TOKEN_URL, {"client_id": client["client_id"], "client_secret": client["client_secret"],
                                  "code": params.get("code", ""), "code_verifier": _login["verifier"],
                                  "redirect_uri": _login["redirect"], "grant_type": "authorization_code"})
        except OSError:
            _login.update(status="erreur", error=_offline().problem)
            return False, _login["error"]
        data = r.json()
        if r.status != 200 or not data.get("refresh_token"):
            _login.update(status="erreur", error=_api_error(r).problem)
            return False, _login["error"]
        scope = set(str(data.get("scope", "")).split())
        if "https://www.googleapis.com/auth/youtube.upload" not in scope:
            _login.update(status="erreur", error=_("Il faut cocher l'autorisation « Gérer tes vidéos YouTube »."))
            return False, _login["error"]
        tok = {"refresh_token": data["refresh_token"], "access_token": data.get("access_token", ""),
               "expires_at": time.time() + int(data.get("expires_in", 3600)), "client_id": client["client_id"]}
        tok["channel"] = _channel(tok["access_token"])
        _save_token(tok)
        _login.update(status="ok", error="")
        name = tok["channel"].get("title")
        return True, (_("FilCutPush est connecté à la chaîne « {name} ». Tu peux fermer cet onglet.", name=name) if name
                      else _("FilCutPush est connecté à YouTube. Tu peux fermer cet onglet."))
    finally:
        LANG.reset(token)


def start_login() -> str:
    """Prépare la connexion : serveur temporaire sur 127.0.0.1 et adresse de la page de Google à ouvrir."""
    client, _src = load_client()
    if not client:
        raise UserError(_("Aucun fichier client OAuth n'est installé."), _("Importe ton fichier client OAuth."))
    stop_login()
    lang = LANG.get()
    verifier = _b64url(secrets.token_bytes(48))
    state = secrets.token_urlsafe(24)

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):                          # noqa: N802 (nom imposé par http.server)
            q = {k: v[0] for k, v in parse_qs(urlparse(self.path).query).items()}
            if not ({"code", "error"} & q.keys()):
                self.send_error(404)
                return
            ok, text = _finish_login(q, lang)
            body = _callback_page(ok, text)
            self.send_response(200 if ok else 400)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            if q.get("state") == state:
                srv.done = True

        def log_message(self, *args):              # pas de journal dans la console
            pass

    srv = HTTPServer(("127.0.0.1", 0), Handler)
    srv.timeout, srv.done = 1, False
    redirect = f"http://127.0.0.1:{srv.server_port}/"
    _login.clear()
    _login.update(state=state, verifier=verifier, redirect=redirect, status="attente", error="", server=srv)

    def serve():
        end = time.time() + LOGIN_TIMEOUT
        try:
            while not srv.done and time.time() < end and _login.get("server") is srv:
                srv.handle_request()
        finally:
            srv.server_close()
            if _login.get("server") is srv and _login.get("status") == "attente":
                _login.update(status="erreur", error=_("La page de Google n'a pas répondu à temps."))

    threading.Thread(target=serve, daemon=True).start()
    return AUTH_URL + "?" + urlencode({
        "client_id": client["client_id"], "redirect_uri": redirect, "response_type": "code", "scope": SCOPES,
        "state": state, "code_challenge": _b64url(hashlib.sha256(verifier.encode("ascii")).digest()),
        "code_challenge_method": "S256", "access_type": "offline", "prompt": "consent select_account"})


def stop_login() -> None:
    _login.pop("server", None)                     # la boucle du serveur temporaire s'arrête d'elle-même


def status() -> dict:
    client, source = load_client()
    tok = _token()
    return {"client": bool(client), "client_source": source,
            "client_id": client["client_id"].split("-")[0] if client else "",
            "connected": bool(tok and tok.get("refresh_token")), "channel": (tok or {}).get("channel") or {},
            "login": _login.get("status", ""), "login_error": _login.get("error", "")}


# --------------------------------------------------------------------------- informations de la vidéo

def _no_angle(s: str, what: str) -> str:
    if "<" in s or ">" in s:
        raise UserError(_("{what} ne peut pas contenir les signes < ou >.", what=what), _("Retire-les, puis réessaie."))
    return s


def normalize_meta(meta: dict) -> dict:
    """Titre, description, tags, catégorie, visibilité, date de publication… vérifiés comme YouTube les vérifie."""
    title = " ".join(str(meta.get("title") or "").split())
    if not title:
        raise UserError(_("Le titre est obligatoire."), _("Écris un titre pour la vidéo."))
    if len(title) > TITLE_MAX:
        raise UserError(_("Le titre fait plus de {n} caractères.", n=TITLE_MAX), _("Raccourcis-le."))
    _no_angle(title, _("Le titre"))
    desc = str(meta.get("description") or "").replace("\r\n", "\n").strip()
    if len(desc.encode("utf-8")) > DESC_MAX:
        raise UserError(_("La description dépasse {n} octets.", n=DESC_MAX), _("Raccourcis-la."))
    _no_angle(desc, _("La description"))
    raw = meta.get("tags") or []
    tags = [" ".join(t.split()).strip("#") for t in (raw.split(",") if isinstance(raw, str) else raw) if str(t).strip()]
    tags = list(dict.fromkeys(t for t in tags if t))
    if sum(len(t) + (2 if " " in t else 0) for t in tags) + max(len(tags) - 1, 0) > TAGS_MAX:
        raise UserError(_("Les tags dépassent {n} caractères au total.", n=TAGS_MAX), _("Retire quelques tags."))
    for t in tags:
        _no_angle(t, _("Un tag"))
    category = str(meta.get("category") or "22")
    if category not in dict(CATEGORIES):
        category = "22"
    privacy = str(meta.get("privacy") or "private")
    if privacy not in PRIVACY:
        raise UserError(_("Visibilité inconnue."), "")
    kids = meta.get("kids")
    if kids not in (True, False):
        raise UserError(_("Indique si la vidéo est conçue pour les enfants."),
                        _("La loi l'impose (COPPA) : coche « Oui » ou « Non »."))
    publish_at = ""
    if meta.get("publish_at"):
        try:
            when = datetime.fromisoformat(str(meta["publish_at"]).replace("Z", "+00:00"))
        except ValueError:
            raise UserError(_("Date de publication invalide."), "")
        if when.tzinfo is None:
            when = when.astimezone()
        if when <= datetime.now(timezone.utc):
            raise UserError(_("La date de publication est déjà passée."), _("Choisis une date à venir."))
        publish_at = when.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")
        privacy = "private"                        # YouTube : une vidéo programmée reste privée jusqu'à la date
    lang = str(meta.get("language") or "")
    lang = lang if lang in VIDEO_LANGS else ""
    snippet = {"title": title, "description": desc, "categoryId": category}
    if tags:
        snippet["tags"] = tags
    if lang:
        snippet["defaultLanguage"] = snippet["defaultAudioLanguage"] = lang
    st = {"privacyStatus": privacy, "selfDeclaredMadeForKids": kids, "embeddable": True,
          "containsSyntheticMedia": bool(meta.get("synthetic"))}
    if publish_at:
        st["publishAt"] = publish_at
    return {"snippet": snippet, "status": st, "notify": meta.get("notify", True) is not False}


def check_thumbnail(path: Path) -> None:
    if path.suffix.lower() not in (".jpg", ".jpeg", ".png"):
        raise UserError(_("La miniature doit être une image JPG ou PNG."), "")
    if path.stat().st_size > THUMB_MAX:
        raise UserError(_("La miniature dépasse 2 Mo (limite de YouTube)."),
                        _("Exporte-la en JPG depuis le studio miniature : elle y est compressée sous 2 Mo."))


# --------------------------------------------------------------------------- envoi

def _resume_offset(session: str, size: int) -> tuple[int, dict | None]:
    """Où en est l'envoi chez YouTube : (octets reçus, vidéo si l'envoi est déjà complet)."""
    r = _http("PUT", session, b"", {"Authorization": f"Bearer {access_token()}", "Content-Range": f"bytes */{size}"})
    if r.status in (200, 201):
        return size, r.json()
    if r.status == 308:
        rng = r.headers.get("range", "")
        return (int(rng.rsplit("-", 1)[1]) + 1 if rng else 0), None
    if r.status == 404:
        raise UserError(_("YouTube a abandonné cet envoi (session expirée)."), _("Relance la publication."))
    raise _api_error(r)


def upload(video: Path, meta: dict, progress=lambda f, msg: None, cancelled=lambda: False) -> dict:
    """Envoie la vidéo (protocole reprenable) ; renvoie la ressource vidéo créée par YouTube."""
    size = video.stat().st_size
    if not size:
        raise UserError(_("Le fichier vidéo est vide."), "")
    body = json.dumps({"snippet": meta["snippet"], "status": meta["status"]}).encode("utf-8")
    query = urlencode({"uploadType": "resumable", "part": "snippet,status",
                       "notifySubscribers": "true" if meta.get("notify", True) else "false"})
    try:
        r = _http("POST", f"{UPLOAD_URL}?{query}", body, {
            "Authorization": f"Bearer {access_token()}", "Content-Type": "application/json; charset=UTF-8",
            "X-Upload-Content-Length": str(size), "X-Upload-Content-Type": mimetypes.guess_type(video.name)[0] or "video/*"})
    except OSError:
        raise _offline()
    if r.status != 200 or not r.headers.get("location"):
        raise _api_error(r)
    session, offset, fails, t0 = r.headers["location"], 0, 0, time.time()
    with open(video, "rb") as f:
        while True:
            if cancelled():
                raise UserError(_("Publication annulée."), "")
            f.seek(offset)
            chunk = f.read(CHUNK)
            try:
                r = _http("PUT", session, chunk, {"Authorization": f"Bearer {access_token()}",
                                                  "Content-Range": f"bytes {offset}-{offset + len(chunk) - 1}/{size}"},
                          timeout=300)
            except OSError:
                r = None
            if r is not None and r.status in (200, 201):
                progress(1.0, _("Vidéo envoyée."))
                return r.json()
            if r is not None and r.status == 308:
                rng = r.headers.get("range", "")
                offset, fails = (int(rng.rsplit("-", 1)[1]) + 1 if rng else 0), 0
            elif r is None or r.status in (401, 500, 502, 503, 504):
                fails += 1
                if fails > RETRIES:
                    raise _offline() if r is None else _api_error(r)
                progress(offset / size, _("Connexion interrompue : reprise dans {s} s…", s=min(2 ** fails, 60)))
                time.sleep(min(2 ** fails, 60))
                if r is not None and r.status == 401 and _token_cache.get("data"):
                    _token_cache["data"]["expires_at"] = 0      # jeton d'accès refusé : le renouveler
                try:
                    offset, done = _resume_offset(session, size)
                except OSError:
                    continue
                if done:
                    progress(1.0, _("Vidéo envoyée."))
                    return done
                continue
            else:
                raise _api_error(r)
            speed = offset / max(time.time() - t0, 0.1)
            left = int((size - offset) / speed) if speed > 0 else 0
            progress(offset / size, _("Envoi : {done} / {total} Mo · encore {left}",
                                      done=f"{offset / 1e6:.0f}", total=f"{size / 1e6:.0f}", left=_duree(left)))


def _duree(s: int) -> str:
    return f"{s // 60} min {s % 60:02d} s" if s >= 60 else f"{s} s"


def set_thumbnail(video_id: str, image: Path) -> None:
    check_thumbnail(image)
    mime = "image/png" if image.suffix.lower() == ".png" else "image/jpeg"
    try:
        r = _http("POST", f"{THUMB_URL}?{urlencode({'videoId': video_id, 'uploadType': 'media'})}", image.read_bytes(),
                  {"Authorization": f"Bearer {access_token()}", "Content-Type": mime})
    except OSError:
        raise _offline()
    if r.status != 200:
        raise _api_error(r, "thumbnail")


# --------------------------------------------------------------------------- historique et tâches

def history() -> list[dict]:
    try:
        data = json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except (OSError, ValueError):
        return []


def _remember(video: Path, res: dict, meta: dict) -> None:
    items = [{"fichier": video.name, "taille": video.stat().st_size, "id": res.get("id", ""),
              "titre": meta["snippet"]["title"], "visibilite": meta["status"]["privacyStatus"],
              "programmee": meta["status"].get("publishAt", ""), "date": time.strftime("%Y-%m-%d %H:%M")}]
    items += history()
    HISTORY_FILE.parent.mkdir(parents=True, exist_ok=True)
    HISTORY_FILE.write_text(json.dumps(items[:200], ensure_ascii=False, indent=1), encoding="utf-8")


def published(video: Path) -> dict | None:
    """Publication précédente du même fichier (même nom, même taille), sinon None."""
    try:
        size = video.stat().st_size
    except OSError:
        return None
    return next((h for h in history() if h.get("fichier") == video.name and h.get("taille") == size), None)


def _run(job: dict, video: Path, meta: dict, thumb: Path | None, lang: str) -> None:
    token = LANG.set(lang)
    try:
        res = upload(video, meta, progress=lambda f, msg: job.update(progress=round(f, 3), message=msg),
                     cancelled=lambda: job.get("annuler", False))
        vid = res.get("id", "")
        job.update(video_id=vid, url=f"https://youtu.be/{vid}", studio=f"https://studio.youtube.com/video/{vid}/edit")
        _remember(video, res, meta)
        if thumb:
            job.update(message=_("Envoi de la miniature…"))
            try:
                set_thumbnail(vid, thumb)
            except UserError as e:
                job.update(warning=_("La vidéo est en ligne, mais pas la miniature : {p} {f}", p=e.problem, f=e.fix))
        locked = (res.get("status") or {}).get("privacyStatus") == "private" and meta["status"]["privacyStatus"] != "private"
        if locked:
            job.update(warning=(job.get("warning", "") + " " + _(
                "YouTube a gardé la vidéo en privé : les projets Google non validés par YouTube ne peuvent publier "
                "qu'en privé.")).strip())
        job.update(state="fini", progress=1.0, message=_("Publiée sur YouTube."))
    except UserError as e:
        job.update(state="erreur", error=f"{e.problem} {e.fix}".strip())
    except Exception as e:                         # bug ou cas imprévu : message brut, mais la page ne bloque pas
        job.update(state="erreur", error=str(e)[-800:])
    finally:
        LANG.reset(token)


def start_publish(video: Path, meta: dict, thumb: Path | None) -> str:
    jid = uuid.uuid4().hex[:12]
    job = _jobs[jid] = {"state": "en cours", "progress": 0.0, "message": _("Préparation de l'envoi…")}
    threading.Thread(target=_run, args=(job, video, meta, thumb, LANG.get()), daemon=True).start()
    return jid


# --------------------------------------------------------------------------- fichiers proposés

def _short_title(p: Path) -> str:
    import re
    stem = re.sub(r"_\d{8}_\d{6}$", "", p.stem)
    return " ".join(stem.replace("_", " ").split())[:TITLE_MAX]


def videos(limit: int = 80) -> list[dict]:
    """Vidéos exportées (dossier sorties), les plus récentes d'abord."""
    root = paths.OUT_DIR
    files = [p for p in root.rglob("*") if p.is_file() and p.suffix.lower() in VIDEO_EXT] if root.is_dir() else []
    files.sort(key=lambda p: p.stat().st_mtime, reverse=True)
    out = []
    for p in files[:limit]:
        st, done = p.stat(), published(p)
        out.append({"path": str(p), "name": p.name, "folder": str(p.parent.relative_to(root)) if p.parent != root else "",
                    "size": st.st_size, "date": time.strftime("%Y-%m-%d %H:%M", time.localtime(st.st_mtime)),
                    "title": _short_title(p), "published": done})
    return out


def images(limit: int = 80) -> list[dict]:
    """Images utilisables comme miniature (JPG, PNG) du dossier sorties, les plus récentes d'abord."""
    root = paths.OUT_DIR
    files = [p for p in root.rglob("*") if p.is_file() and p.suffix.lower() in (".jpg", ".jpeg", ".png")] \
        if root.is_dir() else []
    files.sort(key=lambda p: p.stat().st_mtime, reverse=True)
    return [{"path": str(p), "name": p.name, "size": p.stat().st_size, "too_big": p.stat().st_size > THUMB_MAX}
            for p in files[:limit]]


# --------------------------------------------------------------------------- adresses

def _http_error(e: UserError, code: int = 400) -> HTTPException:
    return HTTPException(code, f"{e.problem} {e.fix}".strip())


def router() -> APIRouter:
    from . import editor, i18n_editeurs
    r = APIRouter(include_in_schema=False)

    @r.get("/publier")
    def page(request: Request, lang: str | None = None):
        lang = i18n_editeurs.lang_of(request, lang)
        html = i18n_editeurs.page((editor.WEB_DIR / "publier.html").read_text(encoding="utf-8"), lang)
        return HTMLResponse(html, headers={"Cache-Control": "no-cache"})

    @r.get("/api/youtube/etat")
    def etat():
        return {**status(), "categories": [{"id": c, "label": _(n)} for c, n in CATEGORIES],
                "short_max": SHORT_MAX, "thumb_max": THUMB_MAX, "title_max": TITLE_MAX, "desc_max": DESC_MAX,
                "lang": LANG.get()}

    @r.post("/api/youtube/client")
    def client(doc: dict):
        try:
            save_client(doc)
        except UserError as e:
            raise _http_error(e)
        return status()

    @r.post("/api/youtube/client/supprimer")
    def client_remove():
        remove_client()
        return status()

    @r.post("/api/youtube/connexion")
    def connexion():
        try:
            url = start_login()
        except UserError as e:
            raise _http_error(e)
        except OSError as e:
            raise HTTPException(500, str(e))
        import webbrowser                          # navigateur par défaut : celui où l'on est déjà connecté à Google
        try:
            webbrowser.open(url)
        except Exception:
            pass                                   # la page propose aussi le lien
        return {"url": url}

    @r.post("/api/youtube/deconnexion")
    def deconnexion():
        stop_login()
        disconnect()
        return status()

    @r.get("/api/youtube/fichiers")
    def fichiers():
        return {"videos": videos(), "images": images()}

    @r.get("/api/youtube/info")
    def info(path: str = Query(...)):
        p = editor.allowed(path)
        i = editor._info(p)
        portrait = i["height"] >= i["width"] > 0
        return {**i, "size": p.stat().st_size, "title": _short_title(p), "published": published(p),
                "short": i["kind"] == "video" and portrait and 0 < i["duration"] <= SHORT_MAX}

    @r.get("/api/youtube/fichier")
    def fichier(path: str = Query(...)):
        p = editor.allowed(path)
        if p.suffix.lower() not in VIDEO_EXT | {".jpg", ".jpeg", ".png"}:
            raise HTTPException(403)
        return FileResponse(p)

    @r.post("/api/youtube/publier")
    def publier(body: dict):
        video = editor.allowed(str(body.get("video") or ""))
        if video.suffix.lower() not in VIDEO_EXT:
            raise HTTPException(400, _("Choisis un fichier vidéo."))
        try:
            meta = normalize_meta(body)
            thumb = editor.allowed(str(body["thumbnail"])) if body.get("thumbnail") else None
            if thumb:
                check_thumbnail(thumb)
            access_token()                         # connecté ? (erreur claire avant de lancer l'envoi)
        except UserError as e:
            raise _http_error(e)
        return {"id": start_publish(video, meta, thumb)}

    @r.get("/api/youtube/publier/{jid}")
    def suivi(jid: str):
        job = _jobs.get(jid)
        if job is None:
            raise HTTPException(404)
        return job

    @r.post("/api/youtube/publier/{jid}/annuler")
    def annuler(jid: str):
        job = _jobs.get(jid)
        if job is None:
            raise HTTPException(404)
        job["annuler"] = True
        return {"ok": True}

    @r.get("/api/youtube/historique")
    def historique():
        return {"items": history()}

    return r
