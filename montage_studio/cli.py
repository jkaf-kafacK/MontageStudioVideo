"""FilCutPush en ligne de commande (pratique pour automatiser).

Exemples :
  python cli.py rendu projets/mon_projet.json -o sorties/final.mp4
  python cli.py serie templates/short_storytelling.json exemples/serie_storytelling.csv --base D:/chaine --sortie sorties/lot1
  python cli.py dossier templates/short_clip_parle.json D:/rushs --duree 59 --sortie sorties/clips
  python cli.py classement exemples/classement_exemple.json -o sorties/top5.mp4 --qualite aperçu
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from core import batch
from core.render import load_project, merge_defaults, render_project


def bar(frac: float, msg: str) -> None:
    n = int(frac * 30)
    sys.stdout.write(f"\r[{'█' * n}{'·' * (30 - n)}] {frac * 100:5.1f}%  {msg[:60]:<60}")
    sys.stdout.flush()


class AideEnFrancais(argparse.HelpFormatter):
    """Aide en français (argparse écrit « usage: » en anglais)."""

    def add_usage(self, usage, actions, groups, prefix=None):
        return super().add_usage(usage, actions, groups, prefix or "utilisation : ")


def classement(a: argparse.Namespace) -> None:
    """Short « Top N » : description JSON -> vidéo (voir core/ranking.py)."""
    from core import errors, paths, ranking

    try:   # messages d'erreur (sortie d'erreur) en UTF-8, comme le reste de l'affichage
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    fichier = Path(a.fichier)
    try:
        spec = ranking.normaliser(json.loads(fichier.read_text(encoding="utf-8")), base=fichier.resolve().parent)
        if a.melanger:
            spec = ranking.melanger(spec)
        out = a.sortie or str(paths.OUT_DIR / f"{fichier.stem}.mp4")
        res = ranking.rendre(spec, out, progression=bar, qualite=a.qualite)
    except json.JSONDecodeError as e:
        sys.exit("\n" + errors.user_message(e, html=False))
    except (ValueError, FileNotFoundError) as e:    # erreur de saisie : le message dit déjà quoi corriger
        sys.exit(f"\n❌ {e}")
    except Exception as e:
        sys.exit("\n" + errors.user_message(e, html=False))
    print(f"\n✅ {res['video']} ({res['duration']:.1f} s, en {res['seconds']:.0f} s)\n{res['log']}")


def regles(a) -> None:
    """Commande « regles » : vidéo à partir d'un fichier de règles, ou fichier d'exemple à compléter."""
    from core import regles_montage as rm
    if a.exemple:
        print(f"✅ règles écrites : {rm.save(rm.DEFAUT, a.exemple)}  (complète « bande.image » et « fond »)")
        return
    if not a.fichier:
        raise SystemExit("indique un fichier de règles, ou --exemple FICHIER pour en écrire un")
    r = rm.load(a.fichier)
    if a.bande:
        r["bande"]["image"] = a.bande
    if a.fond:
        r["fond"]["image"] = a.fond
    out = a.sortie or f"sorties/{Path(a.fichier).stem}.mp4"
    res = rm.render(r, out, progress=bar)
    print(f"\n✅ {res['video']}\n   {res['log']}")


def main() -> None:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    ap = argparse.ArgumentParser(description="FilCutPush (ligne de commande)")
    sub = ap.add_subparsers(dest="cmd", required=True)

    r = sub.add_parser("rendu", help="rendre un projet JSON")
    r.add_argument("projet")
    r.add_argument("-o", "--sortie", default=None)
    r.add_argument("--qualite", choices=["aperçu", "standard", "haute"], default=None)

    s = sub.add_parser("serie", help="une vidéo par ligne d'un CSV")
    s.add_argument("modele")
    s.add_argument("csv")
    s.add_argument("--base", default=None, help="dossier de base des chemins (défaut : dossier du CSV)")
    s.add_argument("--sortie", default="sorties/serie")
    s.add_argument("--qualite", choices=["aperçu", "standard", "haute"], default="haute")

    d = sub.add_parser("dossier", help="une vidéo par fichier d'un dossier")
    d.add_argument("modele")
    d.add_argument("dossier")
    d.add_argument("--duree", type=float, default=59)
    d.add_argument("--titre-nom", action="store_true", help="titre = nom du fichier")
    d.add_argument("--sortie", default="sorties/dossier")
    d.add_argument("--qualite", choices=["aperçu", "standard", "haute"], default="haute")

    v = sub.add_parser("voix", help="créer une voix off (Piper gratuit ou ElevenLabs)")
    v.add_argument("texte", help="texte, ou chemin d'un fichier .txt (scènes séparées par ---)")
    v.add_argument("--moteur", choices=["piper", "elevenlabs"], default="piper")
    v.add_argument("--voix", default="Pierre — homme, français", help="nom Piper ou voice_id ElevenLabs")
    v.add_argument("--modele", default="eleven_multilingual_v2", help="ElevenLabs : modèle")
    v.add_argument("--vitesse", type=float, default=1.0)
    v.add_argument("--hauteur", type=float, default=0.0, help="Piper : demi-tons (ex. -2 = plus grave)")
    v.add_argument("--nom", default="voix")
    v.add_argument("--sortie", default="sorties/voix")
    sub.add_parser("voix-liste", help="lister les voix disponibles")

    c = sub.add_parser("classement", help="Short « Top N » à partir d'un classement JSON", add_help=False,
                       formatter_class=AideEnFrancais,
                       description="Rend un Short 9:16 « Top N » à partir d'une description JSON "
                                   "(voir exemples/classement_exemple.json). Les chemins des clips sont relatifs "
                                   "au dossier du fichier JSON.")
    c._positionals.title, c._optionals.title = "arguments", "options"
    c.add_argument("-h", "--help", action="help", help="afficher cette aide et quitter")
    c.add_argument("fichier", help="description du classement (JSON)")
    c.add_argument("-o", "--sortie", default=None,
                   help="vidéo MP4 à créer (défaut : dossier « sorties », même nom que le fichier JSON)")
    c.add_argument("--qualite", choices=["aperçu", "standard", "haute"], default="haute",
                   help="aperçu (rapide, demi-résolution), standard ou haute (défaut : haute)")
    c.add_argument("--melanger", action="store_true", help="passer les clips dans un ordre au hasard")

    g = sub.add_parser("regles", help="montage décrit par un fichier de règles JSON (cartes en cascade, défilement)")
    g.add_argument("fichier", nargs="?", default=None, help="fichier de règles (voir templates/regles/)")
    g.add_argument("-o", "--sortie", default=None, help="vidéo MP4 à créer (défaut : sorties/<nom du fichier>.mp4)")
    g.add_argument("--bande", default=None, help="remplace « bande.image » (la longue image des cartes)")
    g.add_argument("--fond", default=None, help="remplace « fond.image »")
    g.add_argument("--exemple", default=None, metavar="FICHIER", help="écrire un fichier de règles à compléter")

    a = ap.parse_args()
    if a.cmd == "regles":
        regles(a)
        return
    if a.cmd == "classement":
        classement(a)
        return
    if a.cmd in ("voix", "voix-liste"):
        from core import voice
        if a.cmd == "voix-liste":
            print("Gratuit, local (Kokoro ★, Piper) :")
            for nom, (_m, _s, lic) in voice.PIPER_VOICES.items():
                print(f"  {nom}   [{lic}]")
            try:
                print("ElevenLabs :", *(f"{n}  ->  {i}" for n, i in voice.eleven_voices()), sep="\n  ")
            except Exception as e:
                print(f"ElevenLabs : {e}")
            return
        txt = Path(a.texte).read_text(encoding="utf-8") if Path(a.texte).is_file() else a.texte
        res = voice.generate(txt, a.sortie, name=a.nom, provider=a.moteur, voice=a.voix,
                             model=a.modele, speed=a.vitesse, pitch=a.hauteur)
        print(f"✅ {res['audio']}  ({sum(res['durations']):.1f} s)\n   sous-titres : {res['srt']}")
        return
    if a.cmd == "rendu":
        proj = load_project(a.projet)
        out = a.sortie or f"sorties/{proj.get('name', 'video')}.mp4"
        res = render_project(proj, out, progress=bar, quality=a.qualite)
        print(f"\n✅ {res['video']} ({res['duration']:.1f} s, en {res['seconds']:.0f} s)\n{res['log']}")
    else:
        tpl = merge_defaults(json.loads(Path(a.modele).read_text(encoding="utf-8")))
        if a.cmd == "serie":
            rows = batch.read_csv(a.csv)
            base = a.base or str(Path(a.csv).resolve().parent)
        else:
            rows = batch.folder_rows(a.dossier, a.duree, a.titre_nom)
            base = a.dossier
        files, log = batch.run_batch(tpl, rows, base, a.sortie, quality=a.qualite, progress=bar)
        print("\n" + log)


if __name__ == "__main__":
    main()
