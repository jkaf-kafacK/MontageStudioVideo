"""Page /a-propos, ouverte par les liens « Informations » du pied de page : à propos, confidentialité, licence,
composants tiers, contact. Même présentation que la page /pro.

/a-propos/licence.txt sert le texte de la GPL (fichier LICENSE) : les fichiers de l'application ne sont pas
téléchargeables par ailleurs (voir blocked_paths dans app.py).
"""
from __future__ import annotations

import html
import time

from fastapi import APIRouter, Query
from fastapi.responses import HTMLResponse, PlainTextResponse

from . import edition
from .i18n import LANG, LANGS, _
from .paths import APP_DIR
from .version import __version__

REPO_URL = "https://github.com/jkaf-kafacK/MontageStudioVideo"
ISSUES_URL = REPO_URL + "/issues"
RELEASES_URL = REPO_URL + "/releases"

# Quand FilCutPush utilise Internet : seulement à la demande de l'utilisateur (voir core/voice.py, core/youtube.py,
# core/updates.py et les téléchargements de modèles). Gradio : statistiques coupées (GRADIO_ANALYTICS_ENABLED).
INTERNET = [
    "La voix ElevenLabs : le texte à lire est envoyé à ElevenLabs, avec ta clé API.",
    "La publication sur YouTube : la vidéo et sa miniature sont envoyées sur ta chaîne, après ta connexion à Google.",
    "Le premier téléchargement d'une voix, d'un modèle Whisper ou d'un modèle d'IA.",
    "La recherche de mises à jour, si elle est configurée.",
]


def _tiers_html() -> str:
    """Listes de composants tiers de TIERS.md en HTML, à partir de « ## Bibliothèques… » : le début du fichier
    (éditions, installateur, points à vérifier avant la vente) est destiné aux développeurs. HTML brut désactivé."""
    try:
        text = (APP_DIR / "TIERS.md").read_text(encoding="utf-8")
    except OSError:
        return ""
    start = text.find("\n## Bibliothèques")
    if start < 0:
        return ""
    text = text[start:]
    from markdown_it import MarkdownIt
    return MarkdownIt("commonmark", {"html": False}).enable("table").render(text)


def page_html(lang: str) -> str:
    e = html.escape
    pro = edition.is_pro()
    internet = "".join(f"<li>{e(_(t))}</li>" for t in INTERNET)
    if pro:
        licence = (f"<p>{e(_('FilCutPush Pro est fourni sous licence commerciale personnelle, liée à ta clé de licence.'))}"
                   f"</p><p><a href='/pro?lang={lang}'>{e(_('Gérer ma licence'))}</a></p>")
    else:
        licence = (f"<p>{e(_('FilCutPush (édition libre) est un logiciel libre, distribué sous licence GPL-3.0 ou '
                              'ultérieure : tu peux l’utiliser, l’étudier, le modifier et le partager.'))}</p>"
                   f"<p><a href='/a-propos/licence.txt' target='_blank' rel='noopener'>"
                   f"{e(_('Lire le texte de la licence'))}</a></p>")
    tiers = _tiers_html()
    tiers_card = (f'<section class="carte" id="tiers"><h2>{e(_("Composants tiers"))}</h2>'
                  f'<div class="md" lang="fr">{tiers}</div></section>') if tiers else ""   # TIERS.md : en français
    nom_edition = _("Édition Pro") if pro else _("Édition libre")
    return f"""<!doctype html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>FilCutPush · {e(_("À propos"))}</title><link rel="icon" href="/favicon.ico">
<style>
:root {{ --fond:#FBF7F1; --carte:#fff; --texte:#2B2118; --doux:#6B5D50; --ligne:#EBD7BC; --accent:#A85F05; color-scheme:light; }}
@media (prefers-color-scheme: dark) {{ :root {{ --fond:#17130E; --carte:#211B14; --texte:#F3E9DC; --doux:#BFAE99;
  --ligne:#42372A; --accent:#D9943A; color-scheme:dark; }} }}
* {{ box-sizing:border-box; }}
html {{ scroll-padding-top:16px; }}
body {{ margin:0; background:var(--fond); color:var(--texte); font:16px/1.55 "Segoe UI", system-ui, sans-serif; }}
main {{ max-width:760px; margin:0 auto; padding:32px 16px 48px; }}
@font-face {{ font-family:"Inter FilCutPush"; src:url("/editeur/inter.woff2") format("woff2"); font-weight:100 900; font-display:swap; }}
h1 {{ font-family:"Inter FilCutPush", Inter, "Segoe UI", system-ui, sans-serif; font-size:34px; font-weight:600;
     letter-spacing:-0.025em; margin:18px 0 4px; }}
.sous {{ color:var(--doux); margin:0 0 20px; }}
nav.sommaire {{ display:flex; flex-wrap:wrap; gap:8px; margin:0 0 20px; }}
nav.sommaire a {{ border:1px solid var(--ligne); border-radius:999px; padding:4px 12px; text-decoration:none;
  color:var(--texte); font-size:14px; background:var(--carte); }}
.carte {{ background:var(--carte); border:1px solid var(--ligne); border-radius:14px; padding:18px 20px; margin-bottom:16px; }}
h2 {{ font-size:15px; text-transform:uppercase; letter-spacing:.05em; color:var(--doux); margin:0 0 10px; }}
p {{ margin:0 0 10px; }} p:last-child {{ margin-bottom:0; }}
ul {{ margin:0 0 10px; padding-left:20px; }} li {{ margin:4px 0; }}
a {{ color:var(--accent); }}
a:focus-visible {{ outline:3px solid var(--accent); outline-offset:2px; border-radius:4px; }}
.retour {{ color:var(--doux); text-decoration:none; font-size:14px; }}
.md h1 {{ display:none; }} .md h2 {{ font-size:16px; text-transform:none; letter-spacing:0; color:var(--texte); margin:18px 0 8px; }}
.md table {{ width:100%; border-collapse:collapse; font-size:14px; display:block; overflow-x:auto; }}
.md th, .md td {{ border-bottom:1px solid var(--ligne); padding:8px 6px; text-align:left; vertical-align:top; }}
.md code {{ font:13px Consolas, monospace; background:var(--fond); border-radius:4px; padding:1px 4px; }}
dl {{ display:grid; grid-template-columns:auto 1fr; gap:6px 16px; margin:0; }} dt {{ color:var(--doux); }} dd {{ margin:0; }}
</style></head>
<body><main>
<a class="retour" href="/{lang}/">◀ {e(_("Retour à FilCutPush"))}</a>
<h1>{e(_("À propos de FilCutPush"))}</h1>
<p class="sous">{e(_("Montage vidéo local pour Shorts et vidéos YouTube, propulsé par FFmpeg."))}</p>
<nav class="sommaire" aria-label="{e(_("Sur cette page"))}">
  <a href="#confidentialite">{e(_("Confidentialité"))}</a><a href="#licence">{e(_("Licence"))}</a>
  {f'<a href="#tiers">{e(_("Composants tiers"))}</a>' if tiers else ''}<a href="#contact">{e(_("Contact"))}</a>
</nav>
<section class="carte" id="a-propos"><h2>{e(_("Version"))}</h2>
  <dl><dt>{e(_("Version"))}</dt><dd translate="no">{e(__version__)}</dd>
      <dt>{e(_("Édition"))}</dt><dd>{e(nom_edition)}</dd></dl>
</section>
<section class="carte" id="confidentialite"><h2>{e(_("Confidentialité"))}</h2>
  <p>{e(_("FilCutPush fonctionne sur ton ordinateur : tes vidéos, images, sons et projets ne le quittent pas. "
          "Il n'y a ni compte, ni publicité, ni statistiques d'utilisation."))}</p>
  <p>{e(_("Internet n'est utilisé que dans ces cas, quand tu les choisis :"))}</p>
  <ul>{internet}</ul>
</section>
<section class="carte" id="licence"><h2>{e(_("Licence"))}</h2>{licence}</section>
{tiers_card}
<section class="carte" id="contact"><h2>{e(_("Contact"))}</h2>
  <p>{e(_("Une question, une idée ou un bug ? Écris-nous sur GitHub, en expliquant ce que tu faisais."))}</p>
  <ul><li><a href="{ISSUES_URL}" target="_blank" rel="noopener">{e(_("Signaler un problème"))}</a></li>
      <li><a href="{RELEASES_URL}" target="_blank" rel="noopener">{e(_("Nouveautés et téléchargements"))}</a></li></ul>
</section>
<p class="sous">© {time.strftime("%Y")} FilCutPush</p>
</main></body></html>"""


def router() -> APIRouter:
    r = APIRouter(include_in_schema=False)

    @r.get("/a-propos")
    def page(lang: str = Query("fr")):
        lang = lang if lang in LANGS else "fr"
        token = LANG.set(lang)
        try:
            return HTMLResponse(page_html(lang), headers={"Cache-Control": "no-cache"})
        finally:
            LANG.reset(token)

    @r.get("/a-propos/licence.txt")
    def licence_txt():
        try:
            return PlainTextResponse((APP_DIR / "LICENSE").read_text(encoding="utf-8"))
        except OSError:
            return PlainTextResponse("GPL-3.0-or-later : https://www.gnu.org/licenses/gpl-3.0.txt")

    return r
