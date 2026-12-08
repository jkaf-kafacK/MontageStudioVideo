"use strict";
/* Langue des éditeurs du navigateur (studio miniature, page Miniatures, éditeur vidéo) : français, anglais, italien,
   espagnol, comme le reste de FilCutPush.

   Le serveur sert chaque page dans la langue choisie (cookie « langue », le même que l'interface principale) et y
   ajoute la table de traduction (window.MSV_LANGUE, core/i18n_editeurs.py). Ce module traduit la page pendant son
   chargement puis tout ce qu'elle affiche ensuite (panneaux redessinés, messages, écrans d'attente, questions) :
   le texte français sert de clé, les textes avec des nombres ou des noms passent par des motifs « {} ».
   Rien n'est traduit dans les champs où l'on écrit, ni dans un élément marqué translate="no".

   La liste des langues (drapeau et nom) est posée dans chaque élément [data-msv-langue] : le changement est immédiat, sans recharger la
   page (le travail en cours est gardé), et vaut aussi pour l'interface principale.
     MSV.t("Texte français")   -> le texte dans la langue choisie (pour ce qui est dessiné dans une toile)
     MSV.langue()              -> "fr", "en", "it" ou "es" ; l'événement « msv-langue » signale un changement */
(() => {
  const M = (window.MSV = window.MSV || {});
  const D = window.MSV_LANGUE || {};
  const LANGS = D.langs || { fr: "Français", en: "English", it: "Italiano", es: "Español" };
  let lang = D.lang || document.documentElement.lang || "fr";
  let dict = D.textes || {};
  let motifs = [];
  const ATTRS = ["title", "placeholder", "aria-label", "alt"];
  const SKIP = new Set(["SCRIPT", "STYLE", "TEXTAREA", "CODE", "PRE", "NOSCRIPT"]);
  const PREFIX = /^[^\p{L}\p{N}«"'(¿¡{]+/u;
  const texts = new WeakMap();        // nœud de texte -> { fr, out } (texte français, dernier texte écrit)
  const attrs = new WeakMap();        // élément -> { attribut: { fr, out } }
  const escRe = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");

  function build() {
    motifs = Object.keys(dict).filter((k) => k.includes("{}"))
      .map((k) => [new RegExp("^" + k.split("{}").map(escRe).join("(.*?)") + "$", "su"), dict[k], k.length])
      .sort((a, b) => b[2] - a[2]);                         // le motif le plus précis d'abord
  }
  // « {} » = morceaux pris dans l'ordre ; « {2} » = le 2e morceau (pour changer l'ordre des mots)
  function fill(tpl, parts) {
    let n = 0;
    return tpl.replace(/\{(\d*)\}/g, (_m, d) => { const g = parts[d ? +d - 1 : n++]; return g === undefined ? "" : tr(g); });
  }
  function core(t) {
    if (Object.prototype.hasOwnProperty.call(dict, t)) return dict[t];
    for (const [re, tpl] of motifs) { const m = t.match(re); if (m) return fill(tpl, m.slice(1)); }
    return null;
  }
  /* Texte traduit ; les espaces autour et le symbole de tête (emoji, flèche, puce) sont gardés. */
  function tr(s) {
    if (lang === "fr" || typeof s !== "string" || !/\p{L}/u.test(s)) return s;
    const t = s.trim().replace(/\s+/g, " ");
    let r = core(t);
    if (r === null) {
      const p = t.match(PREFIX);
      if (p && p[0].length < t.length) { const rest = core(t.slice(p[0].length)); if (rest !== null) r = p[0] + rest; }
    }
    return r === null ? s : s.match(/^\s*/)[0] + r + s.match(/\s*$/)[0];
  }
  const skipped = (el) => !el || SKIP.has(el.nodeName) || (el.closest && el.closest('[translate="no"], .notranslate'));

  function textNode(n) {
    if (skipped(n.parentNode)) return;
    const st = texts.get(n);
    const fr = st && st.out === n.data ? st.fr : n.data;        // la page a changé le texte : nouveau texte français
    const out = tr(fr);
    texts.set(n, { fr, out });
    if (out !== n.data) n.data = out;
  }
  function element(el) {
    if (skipped(el)) return;
    let m = attrs.get(el);
    for (const a of ATTRS) {
      if (!el.hasAttribute(a)) continue;
      const v = el.getAttribute(a);
      m = m || {};
      const st = m[a], fr = st && st.out === v ? st.fr : v, out = tr(fr);
      m[a] = { fr, out };
      if (out !== v) el.setAttribute(a, out);
    }
    if (m) attrs.set(el, m);
  }
  function walk(root) {
    if (!root) return;
    if (root.nodeType === 3) { textNode(root); return; }
    if (root.nodeType === 1) { if (skipped(root)) return; element(root); }
    else if (root.nodeType !== 9 && root.nodeType !== 11) return;
    const w = document.createTreeWalker(root, NodeFilter.SHOW_ELEMENT | NodeFilter.SHOW_TEXT);
    for (let n = w.nextNode(); n; n = w.nextNode()) { if (n.nodeType === 3) textNode(n); else element(n); }
  }
  const obs = new MutationObserver((recs) => {
    obs.disconnect();                                       // nos propres changements ne sont pas retraités
    for (const r of recs) {
      if (r.type === "childList") r.addedNodes.forEach(walk);
      else if (r.type === "characterData") textNode(r.target);
      else element(r.target);
    }
    obs.takeRecords();
    watch();
  });
  function watch() {
    if (lang === "fr") return;
    obs.observe(document.documentElement, { subtree: true, childList: true, characterData: true, attributes: true, attributeFilter: ATTRS });
  }
  function proLinks() {
    for (const a of document.querySelectorAll('a[href*="/pro?lang="]')) a.href = a.getAttribute("href").replace(/lang=\w+/, "lang=" + lang);
  }
  /* Drapeaux en SVG (Windows n'affiche pas les emoji de drapeaux) : les mêmes que dans l'en-tête de FilCutPush (app.py). */
  const FLAGS = {
    fr: '<rect width="3" height="2" fill="#ED2939"/><rect width="2" height="2" fill="#fff"/><rect width="1" height="2" fill="#002395"/>',
    en: '<rect width="3" height="2" fill="#B22234"/><path d="M0 .2308H3M0 .5385H3M0 .8462H3M0 1.1538H3M0 1.4615H3M0 1.7692H3" stroke="#fff" stroke-width=".1538"/>'
      + '<rect width="1.2" height="1.0769" fill="#3C3B6E"/><path d="M.1 .108H1.15M.2 .323H1.05M.1 .538H1.15M.2 .754H1.05M.1 .969H1.15" stroke="#fff" stroke-width=".07" stroke-linecap="round" stroke-dasharray="0 .2"/>',   // drapeau des États-Unis
    it: '<rect width="3" height="2" fill="#CE2B37"/><rect width="2" height="2" fill="#fff"/><rect width="1" height="2" fill="#009246"/>',
    es: '<rect width="3" height="2" fill="#AA151B"/><rect y="0.5" width="3" height="1" fill="#F1BF00"/>',
  };
  const flag = (k) => `<svg class="drapeau" width="21" height="14" viewBox="0 0 3 2" preserveAspectRatio="none" aria-hidden="true">${FLAGS[k] || ""}</svg>`;
  const CHEVRON = '<svg class="chevron" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg>';
  /* Menu des langues de chaque [data-msv-langue] : un bouton drapeau + nom qui ouvre la liste des langues, comme dans
     l'en-tête de FilCutPush ; fermée par un choix, un clic ailleurs ou Échap. */
  function listMenu(slot) {
    let box = slot.querySelector(".msv-langue-liste");
    if (!box) {
      style();
      box = document.createElement("details");
      box.className = "msv-langue-liste";
      box.setAttribute("translate", "no");
      box.innerHTML = `<summary></summary><ul>${Object.entries(LANGS).map(([k, v]) =>
        `<li><button type="button" data-lang="${k}" lang="${k}">${flag(k)}<span>${v}</span><span class="coche" aria-hidden="true">✓</span></button></li>`).join("")}</ul>`;
      box.querySelector("ul").onclick = (e) => {
        const b = e.target.closest("button[data-lang]");
        if (!b) return;
        box.open = false;
        box.querySelector("summary").focus();
        M.setLangue(b.dataset.lang);
      };
      slot.appendChild(box);
      if (!M._listeFermee) {                                  // une seule fois pour toute la page
        M._listeFermee = true;
        document.addEventListener("click", (e) => {
          for (const d of document.querySelectorAll(".msv-langue-liste[open]")) if (!d.contains(e.target)) d.open = false;
        });
        document.addEventListener("keydown", (e) => {
          if (e.key !== "Escape") return;
          for (const d of document.querySelectorAll(".msv-langue-liste[open]")) { d.open = false; d.querySelector("summary").focus(); }
        });
      }
    }
    const label = tr("Langue de l'interface");
    const sum = box.querySelector("summary");
    sum.innerHTML = `${flag(lang)}<span>${LANGS[lang] || lang}</span>${CHEVRON}`;
    sum.title = label;
    sum.setAttribute("aria-label", `${label} : ${LANGS[lang] || lang}`);
    box.querySelector("ul").setAttribute("aria-label", label);
    for (const b of box.querySelectorAll("button[data-lang]")) b.setAttribute("aria-current", String(b.dataset.lang === lang));
  }
  function style() {
    if (document.getElementById("msv-langue-style")) return;
    const st = document.createElement("style");
    st.id = "msv-langue-style";
    st.textContent = `
.msv-langue-liste { position: relative; }
.msv-langue-liste summary { display: inline-flex; align-items: center; gap: 7px; padding: 5px 9px; border-radius: 10px;
  cursor: pointer; list-style: none; font-size: 13px; font-weight: 600; background: var(--panneau-2, rgba(128,128,128,.1));
  border: 1px solid var(--ligne, rgba(128,128,128,.35)); }
.msv-langue-liste summary::-webkit-details-marker { display: none; }
.msv-langue-liste summary:hover { border-color: var(--doux, #888); }
.msv-langue-liste summary:focus-visible, .msv-langue-liste button:focus-visible { outline: 2px solid #E0A040; outline-offset: 2px; }
.msv-langue-liste .chevron { opacity: .6; transition: transform .15s; }
.msv-langue-liste[open] .chevron { transform: rotate(180deg); }
.msv-langue-liste ul { position: absolute; right: 0; top: calc(100% + 6px); z-index: 50; min-width: 170px; margin: 0; padding: 5px;
  list-style: none; border-radius: 12px; background: var(--panneau, #fff); border: 1px solid var(--ligne, rgba(128,128,128,.35));
  box-shadow: 0 10px 30px -8px rgba(0,0,0,.35); }
.msv-langue-liste ul button { display: flex; align-items: center; gap: 10px; width: 100%; padding: 7px 10px; border: 0;
  border-radius: 8px; background: none; color: inherit; font: inherit; font-size: 14px; text-align: left; cursor: pointer; }
.msv-langue-liste ul button:hover { background: var(--panneau-2, rgba(128,128,128,.15)); }
.msv-langue-liste ul button[aria-current="true"] { font-weight: 700; color: var(--accent, #A85F05); }
.msv-langue-liste .coche { margin-left: auto; visibility: hidden; }
.msv-langue-liste button[aria-current="true"] .coche { visibility: visible; }
.msv-langue-liste svg.drapeau { display: block; flex: none; border-radius: 2px; box-shadow: 0 0 0 1px rgba(0,0,0,.18); }
@media (prefers-reduced-motion: reduce) { .msv-langue-liste .chevron { transition: none; } }`;
    document.head.appendChild(st);
  }
  function menus() {
    for (const slot of document.querySelectorAll("[data-msv-langue]")) listMenu(slot);
  }

  M.t = tr;
  M.langue = () => lang;
  M.setLangue = async (code) => {
    if (!LANGS[code] || code === lang) return;
    try {
      await fetch("/api/langue", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ lang: code }) });
      const d = await (await fetch(`/api/langue/textes?lang=${encodeURIComponent(code)}`, { cache: "no-store" })).json();
      dict = d.textes || {};
    } catch (e) { return; }                                 // serveur injoignable : on garde la langue actuelle
    lang = code;
    build();
    document.documentElement.lang = code;
    obs.disconnect();
    walk(document);
    watch();
    proLinks();
    menus();
    window.dispatchEvent(new CustomEvent("msv-langue", { detail: code }));
  };

  build();
  watch();                                                  // traduit la page au fur et à mesure de son chargement
  const ready = () => { if (lang !== "fr") { obs.disconnect(); walk(document); watch(); } proLinks(); menus(); };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", ready, { once: true });
  else ready();
})();
