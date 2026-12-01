"use strict";
/* Langue des éditeurs du navigateur (studio miniature, page Miniatures, éditeur vidéo) : français, anglais, italien,
   espagnol, comme le reste de FilCutPush.

   Le serveur sert chaque page dans la langue choisie (cookie « langue », le même que l'interface principale) et y
   ajoute la table de traduction (window.MSV_LANGUE, core/i18n_editeurs.py). Ce module traduit la page pendant son
   chargement puis tout ce qu'elle affiche ensuite (panneaux redessinés, messages, écrans d'attente, questions) :
   le texte français sert de clé, les textes avec des nombres ou des noms passent par des motifs « {} ».
   Rien n'est traduit dans les champs où l'on écrit, ni dans un élément marqué translate="no".

   Un menu de langue est posé dans chaque élément [data-msv-langue] : le changement est immédiat, sans recharger la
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
  function menus() {
    for (const slot of document.querySelectorAll("[data-msv-langue]")) {
      let s = slot.querySelector("select");
      if (!s) {
        s = document.createElement("select");
        s.className = "msv-langue";
        s.setAttribute("translate", "no");
        s.innerHTML = Object.entries(LANGS).map(([k, v]) => `<option value="${k}" title="${v}">${k.toUpperCase()}</option>`).join("");
        s.onchange = () => M.setLangue(s.value);
        slot.appendChild(s);
      }
      s.value = lang;
      s.title = s.ariaLabel = `${tr("Langue de l'interface")} · ${LANGS[lang] || lang}`;
    }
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
