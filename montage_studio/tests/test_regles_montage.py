"""Règles de montage JSON (core/regles_montage.py) : fichier de règles, découpe de la bande, minutage, rendu."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from core import ff, paths, regles_montage as rm  # noqa: E402

FOND = (14, 17, 37)


def bande(path: Path, n: int = 5, w: int = 300, h: int = 180, gap: int = 20) -> tuple[Path, list[int]]:
    """Bande de test : n cartes de couleurs différentes, séparées par des bandes de fond (une avec un trait fin)."""
    W = n * w + (n + 1) * gap
    im = Image.new("RGB", (W, h), FOND)
    d = ImageDraw.Draw(im)
    centres = []
    for i in range(n):
        x = gap + i * (w + gap)
        d.rectangle([x, 4, x + w - 1, h - 5], fill=(40 + 40 * i, 200 - 30 * i, 90))
        centres.append(x + w + gap // 2)
    d.line([(gap + w + gap // 2, 0), (gap + w + gap // 2, h)], fill=(60, 60, 70), width=1)   # trait fin
    im.save(path)
    return path, centres[:-1]


def test_regles_partielles_completees_par_defaut(tmp_path):
    f = tmp_path / "regles.json"
    f.write_text(json.dumps({"bande": {"image": "ep2.png"}, "defilement": {"vitesse_px_s": 120}}), encoding="utf-8")
    r = rm.load(f)
    assert r["bande"]["image"] == "ep2.png" and r["bande"]["decoupe"] == "auto"
    assert r["defilement"]["vitesse_px_s"] == 120 and r["defilement"]["mise_en_route"] == 0.3
    assert r["apparition"]["intervalle"] == 1.27                       # valeur mesurée sur video111
    rm.save(r, tmp_path / "copie.json")
    assert rm.load(tmp_path / "copie.json") == r                       # aller-retour sans perte
    fourni = rm.load(paths.SHIPPED_TEMPLATES / "regles" / "cartes_defilement.json")
    assert fourni == rm.check(rm.merge(rm.DEFAUT, {}))


@pytest.mark.parametrize("faux, message", [({"apparition": {"intervalle": 0}}, "intervalle"),
                                           ({"apparition": {"bandeau_milieu": {"zone": [0.6, 0.4]}}}, "zone"),
                                           ({"defilement": {"vitesse_px_s": -5}}, "vitesse"),
                                           ({"format": {"largeur": 50}}, "format")])
def test_valeurs_impossibles_refusees(tmp_path, faux, message):
    f = tmp_path / "r.json"
    f.write_text(json.dumps(faux), encoding="utf-8")
    with pytest.raises(ValueError, match=message):
        rm.load(f)


def test_decoupe_automatique_de_la_bande(tmp_path):
    p, attendu = bande(tmp_path / "b.png")
    cuts = rm.detect_cuts(Image.open(p))
    assert cuts[0] == 0 and cuts[-1] == Image.open(p).width and len(cuts) == 6     # 5 cartes
    assert all(abs(c - e) <= 2 for c, e in zip(cuts[1:-1], attendu))             # au milieu des bandes de fond


def test_minutage_par_defaut_comme_video111():
    cuts = [0, 560, 1080, 1597, 2115, 6165]
    pl = rm.plan(rm.DEFAUT, 6165, cuts)
    assert pl["first"] == [0, 1, 2, 3]                                          # cartes visibles au départ
    assert pl["starts"] == pytest.approx([4.47, 5.74, 7.01, 8.28])
    assert pl["t_scroll"] == pytest.approx(8.28 + 1.05 + 2.17)
    assert pl["total"] == pytest.approx(pl["t_end"] + 2.5)
    assert rm.scroll_offset(0, 4245, rm.DEFAUT["defilement"]) == 0
    assert rm.scroll_offset(1e6, 4245, rm.DEFAUT["defilement"]) == 4245
    v = rm.scroll_offset(10.1, 4245, rm.DEFAUT["defilement"]) - rm.scroll_offset(10, 4245, rm.DEFAUT["defilement"])
    assert v == pytest.approx(9.8, abs=0.01)                                    # 98 px/s


def test_rendu_depuis_des_regles(tmp_path):
    p, _ = bande(tmp_path / "b.png", n=6)
    r = rm.merge(rm.DEFAUT, {
        "format": {"largeur": 320, "hauteur": 180, "images_par_seconde": 10},
        "fond": {"couleur": "#203040"}, "bande": {"image": str(p), "premier_panneau_intro": False},
        "apparition": {"debut": 0.2, "intervalle": 0.3, "duree": 0.4}, "pause_avant_defilement": 0.1,
        "defilement": {"vitesse_px_s": 600}, "fin": {"pause": 0.4, "fondu_au_noir": 0.0}, "son": {"effet": ""}})
    res = rm.render(r, tmp_path / "v.mp4")
    assert res["cartes"] == 6 and Path(res["video"]).exists()
    assert ff.probe(res["video"]).duration == pytest.approx(res["duree"], abs=0.25)

    def image(t):
        raw = subprocess.run([ff.ffmpeg_exe(), "-loglevel", "error", "-ss", str(t), "-i", res["video"], "-frames:v",
                              "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
        return np.frombuffer(raw, np.uint8).reshape(180, 320, 3).astype(int)
    debut, fin = image(0.05), image(res["duree"] - 0.1)
    assert np.abs(debut - [0x20, 0x30, 0x40]).mean() < 12                      # le fond seul au début
    derniere = np.asarray(Image.open(p).convert("RGB")).astype(int)[:, -150]     # bande déjà à 180 px de haut
    assert np.abs(fin[:, -150] - derniere).mean() < 25                         # la bande est allée jusqu'au bout


def test_commande_exemple(tmp_path):
    out = tmp_path / "mes_regles.json"
    res = subprocess.run([sys.executable, "cli.py", "regles", "--exemple", str(out)], cwd=ROOT, capture_output=True,
                         text=True, encoding="utf-8")
    assert res.returncode == 0, res.stderr
    assert json.loads(out.read_text(encoding="utf-8"))["apparition"]["debut"] == 4.47


def test_page_bande_defilante_enregistrer_puis_charger(tmp_path, monkeypatch):
    """Créer → Bande défilante : les réglages deviennent des règles, s'enregistrent et se rechargent à l'identique."""
    import app
    monkeypatch.setattr(rm, "DIR", tmp_path / "regles")
    p, _ = bande(tmp_path / "b.png")
    vals = [d for _k, d in app.SB_FIELDS]
    vals[1], vals[4] = 0.9, 150.0                                              # une carte toutes les 0,9 s, 150 px/s
    ui = [str(p), None, 1.0, 0.9, "9:16 (1080 × 1920)", True, 0.4, 0.55, *vals]
    r = app.strip_rules(*ui)
    assert r["format"]["largeur"] == 1080 and r["format"]["hauteur"] == 1920
    assert r["apparition"]["intervalle"] == 0.9 and r["defilement"]["vitesse_px_s"] == 150
    assert r["apparition"]["bandeau_milieu"]["zone"] == [0.4, 0.55] and r["son"]["effet"] == "whoosh"
    menu, fichier = app.strip_save("Mon épisode", *ui)
    assert Path(fichier).parent == tmp_path / "regles" and Path(fichier).exists()
    charge = app.strip_load(fichier)
    assert charge[0] == str(p) and charge[4] == "9:16 (1080 × 1920)"
    valeurs = [v["value"] if isinstance(v, dict) else v for v in charge[8:-1]]   # projets : liste mise à jour
    assert valeurs == vals and charge[-1] == Path(fichier).stem
    assert any(path == fichier for _lbl, path in app.strip_rules_files())


# --------------------------------------------------------------------------- tous les réglages (fond qui bouge, effets,
# musique, aperçu) : éteints par défaut, chacun réglable depuis la page et le fichier de règles

def _video(path: Path, couleurs: list[str], d: float = 0.5, w: int = 160, h: int = 90) -> Path:
    """Petite vidéo : une couleur unie par morceau de d secondes."""
    args = []
    for c in couleurs:
        args += ["-f", "lavfi", "-i", f"color=c={c}:s={w}x{h}:r=10:d={d}"]
    filt = "".join(f"[{i}:v]" for i in range(len(couleurs))) + f"concat=n={len(couleurs)}:v=1:a=0[v]"
    subprocess.run([ff.ffmpeg_exe(), "-y", "-loglevel", "error", *args, "-filter_complex", filt, "-map", "[v]",
                    "-pix_fmt", "yuv420p", str(path)], check=True)
    return path


def _son(path: Path, d: float = 6.0, hz: int = 440) -> Path:
    subprocess.run([ff.ffmpeg_exe(), "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"sine=f={hz}:d={d}",
                    "-ac", "2", str(path)], check=True)
    return path


def test_nouvelles_options_eteintes_par_defaut_et_verifiees(tmp_path):
    d = rm.DEFAUT
    assert d["fond"]["video_animee"] is False and d["fond"]["changement"]["image"] == ""
    assert d["fond"]["zoom_lent"] == 0 and d["fond"]["assombrir"] == 0 and d["fond"]["flou"] == 0
    assert d["apparition"]["zoom_premiere"]["actif"] is False and d["apparition"]["effet_cartes"]["effet"] == "aucun"
    assert d["apparition"]["bandeau_milieu"]["depuis"] == "gauche" and d["son"]["musique"]["fichier"] == ""
    assert d["ouverture"]["fondu_depuis_noir"] == 0
    for faux, message in [({"apparition": {"effet_cartes": {"effet": "explosion"}}}, "effet_cartes"),
                          ({"apparition": {"effet_cartes": {"liste": ["zoom", "x"]}}}, "effet_cartes"),
                          ({"apparition": {"bandeau_milieu": {"depuis": "haut"}}}, "depuis"),
                          ({"apparition": {"zoom_premiere": {"echelle": 0}}}, "echelle"),
                          ({"son": {"effet": "tonnerre"}}, "son.effet")]:
        f = tmp_path / "r.json"
        f.write_text(json.dumps(faux), encoding="utf-8")
        with pytest.raises(ValueError, match=message):
            rm.load(f)


def test_effets_des_cartes_et_zoom_de_la_premiere():
    r = rm.merge(rm.DEFAUT, {"apparition": {"effet_cartes": {"effet": "aléatoire", "liste": ["zoom", "rebond"],
                                                             "graine": 3}}})
    tirage = rm.card_effects(r, 12)
    assert set(tirage) <= {"zoom", "rebond"} and len(set(tirage)) == 2
    assert rm.card_effects(r, 12) == tirage                                   # même numéro : mêmes effets
    r["apparition"]["effet_cartes"]["graine"] = 4
    assert rm.card_effects(r, 12) != tirage
    assert rm.card_effects(rm.DEFAUT, 3) == ["aucun"] * 3

    W, H = 1920, 1080
    mv = lambda e, s, rr=r, first=False: rm.motion(e, s, rr, first, W, H)   # noqa: E731
    assert mv("aucun", 0.0) == {"echelle": 1.0, "angle": 0.0, "dx": 0.0, "dy": 0.0, "flash": 0.0}
    assert mv("zoom", 0.0)["echelle"] == pytest.approx(1.35) and mv("zoom", 0.5)["echelle"] == pytest.approx(1)
    assert mv("rebond", 0.0)["dy"] < -300 and mv("rebond", 0.5)["dy"] == pytest.approx(0)
    assert mv("rotation", 0.0)["angle"] == pytest.approx(20) and mv("rotation", 0.5)["angle"] == pytest.approx(0)
    assert mv("flash", 0.0)["flash"] == pytest.approx(0.9) and mv("flash", 0.4)["flash"] == 0
    assert mv("glissement", 0.0)["dx"] == pytest.approx(-960)                 # arrive par la gauche…
    droite = rm.merge(r, {"apparition": {"bandeau_milieu": {"depuis": "droite"}}})
    assert mv("glissement", 0.0, droite)["dx"] == pytest.approx(960)          # … ou par la droite
    z = rm.merge(r, {"apparition": {"zoom_premiere": {"actif": True, "echelle": 1.6, "duree": 0.8}}})
    assert mv("rebond", 0.0, z, True)["echelle"] == pytest.approx(1.6)        # 1re carte : le zoom remplace l'effet
    assert mv("rebond", 0.8, z, True)["echelle"] == pytest.approx(1.0)
    assert mv("rebond", 0.0, z, False)["dy"] < 0


def test_bandeau_du_milieu_par_la_droite_et_pose_transformee():
    panel = np.full((100, 200, 3), 200, np.float32)
    a = rm.merge(rm.DEFAUT, {})["apparition"]
    _img, al = rm.entry_layer(panel, 0.03, a)
    y = int(0.47 * 100)
    assert al[y, 5] > 0 and al[y, 195] == 0                                    # par la gauche : bord droit vide
    a["bandeau_milieu"]["depuis"] = "droite"
    _img, al = rm.entry_layer(panel, 0.03, a)
    assert al[y, 5] == 0 and al[y, 195] > 0                                    # par la droite : bord gauche vide
    img, al = rm.transform(panel, np.ones((100, 200), np.float32), 1.5, 0)
    assert al.shape == (150, 300) and img.shape == (150, 300, 3)
    img, al = rm.transform(panel, np.ones((100, 200), np.float32), 1.0, 30)
    assert al.shape[0] > 100 and al[0, 0] == 0                                 # tournée : coins transparents
    frame = np.zeros((50, 50, 3), np.float32)
    rm.blend(frame, np.full((20, 20, 3), 100, np.float32), np.ones((20, 20), np.float32), 40, -10)
    assert frame[0, 45, 0] == 100 and frame[15, 45, 0] == 0 and frame[0, 35, 0] == 0   # coupée aux bords


def test_fond_qui_joue_second_fond_zoom_et_assombri(tmp_path):
    rouge_bleu = _video(tmp_path / "rb.mp4", ["red", "blue"])
    r = rm.merge(rm.DEFAUT, {"format": {"images_par_seconde": 10},
                             "fond": {"depuis_video": {"fichier": str(rouge_bleu), "temps": 0, "garder_hauteur": 1},
                                      "video_animee": True, "boucle": False}})
    f = rm.Fond(r, 64, 36, 2.0)
    try:
        assert not f.static
        debut, fin = f.at(0.1)[18, 32], f.at(0.8)[18, 32]
        assert debut[0] > 180 and debut[2] < 80 and fin[2] > 180 and fin[0] < 80   # la vidéo joue : rouge puis bleu
        assert f.at(5.0)[18, 32][2] > 180                                          # trop courte : dernière image
    finally:
        f.close()
    vert = tmp_path / "vert.png"
    Image.new("RGB", (64, 36), (0, 200, 0)).save(vert)
    r = rm.merge(rm.DEFAUT, {"fond": {"couleur": "#C80000", "assombrir": 0.5,
                                      "changement": {"image": str(vert), "a": 1.0, "fondu": 1.0}}})
    f = rm.Fond(r, 64, 36, 4.0)
    assert f.at(0.5)[0, 0] == pytest.approx([100, 0, 0])                      # couleur assombrie de moitié
    milieu = f.at(1.5)[0, 0]
    assert 20 < milieu[0] < 80 and 20 < milieu[1] < 80                        # fondu entre les deux fonds
    assert f.at(2.5)[0, 0] == pytest.approx([0, 100, 0])
    damier = tmp_path / "damier.png"
    im = Image.new("RGB", (64, 36), (0, 0, 0))
    ImageDraw.Draw(im).rectangle([24, 0, 39, 35], fill=(255, 255, 255))      # bande blanche de 16 px au centre
    im.save(damier)
    f = rm.Fond(rm.merge(rm.DEFAUT, {"fond": {"image": str(damier), "zoom_lent": 0.5}}), 64, 36, 2.0)
    assert not f.static
    large = lambda img: int((img[18, :, 0] > 128).sum())                      # noqa: E731
    assert large(f.at(0)) == 16 and large(f.at(2.0)) == pytest.approx(24, abs=2)   # grossit de 50 % au centre


def test_musique_de_fond_avec_montee_et_fondu(tmp_path):
    r = rm.merge(rm.DEFAUT, {"son": {"effet": "", "musique": {"fichier": str(_son(tmp_path / "m.wav")),
                                                              "volume": 1.0, "debut": 1.0, "fondu_entree": 2.0,
                                                              "fondu_sortie": 1.0}}})
    a = rm.soundtrack(r, [], 5.0)
    rms = lambda t0, t1: float(np.sqrt((a[int(t0 * rm.RATE):int(t1 * rm.RATE)] ** 2).mean()))   # noqa: E731
    assert a.ndim == 2 and a.shape[1] == 2                                     # stéréo
    assert rms(0, 0.9) == 0                                                    # avant le début de la musique
    assert 0 < rms(1.0, 1.4) < 0.5 * rms(3.2, 3.8)                             # montée progressive
    assert rms(4.6, 4.95) < 0.5 * rms(3.2, 3.8) and rms(5.0, 5.5) == 0         # fondu calé sur la fin
    w = rm.merge(rm.DEFAUT, {"son": {"volume": 1.0, "avance": 0.0}})
    b = rm.soundtrack(w, [1.0], 3.0)
    assert np.abs(b[:int(0.99 * rm.RATE)]).max() == 0 and np.abs(b[int(1.0 * rm.RATE):]).max() > 0.05


def _rythme(path: Path, d: float = 4.37, bar: float = 1.0) -> Path:
    """Musique de test : un coup par temps (4 par mesure, le 1er plus fort), montée sur la 1re seconde, coupée en
    pleine mesure (comme une vraie musique qui s'arrête net)."""
    import wave
    sr = rm.RATE
    t = np.arange(int(d * sr)) / sr
    x = np.zeros_like(t)
    for k in range(int(d / bar * 4) + 1):
        t0 = k * bar / 4
        m = t >= t0
        x[m] += (1.0 if k % 4 == 0 else 0.4) * np.sin(2 * np.pi * 220 * (t[m] - t0)) * np.exp(-(t[m] - t0) * 18)
    x *= np.clip(t / 1.0, 0, 1) * 0.5
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((np.repeat(x[:, None], 2, axis=1) * 32767).astype(np.int16).tobytes())
    return path


def test_musique_courte_rejouee_en_boucle_sans_coupure(tmp_path):
    son = _rythme(tmp_path / "r.wav")
    musique = {"fichier": str(son), "volume": 1.0, "fondu_entree": 0.0, "fondu_sortie": 0.0}
    a = rm.soundtrack(rm.merge(rm.DEFAUT, {"son": {"effet": "", "musique": musique}}), [], 14.0)[:, 0]
    fen = int(0.25 * rm.RATE)                                                  # un temps par fenêtre
    env = np.sqrt((a[:len(a) // fen * fen].reshape(-1, fen) ** 2).mean(axis=1))
    assert env[6:54].min() > 0.5 * np.median(env[6:54])                       # aucun trou jusqu'à la fin
    # temps forts (1er temps de chaque mesure) : toujours espacés d'une mesure, raccords compris
    fin = int(0.005 * rm.RATE)
    e5 = np.sqrt((a[:len(a) // fin * fin].reshape(-1, fin) ** 2).mean(axis=1))
    pics = [i for i in range(1, len(e5) - 1) if e5[i] > 0.7 * e5[300:2700].max() and e5[i] >= e5[i - 1]
            and e5[i] > e5[i + 1] and (i == 0 or e5[i - 1] < 0.7 * e5[300:2700].max())]
    ecarts = np.diff(np.array(pics) * 0.005)
    assert len(pics) >= 12 and np.abs(ecarts - 1.0).max() < 0.02, ecarts
    # sans boucle : la musique s'arrête à la fin du fichier
    b = rm.soundtrack(rm.merge(rm.DEFAUT, {"son": {"effet": "", "musique": {**musique, "boucle": False}}}), [], 8.0)
    assert np.abs(b[int(4.5 * rm.RATE):]).max() == 0


def test_rendu_avec_effets_musique_et_fond_qui_joue(tmp_path):
    p, _ = bande(tmp_path / "b.png", n=4)
    r = rm.merge(rm.DEFAUT, {
        "format": {"largeur": 320, "hauteur": 180, "images_par_seconde": 10},
        "fond": {"depuis_video": {"fichier": str(_video(tmp_path / "f.mp4", ["red", "blue"], d=1.5)), "temps": 0,
                                  "garder_hauteur": 1}, "video_animee": True},
        "bande": {"image": str(p), "premier_panneau_intro": False},
        "apparition": {"debut": 0.5, "intervalle": 0.3, "duree": 0.4,
                       "zoom_premiere": {"actif": True, "echelle": 1.8, "duree": 0.6},
                       "effet_cartes": {"effet": "aléatoire", "duree": 0.4}},
        "pause_avant_defilement": 0.1, "defilement": {"vitesse_px_s": 600},
        "ouverture": {"fondu_depuis_noir": 0.3}, "fin": {"pause": 0.3, "fondu_au_noir": 0.0},
        "son": {"musique": {"fichier": str(_son(tmp_path / "m.wav")), "fondu_entree": 0.5}}})
    res = rm.render(r, tmp_path / "v.mp4")
    info = ff.probe(res["video"])
    assert info.has_audio and info.duration == pytest.approx(res["duree"], abs=0.25)
    assert "effets" in res["log"] and "musique" in res["log"]
    raw = subprocess.run([ff.ffmpeg_exe(), "-loglevel", "error", "-i", res["video"], "-frames:v", "1", "-f", "rawvideo",
                          "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    assert np.frombuffer(raw, np.uint8).reshape(180, 320, 3).mean() < 10         # fondu depuis le noir


def test_apercu_rapide_garde_le_minutage():
    r = rm.merge(rm.DEFAUT, {"fond": {"flou": 12}})
    a = rm.apercu(r)
    assert (a["format"]["largeur"], a["format"]["hauteur"], a["format"]["images_par_seconde"]) == (640, 360, 15)
    assert a["defilement"]["vitesse_px_s"] == pytest.approx(98 / 3)            # même durée de défilement
    assert a["apparition"]["bandeau_milieu"]["flou_px"] == pytest.approx(28 / 3) and a["fond"]["flou"] == pytest.approx(4)
    assert a["apparition"]["debut"] == r["apparition"]["debut"] and r["format"]["hauteur"] == 1080   # règles intactes


def test_page_bande_defilante_tous_les_reglages(tmp_path, monkeypatch):
    """Chaque clé des règles a son réglage sur la page ; les nouvelles valeurs s'enregistrent et se rechargent."""
    import app
    monkeypatch.setattr(rm, "DIR", tmp_path / "regles")
    feuilles = []

    def walk(d, pre=""):
        for k, v in d.items():
            if isinstance(v, dict):
                walk(v, f"{pre}{k}.")
            elif isinstance(v, list) and v and isinstance(v[0], dict):
                for i, x in enumerate(v):
                    walk(x, f"{pre}{k}.{i}.")
            else:
                feuilles.append(pre + k)
    walk(rm.DEFAUT)
    speciales = {"version", "nom", "description", "format.largeur", "format.hauteur", "fond.image",
                 "fond.depuis_video.fichier", "fond.depuis_video.temps", "fond.depuis_video.garder_hauteur",
                 "bande.image", "son.effet", "apparition.bandeau_milieu.zone"}
    cascade = {f"apparition.cascade_bas.{i}.zone" for i in range(3)}
    assert set(feuilles) - speciales - cascade == set(app.SB_KEYS) - {k for k in app.SB_KEYS if ".zone." in k}

    p, _ = bande(tmp_path / "b.png")
    musique = _son(tmp_path / "m.wav", d=1)
    vals = dict(app.SB_FIELDS)
    vals.update({"bande.decoupe": "320, 640", "apparition.bandeau_milieu.depuis": "droite",
                 "apparition.effet_cartes.effet": "aléatoire", "apparition.effet_cartes.liste": ["flash", "zoom"],
                 "apparition.zoom_premiere.actif": True, "son.musique.fichier": str(musique),
                 "apparition.cascade_bas.1.debut": 0.4, "format.images_par_seconde": 25, "fond.zoom_lent": 0.1,
                 "bande.cartes": [str(p), str(musique)], "bande.ordre": "nom", "bande.espace": 20})
    ui = [str(p), None, 1.0, 0.9, "16:9 (1920 × 1080)", "pop", 0.4, 0.55, *[vals[k] for k in app.SB_KEYS]]
    r = app.strip_rules(*ui)
    assert r["bande"]["decoupe"] == [320, 640] and r["son"]["effet"] == "pop"
    assert r["apparition"]["cascade_bas"][1]["debut"] == 0.4 and r["son"]["musique"]["fichier"] == str(musique)
    assert r["apparition"]["effet_cartes"]["liste"] == ["flash", "zoom"] and r["format"]["images_par_seconde"] == 25
    assert r["bande"]["cartes"] == [str(p), str(musique)] and r["bande"]["ordre"] == "nom"
    _menu, fichier = app.strip_save("Tout", *ui)
    charge = app.strip_load(fichier)
    recharge = dict(zip(app.SB_KEYS, charge[8:-1]))
    recharge["bande.projets"] = recharge["bande.projets"]["value"]           # liste des projets mise à jour
    assert charge[5] == "pop" and recharge == vals
    with pytest.raises(Exception, match="auto"):
        app.strip_rules(*ui[:8], *[("x, y" if k == "bande.decoupe" else vals[k]) for k in app.SB_KEYS])


def test_cartes_separees_triees_par_annee_et_assemblees(tmp_path):
    noms = ["miniature_s1961_x.jpg", "miniature_Real1956_Shorts_20261202.jpg", "miniature_Real1966_y.jpg",
            "miniature_s1962_.jpg"]
    files = []
    for i, n in enumerate(noms):
        Image.new("RGB", (108, 192), (60 * i, 100, 200 - 40 * i)).save(tmp_path / n)
        files.append(str(tmp_path / n))
    assert [Path(f).name for f in rm.card_order(files)] == [noms[1], noms[0], noms[3], noms[2]]   # 1956…1966
    assert rm.card_order(files, "tel_quel") == files
    assert Path(rm.card_order(files, "nom")[0]).name == noms[1]                 # « miniature_Real… » d'abord
    strip, cuts = rm.build_strip({"cartes": files, "espace": 20, "couleur_espace": "#FF0000"}, 180)
    gap, w = round(20 * 180 / 1080), round(108 * 180 / 192)
    assert strip.shape == (180, 4 * (w + gap), 3)
    assert cuts == [0, *[(w + gap) * k for k in (1, 2, 3)], strip.shape[1]]  # au milieu des espaces
    assert strip[90, 0].tolist() == [255, 0, 0] and strip[90, w + gap].tolist() == [255, 0, 0]   # espaces rouges
    assert np.abs(strip[90, gap // 2 + 5] - [60, 100, 160]).max() < 6           # 1re carte : 1956

    r = rm.merge(rm.DEFAUT, {"format": {"largeur": 320, "hauteur": 180, "images_par_seconde": 10},
                             "bande": {"cartes": files, "premier_panneau_intro": False},
                             "apparition": {"debut": 0.1, "intervalle": 0.2, "duree": 0.3},
                             "pause_avant_defilement": 0.1, "defilement": {"vitesse_px_s": 600},
                             "fin": {"pause": 0.2, "fondu_au_noir": 0}, "son": {"effet": ""}})
    res = rm.render(r, tmp_path / "v.mp4")
    assert res["cartes"] == 4 and Path(res["video"]).exists()
    with pytest.raises(ValueError, match="ordre"):
        rm.check(rm.merge(r, {"bande": {"ordre": "hasard"}}))


def test_cartes_de_l_editeur_de_miniatures_modifiables(tmp_path, monkeypatch):
    """Créer → Bande défilante prend les projets de l'éditeur de miniatures (dernière carte enregistrée) ; chaque
    carte a son lien ✏️ Modifier qui ouvre le projet dans l'éditeur."""
    import app
    from core import miniature_studio as studio
    monkeypatch.setattr(studio, "WORK_DIR", tmp_path / "studio")
    studio.WORK_DIR.mkdir()
    for nom, couleur in (("Real1957 Shorts", (0, 0, 200)), ("Real1956 Shorts", (200, 0, 0)), ("s1961 Shorts", None)):
        (studio.WORK_DIR / f"{nom}.json").write_text("{}", encoding="utf-8")
        if couleur:
            Image.new("RGB", (108, 192), couleur).save(studio.card_path(nom))
    with pytest.raises(ValueError, match="s1961 Shorts"):
        rm.project_cards(["Real1956 Shorts", "s1961 Shorts"])                 # carte pas encore enregistrée
    strip, cuts = rm.build_strip({"projets": ["Real1957 Shorts", "Real1956 Shorts"], "espace": 0}, 192)
    assert strip[96, 10].tolist() == [200, 0, 0] and strip[96, 118].tolist() == [0, 0, 200]   # 1956 puis 1957
    assert app.strip_project_choices() == [("✓ Real1956 Shorts", "Real1956 Shorts"),
                                           ("✓ Real1957 Shorts", "Real1957 Shorts"), ("⚠ s1961 Shorts", "s1961 Shorts")]
    h = app.strip_projects_html(["s1961 Shorts", "Real1956 Shorts"])
    assert h.index("Real1956") < h.index("s1961")
    assert "/miniature/studio?projet=Real1956%20Shorts&amp;lang=" in h or "/miniature/studio?projet=Real1956%20Shorts&lang=" in h
    assert h.count("✏️") == 2 and "⚠" in h and app.strip_projects_html([]) == ""
    maj, html = app.strip_projects_refresh(["Real1956 Shorts", "supprimé"])
    assert maj["value"] == ["Real1956 Shorts"] and "Real1956" in html

    monkeypatch.setattr(rm, "DIR", tmp_path / "regles")
    vals = dict(app.SB_FIELDS)
    vals["bande.projets"] = ["Real1956 Shorts", "Real1957 Shorts"]
    ui = [None, None, 1.0, 1.0, "16:9 (1920 × 1080)", "", 0.4, 0.55, *[vals[k] for k in app.SB_KEYS]]
    assert app.strip_rules(*ui)["bande"]["projets"] == ["Real1956 Shorts", "Real1957 Shorts"]
    _m, fichier = app.strip_save("Projets", *ui)
    charge = dict(zip(app.SB_KEYS, app.strip_load(fichier)[8:-1]))
    assert charge["bande.projets"]["value"] == ["Real1956 Shorts", "Real1957 Shorts"]
    assert ("✓ Real1957 Shorts", "Real1957 Shorts") in charge["bande.projets"]["choices"]


def test_page_organisee_resume_des_cartes_et_zones(tmp_path, monkeypatch):
    """Page en onglets : ① dit quelles cartes seront utilisées, ③ montre les zones sur la 1re carte et le minutage."""
    import app
    from core import miniature_studio as studio
    monkeypatch.setattr(studio, "WORK_DIR", tmp_path / "studio")
    studio.WORK_DIR.mkdir()
    Image.new("RGB", (108, 192), (200, 0, 0)).save(studio.card_path("Real1956 Shorts"))
    assert "A, B" in app.strip_cards_summary(None, None, None)
    assert "longue image" in app.strip_cards_summary("b.png", [], [])
    txt = app.strip_cards_summary("b.png", ["x.png", "y.png"], ["Real1956 Shorts", "Real1957 Shorts"])
    assert txt.startswith("⚠") and "4 cartes" in txt and "1 prêt" in txt and "(C) n'est pas utilisée" in txt

    vals = dict(app.SB_FIELDS)
    vals.update({"bande.projets": ["Real1956 Shorts"], "bande.premier_panneau_intro": False})
    ui = [None, None, 1.0, 1.0, "16:9 (1920 × 1080)", "", 0.4, 0.55, *[vals[k] for k in app.SB_KEYS]]
    img, md = app.strip_zones(*ui)
    assert img.size == (405, 720)                                              # carte 9:16 montrée en 720 de haut
    milieu = np.asarray(img)[int(0.47 * 720), 200].astype(int)
    assert milieu[1] > 30                                                      # bandeau du milieu teinté de jaune
    assert "1 cartes" in md and "défilement" in md and "4.5" in md
    vide, msg = app.strip_zones(None, None, 1.0, 1.0, "16:9 (1920 × 1080)", "", 0.4, 0.55,
                                *[dict(app.SB_FIELDS)[k] for k in app.SB_KEYS])
    assert vide.size == (405, 720) and "① Cartes" in msg                       # carte type avec ses zones
    p, _ = bande(tmp_path / "b.png")                                           # C : longue image, 1re carte découpée
    img, md = app.strip_zones(str(p), None, 1.0, 1.0, "16:9 (1920 × 1080)", "", 0.4, 0.55,
                              *[dict(app.SB_FIELDS)[k] for k in app.SB_KEYS])
    assert img.size[1] == 720 and abs(img.size[0] - 330 * 4) <= 8 and "5 cartes" in md   # 1re carte : 330 px
