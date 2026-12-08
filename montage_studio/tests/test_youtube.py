"""Publication directe sur YouTube (core/youtube.py, page /publier) : client OAuth, connexion PKCE par le serveur
temporaire, jeton chiffré, informations de la vidéo, envoi reprenable, miniature, adresses de la page.

Aucun appel réel à Google : un faux serveur remplace les requêtes HTTPS (youtube._http).

    .venv\\Scripts\\python.exe -m pytest tests/test_youtube.py -v
"""
from __future__ import annotations

import hashlib
import json
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from fastapi import FastAPI  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from core import editor, paths, youtube  # noqa: E402
from core.errors import UserError  # noqa: E402

CLIENT = {"installed": {"client_id": "123-abc.apps.googleusercontent.com", "client_secret": "GOCSPX-test",
                        "redirect_uris": ["http://localhost"]}}
META = {"title": "Ma vidéo", "kids": False}


@pytest.fixture
def yt(tmp_path, monkeypatch):
    for name in ("MEDIA_DIR", "OUT_DIR", "PROJ_DIR"):
        d = tmp_path / name.lower()
        d.mkdir()
        monkeypatch.setattr(paths, name, d)
    priv = tmp_path / "prive"
    monkeypatch.setattr(youtube, "CLIENT_FILE", priv / "youtube_client.json")
    monkeypatch.setattr(youtube, "SHIPPED_CLIENT", tmp_path / "assets" / "youtube_client.json")
    monkeypatch.setattr(youtube, "TOKEN_FILE", priv / "youtube_jeton.json")
    monkeypatch.setattr(youtube, "HISTORY_FILE", priv / "youtube_publications.json")
    monkeypatch.setattr(youtube, "_token_cache", {})
    monkeypatch.setattr(youtube, "_login", {})
    monkeypatch.setattr(youtube, "_jobs", {})
    monkeypatch.setattr(youtube.time, "sleep", lambda s: None)
    return tmp_path


class FakeGoogle:
    """Faux serveurs OAuth et YouTube : jetons, chaîne, envoi reprenable (avec une coupure), miniature."""

    def __init__(self, fail_once: bool = True):
        self.received = bytearray()
        self.fail_once, self.calls, self.meta, self.thumb, self.forms = fail_once, [], None, None, []

    def __call__(self, method, url, data=None, headers=None, timeout=60):
        headers = headers or {}
        self.calls.append((method, url.split("?")[0]))
        if url == youtube.TOKEN_URL:
            form = {k: v[0] for k, v in parse_qs(data.decode()).items()}
            self.forms.append(form)
            if form["grant_type"] == "authorization_code":
                return youtube._Http(200, {}, json.dumps({"access_token": "at1", "refresh_token": "rt-secret",
                                                          "expires_in": 3600, "scope": youtube.SCOPES}).encode())
            return youtube._Http(200, {}, json.dumps({"access_token": "at2", "expires_in": 3600}).encode())
        if url == youtube.REVOKE_URL:
            return youtube._Http(200, {}, b"")
        if url.startswith(youtube.CHANNELS_URL):
            return youtube._Http(200, {}, json.dumps({"items": [{"id": "UC1", "snippet": {
                "title": "Ma chaîne", "thumbnails": {"default": {"url": "https://yt3.example/a.jpg"}}}}]}).encode())
        if url.startswith(youtube.UPLOAD_URL) and method == "POST":
            assert headers["Authorization"].startswith("Bearer ")
            self.size = int(headers["X-Upload-Content-Length"])
            self.meta = json.loads(data)
            self.query = parse_qs(urlparse(url).query)
            return youtube._Http(200, {"location": "https://upload.example/session1"}, b"")
        if url == "https://upload.example/session1" and method == "PUT":
            rng = headers["Content-Range"]
            if rng.startswith("bytes */"):           # où en est l'envoi ?
                return youtube._Http(308, {"range": f"bytes=0-{len(self.received) - 1}"} if self.received else {}, b"")
            a, b = map(int, rng.split()[1].split("/")[0].split("-"))
            assert a == len(self.received), "l'envoi doit reprendre exactement là où YouTube s'est arrêté"
            if self.fail_once and a > 0:
                self.fail_once = False
                raise OSError("coupure réseau")
            self.received += data
            if len(self.received) < self.size:
                return youtube._Http(308, {"range": f"bytes=0-{len(self.received) - 1}"}, b"")
            return youtube._Http(200, {}, json.dumps({"id": "vid123", "status": {
                "privacyStatus": self.meta["status"]["privacyStatus"]}}).encode())
        if url.startswith(youtube.THUMB_URL):
            self.thumb = (parse_qs(urlparse(url).query)["videoId"][0], headers["Content-Type"], len(data))
            return youtube._Http(200, {}, b"{}")
        raise AssertionError(f"requête inattendue {method} {url}")


def _connect(fake):
    """Jeton déjà obtenu (sans passer par la page de Google)."""
    youtube.save_client(CLIENT)
    youtube._save_token({"refresh_token": "rt-secret", "access_token": "at1", "expires_at": time.time() + 3600,
                         "channel": {"title": "Ma chaîne"}})


# --------------------------------------------------------------------------- client OAuth et informations

def test_client_oauth(yt):
    assert youtube.parse_client(CLIENT)["client_id"].endswith(".apps.googleusercontent.com")
    with pytest.raises(UserError, match="Application Web"):
        youtube.parse_client({"web": CLIENT["installed"]})
    with pytest.raises(UserError):
        youtube.parse_client({"installed": {"client_id": "x", "client_secret": "y"}})
    assert youtube.status()["client"] is False
    youtube.SHIPPED_CLIENT.parent.mkdir(parents=True)
    youtube.SHIPPED_CLIENT.write_text(json.dumps(CLIENT), encoding="utf-8")
    assert youtube.status()["client_source"] == "fourni"
    youtube.save_client({"installed": {**CLIENT["installed"], "client_id": "999-z.apps.googleusercontent.com"}})
    st = youtube.status()
    assert st["client_source"] == "perso" and st["client_id"] == "999"


def test_informations_de_la_video(yt):
    m = youtube.normalize_meta({"title": "  Mon   titre ", "description": "Ligne 1\r\nLigne 2", "kids": False,
                                "tags": "montage, #shorts, montage , tuto vidéo", "category": "999", "language": "fr",
                                "privacy": "unlisted", "synthetic": True, "notify": False})
    assert m["snippet"] == {"title": "Mon titre", "description": "Ligne 1\nLigne 2", "categoryId": "22",
                            "tags": ["montage", "shorts", "tuto vidéo"], "defaultLanguage": "fr",
                            "defaultAudioLanguage": "fr"}
    assert m["status"]["privacyStatus"] == "unlisted" and m["status"]["containsSyntheticMedia"] is True
    assert m["status"]["selfDeclaredMadeForKids"] is False and m["notify"] is False
    for bad, msg in [({"title": ""}, "obligatoire"), ({"title": "x" * 101}, "100"), ({"title": "a < b"}, "< ou >"),
                     ({"title": "ok", "kids": None}, "enfants"), ({"title": "ok", "tags": ["x" * 300, "y" * 300]}, "500"),
                     ({"title": "ok", "publish_at": "2000-01-01T10:00:00Z"}, "passée")]:
        with pytest.raises(UserError, match=msg):
            youtube.normalize_meta({"kids": False, **bad})
    when = (datetime.now(timezone.utc) + timedelta(days=2)).replace(microsecond=0)
    m = youtube.normalize_meta({**META, "privacy": "public", "publish_at": when.isoformat()})
    assert m["status"]["privacyStatus"] == "private"          # programmée : privée jusqu'à la date
    assert m["status"]["publishAt"] == when.strftime("%Y-%m-%dT%H:%M:%S.000Z")


def test_jeton_chiffre(yt):
    youtube._save_token({"refresh_token": "rt-tres-secret", "expires_at": 1})
    raw = youtube.TOKEN_FILE.read_text(encoding="utf-8")
    if sys.platform == "win32":
        assert "rt-tres-secret" not in raw and json.loads(raw)["dpapi"] is True
    youtube._token_cache.clear()
    assert youtube._token()["refresh_token"] == "rt-tres-secret"


# --------------------------------------------------------------------------- connexion

def test_connexion_pkce_par_le_serveur_temporaire(yt, monkeypatch):
    fake = FakeGoogle()
    monkeypatch.setattr(youtube, "_http", fake)
    youtube.save_client(CLIENT)
    url = youtube.start_login()
    q = {k: v[0] for k, v in parse_qs(urlparse(url).query).items()}
    assert url.startswith(youtube.AUTH_URL) and q["code_challenge_method"] == "S256" and q["access_type"] == "offline"
    assert "youtube.upload" in q["scope"] and q["redirect_uri"].startswith("http://127.0.0.1:")
    assert youtube.status()["login"] == "attente"

    with pytest.raises(urllib.error.HTTPError) as e:        # autre « state » : refusé
        urllib.request.urlopen(f"{q['redirect_uri']}?code=c&state=faux", timeout=5)
    assert e.value.code == 400
    page = urllib.request.urlopen(f"{q['redirect_uri']}?code=CODE42&state={q['state']}", timeout=5).read().decode()
    assert "Ma chaîne" in page

    form = fake.forms[-1]
    assert form["code"] == "CODE42" and form["redirect_uri"] == q["redirect_uri"]
    challenge = youtube._b64url(hashlib.sha256(form["code_verifier"].encode()).digest())
    assert challenge == q["code_challenge"]                 # PKCE : le vérificateur correspond au défi
    st = youtube.status()
    assert st["connected"] and st["login"] == "ok" and st["channel"]["title"] == "Ma chaîne"

    youtube._token_cache["data"]["expires_at"] = 0          # jeton d'accès expiré : renouvelé
    assert youtube.access_token() == "at2" and fake.forms[-1]["grant_type"] == "refresh_token"
    youtube.disconnect()
    assert not youtube.status()["connected"] and not youtube.TOKEN_FILE.exists()
    assert ("POST", youtube.REVOKE_URL) in fake.calls


def test_connexion_expiree(yt, monkeypatch):
    _connect(None)
    youtube._token_cache["data"]["expires_at"] = 0
    monkeypatch.setattr(youtube, "_http", lambda *a, **k: youtube._Http(400, {}, b'{"error": "invalid_grant"}'))
    with pytest.raises(UserError, match="expiré"):
        youtube.access_token()
    assert not youtube.status()["connected"]


# --------------------------------------------------------------------------- envoi

def test_envoi_reprenable_avec_coupure(yt, monkeypatch):
    fake = FakeGoogle()
    monkeypatch.setattr(youtube, "_http", fake)
    monkeypatch.setattr(youtube, "CHUNK", 256 * 1024)
    _connect(fake)
    video = paths.OUT_DIR / "clip.mp4"
    data = bytes(range(256)) * 2500                          # 640 000 octets : 3 morceaux
    video.write_bytes(data)
    steps = []
    res = youtube.upload(video, youtube.normalize_meta({**META, "privacy": "public", "notify": False}),
                         progress=lambda f, msg: steps.append((f, msg)))
    assert res["id"] == "vid123" and bytes(fake.received) == data
    assert fake.meta["snippet"]["title"] == "Ma vidéo" and fake.query["notifySubscribers"] == ["false"]
    assert any("reprise" in m for _f, m in steps) and steps[-1][0] == 1.0

    fake2 = FakeGoogle(fail_once=False)
    monkeypatch.setattr(youtube, "_http", fake2)
    with pytest.raises(UserError, match="annulée"):
        youtube.upload(video, youtube.normalize_meta(META), cancelled=lambda: True)


def test_erreurs_de_youtube(yt):
    r = youtube._Http(403, {}, json.dumps({"error": {"code": 403, "message": "quota",
                                                     "errors": [{"reason": "quotaExceeded"}]}}).encode())
    assert "quota" in youtube._api_error(r).problem
    r = youtube._Http(403, {}, json.dumps({"error": {"code": 403, "message": "x", "errors": [{"reason": "forbidden"}]}}).encode())
    assert "téléphone" in youtube._api_error(r, "thumbnail").fix
    r = youtube._Http(401, {}, b"{}")
    assert "expiré" in youtube._api_error(r).problem


# --------------------------------------------------------------------------- page et adresses

@pytest.fixture
def client(yt):
    app = FastAPI()
    app.include_router(youtube.router())
    return TestClient(app, base_url="http://127.0.0.1:7860")


@pytest.mark.parametrize("edition", ["libre", "pro"])
def test_page_dans_les_deux_editions(client, monkeypatch, edition):
    from core import edition as ed
    monkeypatch.setattr(ed, "edition", lambda: edition)
    monkeypatch.setattr(ed, "is_pro", lambda: edition == "pro")
    r = client.get("/publier?lang=it")
    assert r.status_code == 200 and 'lang="it"' in r.text and "Pubblica su YouTube" in r.text
    st = client.get("/api/youtube/etat").json()
    assert st["client"] is False and len(st["categories"]) == 15


def test_adresses_publication(client, monkeypatch):
    fake = FakeGoogle(fail_once=False)
    monkeypatch.setattr(youtube, "_http", fake)
    opened = []
    monkeypatch.setattr("webbrowser.open", lambda url: opened.append(url))
    video = paths.OUT_DIR / "editeur" / "mon_montage_20261205_101500.mp4"
    video.parent.mkdir()
    video.write_bytes(b"\0" * 5000)
    thumb = paths.OUT_DIR / "miniature.jpg"
    thumb.write_bytes(b"\xff\xd8" + b"\0" * 1000)
    (paths.OUT_DIR / "lourde.png").write_bytes(b"\0" * (youtube.THUMB_MAX + 1))

    f = client.get("/api/youtube/fichiers").json()
    assert [v["title"] for v in f["videos"]] == ["mon montage"]
    assert {i["name"]: i["too_big"] for i in f["images"]} == {"miniature.jpg": False, "lourde.png": True}

    body = {**META, "video": str(video), "thumbnail": str(thumb), "privacy": "public"}
    r = client.post("/api/youtube/publier", json=body)
    assert r.status_code == 400 and "connecté" in r.json()["detail"]
    assert client.post("/api/youtube/connexion").status_code == 400          # pas de fichier client
    assert client.post("/api/youtube/client", json={"web": {}}).status_code == 400
    assert client.post("/api/youtube/client", json=CLIENT).json()["client"] is True
    url = client.post("/api/youtube/connexion").json()["url"]
    assert opened == [url]                                                  # navigateur par défaut
    youtube.stop_login()
    _connect(fake)

    assert client.post("/api/youtube/publier", json={**body, "video": str(ROOT / "app.py")}).status_code == 403
    assert client.post("/api/youtube/publier", json={**body, "thumbnail": str(paths.OUT_DIR / "lourde.png")}).status_code == 400
    jid = client.post("/api/youtube/publier", json=body).json()["id"]
    for _ in range(100):
        st = client.get(f"/api/youtube/publier/{jid}").json()
        if st["state"] != "en cours":
            break
        time.sleep(0.05)
    assert st["state"] == "fini", st
    assert st["url"] == "https://youtu.be/vid123" and fake.thumb == ("vid123", "image/jpeg", 1002)
    assert "warning" not in st

    h = client.get("/api/youtube/historique").json()["items"]
    assert h[0]["id"] == "vid123" and h[0]["fichier"] == video.name
    info = client.get("/api/youtube/info", params={"path": str(video)}).json()
    assert info["published"]["id"] == "vid123"
    assert client.get("/api/youtube/fichier", params={"path": str(thumb)}).status_code == 200
    assert client.post("/api/youtube/deconnexion").json()["connected"] is False


def test_projet_non_valide_garde_la_video_privee(client, monkeypatch):
    class Locked(FakeGoogle):
        def __call__(self, method, url, data=None, headers=None, timeout=60):
            r = super().__call__(method, url, data, headers, timeout)
            if r.status == 200 and b"vid123" in r.body:
                return youtube._Http(200, {}, b'{"id": "vid123", "status": {"privacyStatus": "private"}}')
            return r

    monkeypatch.setattr(youtube, "_http", Locked(fail_once=False))
    _connect(None)
    video = paths.OUT_DIR / "a.mp4"
    video.write_bytes(b"\0" * 100)
    jid = client.post("/api/youtube/publier", json={**META, "video": str(video), "privacy": "public"}).json()["id"]
    for _ in range(100):
        st = client.get(f"/api/youtube/publier/{jid}").json()
        if st["state"] != "en cours":
            break
        time.sleep(0.05)
    assert st["state"] == "fini" and "privé" in st["warning"]


def test_editeur_propose_la_publication():
    js = (ROOT / "editeur" / "editeur.js").read_text(encoding="utf-8")
    assert "/publier?video=" in js and f"API_VERSION = {editor.API_VERSION}" in js
