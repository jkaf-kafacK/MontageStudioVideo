"use strict";
/* Studio miniature (page /miniature/studio) : éditeur libre façon Canva, dessiné avec Fabric.js (licence MIT).
   Calques d'images, de textes et de formes ; cadrage, couleurs, ombres, lueurs, dégradés, bandeaux, styles ; export
   par le serveur (core/miniature_studio.py). Le presse-papiers du système n'est jamais utilisé : copier / coller
   reste dans la page. */
(() => {
  const F = window.fabric;
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const enc = encodeURIComponent;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const round = (v, d = 0) => Math.round(v * 10 ** d) / 10 ** d;
  const T = (t) => (window.MSV && MSV.t ? MSV.t(t) : t);          // texte dessiné dans la toile, dans la langue choisie

  // dimensions de travail (les exports sont faits plus grands, à la résolution choisie)
  const BASE = { "16:9": [1280, 720], "9:16": [1080, 1920], "1:1": [1080, 1080], "4:5": [1080, 1350], "3:4": [1080, 1440], "3:1": [1500, 500] };
  /* Destinations : un format (taille de la toile), la résolution d'export conseillée et les zones que l'application
     recouvre (en % de l'image : t/b/l/r = bord haut, bas, gauche, droit ; w/h = taille ; rond = cercle). */
  const DESTS = [
    { id: "youtube", app: "YouTube", nom: "Miniature de vidéo", court: "YouTube", fmt: "16:9", taille: [1920, 1080], zones: "duree" },
    { id: "shorts", app: "YouTube", nom: "Miniature de Shorts", court: "Shorts", fmt: "9:16", taille: [1080, 1920], zones: [
      { b: 0, h: 18, txt: "Titre et nombre de vues (étagère Shorts sur mobile)" }] },
    { id: "wa-statut", app: "WhatsApp", nom: "Statut WhatsApp", court: "Statut WhatsApp", fmt: "9:16", taille: [1080, 1920], zones: [
      { t: 0, h: 9, txt: "Nom et barre de progression" }, { b: 0, h: 11, txt: "Champ « Répondre »" }] },
    { id: "ig-carre", app: "Instagram", nom: "Publication carrée", court: "Insta carré", fmt: "1:1", taille: [1080, 1080], zones: [
      { l: 0, w: 12.5, txt: "" }, { r: 0, w: 12.5, txt: "Coupé dans la grille du profil" }] },
    { id: "ig-portrait", app: "Instagram", nom: "Publication portrait", court: "Insta portrait", fmt: "4:5", taille: [1080, 1350], zones: [
      { l: 0, w: 3.1, txt: "" }, { r: 0, w: 3.1, txt: "" }] },
    { id: "ig-34", app: "Instagram", nom: "Publication 3:4 (grille du profil)", court: "Insta grille", fmt: "3:4", taille: [1080, 1440] },
    { id: "ig-story", app: "Instagram", nom: "Story ou Reel Instagram", court: "Story / Reel", fmt: "9:16", taille: [1080, 1920], zones: [
      { t: 0, h: 13, txt: "Nom du compte" }, { b: 0, h: 18, txt: "Champ « Envoyer un message » et boutons" }] },
    { id: "tiktok", app: "TikTok", nom: "Couverture de vidéo TikTok", court: "TikTok", fmt: "9:16", taille: [1080, 1920], zones: [
      { t: 0, h: 12.5, txt: "Coupé dans la grille du profil (3:4)" }, { b: 0, h: 12.5, txt: "Coupé dans la grille du profil (3:4)" },
      { l: 0, b: 12.5, w: 28, h: 5, txt: "Nombre de vues" }] },
    { id: "x-post", app: "X", nom: "Image de post X", court: "Post X", fmt: "16:9", taille: [1920, 1080] },
    { id: "x-carre", app: "X", nom: "Post X carré", court: "Post X carré", fmt: "1:1", taille: [1080, 1080] },
    { id: "x-banniere", app: "X", nom: "Bannière de profil X", court: "Bannière X", fmt: "3:1", taille: [1500, 500], zones: [
      { l: 2.7, b: -33, w: 22, h: 66, rond: true, txt: "Photo de profil" }] },
  ];
  const DEST = Object.fromEntries(DESTS.map((d) => [d.id, d]));
  const FMT_NAMES = { "16:9": "Paysage", "9:16": "Vertical", "1:1": "Carré", "4:5": "Portrait", "3:4": "Portrait 3:4", "3:1": "Bannière" };
  const TEMPLATE_FORMATS = ["16:9", "9:16", "1:1"];
  const PROPS = ["name", "role", "adj", "faces", "srcPath", "srcT", "bgPad", "bgRadius", "locked", "fxShape", "fx", "warp", "cadre"];
  const OVERLAYS = ["vignette", "lumiere", "ambiance", "bordure"];
  const STYLE_NAMES = { viral: "🔥 Viral", gaming: "🎮 Gaming", tuto: "🎓 Tuto & tech", business: "💼 Business",
    actu: "📰 Actu & docu", lifestyle: "🌿 Lifestyle", minimaliste: "◻ Minimaliste" };
  const EMOJI_FONT = '"Segoe UI Emoji","Apple Color Emoji","Noto Color Emoji",sans-serif';
  const BLENDS = [["source-over", "Normal"], ["multiply", "Produit"], ["screen", "Écran"], ["overlay", "Incrustation"],
    ["soft-light", "Lumière douce"], ["hard-light", "Lumière crue"], ["color-dodge", "Densité −"], ["lighten", "Éclaircir"],
    ["darken", "Assombrir"], ["luminosity", "Luminosité"]];

  F.FabricObject.customProperties = PROPS;
  Object.assign(F.FabricObject.ownDefaults, {
    originX: "center", originY: "center", transparentCorners: false, cornerColor: "#ffffff",
    cornerStrokeColor: "#f97316", borderColor: "#f97316", cornerStyle: "circle", strokeUniform: true,
  });
  try { F.config.configure({ textureSize: 4096 }); } catch (e) { /* ancienne version : taille par défaut */ }

  // fond d'un texte avec marge et coins arrondis (badges, étiquettes, surlignage)
  const baseBackground = F.Textbox.prototype._renderBackground;
  F.Textbox.prototype._renderBackground = function (ctx) {
    if (!this.backgroundColor || this._warp) return;           // texte en forme : pas de pavé droit derrière
    const pad = this.bgPad || 0, r = this.bgRadius || 0;
    if (!pad && !r) { baseBackground.call(this, ctx); return; }
    const w = this.width + pad * 2, h = this.height + pad * 2, rr = Math.min(r, h / 2, w / 2);
    ctx.fillStyle = this.backgroundColor;
    ctx.beginPath();
    if (ctx.roundRect) ctx.roundRect(-w / 2, -h / 2, w, h, rr);
    else ctx.rect(-w / 2, -h / 2, w, h);
    ctx.fill();
    this._removeShadow(ctx);
  };

  /* Forme du texte (propriété warp = { type, v }) : chaque lettre est posée et tournée le long d'une courbe
     (arc de cercle, parabole, hyperbole, vague) ou montée sur une diagonale, lettres droites. v va de -100 à 100 :
     positif = le milieu monte (∩), négatif = le milieu descend (∪) ; pour la diagonale, positif = vers le haut.
     Les lignes suivent la courbe en parallèle. Pendant l'écriture dans l'image, le texte redevient droit (curseur juste). */
  const WARPS = [
    ["droit", "Droit", '<path d="M6 18 H54" />'],
    ["courbe", "Arc", '<path d="M6 26 A30 30 0 0 1 54 26" />'],
    ["parabole", "Parabole", '<path d="M6 28 Q30 -8 54 28" />'],
    ["hyperbole", "Hyperbole", '<path d="M6 30 L24 12 Q30 7 36 12 L54 30" />'],
    ["diagonale", "Diagonale", '<path d="M8 30 L52 6" />'],
    ["vague", "Vague", '<path d="M4 18 Q14 4 24 18 T44 18 T64 18" />'],
  ];
  function warpCurve(type, t, h) {
    const sg = t < 0 ? -1 : 1, k = Math.abs(t);
    if (type === "courbe") {                                   // arc : le texte couvre jusqu'à 200° du cercle
      const R = h / Math.max(0.02, k * 1.75);
      return (s) => { const p = s / R; return { x: R * Math.sin(p), y: sg * R * (1 - Math.cos(p)), a: sg * p, m: 0 }; };
    }
    if (type === "diagonale") { const m = -t * 0.7; return (s) => ({ x: s, y: m * s, a: 0, m }); }
    const b = h * 0.3;
    const g = type === "parabole" ? (x) => sg * k * 0.9 * x * x / h
      : type === "hyperbole" ? (x) => sg * k * 1.1 * b * (Math.sqrt(1 + (x / b) ** 2) - 1)
        : (x) => -sg * k * 0.22 * h * Math.sin(Math.PI * x / h * 1.5);            // vague
    // abscisse curviligne : les lettres gardent leur espacement le long de la courbe
    const step = h / 160, n = 640, xs = [0], ss = [0];
    for (let i = 1; i <= n; i++) { const x = i * step, d = g(x) - g(x - step); xs.push(x); ss.push(ss[i - 1] + Math.hypot(step, d)); }
    const xOf = (s) => {
      const a = Math.abs(s);
      if (a >= ss[n]) return Math.sign(s) * (xs[n] + a - ss[n]);
      let lo = 0, hi = n;
      while (hi - lo > 1) { const mid = (lo + hi) >> 1; if (ss[mid] < a) lo = mid; else hi = mid; }
      const f = (a - ss[lo]) / ((ss[hi] - ss[lo]) || 1);
      return Math.sign(s) * (xs[lo] + f * step);
    };
    return (s) => { const x = xOf(s), e = step / 4; return { x, y: g(x), a: Math.atan((g(x + e) - g(x - e)) / (2 * e)), m: 0 }; };
  }
  function layoutWarp(o) {
    const H0 = o.height, fs = o.fontSize, curve = warpCurve(o.warp.type, clamp((o.warp.v ?? 50) / 100, -1, 1), Math.max(20, o.calcTextWidth() / 2));
    let top = -H0 / 2, minY = Infinity, maxY = -Infinity;
    const chars = o._textLines.map((line, li) => {
      const hi = o.getHeightOfLineImpl(li), base = top + hi - hi * o._fontSizeFraction;
      const left = -o.width / 2 + o._getLineLeftOffset(li), bounds = o.__charBounds[li] || [];
      top += o.getHeightOfLine(li);
      return line.map((_ch, i) => {
        const cb = bounds[i];
        if (!cb) return null;
        const ax = left + cb.left + cb.kernedWidth / 2, ay = base - fs * 0.32, P = curve(ax);
        const px = P.x - Math.sin(P.a) * ay, py = P.y + Math.cos(P.a) * ay;
        const ext = Math.abs(Math.cos(P.a)) * fs * 0.6 + Math.abs(Math.sin(P.a)) * cb.kernedWidth / 2 + Math.abs(P.m) * cb.kernedWidth / 2 + (o.strokeWidth || 0);
        minY = Math.min(minY, py - ext); maxY = Math.max(maxY, py + ext);
        return { ax, ay, px, py, a: P.a, m: P.m };
      });
    });
    if (!Number.isFinite(minY)) return;
    o._warp = { H0, dy: -(minY + maxY) / 2, chars };
    o.height = Math.max(H0, maxY - minY);
  }
  const baseTextInit = F.Textbox.prototype.initDimensions;
  F.Textbox.prototype.initDimensions = function () {
    baseTextInit.call(this);
    this._warp = null;
    if (this.warp && this.warp.type && this.warp.type !== "droit" && !this.isEditing && this._textLines) layoutWarp(this);
  };
  const baseChars = F.Textbox.prototype._renderChars;
  F.Textbox.prototype._renderChars = function (method, ctx, line, left, top, li) {
    const w = this._warp;
    if (!w || this.isEditing || !w.chars[li]) { baseChars.call(this, method, ctx, line, left, top, li); return; }
    const row = w.chars[li], sh = (this.height - w.H0) / 2, bounds = this.__charBounds[li] || [];
    const base = top - this.getHeightOfLineImpl(li) * this._fontSizeFraction;
    for (let i = 0; i < line.length; i++) {
      const c = row[i], cb = bounds[i];
      if (!c || !cb || !line[i].trim()) continue;
      ctx.save();
      ctx.translate(c.px, c.py + w.dy);
      if (c.a) ctx.rotate(c.a);
      if (c.m) ctx.transform(1, c.m, 0, 1, 0, 0);
      ctx.translate(-c.ax, -(c.ay - sh));
      this._renderChar(method, ctx, li, i, line[i], left + cb.left, base);
      ctx.restore();
    }
  };

  const baseRectRender = F.Rect.prototype._render;
  F.Rect.prototype._render = function (ctx) {
    if (this.role !== "cadre-vide") { baseRectRender.call(this, ctx); return; }
    if (S.hideEmpty) return;                                     // export et aperçu : les cadres vides n'y sont pas
    baseRectRender.call(this, ctx);
    const w = this.width, h = this.height, u = Math.min(W(), Hh()) / 720;
    ctx.save();
    ctx.beginPath();
    if (this.fxShape === "cercle") ctx.ellipse(0, 0, Math.max(1, w / 2 - 2 * u), Math.max(1, h / 2 - 2 * u), 0, 0, Math.PI * 2);
    else if (ctx.roundRect) ctx.roundRect(-w / 2 + 2 * u, -h / 2 + 2 * u, w - 4 * u, h - 4 * u, this.rx || 0);
    else ctx.rect(-w / 2 + 2 * u, -h / 2 + 2 * u, w - 4 * u, h - 4 * u);
    ctx.setLineDash([12 * u, 8 * u]);
    ctx.lineWidth = 3 * u;
    ctx.strokeStyle = "rgba(255,255,255,0.55)";
    ctx.stroke();
    const fs = clamp(Math.min(w, h) * 0.18, 16 * u, 80 * u);
    ctx.fillStyle = "rgba(255,255,255,0.85)";
    ctx.textAlign = "center"; ctx.textBaseline = "middle";
    ctx.font = `300 ${fs}px "Segoe UI", system-ui, sans-serif`;
    ctx.fillText("+", 0, -fs * 0.35);
    ctx.font = `600 ${Math.max(12 * u, fs * 0.26)}px "Segoe UI", system-ui, sans-serif`;
    ctx.fillStyle = "rgba(255,255,255,0.72)";
    ctx.fillText(T(w > 260 * u ? "Double-clique ou glisse une photo" : "Photo"), 0, fs * 0.45, w * 0.9);
    ctx.restore();
  };

  const S = {
    cfg: null, pan: null, panStart: null, fillTarget: null, dropFrame: null, hideEmpty: false, gap: 0, format: "16:9", dest: "youtube", res: 1, zoom: 1, fit: 1, pose: "fond", medias: [], handoff: null,
    accent: "#FFD60A", badge: "#E53935", clip: null, plan: "moyen", side: "c", lightPos: "hg", families: {}, fonts: [], guides: { v: [], h: [] },
  };
  const H = { stack: [], i: -1, mute: 0, timer: 0 };

  const canvas = new F.Canvas("toile", {
    preserveObjectStacking: true, enableRetinaScaling: true, backgroundColor: "#1b1e25", stopContextMenu: true,
    controlsAboveOverlay: true, selectionColor: "rgba(249,115,22,.12)", selectionBorderColor: "#f97316", width: 1280, height: 720,
  });
  const W = () => canvas.getWidth(), Hh = () => canvas.getHeight();
  /* Netteté à l'écran : la toile garde ses dimensions (1280 × 720…), mais elle est dessinée avec autant de pixels qu'elle
     en occupe à l'écran (zoom × échelle de Windows), plafonnés à ~12 millions de pixels. Sans cela, l'image était
     dessinée en 1280 × 720 puis étirée : floue dès 125 % d'échelle ou au zoom. L'export n'en dépend pas (toDataURL). */
  S.ret = 1;
  canvas.getRetinaScaling = () => S.ret;
  // photos réduites dans la toile : lissage de haute qualité (le navigateur prend le plus rapide par défaut)
  const imgRender = F.FabricImage.prototype._render;
  F.FabricImage.prototype._render = function (ctx) { ctx.imageSmoothingQuality = "high"; return imgRender.call(this, ctx); };
  canvas.on("before:render", () => { canvas.getContext().imageSmoothingQuality = "high"; });
  window.msvStudio = { canvas, state: S };              // pour le diagnostic depuis la console
  const U = () => Math.min(W(), Hh()) / 720;

  // --------------------------------------------------------------------------- outils
  async function api(url, opts = {}) {
    const o = { ...opts };
    if (o.body && !(o.body instanceof FormData)) { o.headers = { "Content-Type": "application/json" }; o.body = JSON.stringify(o.body); }
    const r = await fetch(url, o);
    if (!r.ok) {
      let m = r.statusText;
      try { const j = await r.json(); m = j.detail || m; } catch (e) { /* pas de JSON */ }
      throw new Error(typeof m === "string" ? m : JSON.stringify(m));
    }
    return r.json();
  }
  let msgTimer = 0;
  function msg(text, err = false, ms = 5000) {
    const m = $("#msg");
    m.textContent = text || "";
    m.classList.toggle("erreur", !!err);
    clearTimeout(msgTimer);
    if (text && ms) msgTimer = setTimeout(() => { m.textContent = ""; }, ms);
  }
  const TIPS = ["3 à 5 mots suffisent : le titre doit se lire en tout petit.",
    "Un visage expressif attire plus de clics qu'un paysage.",
    "Contraste fort : texte clair sur fond sombre, ou un bandeau derrière.",
    "Laisse libre le coin en bas à droite : YouTube y affiche la durée.",
    "Détoure la personne pour faire passer le titre derrière elle.",
    "Coche « Aperçu YouTube » pour juger la lisibilité à la taille réelle.",
    "Ctrl+D duplique un calque, les flèches le déplacent au pixel près.",
    "Les *mots* entre étoiles prennent la couleur d'accent.",
    "Glisse une image de ton ordinateur directement sur la toile."];
  // attente et questions : module commun de FilCutPush (editeur/attente.js), avec les astuces du studio
  const busy = (title, detail = "", opt = {}) => MSV.attente(title, detail, { now: opt.now, astuces: opt.tips ? TIPS : null });
  const ask = (o) => MSV.question(o);
  const nextFrame = () => new Promise((r) => requestAnimationFrame(() => setTimeout(r, 30)));   // laisse l'attente s'afficher
  /* Envoi d'un fichier à la médiathèque, avec la progression (fetch ne la donne pas). */
  function upload(file, onProgress, nom = "") {
    return new Promise((resolve, reject) => {
      const x = new XMLHttpRequest(), fd = new FormData();
      fd.append("fichier", file);
      fd.append("nom", nom);
      x.open("POST", "/api/editeur/importer");
      x.upload.onprogress = (e) => { if (e.lengthComputable) onProgress(e.loaded / e.total); };
      x.onload = () => {
        let j = null;
        try { j = JSON.parse(x.responseText); } catch (e) { /* pas de JSON */ }
        if (x.status >= 200 && x.status < 300 && j) resolve(j);
        else reject(new Error((j && (typeof j.detail === "string" ? j.detail : JSON.stringify(j.detail))) || x.statusText || "Import impossible."));
      };
      x.onerror = () => reject(new Error("Import impossible : FilCutPush ne répond pas."));
      x.send(fd);
    });
  }
  const shadow = (color, blur, x = 0, y = 0) => new F.Shadow({ color, blur, offsetX: x, offsetY: y });
  function gradient(colors, dir = "v") {
    const coords = { v: { x1: 0, y1: 0, x2: 0, y2: 1 }, h: { x1: 0, y1: 0, x2: 1, y2: 0 }, d: { x1: 0, y1: 0, x2: 1, y2: 1 } }[dir] || { x1: 0, y1: 0, x2: 0, y2: 1 };
    return new F.Gradient({ type: "linear", gradientUnits: "percentage", coords,
      colorStops: colors.map((color, i) => ({ offset: colors.length > 1 ? i / (colors.length - 1) : 0, color })) });
  }
  function rgba(hex, a) {
    const c = new F.Color(hex); const [r, g, b] = c.getSource();
    return `rgba(${r},${g},${b},${round(a, 3)})`;
  }
  function hexOf(color, fallback = "#000000") {
    if (!color || typeof color !== "string") return fallback;
    try { return "#" + new F.Color(color).toHex(); } catch (e) { return fallback; }
  }
  function alphaOf(color) {
    if (!color || typeof color !== "string") return 1;
    try { return new F.Color(color).getAlpha(); } catch (e) { return 1; }
  }
  function rng(seed) {                       // nombres pseudo-aléatoires reproductibles (bords de pinceau)
    let a = seed >>> 0;
    return () => { a = (a + 0x6D2B79F5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  }
  const isText = (o) => o instanceof F.Textbox;
  const isImage = (o) => o instanceof F.FabricImage;
  const isOverlay = (o) => OVERLAYS.includes(o.role);
  const active = () => canvas.getActiveObject();
  const kindName = (o) => isText(o) ? (o.role === "emoji" ? "Emoji" : "Texte") : isImage(o) ? "Image" : "Forme";

  function controls(o) {
    const k = S.fit * S.zoom || 1;
    o.set({ cornerSize: 12 / k, touchCornerSize: 26 / k, borderScaleFactor: 1.6 / k, padding: 3 / k });
    if (o.locked) o.set({ selectable: false, evented: false });
    if (isOverlay(o)) o.set({ selectable: false, evented: false });
    if (isText(o)) o.objectCaching = false;            // fond avec marge : pas de coupure par le cache
    if (isFrame(o)) o.set({ lockScalingFlip: true, objectCaching: !isEmptyFrame(o) });
  }

  // --------------------------------------------------------------------------- polices
  function loadFontFaces() {
    const css = S.cfg.fonts.map((f) => `@font-face{font-family:"${f.family}";src:url("${f.url}");font-weight:100 900;font-display:swap}`).join("\n");
    const st = document.createElement("style"); st.textContent = css; document.head.appendChild(st);
    S.families = Object.fromEntries(S.cfg.fonts.map((f) => [f.file, f.family]));
    const sys = S.cfg.system_fonts.filter(hasLocalFont);
    S.fonts = [...S.cfg.fonts.map((f) => f.family), ...sys.filter((s) => !S.cfg.fonts.some((f) => f.family === s))];
  }
  function hasLocalFont(name) {
    const c = document.createElement("canvas").getContext("2d");
    const probe = "mmmmmmmmmwwwwwwwlli 0123";
    return ["monospace", "serif", "sans-serif"].some((base) => {
      c.font = `72px ${base}`; const a = c.measureText(probe).width;
      c.font = `72px "${name}", ${base}`; return c.measureText(probe).width !== a;
    });
  }
  async function ensureFont(family) {
    if (!family || family.includes(",")) return;
    try { await document.fonts.load(`64px "${family}"`); await document.fonts.load(`900 64px "${family}"`); } catch (e) { return; }
    try { F.cache.clearFontCache(family); } catch (e) { /* rien à vider */ }
    for (const o of canvas.getObjects()) {
      if (isText(o) && o.fontFamily === family) { o.initDimensions(); o.setCoords(); }
    }
    canvas.requestRenderAll();
  }
  async function ensureAllFonts() {
    const fams = new Set(canvas.getObjects().filter(isText).map((o) => o.fontFamily));
    await Promise.all([...fams].map(ensureFont));
  }

  // --------------------------------------------------------------------------- taille, zoom, format
  function fit() {
    const sc = $("#scene");
    const [w, h] = [W(), Hh()];
    S.fit = Math.max(0.05, Math.min((sc.clientWidth - 56) / w, (sc.clientHeight - 100) / h));
    const k = S.fit * S.zoom;
    const cw = Math.round(w * k), ch = Math.round(h * k);
    const ret = Math.max(1, Math.min(4, k * (window.devicePixelRatio || 1), Math.sqrt(12e6 / (w * h))));
    if (Math.abs(ret - S.ret) > 0.02) { S.ret = ret; canvas.setDimensions({ width: w, height: h }, { backstoreOnly: true }); }
    canvas.setDimensions({ width: cw + "px", height: ch + "px" }, { cssOnly: true });
    Object.assign($("#feuille").style, { width: cw + "px", height: ch + "px" });
    $("#zoom-val").textContent = Math.round(k * 100) + " %";
    for (const o of canvas.getObjects()) controls(o);
    canvas.requestRenderAll();
  }
  /* Menu Format : les destinations (YouTube, statut WhatsApp, Instagram, X), puis les formats libres. Les noms passent par
     T() : le menu est redessiné quand la langue change. */
  function fillFormats() {
    const cur = S.dest || S.format;
    const opt = (v, t, title) => `<option value="${v}" title="${esc(title)}" ${v === cur ? "selected" : ""}>${esc(t)}</option>`;
    const apps = [...new Set(DESTS.map((d) => d.app))];
    $("#format").innerHTML = apps.map((a) => `<optgroup label="${a}">${DESTS.filter((d) => d.app === a).map((d) => opt(d.id, `${T(d.court)} · ${d.fmt}`, T(d.nom))).join("")}</optgroup>`).join("")
      + `<optgroup label="${esc(T("Format libre"))}">${Object.keys(S.cfg.formats).filter((f) => BASE[f]).map((f) => opt(f, f, T(FMT_NAMES[f] || ""))).join("")}</optgroup>`;
    const res = S.cfg.formats[S.format];
    S.res = clamp(S.res, 0, res.length - 1);
    const conseil = resOf(S.format, S.dest);              // taille conseillée pour la destination (ou la plus légère)
    $("#resolution").innerHTML = res.map(([w, h], i) => `<option value="${i}" ${i === S.res ? "selected" : ""}>${w} × ${h}${w >= 3840 || h >= 3840 ? " (4K)" : ""}${i === conseil ? " (conseillé)" : ""}</option>`).join("");
    renderZones();
  }
  /* Zones que l'application recouvre (case « Zones masquées » sous la toile) : durée d'une vidéo YouTube, nom et champ
     de réponse d'un statut ou d'une story, photo de profil sur une bannière X, bords coupés dans la grille Instagram. */
  function renderZones() {
    const d = DEST[S.dest], z = d && d.zones;
    $("#v-yt").closest("label").hidden = !z;
    const pc = (v) => `${v}%`;
    $("#zone-yt").innerHTML = !z ? "" : z === "duree" ? "<span>12:34</span>" : z.map((r) => {
      const st = [["t", "top"], ["b", "bottom"], ["l", "left"], ["r", "right"], ["w", "width"], ["h", "height"]]
        .filter(([k]) => r[k] !== undefined).map(([k, css]) => `${css}:${pc(r[k])}`);
      if (r.w === undefined) st.push("left:0", "right:0");
      if (r.h === undefined) st.push("top:0", "bottom:0");
      return `<i class="${r.rond ? "rond" : ""}" style="${st.join(";")}">${r.txt ? `<em>${esc(r.txt)}</em>` : ""}</i>`;
    }).join("");
    $("#zone-yt").classList.toggle("duree", z === "duree");
  }
  function resOf(fmt, dest) {
    const d = DEST[dest], list = (S.cfg && S.cfg.formats[fmt]) || [];
    const i = d ? list.findIndex(([w, h]) => w === d.taille[0] && h === d.taille[1]) : -1;
    return i >= 0 ? i : fmt === "16:9" ? 1 : 0;
  }
  const DEST_PAR_DEFAUT = { "16:9": "youtube", "9:16": "shorts" };   // anciens projets, modèles venus de la page Miniatures
  /* Valeur du menu Format : une destination (format + résolution conseillée + zones) ou un format libre. */
  function choose(v, keep = true) {
    const d = DEST[v], fmt = d ? d.fmt : v;
    if (!BASE[fmt]) return;
    S.dest = d ? d.id : null;
    if (fmt !== S.format) { setFormat(fmt, keep); return; }
    S.res = resOf(fmt, S.dest);
    fillFormats();
    commit();
    if (!canvas.getActiveObject()) props();               // section Export : nouvelle destination, mêmes dimensions
  }
  function setFormat(fmt, keep = true) {
    if (!BASE[fmt]) return;
    const ow = W(), oh = Hh();
    S.format = fmt;
    if (S.dest && DEST[S.dest].fmt !== fmt) S.dest = DEST_PAR_DEFAUT[fmt] || null;
    const [w, h] = BASE[fmt];
    canvas.setDimensions({ width: w, height: h });
    if (keep) {
      /* Le contenu (textes, images libres, cadres sans case, formes…) change d'échelle d'un seul bloc : mêmes
         écarts entre les éléments, rien ne se disperse. Le bloc remplit la nouvelle toile sans en sortir (échelle
         gardant sa part de la toile), à la même place relative ; un aller-retour de format
         redonne la mise en page de départ. Fond, filtres et cadres d'une mise en page suivent leurs propres règles. */
      const kx = w / ow, ky = h / oh;
      const free = canvas.getObjects().filter((o) => o.role !== "fond" && o.role !== "modele" && !isOverlay(o)
        && !(isFrame(o) && o.cadre.slot) && o.visible !== false);
      let k = Math.min(kx, ky), bcx = ow / 2, bcy = oh / 2, ncx = w / 2, ncy = h / 2;
      if (free.length) {
        const r = free.map((o) => { o.setCoords(); return o.getBoundingRect(); });
        const x0 = Math.min(...r.map((b) => b.left)), y0 = Math.min(...r.map((b) => b.top));
        const x1 = Math.max(...r.map((b) => b.left + b.width)), y1 = Math.max(...r.map((b) => b.top + b.height));
        const bw = Math.max(1, x1 - x0), bh = Math.max(1, y1 - y0);
        // même part de la toile qu'avant dans le sens qui limite (marges gardées) : un aller-retour redonne la taille
        const f = Math.min(1, Math.max(bw / ow, bh / oh));
        k = Math.min(f * w / bw, f * h / bh);
        bcx = (x0 + x1) / 2; bcy = (y0 + y1) / 2;
        const half = (size, total) => Math.min(size * k, total) / 2;
        ncx = clamp(bcx / ow * w, half(bw, w), w - half(bw, w));
        ncy = clamp(bcy / oh * h, half(bh, h), h - half(bh, h));
      }
      const map = (x, y) => [ncx + (x - bcx) * k, ncy + (y - bcy) * k];
      for (const o of canvas.getObjects()) {
        if (o.role === "fond" || o.role === "modele") cover(o);
        else if (isOverlay(o)) sizeOverlay(o);
        else if (isFrame(o)) {
          if (o.cadre.slot) relayoutFrame(o, slotRect(o.cadre.slot));
          else { const [fw, fh] = frameSize(o), [cx, cy] = map(o.left, o.top); relayoutFrame(o, { cx, cy, fw: fw * k, fh: fh * k }); }
        } else {
          const [x, y] = map(o.left, o.top);
          o.set({ left: x, top: y, scaleX: o.scaleX * k, scaleY: o.scaleY * k });
        }
        o.setCoords();
      }
    }
    S.res = resOf(fmt, S.dest);
    fillFormats();
    renderGrids();
    fit();
    commit();
    props();
  }

  // --------------------------------------------------------------------------- historique, brouillon
  function relSrc(objs) {
    for (const o of objs || []) {
      if (typeof o.src === "string" && o.src.startsWith(location.origin)) o.src = o.src.slice(location.origin.length);
      if (o.objects) relSrc(o.objects);
    }
  }
  function snapshot() {
    const c = canvas.toObject();
    relSrc(c.objects);
    return JSON.stringify({ format: S.format, dest: S.dest, res: S.res, canvas: c });
  }
  function commit(now = false) {
    if (H.mute) return;
    clearTimeout(H.timer);
    H.timer = setTimeout(() => {
      const s = snapshot();
      if (H.stack[H.i] !== s) {
        H.stack = H.stack.slice(0, H.i + 1);
        H.stack.push(s);
        if (H.stack.length > 60) H.stack.shift();
        H.i = H.stack.length - 1;
        try { localStorage.setItem("msv-studio-brouillon", s); localStorage.setItem("msv-studio-nom", $("#nom").value); } catch (e) { /* stockage indisponible */ }
      }
      undoButtons();
      layers();
      preview();
    }, now ? 0 : 220);
  }
  function undoButtons() {
    $("#annuler").disabled = H.i <= 0;
    $("#refaire").disabled = H.i >= H.stack.length - 1;
  }
  async function restore(s) {
    H.mute++;
    try {
      const d = JSON.parse(s);
      const fmt = BASE[d.format] ? d.format : "16:9";
      S.format = fmt;
      S.dest = DEST[d.dest] && DEST[d.dest].fmt === fmt ? d.dest : d.dest === null ? null : DEST_PAR_DEFAUT[fmt] || null;
      canvas.setDimensions({ width: BASE[fmt][0], height: BASE[fmt][1] });
      S.res = Number.isInteger(d.res) ? d.res : 0;
      canvas.discardActiveObject();
      // une image déplacée ou supprimée ne doit pas faire perdre le reste (textes, formes, réglages)
      const objs = (d.canvas && d.canvas.objects) || [];
      const ok = await Promise.all(objs.map(async (o) => {
        if (String(o.type || "").toLowerCase() !== "image" || !o.src) return true;
        try { return (await fetch(o.src)).ok; } catch (e) { return false; }      // le serveur ne répond pas à HEAD
      }));
      const missing = ok.filter((x) => !x).length;
      if (missing) {
        d.canvas.objects = objs.filter((_o, i) => ok[i]);
        setTimeout(() => msg(`${missing} image${missing > 1 ? "s" : ""} introuvable${missing > 1 ? "s" : ""} (déplacée${missing > 1 ? "s" : ""} ou supprimée${missing > 1 ? "s" : ""}) : le reste de la miniature est repris. Repose l'image depuis l'onglet « Images ».`, true, 12000), 50);
      }
      await canvas.loadFromJSON(d.canvas);
      for (const o of canvas.getObjects()) {
        controls(o);
        if (isImage(o) && o.adj && Object.keys(o.adj).length) applyAdj(o);
        if (isText(o) && o.warp) o.initDimensions();
      }
      await ensureAllFonts();
      syncFinish();
      canvas.requestRenderAll();
    } finally {
      H.mute--;
      fillFormats();                 // même si une image manque : format affiché = taille de la toile
      renderGrids();
      syncGap();
      fit();
    }
    layers(); props(); preview();
  }
  async function undo() { if (H.i > 0) { H.i--; await restore(H.stack[H.i]); undoButtons(); } }
  async function redo() { if (H.i < H.stack.length - 1) { H.i++; await restore(H.stack[H.i]); undoButtons(); } }
  function resetHistory() { H.stack = []; H.i = -1; commit(true); }

  // --------------------------------------------------------------------------- images
  function cover(o, mode = "cover") {
    const w = o.width, h = o.height;
    const k = mode === "contain" ? Math.min(W() / w, Hh() / h) : Math.max(W() / w, Hh() / h);
    o.set({ scaleX: k, scaleY: k, left: W() / 2, top: Hh() / 2, angle: 0 });
    o.setCoords();
  }
  async function addImage(res, opt = {}) {
    const img = await F.FabricImage.fromURL(res.url, { crossOrigin: "anonymous" });
    const pose = opt.pose || "calque";
    img.set({ srcPath: opt.srcPath || res.path || "", srcT: opt.srcT || 0, faces: res.faces || [], adj: {},
      role: opt.role || (pose === "fond" ? "fond" : "photo"), name: opt.name || (pose === "fond" ? "Image de fond" : "Image") });
    if (pose === "fond") {
      for (const o of canvas.getObjects().filter((x) => x.role === "fond")) canvas.remove(o);
      cover(img);
      canvas.add(img);
      canvas.sendObjectToBack(img);
      if (img.faces.length && !opt.whole) frameFace(img, "moyen", img.faces[0][0] + img.faces[0][2] / 2 < 0.5 ? "g" : "d");
    } else {
      const k = Math.min(W() * 0.5 / img.width, Hh() * 0.6 / img.height);
      img.set({ scaleX: k, scaleY: k, left: W() / 2, top: Hh() / 2 });
      canvas.add(img);
    }
    if (opt.locked) img.set({ locked: true });
    controls(img);
    if (img.selectable && opt.select !== false) canvas.setActiveObject(img);
    canvas.requestRenderAll();
    commit();
    return img;
  }
  /* Capture d'écran (ou image d'une vidéo) à éditer : toile au format le plus proche de l'image, image en fond ;
     on ajoute ensuite flèches, textes, flou, cadres… puis on exporte. */
  async function openImage(path, t = 0) {
    const name = path.split(/[\\/]/).pop();
    const w = busy("Ouverture de l'image…", name, { now: true });
    try {
      const res = await api("/api/miniature/studio/image", { method: "POST", body: { path, t } });
      const r = res.width / res.height;
      const fmt = Object.keys(BASE).filter((f) => S.cfg.formats[f])
        .reduce((b, f) => (Math.abs(BASE[f][0] / BASE[f][1] - r) < Math.abs(BASE[b][0] / BASE[b][1] - r) ? f : b), "16:9");
      H.mute++; canvas.clear(); canvas.backgroundColor = "#1b1e25"; H.mute--;
      if (fmt !== S.format) setFormat(fmt, false);
      await addImage(res, { pose: "fond", srcPath: path, srcT: t, name, select: false, whole: true });   // image entière
      $("#nom").value = name.replace(/\.[^.]+$/, "");
      msg("Image ouverte : ajoute des flèches, des textes, floute une zone… puis Exporter.", false, 9000);
    } catch (e) {
      msg("Impossible d'ouvrir l'image : " + e.message, true, 9000);
    } finally { w.done(); }
  }
  async function addMedia(m, opt = {}) {
    const frame = "frame" in opt ? opt.frame : (isFrame(active()) ? active() : null);   // cadre choisi : la photo le remplit
    const t = m.kind === "video" ? Math.max(0, parseFloat($("#moment").value) || 0) : 0;
    const w = opt.wait || busy(m.kind === "video" ? "Image de la vidéo…" : "Préparation de l'image…", m.name);
    try {
      w.step(m.kind === "video" ? `Image de la vidéo à ${t} s…` : "Préparation de l'image…", "Mise à la bonne taille et recherche des visages");
      const res = await api("/api/miniature/studio/image", { method: "POST", body: { path: m.path, t } });
      w.step("Pose sur la toile…", m.name);
      if (frame) {
        await fillFrame(frame, res, { srcPath: m.path, srcT: t, name: m.name });
        msg("Photo posée dans le cadre. Double-clique dessus pour la repositionner.", false, 7000);
      } else {
        await addImage(res, { pose: opt.pose || S.pose, srcPath: m.path, srcT: t, name: m.name });
        msg(res.faces.length ? `Image posée : ${res.faces.length} visage(s) trouvé(s), cadrage possible dans « Propriétés ».` : "Image posée.");
      }
    } catch (e) { msg(e.message, true); }
    if (!opt.wait) w.done();
  }
  /* Import de fichiers de l'ordinateur (bouton, fenêtre « Nouvelle miniature » ou glisser-déposer). */
  async function importFiles(files, pose) {
    const list = [...files].filter((f) => /^(image|video)\//.test(f.type) || /\.(png|jpe?g|webp|gif|bmp|tiff?|mp4|mov|mkv|webm|avi)$/i.test(f.name));
    if (!list.length) { msg("Ce fichier n'est ni une image ni une vidéo.", true); return; }
    // cadre visé (double-clic, bouton, dépôt) ou choisi : la 1re photo le remplit, les suivantes les cadres vides restants
    const first = S.fillTarget || (isFrame(active()) ? active() : null);
    S.fillTarget = null;
    const noms = list.map((f) => f.name);                  // nom d'origine gardé : le nom se choisit à l'export
    for (const [i, f] of list.entries()) {
      const w = busy(`Import de ${list.length > 1 ? `l'image ${i + 1} sur ${list.length}` : "l'image"}…`, noms[i], { now: true });
      try {
        const m = await upload(f, (fr) => { w.progress(fr); if (fr >= 1) w.step("Copie dans la médiathèque…", noms[i]); });
        S.medias.unshift(m);
        renderMedias(); fillImageSelects();
        // une seule image posée sur une toile vide : c'est peut-être une carte de FilCutPush à rouvrir avec ses calques
        if (list.length === 1 && pose === "fond" && !first && !canvas.getObjects().length && m.kind !== "video") {
          w.done();
          if (await importCard(m.path)) continue;
          await addMedia(m, { pose });
          continue;
        }
        await addMedia(m, { pose: i === 0 ? pose : "calque", wait: w, frame: i === 0 ? first : (first ? nextEmptyFrame() : null) });
      } catch (err) { msg(err.message, true); }
      w.done();
    }
  }
  function applyAdj(o) {
    const a = o.adj || {}, f = [], FL = F.filters;
    if (a.brightness) f.push(new FL.Brightness({ brightness: a.brightness / 200 }));
    if (a.contrast) f.push(new FL.Contrast({ contrast: a.contrast / 200 }));
    if (a.saturation) f.push(new FL.Saturation({ saturation: a.saturation / 100 }));
    if (a.vibrance) f.push(new FL.Vibrance({ vibrance: a.vibrance / 100 }));
    if (a.hue) f.push(new FL.HueRotation({ rotation: a.hue / 180 }));
    if (a.exposure) { const g = 2 ** (a.exposure / 100); f.push(new FL.Gamma({ gamma: [g, g, g] })); }
    if (a.temp) { const t = a.temp / 100; f.push(new FL.ColorMatrix({ matrix: [1 + 0.18 * t, 0, 0, 0, 0, 0, 1 + 0.03 * t, 0, 0, 0, 0, 0, 1 - 0.18 * t, 0, 0, 0, 0, 0, 1, 0] })); }
    if (a.bw) f.push(new FL.Grayscale());
    if (a.sepia) f.push(new FL.Sepia());
    if (a.sharpen) { const k = a.sharpen / 100; f.push(new FL.Convolute({ matrix: [0, -k, 0, -k, 1 + 4 * k, -k, 0, -k, 0] })); }
    if (a.blur) f.push(new FL.Blur({ blur: a.blur / 100 * 0.5 }));
    if (a.noise) f.push(new FL.Noise({ noise: a.noise * 2.5 }));
    o.filters = f;
    o.applyFilters();
  }
  function crops(o) {
    const { width: nw, height: nh } = o.getOriginalSize();
    return { L: o.cropX / nw * 100, R: (nw - o.cropX - o.width) / nw * 100, T: o.cropY / nh * 100, B: (nh - o.cropY - o.height) / nh * 100, nw, nh };
  }
  function setCrop(o, side, pct) {
    const c = crops(o);
    const other = { L: "R", R: "L", T: "B", B: "T" }[side];
    c[side] = clamp(pct, 0, 92 - c[other]);
    const cx0 = o.cropX + o.width / 2, cy0 = o.cropY + o.height / 2;
    const cropX = c.L / 100 * c.nw, cropY = c.T / 100 * c.nh;
    const width = c.nw - cropX - c.R / 100 * c.nw, height = c.nh - cropY - c.B / 100 * c.nh;
    const dx = (cropX + width / 2 - cx0) * o.scaleX * (o.flipX ? -1 : 1), dy = (cropY + height / 2 - cy0) * o.scaleY * (o.flipY ? -1 : 1);
    const a = o.angle * Math.PI / 180;
    o.set({ cropX, cropY, width, height, left: o.left + dx * Math.cos(a) - dy * Math.sin(a), top: o.top + dx * Math.sin(a) + dy * Math.cos(a) });
    if (o.fxShape) setShape(o, o.fxShape);
    o.setCoords();
  }
  function setShape(o, shape) {
    o.fxShape = shape === "aucune" ? "" : shape;
    const w = o.width, h = o.height;
    if (shape === "cercle" && o.cadre) o.clipPath = new F.Ellipse({ rx: w / 2, ry: h / 2, originX: "center", originY: "center" });
    else if (shape === "cercle") o.clipPath = new F.Circle({ radius: Math.min(w, h) / 2, originX: "center", originY: "center" });
    else if (shape === "arrondi") o.clipPath = new F.Rect({ width: w, height: h, rx: Math.min(w, h) * 0.08, ry: Math.min(w, h) * 0.08, originX: "center", originY: "center" });
    else o.clipPath = undefined;
    o.dirty = true;
  }
  /* Cadrage sur le visage : « gros » (visage = 40 % de la hauteur), « moyen » (22 %), « large » (toute l'image) ;
     le visage est posé sur la ligne des tiers choisie (g, c, d), sans laisser de bord vide. */
  function frameFace(o, plan, side) {
    const f = (o.faces || [])[0];
    const { width: nw, height: nh } = o.getOriginalSize();
    o.set({ cropX: 0, cropY: 0, width: nw, height: nh, angle: 0 });
    if (o.fxShape) setShape(o, o.fxShape);
    const coverK = Math.max(W() / nw, Hh() / nh);
    if (!f || plan === "large") { cover(o); return; }
    const share = plan === "gros" ? 0.4 : 0.22;
    const k = Math.max(coverK, Hh() * share / (f[3] * nh));
    let fx = (f[0] + f[2] / 2) * nw, fy = (f[1] + f[3] / 2) * nh;
    if (o.flipX) fx = nw - fx;
    if (o.flipY) fy = nh - fy;
    const tx = W() * ({ g: 1 / 3, c: 0.5, d: 2 / 3 }[side] ?? 0.5), ty = Hh() * 0.42;
    const iw = nw * k, ih = nh * k;
    const cx = clamp(tx - (fx - nw / 2) * k, W() - iw / 2, iw / 2);
    const cy = clamp(ty - (fy - nh / 2) * k, Hh() - ih / 2, ih / 2);
    o.set({ scaleX: k, scaleY: k, left: cx, top: cy });
    o.setCoords();
  }
  async function cutoutSubject(o) {
    if (!S.cfg.allowed) { msg("Le détourage demande FilCutPush Pro avec l'extra « Miniatures ».", true); return; }
    if (!o.srcPath) { msg("Cette image ne vient pas de la médiathèque : importe-la d'abord.", true); return; }
    const w = busy("Détourage de la personne…", "L'IA sépare le sujet du fond (quelques secondes)", { tips: true });
    try {
      const res = await api("/api/miniature/studio/detourer", { method: "POST", body: { path: o.srcPath, t: o.srcT || 0 } });
      w.step("Mise en place du sujet…", "Devant les textes, avec une ombre douce");
      const img = await F.FabricImage.fromURL(res.url, { crossOrigin: "anonymous" });
      const sx = img.width / o.getOriginalSize().width;
      img.set({ left: o.left, top: o.top, angle: o.angle, flipX: o.flipX, flipY: o.flipY,
        scaleX: o.scaleX / sx, scaleY: o.scaleY / sx, cropX: o.cropX * sx, cropY: o.cropY * sx, width: o.width * sx, height: o.height * sx,
        role: "sujet", name: "Sujet détouré", adj: { ...(o.adj || {}) }, srcPath: o.srcPath, srcT: o.srcT, faces: o.faces,
        shadow: shadow("rgba(0,0,0,0.45)", 30 * U(), 0, 8 * U()) });
      delete img.adj.blur;
      canvas.add(img);
      canvas.bringObjectToFront(img);
      controls(img);
      if (Object.keys(img.adj).length) applyAdj(img);
      canvas.setActiveObject(img);
      canvas.requestRenderAll();
      commit();
      msg("Le sujet détouré est au premier plan : les textes passent derrière lui (effet de profondeur). Floute l'image du fond pour accentuer.", false, 9000);
    } catch (e) { msg(e.message, true); }
    w.done();
  }

  // --------------------------------------------------------------------------- cadres photo (mises en page)
  /* Un cadre est une zone à remplir d'une photo. Vide : rectangle en pointillés (role « cadre-vide », jamais exporté).
     Rempli : l'image elle-même (role « cadre »), recadrée pour couvrir exactement le cadre (cadre.fw × cadre.fh en px de
     la toile) sans déformation, autour d'un point de mire (fx, fy en 0..1 de l'image) avec un zoom z ≥ 1. Les cadres
     d'une mise en page gardent leur case (cadre.slot) : au changement de format, la mise en page se recompose (cases
     échangées en portrait) et chaque photo se recadre. L'image gardée est celle du média (jusqu'à 3840 px) : la netteté
     à la résolution d'export est indiquée pour chaque cadre. */
  const isFrame = (o) => !!(o && o.cadre && (o.role === "cadre" || o.role === "cadre-vide"));
  const isEmptyFrame = (o) => !!(o && o.role === "cadre-vide");
  const GRIDS = [
    { id: "plein", label: "Plein cadre", cells: [[0, 0, 1, 1]] },
    { id: "moities", label: "Deux moitiés", cells: [[0, 0, 0.5, 1], [0.5, 0, 0.5, 1]] },
    { id: "trois", label: "Trois colonnes", cells: [[0, 0, 1 / 3, 1], [1 / 3, 0, 1 / 3, 1], [2 / 3, 0, 1 / 3, 1]] },
    { id: "grande-2", label: "1 grande + 2", cells: [[0, 0, 0.62, 1], [0.62, 0, 0.38, 0.5], [0.62, 0.5, 0.38, 0.5]] },
    { id: "grille", label: "Grille 2 × 2", cells: [[0, 0, 0.5, 0.5], [0.5, 0, 0.5, 0.5], [0, 0.5, 0.5, 0.5], [0.5, 0.5, 0.5, 0.5]] },
    { id: "cote", label: "Photo d'un côté", cells: [[0.45, 0, 0.55, 1]] },
    { id: "pip", label: "Photo dans la photo", cells: [[0, 0, 1, 1], [0.62, 0.07, 0.33, 0.42]] },
    { id: "rond", label: "Portrait rond", cells: [{ sq: [0.74, 0.5, 0.74] }], shape: "cercle" },
    { id: "trio-rond", label: "Trois ronds", cells: [{ sq: [0.2, 0.5, 0.44] }, { sq: [0.5, 0.5, 0.44] }, { sq: [0.8, 0.5, 0.44] }], shape: "cercle" },
  ];
  const FREE_FRAMES = [
    { id: "rect", label: "Rectangle", svg: '<rect x="12" y="5" width="36" height="26" fill="#3b4252" stroke="#9aa1ae" stroke-dasharray="3 2"/>', w: 0.42, h: 0.6, shape: "" },
    { id: "arrondi", label: "Arrondi", svg: '<rect x="16" y="4" width="28" height="28" rx="6" fill="#3b4252" stroke="#9aa1ae" stroke-dasharray="3 2"/>', sq: 0.5, shape: "arrondi" },
    { id: "rond", label: "Rond", svg: '<circle cx="30" cy="18" r="14" fill="#3b4252" stroke="#9aa1ae" stroke-dasharray="3 2"/>', sq: 0.5, shape: "cercle" },
  ];
  function slotRect(sl, w = W(), h = Hh(), unit = U()) {
    const port = h > w * 1.05, g = (sl.g || 0) * unit;
    if (sl.sq) {
      let [cx, cy] = sl.sq;
      const s = sl.sq[2];
      if (port) [cx, cy] = [cy, cx];
      const room = 2 * Math.min(cx * w, w - cx * w, cy * h, h - cy * h) * 0.96;
      const d = Math.max(20, Math.min(s * Math.min(w, h), room) - g);
      return { cx: cx * w, cy: cy * h, fw: d, fh: d };
    }
    let [x, y, cw, ch] = sl.r;
    if (port) [x, y, cw, ch] = [y, x, ch, cw];
    const near = (v, t) => Math.abs(v - t) < 0.001;
    const L = x * w + (near(x, 0) ? g : g / 2), T = y * h + (near(y, 0) ? g : g / 2);
    const R = (x + cw) * w - (near(x + cw, 1) ? g : g / 2), B = (y + ch) * h - (near(y + ch, 1) ? g : g / 2);
    return { cx: (L + R) / 2, cy: (T + B) / 2, fw: Math.max(20, R - L), fh: Math.max(20, B - T) };
  }
  function gridIcon(gr) {
    const [bw, bh] = BASE[S.format], k = Math.min(60 / bw, 34 / bh), w = bw * k, h = bh * k, ox = (60 - w) / 2, oy = (36 - h) / 2;
    const cells = gr.cells.map((c) => slotRect(Array.isArray(c) ? { r: c, g: 2.2 } : { sq: c.sq, g: 2.2 }, w, h, 1));
    const col = (i) => (i ? "#5b6b8a" : "#7c8db0");
    return `<rect x="${ox}" y="${oy}" width="${w}" height="${h}" fill="#0b0d11"/>` + cells.map((r, i) => gr.shape === "cercle"
      ? `<circle cx="${ox + r.cx}" cy="${oy + r.cy}" r="${r.fw / 2}" fill="${col(i)}"/>`
      : `<rect x="${ox + r.cx - r.fw / 2}" y="${oy + r.cy - r.fh / 2}" width="${r.fw}" height="${r.fh}" fill="${col(i)}"${i && gr.id === "pip" ? ' stroke="#fff" stroke-width=".8"' : ""}/>`).join("");
  }
  function renderGrids() {
    $("#grilles").innerHTML = GRIDS.map((g) => `<button data-grille="${g.id}" title="${esc(g.label)}"><svg viewBox="0 0 60 36" aria-hidden="true">${gridIcon(g)}</svg>${esc(g.label)}</button>`).join("");
  }
  function shapeEmpty(o) {
    const m = Math.min(o.width, o.height) * 0.08;
    const r = o.fxShape === "cercle" ? [o.width / 2, o.height / 2] : o.fxShape === "arrondi" ? [m, m] : [0, 0];
    o.set({ rx: r[0], ry: r[1] });
    o.dirty = true;
  }
  function makeEmptyFrame(rect, extra = {}) {
    const o = new F.Rect({ left: rect.cx, top: rect.cy, width: rect.fw, height: rect.fh, fill: "#323846", strokeWidth: 0, angle: extra.angle || 0,
      role: "cadre-vide", name: "Cadre photo (vide)", cadre: { slot: extra.slot || null }, fxShape: extra.fxShape || "" });
    shapeEmpty(o);
    return o;
  }
  /* Photo dans son cadre : recadrage (cropX, cropY, width, height) et échelle pour couvrir fw × fh exactement. */
  function frameApply(o) {
    const c = o.cadre, { width: nw, height: nh } = o.getOriginalSize();
    const z = clamp(c.z || 1, 1, 60), k = Math.max(c.fw / nw, c.fh / nh) * z;
    const w = Math.min(nw, c.fw / k), h = Math.min(nh, c.fh / k);
    const cx = clamp((c.fx ?? 0.5) * nw, w / 2, nw - w / 2), cy = clamp((c.fy ?? 0.5) * nh, h / 2, nh - h / 2);
    o.cadre = { ...c, z, fx: cx / nw, fy: cy / nh };
    o.set({ cropX: cx - w / 2, cropY: cy - h / 2, width: w, height: h, scaleX: k, scaleY: k });
    if (o.fxShape) setShape(o, o.fxShape); else o.clipPath = undefined;
    o.dirty = true;
    o.setCoords();
  }
  /* Bords coupés : le cadre suit le recadrage actuel de la photo, sans la déplacer ni la zoomer (échelle gardée). */
  function syncFrame(o) {
    const { width: nw, height: nh } = o.getOriginalSize(), k = o.scaleX, fw = o.width * k, fh = o.height * k;
    o.cadre = { ...o.cadre, fw, fh, fx: (o.cropX + o.width / 2) / nw, fy: (o.cropY + o.height / 2) / nh,
      z: k / Math.max(fw / nw, fh / nh), slot: null };
  }
  function frameCut(o, side, pct) { setCrop(o, side, pct); syncFrame(o); }
  /* Nouvelle taille du cadre (px de la toile), centre gardé : la photo le couvre toujours, sans déformation. */
  function frameResize(o, fw, fh) {
    fw = clamp(fw, 20, W() * 1.5); fh = clamp(fh, 20, Hh() * 1.5);
    if (isEmptyFrame(o)) { o.set({ width: fw, height: fh, scaleX: 1, scaleY: 1 }); shapeEmpty(o); o.cadre = { ...o.cadre, slot: null }; }
    else { o.cadre = { ...o.cadre, fw, fh, slot: null }; frameApply(o); }
    o.setCoords();
  }
  /* Proportions du cadre (largeur / hauteur), surface à peu près gardée et cadre dans la toile ; « photo » : celles de la
     photo, entière dans le cadre. */
  function frameRatio(o, v) {
    const [fw, fh] = frameSize(o);
    let r = v === "photo" && !isEmptyFrame(o) ? o.getOriginalSize().width / o.getOriginalSize().height : Number(v);
    if (!(r > 0)) { const [a, b] = String(v).split(":").map(Number); r = a / b; }
    if (!(r > 0)) return;
    let w = Math.sqrt(fw * fh * r), h = w / r;
    const fit = Math.min(1, W() / w, Hh() / h);
    w *= fit; h *= fit;
    if (!isEmptyFrame(o)) o.cadre = { ...o.cadre, z: 1, ...(v === "photo" ? { fx: 0.5, fy: 0.5 } : {}) };
    frameResize(o, w, h);
  }
  function frameSize(o) { return isEmptyFrame(o) ? [o.width * o.scaleX, o.height * o.scaleY] : [o.cadre.fw, o.cadre.fh]; }
  function relayoutFrame(o, rect) {
    if (isEmptyFrame(o)) { o.set({ left: rect.cx, top: rect.cy, width: rect.fw, height: rect.fh, scaleX: 1, scaleY: 1 }); shapeEmpty(o); o.setCoords(); return; }
    o.cadre = { ...o.cadre, fw: rect.fw, fh: rect.fh };
    o.set({ left: rect.cx, top: rect.cy });
    frameApply(o);
  }
  function nextEmptyFrame(except) { return canvas.getObjects().find((o) => isEmptyFrame(o) && o !== except) || null; }
  async function fillFrame(fr, res, meta = {}) {
    const img = await F.FabricImage.fromURL(res.url, { crossOrigin: "anonymous" });
    if (!canvas.getObjects().includes(fr)) return null;                 // cadre supprimé pendant le chargement
    const old = isImage(fr) ? fr : null, [fw, fh] = frameSize(fr), f = (res.faces || [])[0];
    img.set({ left: fr.left, top: fr.top, angle: fr.angle, flipX: !!(old && old.flipX), role: "cadre",
      name: meta.name ? `Cadre · ${meta.name}` : "Cadre photo", srcPath: meta.srcPath || res.path || "", srcT: meta.srcT || 0,
      faces: res.faces || [], adj: old ? { ...(old.adj || {}) } : {}, fxShape: fr.fxShape || "", shadow: fr.shadow || null,
      opacity: fr.opacity ?? 1, globalCompositeOperation: fr.globalCompositeOperation || "source-over",
      cadre: { slot: fr.cadre ? fr.cadre.slot : null, fw, fh, z: 1, fx: f ? f[0] + f[2] / 2 : 0.5, fy: f ? Math.min(1, f[1] + f[3] * 0.85) : 0.5 } });
    frameApply(img);
    if (Object.keys(img.adj).length) applyAdj(img);
    controls(img);
    const idx = canvas.getObjects().indexOf(fr);
    H.mute++;
    if (S.pan === fr) togglePan(fr, false);
    canvas.remove(fr);
    canvas.insertAt(Math.max(0, idx), img);
    H.mute--;
    canvas.setActiveObject(img);
    canvas.requestRenderAll();
    commit(); props();
    return img;
  }
  function emptyFrameOf(o) {
    const e = makeEmptyFrame({ cx: o.left, cy: o.top, fw: o.cadre.fw, fh: o.cadre.fh }, { slot: o.cadre.slot, fxShape: o.fxShape, angle: o.angle });
    controls(e);
    const idx = canvas.getObjects().indexOf(o);
    if (S.pan === o) togglePan(o, false);
    H.mute++;
    canvas.remove(o);
    canvas.insertAt(Math.max(0, idx), e);
    H.mute--;
    canvas.setActiveObject(e);
    canvas.requestRenderAll();
    commit(); props();
  }
  /* Mise en page : remplace les cadres de la mise en page précédente ; leurs photos passent dans les nouvelles cases. */
  function placeGrid(gr) {
    const old = canvas.getObjects().filter((o) => isFrame(o) && o.cadre.slot);
    const photos = old.filter(isImage);
    const idx = old.length ? canvas.getObjects().indexOf(old[0]) : aboveBackgrounds();
    if (S.pan) togglePan(S.pan, false);
    H.mute++;
    canvas.discardActiveObject();
    for (const o of old) if (isEmptyFrame(o) || photos.indexOf(o) < gr.cells.length) canvas.remove(o);
    const made = gr.cells.map((cell, i) => {
      const slot = Array.isArray(cell) ? { r: cell, g: S.gap, grid: gr.id } : { sq: cell.sq, g: S.gap, grid: gr.id };
      const rect = slotRect(slot), ph = photos[i];
      let o;
      if (ph) {
        ph.set({ angle: 0 });
        ph.cadre = { ...ph.cadre, slot };
        ph.fxShape = gr.shape || "";
        relayoutFrame(ph, rect);
        o = ph;
      } else o = makeEmptyFrame(rect, { slot, fxShape: gr.shape || "" });
      controls(o);
      canvas.insertAt(Math.min(idx + i, canvas.getObjects().length), o);
      return o;
    });
    for (const o of photos.slice(gr.cells.length)) o.cadre = { ...o.cadre, slot: null };   // photos en trop : gardées, libres
    H.mute--;
    const first = made.find(isEmptyFrame) || made[0];
    canvas.setActiveObject(first);
    canvas.requestRenderAll();
    commit(); props();
    const n = made.filter(isEmptyFrame).length;
    msg(n ? `Mise en page « ${gr.label} » : ${n} cadre(s) à remplir. Clique sur une image de la médiathèque, importe une photo ou glisse-la sur un cadre.`
      : `Mise en page « ${gr.label} » : tes photos ont été replacées.`, false, 9000);
  }
  function addFreeFrame(def) {
    const d = def.sq ? def.sq * Math.min(W(), Hh()) : 0;
    const o = makeEmptyFrame({ cx: W() / 2, cy: Hh() / 2, fw: d || W() * def.w, fh: d || Hh() * def.h }, { fxShape: def.shape });
    controls(o);
    canvas.add(o);
    canvas.setActiveObject(o);
    canvas.requestRenderAll();
    commit();
  }
  function setGap(v) {
    S.gap = v;
    for (const o of canvas.getObjects()) {
      if (!isFrame(o) || !o.cadre.slot) continue;
      o.cadre = { ...o.cadre, slot: { ...o.cadre.slot, g: v } };
      relayoutFrame(o, slotRect(o.cadre.slot));
    }
    canvas.requestRenderAll();
    commit();
  }
  /* Netteté d'une image à la résolution d'export : pixels de l'image visibles / pixels à remplir. */
  function sharpness(o) {
    const [rw] = (S.cfg.formats[S.format] || [])[S.res] || BASE[S.format];
    const shown = isFrame(o) ? o.cadre.fw : o.width * Math.abs(o.scaleX);
    const need = shown * rw / W();
    return { have: Math.round(o.width), need: Math.round(need), r: o.width / Math.max(1, need), rw };
  }
  function qualityLine(o) {
    const q = sharpness(o);
    if (q.r >= 0.98) return `<p class="qualite ok">✓ Netteté parfaite en ${q.rw} px de large : ${q.have} px d'image pour ${q.need} px à remplir.</p>`;
    if (q.r >= 0.7) return `<p class="qualite moyen">≈ Bonne netteté : la photo est agrandie ×${round(1 / q.r, 1)} à l'export (${q.have} px pour ${q.need} px).</p>`;
    return `<p class="qualite faible">⚠ Photo trop petite pour ${q.rw} px : ${q.have} px pour ${q.need} px. Elle sera floue : prends une photo plus grande, dézoome ou baisse la résolution.</p>`;
  }
  // repositionnement de la photo dans son cadre (double-clic) : glisser = déplacer, molette = zoomer
  function togglePan(o, on = S.pan !== o) {
    if (S.pan) S.pan.set({ lockMovementX: false, lockMovementY: false, hoverCursor: null });
    S.pan = on ? o : null;
    S.panStart = null;
    if (on) {
      o.set({ lockMovementX: true, lockMovementY: true, hoverCursor: "grab" });
      if (active() !== o) canvas.setActiveObject(o);
      msg("Repositionnement : fais glisser la photo dans son cadre, la molette zoome. Double-clique ou Échap pour terminer.", false, 9000);
    }
    canvas.requestRenderAll();
    props();
  }
  function scenePoint(e) {
    const r = canvas.upperCanvasEl.getBoundingClientRect();
    return new F.Point((e.clientX - r.left) * W() / r.width, (e.clientY - r.top) * Hh() / r.height);
  }
  function frameAt(e) {
    const p = scenePoint(e);
    return [...canvas.getObjects()].reverse().find((o) => isFrame(o) && o.visible !== false && o.containsPoint(p)) || null;
  }

  // --------------------------------------------------------------------------- textes
  const LEVELS = {
    titre: { text: "TITRE QUI ACCROCHE", name: "Titre", fontFamily: "Anton", fontSize: 128, fill: "#FFFFFF", stroke: "#000000",
      strokeWidth: 12, lineHeight: 0.95, wrap: 0.84, y: 0.62, shadow: ["rgba(0,0,0,0.55)", 18, 5, 7] },
    sous: { text: "Le sous-titre qui complète", name: "Sous-titre", fontFamily: "Montserrat", fontWeight: 800, fontSize: 50,
      fill: "#FFFFFF", wrap: 0.72, y: 0.8, shadow: ["rgba(0,0,0,0.6)", 10, 2, 3] },
    accroche: { text: "EXCLUSIF", name: "Accroche", fontFamily: "Montserrat", fontWeight: 900, fontSize: 40, fill: "#FFFFFF",
      bg: "badge", bgPad: 14, bgRadius: 10, x: 0.16, y: 0.13, angle: -3 },
    chiffre: { text: "#1", name: "Chiffre", fontFamily: "Anton", fontSize: 240, fill: "accent", stroke: "#000000", strokeWidth: 12,
      x: 0.16, y: 0.5, shadow: ["rgba(0,0,0,0.5)", 20, 6, 8] },
    legende: { text: "Nom · source · date", name: "Légende", fontFamily: "Montserrat", fontWeight: 600, fontSize: 26,
      fill: "#FFFFFF", bg: "rgba(0,0,0,0.6)", bgPad: 9, bgRadius: 6, x: 0.2, y: 0.92 },
    manuscrit: { text: "regarde ça !", name: "Note", fontFamily: "Caveat", fontWeight: 700, fontSize: 70, fill: "accent",
      x: 0.78, y: 0.2, angle: -7, shadow: ["rgba(0,0,0,0.6)", 8, 2, 3] },
  };
  function colorOf(v) { return v === "accent" ? S.accent : v === "badge" ? S.badge : v; }
  function fitWidth(o) {
    o.set({ width: 4000 });
    o.initDimensions();
    const w = Math.max(...o._textLines.map((_l, i) => o.getLineWidth(i)));
    o.set({ width: Math.ceil(w + 4) });
    o.initDimensions();
  }
  /* Texte avec les *mots* entre étoiles dans la couleur d'accent. */
  function richText(o, raw, color) {
    const parts = String(raw).split("*");
    const plain = parts.join("");
    o.set({ text: plain, styles: {} });
    o.initDimensions();
    let pos = 0;
    parts.forEach((p, i) => {
      if (i % 2 === 1 && p) o.setSelectionStyles({ fill: color }, pos, pos + p.length);
      pos += p.length;
    });
  }
  async function addText(level, over = {}) {
    const L = { ...LEVELS[level], ...over };
    const u = U();
    const o = new F.Textbox("", {
      fontFamily: L.fontFamily, fontWeight: L.fontWeight || 400, fontSize: L.fontSize * u, fill: colorOf(L.fill),
      stroke: L.stroke || null, strokeWidth: (L.strokeWidth || 0) * u, paintFirst: "stroke", strokeLineJoin: "round",
      lineHeight: L.lineHeight || 1.05, textAlign: "center", angle: L.angle || 0, name: L.name, role: L.role || "texte",
      backgroundColor: L.bg ? colorOf(L.bg) : "", bgPad: (L.bgPad || 0) * u, bgRadius: (L.bgRadius || 0) * u,
      shadow: L.shadow ? shadow(L.shadow[0], L.shadow[1] * u, L.shadow[2] * u, L.shadow[3] * u) : null,
      splitByGrapheme: false, objectCaching: false,
    });
    await ensureFont(L.fontFamily);
    richText(o, over.text !== undefined ? L.text : T(L.text), S.accent);      // texte par défaut dans la langue choisie
    if (L.wrap) {
      o.set({ width: W() * L.wrap });
      o.initDimensions();
      if (o._textLines.length === 1) fitWidth(o);          // texte court : cadre ajusté au texte
      while (o.height > Hh() * 0.42 && o.fontSize > 24 * u) { o.set("fontSize", o.fontSize * 0.92); o.initDimensions(); }
    } else fitWidth(o);
    o.set({ left: W() * (L.x ?? 0.5), top: Hh() * (L.y ?? 0.5) });
    keepInside(o);
    controls(o);
    canvas.add(o);
    if (over.select !== false) canvas.setActiveObject(o);
    canvas.requestRenderAll();
    commit();
    return o;
  }
  /* Garde un élément dans la miniature (marge comprise), s'il est plus petit qu'elle. */
  function keepInside(o) {
    o.setCoords();
    const r = o.getBoundingRect(), m = (o.bgPad || 0) + 10 * U();
    let dx = 0, dy = 0;
    if (r.width + 2 * m <= W()) { if (r.left < m) dx = m - r.left; else if (r.left + r.width > W() - m) dx = W() - m - r.left - r.width; }
    if (r.height + 2 * m <= Hh()) { if (r.top < m) dy = m - r.top; else if (r.top + r.height > Hh() - m) dy = Hh() - m - r.top - r.height; }
    o.set({ left: o.left + dx, top: o.top + dy });
    o.setCoords();
  }
  const TEXT_STYLES = [
    { id: "impact", label: "IMPACT", css: "font:400 22px Anton;color:#fff;-webkit-text-stroke:1.5px #000;text-shadow:2px 3px 4px #000",
      set: { fontFamily: "Anton", fill: "#FFFFFF", stroke: "#000000", sw: 12, sh: ["rgba(0,0,0,0.55)", 18, 5, 7] } },
    { id: "jaune", label: "CONTOUR", css: "font:400 22px Anton;color:#111;-webkit-text-stroke:1.5px #FFD60A",
      set: { fontFamily: "Anton", fill: "#111111", stroke: "#FFD60A", sw: 10 } },
    { id: "or", label: "DÉGRADÉ OR", css: "font:400 20px Anton;background:linear-gradient(#FFF3B0,#FFB800,#B86E00);-webkit-background-clip:text;color:transparent;-webkit-text-stroke:1px #2b1600",
      set: { fontFamily: "Anton", grad: ["#FFF3B0", "#FFB800", "#B86E00"], stroke: "#2B1600", sw: 8, sh: ["rgba(0,0,0,0.5)", 14, 4, 6] } },
    { id: "feu", label: "FEU", css: "font:400 22px Anton;background:linear-gradient(#FFE14D,#FF7A00,#D7261E);-webkit-background-clip:text;color:transparent;-webkit-text-stroke:1px #000",
      set: { fontFamily: "Anton", grad: ["#FFE14D", "#FF7A00", "#D7261E"], stroke: "#000000", sw: 10, sh: ["rgba(0,0,0,0.5)", 16, 4, 6] } },
    { id: "glace", label: "GLACE", css: "font:400 22px Anton;background:linear-gradient(#FFFFFF,#7FE7FF,#1C8DD9);-webkit-background-clip:text;color:transparent;-webkit-text-stroke:1px #00203a",
      set: { fontFamily: "Anton", grad: ["#FFFFFF", "#7FE7FF", "#1C8DD9"], stroke: "#00203A", sw: 9 } },
    { id: "neon", label: "Néon", css: "font:900 20px Montserrat;color:#fff;text-shadow:0 0 6px #FF2BD6,0 0 12px #FF2BD6",
      set: { fontFamily: "Montserrat", fontWeight: 900, fill: "#FFFFFF", stroke: "#FF2BD6", sw: 3, sh: ["#FF2BD6", 34, 0, 0] } },
    { id: "dure", label: "OMBRE DURE", css: "font:400 22px 'Bebas Neue';color:#fff;text-shadow:3px 3px 0 #E53935",
      set: { fontFamily: "Bebas Neue", fill: "#FFFFFF", sh: ["#E53935", 0, 9, 9] } },
    { id: "etiquette", label: "ÉTIQUETTE", css: "font:900 14px Montserrat;color:#fff;background:#E53935;padding:4px 7px;border-radius:5px",
      set: { fontFamily: "Montserrat", fontWeight: 900, fill: "#FFFFFF", bg: "#E53935", pad: 14, radius: 8 } },
    { id: "surligne", label: "SURLIGNÉ", css: "font:900 14px Montserrat;color:#111;background:#FFD60A;padding:3px 6px",
      set: { fontFamily: "Montserrat", fontWeight: 900, fill: "#111111", bg: "#FFD60A", pad: 8, radius: 2 } },
    { id: "bd", label: "BANG !", css: "font:400 22px Bangers;color:#FFD60A;-webkit-text-stroke:1.2px #111;text-shadow:2px 2px 0 #111",
      set: { fontFamily: "Bangers", fill: "#FFD60A", stroke: "#111111", sw: 8, sh: ["#111111", 0, 6, 6] } },
    { id: "retro", label: "RETRO", css: "font:400 12px 'Press Start 2P';color:#00E5FF;text-shadow:2px 2px 0 #FF1744",
      set: { fontFamily: "Press Start 2P", fill: "#00E5FF", sh: ["#FF1744", 0, 5, 5] } },
    { id: "journal", label: "Le Journal", css: "font:400 20px 'Unifraktur Maguntia';color:#111;background:#efe6cc;padding:2px 6px",
      set: { fontFamily: "Unifraktur Maguntia", fill: "#111111" } },
    { id: "machine", label: "Machine", css: "font:700 15px 'Courier New';color:#111;background:#f4f1e8;padding:3px 6px",
      set: { fontFamily: "Courier New", fontWeight: 700, fill: "#111111", bg: "rgba(244,241,232,0.92)", pad: 8, radius: 2 } },
    { id: "marqueur", label: "Marqueur", css: "font:400 18px 'Permanent Marker';color:#fff;text-shadow:1px 2px 3px #000",
      set: { fontFamily: "Permanent Marker", fill: "#FFFFFF", sh: ["rgba(0,0,0,0.6)", 8, 2, 3] } },
    { id: "elegant", label: "Élégant", css: "font:italic 700 20px 'Playfair Display';color:#fff;text-shadow:0 2px 6px #000",
      set: { fontFamily: "Playfair Display", fontWeight: 700, fontStyle: "italic", fill: "#FFFFFF", sh: ["rgba(0,0,0,0.6)", 14, 0, 4] } },
    { id: "minimal", label: "M I N I M A L", css: "font:600 12px Montserrat;color:#fff;letter-spacing:3px",
      set: { fontFamily: "Montserrat", fontWeight: 600, fill: "#FFFFFF", spacing: 320 } },
  ];
  async function applyTextStyle(o, st) {
    const u = U(), s = st.set;
    o.set({ fontFamily: s.fontFamily, fontWeight: s.fontWeight || 400, fontStyle: s.fontStyle || "normal",
      fill: s.grad ? gradient(s.grad) : s.fill, stroke: s.stroke || null, strokeWidth: (s.sw || 0) * u,
      shadow: s.sh ? shadow(s.sh[0], s.sh[1] * u, s.sh[2] * u, s.sh[3] * u) : null, backgroundColor: s.bg || "",
      bgPad: (s.pad || 0) * u, bgRadius: (s.radius || 0) * u, charSpacing: s.spacing || 0 });
    o.dirty = true;
    await ensureFont(s.fontFamily);
    o.initDimensions(); o.setCoords();
    canvas.requestRenderAll();
    commit(); props();
  }

  // --------------------------------------------------------------------------- éléments (bandeaux, formes, emojis)
  function brushPath(w, h, seed) {
    const r = rng(seed), pts = [], n = 22;
    for (let i = 0; i <= n; i++) pts.push([w * i / n, (r() - 0.5) * h * 0.14]);
    for (let i = 1; i < 6; i++) pts.push([w + (r() - 0.25) * h * 0.22, h * i / 6]);
    for (let i = n; i >= 0; i--) pts.push([w * i / n, h + (r() - 0.5) * h * 0.14]);
    for (let i = 5; i > 0; i--) pts.push([(r() - 0.75) * h * 0.22, h * i / 6]);
    return "M " + pts.map((p) => p.map((v) => v.toFixed(1)).join(" ")).join(" L ") + " Z";
  }
  function starPoints(n, outer, inner) {
    const pts = [];
    for (let i = 0; i < n * 2; i++) {
      const a = Math.PI * i / n - Math.PI / 2, r = i % 2 ? inner : outer;
      pts.push({ x: Math.cos(a) * r, y: Math.sin(a) * r });
    }
    return pts;
  }
  const BANDS = [
    { id: "pleine", label: "Bande pleine", svg: '<rect x="2" y="12" width="56" height="12" fill="#E53935"/>',
      make: () => new F.Rect({ width: W(), height: Hh() * 0.16, fill: S.badge, left: W() / 2, top: Hh() * 0.86, name: "Bandeau" }) },
    { id: "inclinee", label: "Inclinée", svg: '<rect x="0" y="12" width="60" height="11" fill="#FFD60A" transform="rotate(-6 30 18)"/>',
      make: () => new F.Rect({ width: W() * 1.1, height: Hh() * 0.14, fill: S.accent, left: W() / 2, top: Hh() * 0.5, angle: -4, name: "Bandeau incliné" }) },
    { id: "pinceau", label: "Pinceau", svg: '<path d="M4 11 L56 9 L58 25 L3 26 Z" fill="#111"/>',
      make: () => new F.Path(brushPath(W() * 0.8, Hh() * 0.17, Math.floor(Math.random() * 1e6)), { fill: "#111111", left: W() / 2, top: Hh() * 0.5, name: "Coup de pinceau" }) },
    { id: "etiquette", label: "Étiquette", svg: '<rect x="12" y="10" width="36" height="16" rx="5" fill="#E53935"/>',
      make: () => new F.Rect({ width: W() * 0.3, height: Hh() * 0.1, rx: 14 * U(), ry: 14 * U(), fill: S.badge, left: W() * 0.2, top: Hh() * 0.14, name: "Étiquette" }) },
    { id: "ruban", label: "Ruban", svg: '<path d="M2 10 H58 L52 18 L58 26 H2 L8 18 Z" fill="#E53935"/>',
      make: () => { const w = W() * 0.62, h = Hh() * 0.13, n = h * 0.45;
        return new F.Polygon([{ x: 0, y: 0 }, { x: w, y: 0 }, { x: w - n, y: h / 2 }, { x: w, y: h }, { x: 0, y: h }, { x: n, y: h / 2 }], { fill: S.badge, left: W() / 2, top: Hh() * 0.82, name: "Ruban" }); } },
    { id: "degrade", label: "Dégradé sombre", svg: '<defs><linearGradient id="gd" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000"/></linearGradient></defs><rect x="2" y="2" width="56" height="30" fill="url(#gd)"/>',
      make: () => new F.Rect({ width: W(), height: Hh() * 0.55, left: W() / 2, top: Hh() * 0.725, name: "Dégradé de lisibilité",
        fill: gradient(["rgba(0,0,0,0)", "rgba(0,0,0,0.88)"]) }) },
    { id: "degrade-cote", label: "Dégradé côté", svg: '<defs><linearGradient id="gc" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#000"/><stop offset="1" stop-color="#000" stop-opacity="0"/></linearGradient></defs><rect x="2" y="2" width="56" height="30" fill="url(#gc)"/>',
      make: () => new F.Rect({ width: W() * 0.6, height: Hh(), left: W() * 0.3, top: Hh() / 2, name: "Dégradé latéral",
        fill: gradient(["rgba(0,0,0,0.9)", "rgba(0,0,0,0)"], "h") }) },
    { id: "cadre", label: "Cadre", svg: '<rect x="5" y="5" width="50" height="24" fill="none" stroke="#FFD60A" stroke-width="3"/>',
      make: () => new F.Rect({ width: W() * 0.9, height: Hh() * 0.86, fill: "", stroke: S.accent, strokeWidth: 14 * U(), left: W() / 2, top: Hh() / 2, name: "Cadre" }) },
    { id: "bulle", label: "Bulle", svg: '<path d="M8 6 H52 Q56 6 56 10 V22 Q56 26 52 26 H24 L14 32 L16 26 H8 Q4 26 4 22 V10 Q4 6 8 6 Z" fill="#fff"/>',
      make: () => { const w = W() * 0.34, h = Hh() * 0.2, r = 18 * U();
        const d = `M ${r} 0 H ${w - r} Q ${w} 0 ${w} ${r} V ${h - r} Q ${w} ${h} ${w - r} ${h} H ${w * 0.4} L ${w * 0.18} ${h * 1.35} L ${w * 0.24} ${h} H ${r} Q 0 ${h} 0 ${h - r} V ${r} Q 0 0 ${r} 0 Z`;
        return new F.Path(d, { fill: "#FFFFFF", left: W() * 0.7, top: Hh() * 0.25, name: "Bulle", shadow: shadow("rgba(0,0,0,0.4)", 16 * U(), 0, 6 * U()) }); } },
  ];
  const SHAPES = [
    { id: "rect", label: "Rectangle", svg: '<rect x="12" y="6" width="36" height="24" rx="3" fill="#FFD60A"/>',
      make: () => new F.Rect({ width: 300 * U(), height: 200 * U(), rx: 10 * U(), ry: 10 * U(), fill: S.accent, left: W() / 2, top: Hh() / 2, name: "Rectangle" }) },
    { id: "rond", label: "Rond", svg: '<circle cx="30" cy="18" r="13" fill="#FFD60A"/>',
      make: () => new F.Circle({ radius: 110 * U(), fill: S.accent, left: W() / 2, top: Hh() / 2, name: "Rond" }) },
    { id: "triangle", label: "Triangle", svg: '<path d="M30 4 L46 30 H14 Z" fill="#FFD60A"/>',
      make: () => new F.Triangle({ width: 220 * U(), height: 200 * U(), fill: S.accent, left: W() / 2, top: Hh() / 2, name: "Triangle" }) },
    { id: "etoile", label: "Étoile", svg: '<path d="M30 3 L34 14 L46 14 L36 21 L40 32 L30 25 L20 32 L24 21 L14 14 L26 14 Z" fill="#FFD60A"/>',
      make: () => new F.Polygon(starPoints(5, 120 * U(), 52 * U()), { fill: S.accent, left: W() / 2, top: Hh() / 2, name: "Étoile" }) },
    { id: "explosion", label: "Explosion", svg: '<path d="M30 2 L34 11 L44 6 L41 16 L52 18 L42 23 L47 32 L36 28 L30 34 L25 28 L13 32 L18 23 L8 18 L19 16 L16 6 L26 11 Z" fill="#E53935"/>',
      make: () => new F.Polygon(starPoints(12, 150 * U(), 105 * U()), { fill: S.badge, left: W() * 0.8, top: Hh() * 0.25, name: "Explosion", stroke: "#FFFFFF", strokeWidth: 6 * U() }) },
    { id: "fleche", label: "Flèche", svg: '<path d="M6 14 H38 V8 L54 18 L38 28 V22 H6 Z" fill="#E53935"/>',
      make: () => { const k = U(); return new F.Path(`M 0 ${30 * k} H ${150 * k} V 0 L ${230 * k} ${55 * k} L ${150 * k} ${110 * k} V ${80 * k} H 0 Z`,
        { fill: S.badge, stroke: "#FFFFFF", strokeWidth: 6 * k, left: W() / 2, top: Hh() / 2, name: "Flèche", shadow: shadow("rgba(0,0,0,0.45)", 14 * k, 0, 5 * k) }); } },
    { id: "courbe", label: "Flèche courbe", svg: '<path d="M8 28 Q22 4 50 12 M42 5 L51 12 L43 20" fill="none" stroke="#E53935" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/>',
      make: () => { const k = U(); return new F.Path(`M ${10 * k} ${170 * k} Q ${70 * k} ${20 * k} ${240 * k} ${50 * k} M ${200 * k} ${10 * k} L ${244 * k} ${50 * k} L ${196 * k} ${88 * k}`,
        { fill: "", stroke: S.badge, strokeWidth: 16 * k, strokeLineCap: "round", strokeLineJoin: "round", left: W() / 2, top: Hh() / 2, name: "Flèche courbe", shadow: shadow("rgba(0,0,0,0.5)", 10 * k, 0, 4 * k) }); } },
    { id: "entourage", label: "Entourer", svg: '<ellipse cx="30" cy="18" rx="24" ry="12" fill="none" stroke="#E53935" stroke-width="3.5"/>',
      make: () => new F.Ellipse({ rx: 150 * U(), ry: 95 * U(), fill: "", stroke: S.badge, strokeWidth: 12 * U(), left: W() / 2, top: Hh() / 2, name: "Cercle rouge", shadow: shadow("rgba(0,0,0,0.5)", 10 * U(), 0, 3 * U()) }) },
    { id: "souligne", label: "Soulignement", svg: '<path d="M4 20 L56 17 L56 23 L4 25 Z" fill="#E53935"/>',
      make: () => new F.Path(brushPath(W() * 0.45, 22 * U(), Math.floor(Math.random() * 1e6)), { fill: S.badge, left: W() / 2, top: Hh() * 0.75, name: "Soulignement" }) },
    { id: "ligne", label: "Ligne", svg: '<rect x="4" y="16" width="52" height="4" fill="#fff"/>',
      make: () => new F.Rect({ width: W() * 0.4, height: 8 * U(), fill: "#FFFFFF", left: W() / 2, top: Hh() / 2, name: "Ligne" }) },
    { id: "coche", label: "Validé", svg: '<circle cx="30" cy="18" r="14" fill="#22c55e"/><path d="M22 18 L28 24 L39 12" fill="none" stroke="#fff" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/>',
      make: () => new F.Textbox("✅", { fontFamily: EMOJI_FONT, fontSize: 160 * U(), left: W() * 0.8, top: Hh() * 0.3, role: "emoji", name: "Validé", objectCaching: false }) },
    { id: "croix", label: "Refusé", svg: '<circle cx="30" cy="18" r="14" fill="#ef4444"/><path d="M24 12 L36 24 M36 12 L24 24" stroke="#fff" stroke-width="3.5" stroke-linecap="round"/>',
      make: () => new F.Textbox("❌", { fontFamily: EMOJI_FONT, fontSize: 160 * U(), left: W() * 0.2, top: Hh() * 0.3, role: "emoji", name: "Refusé", objectCaching: false }) },
  ];
  const EMOJIS = ["😱", "🤯", "😂", "😍", "🥶", "😡", "🔥", "💰", "💯", "⚠️", "🚨", "❗", "❓", "👉", "👀", "⭐", "❤️", "🏆", "📈", "📉", "💀", "🎁", "⏰", "🚀"];
  function addShape(def) {
    const o = def.make();
    if (!(o instanceof F.Textbox) && !o.role) o.role = "forme";
    if (o instanceof F.Textbox) fitWidth(o);
    controls(o);
    canvas.add(o);
    if (o.name === "Dégradé de lisibilité" || o.name === "Dégradé latéral") canvas.moveObjectTo(o, aboveBackgrounds());
    canvas.setActiveObject(o);
    canvas.requestRenderAll();
    commit();
  }
  function addEmoji(e) {
    const o = new F.Textbox(e, { fontFamily: EMOJI_FONT, fontSize: 170 * U(), left: W() * 0.8, top: Hh() * 0.25, role: "emoji", name: "Emoji " + e,
      shadow: shadow("rgba(0,0,0,0.45)", 16 * U(), 0, 6 * U()), objectCaching: false });
    fitWidth(o);
    controls(o);
    canvas.add(o);
    canvas.setActiveObject(o);
    canvas.requestRenderAll();
    commit();
  }

  // --------------------------------------------------------------------------- styles (traitement des couleurs) et finitions
  const LOOKS = [
    { id: "naturel", label: "Naturel", chip: "linear-gradient(90deg,#6b8e9e,#d9c7a3)", adj: {} },
    { id: "pop", label: "Pop saturé", chip: "linear-gradient(90deg,#ff006e,#ffbe0b,#3a86ff)", adj: { contrast: 22, saturation: 40, vibrance: 30, brightness: 4, sharpen: 25 } },
    { id: "cinema", label: "Cinéma", chip: "linear-gradient(90deg,#0f4c5c,#e36414)", adj: { contrast: 24, saturation: -12, temp: 14, sharpen: 15 } },
    { id: "archive", label: "Archive sépia", chip: "linear-gradient(90deg,#3b2a1a,#d9b98a)", adj: { sepia: true, contrast: 12, noise: 25, brightness: -3 } },
    { id: "nb", label: "N&B dramatique", chip: "linear-gradient(90deg,#000,#888,#fff)", adj: { bw: true, contrast: 40, brightness: -4, sharpen: 25 } },
    { id: "froid", label: "Froid", chip: "linear-gradient(90deg,#1b3b6f,#9ad1f5)", adj: { temp: -35, saturation: -6, contrast: 10 } },
    { id: "chaud", label: "Chaud doré", chip: "linear-gradient(90deg,#9c3d00,#ffcf70)", adj: { temp: 40, brightness: 4, saturation: 10 } },
    { id: "nuit", label: "Néon nuit", chip: "linear-gradient(90deg,#240046,#ff2bd6,#00e5ff)", adj: { contrast: 28, saturation: 35, temp: -28, brightness: -8, hue: -8 } },
    { id: "pastel", label: "Pastel doux", chip: "linear-gradient(90deg,#ffc8dd,#bde0fe)", adj: { contrast: -18, saturation: -22, brightness: 10 } },
    { id: "delave", label: "Délavé", chip: "linear-gradient(90deg,#8d99ae,#edf2f4)", adj: { contrast: -24, brightness: 6, saturation: -16, noise: 10 } },
    { id: "horreur", label: "Horreur", chip: "linear-gradient(90deg,#000,#3a0a0a,#5b6b4a)", adj: { contrast: 35, saturation: -45, temp: -10, brightness: -14, noise: 20 } },
    { id: "vif", label: "Visage net", chip: "linear-gradient(90deg,#f4a261,#e9c46a)", adj: { contrast: 12, vibrance: 25, sharpen: 45, exposure: 8 } },
  ];
  function applyLook(look) {
    const sel = active();
    const imgs = sel && isImage(sel) ? [sel] : canvas.getObjects().filter(isImage);
    if (!imgs.length) { msg("Pose d'abord une image (onglet « Images »).", true); return; }
    for (const o of imgs) { o.adj = { ...look.adj }; applyAdj(o); }
    canvas.requestRenderAll();
    commit(); props();
    msg(`Style « ${look.label} » appliqué à ${imgs.length > 1 ? imgs.length + " images" : "l'image"}.`);
  }
  function aboveBackgrounds() {
    const objs = canvas.getObjects();
    let idx = -1;
    objs.forEach((o, i) => { if (o.role === "fond" || o.role === "modele") idx = i; });
    return idx + 1;
  }
  function sizeOverlay(o) {
    if (o.role === "bordure") {
      const sw = o.strokeWidth || 0;
      o.set({ width: W() - sw, height: Hh() - sw, left: W() / 2, top: Hh() / 2, scaleX: 1, scaleY: 1, angle: 0 });
    } else o.set({ width: W(), height: Hh(), left: W() / 2, top: Hh() / 2, scaleX: 1, scaleY: 1, angle: 0 });
    o.setCoords();
  }
  function overlay(role) { return canvas.getObjects().find((o) => o.role === role); }
  function setOverlay(role, value) {
    let o = overlay(role);
    if (!value) { if (o) canvas.remove(o); canvas.requestRenderAll(); commit(); return; }
    const isNew = !o;
    if (isNew) {
      o = new F.Rect({ role, name: { vignette: "Vignettage", lumiere: "Éclairage", ambiance: "Couleur d'ambiance", bordure: "Bordure" }[role], fx: {} });
      canvas.add(o);
    }
    o.fx = { ...(o.fx || {}), v: value };
    const v = value / 100;
    if (role === "vignette") o.set({ fill: new F.Gradient({ type: "radial", gradientUnits: "percentage",
      coords: { x1: 0.5, y1: 0.5, r1: 0.25, x2: 0.5, y2: 0.5, r2: 0.75 },
      colorStops: [{ offset: 0, color: "rgba(0,0,0,0)" }, { offset: 0.45, color: "rgba(0,0,0,0)" }, { offset: 1, color: `rgba(0,0,0,${round(0.92 * v, 3)})` }] }) });
    if (role === "lumiere") {
      const pos = { hg: [0.12, 0.08], h: [0.5, 0.0], hd: [0.88, 0.08], c: [0.5, 0.45] }[S.lightPos] || [0.12, 0.08];
      o.fx.pos = S.lightPos;
      o.set({ globalCompositeOperation: "screen", fill: new F.Gradient({ type: "radial", gradientUnits: "percentage",
        coords: { x1: pos[0], y1: pos[1], r1: 0, x2: pos[0], y2: pos[1], r2: 0.85 },
        colorStops: [{ offset: 0, color: `rgba(255,236,200,${round(0.95 * v, 3)})` }, { offset: 0.45, color: `rgba(255,190,120,${round(0.35 * v, 3)})` }, { offset: 1, color: "rgba(255,190,120,0)" }] }) });
    }
    if (role === "ambiance") {
      const c = $("#g-teinte-couleur").value;
      o.fx.color = c;
      o.set({ fill: c, opacity: v * 0.8, globalCompositeOperation: "soft-light" });
    }
    if (role === "bordure") {
      const c = $("#g-bordure-couleur").value;
      o.fx.color = c;
      o.set({ fill: "", stroke: c, strokeWidth: value * U(), strokeUniform: false });
    }
    sizeOverlay(o);
    controls(o);
    if (isNew) {
      if (role === "bordure") canvas.bringObjectToFront(o);
      else canvas.moveObjectTo(o, aboveBackgrounds());
    }
    o.dirty = true;
    canvas.requestRenderAll();
    commit();
  }
  function syncFinish() {
    for (const role of OVERLAYS) {
      const o = overlay(role);
      const v = o && o.fx ? o.fx.v || 0 : 0;
      const id = { vignette: "vignette", lumiere: "lumiere", ambiance: "teinte", bordure: "bordure" }[role];
      $("#g-" + id).value = v; $("#o-" + id).textContent = v;
      if (o && o.fx && o.fx.color) $(role === "ambiance" ? "#g-teinte-couleur" : "#g-bordure-couleur").value = o.fx.color;
      if (role === "lumiere" && o && o.fx && o.fx.pos) { S.lightPos = o.fx.pos; $$("#g-lumiere-pos button").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.pos === S.lightPos))); }
    }
    const img = canvas.getObjects().find(isImage);
    const g = img && img.adj ? img.adj.noise || 0 : 0;
    $("#g-grain").value = g; $("#o-grain").textContent = g;
  }

  // --------------------------------------------------------------------------- modèle de la page /miniature
  const IMG_SELECTS = ["#m-img1", "#m-img2", "#m-img3", "#m-img4"];   // images d'un modèle (4 au plus : moodboard)
  function fillTemplateTab() {
    const groups = {};
    for (const [k, t] of Object.entries(S.cfg.templates)) (groups[t.style || "autres"] ||= []).push([k, t]);
    $("#m-modele").innerHTML = Object.entries(groups).map(([st, list]) =>
      `<optgroup label="${esc(STYLE_NAMES[st] || st)}">${list.map(([k, t]) => `<option value="${k}">${t.ico} ${esc(t.name)}</option>`).join("")}</optgroup>`).join("");
    fillImageSelects();
  }
  function fillImageSelects() {
    const list = S.medias.filter((m) => m.kind === "image" || m.kind === "video");
    const opts = `<option value="">— illustrations de FilCutPush —</option>` + list.map((m) => `<option value="${esc(m.path)}">${m.kind === "video" ? "🎬 " : ""}${esc(m.name)}</option>`).join("");
    for (const id of IMG_SELECTS) { const keep = $(id).value; $(id).innerHTML = opts; $(id).value = keep; }
    const t = S.cfg.templates[$("#m-modele").value];
    for (let i = 2; i <= IMG_SELECTS.length; i++) $(`#m-img${i}-champ`).hidden = !t || t.images < i;   // une case par image du modèle
    if (t) $("#m-titre").placeholder = (t.example && t.example.titre) || "Ton titre";
  }
  function templateSpec() {
    const modele = $("#m-modele").value;
    const same = S.handoff && S.handoff.modele === modele;
    const h = same ? S.handoff : { ...(S.cfg.templates[modele].example || {}), images: (S.handoff || {}).images || [] };
    const imgs = [];
    for (const id of IMG_SELECTS) {
      const p = $(id).value;
      if (!p || $(id).closest("label").hidden) continue;
      const old = (h.images || []).find((it) => it.path === p);
      imgs.push({ path: p, t: old ? old.t : 0 });
    }
    return { ...h, modele, format: S.format, images: imgs, titre: $("#m-titre").value.trim() || h.titre || "",
      accent: $("#m-accent").value, badge_color: $("#m-badge").value };
  }
  async function applyTemplate(withText) {
    if (!TEMPLATE_FORMATS.includes(S.format)) { msg("Les modèles existent en 16:9, 9:16 et 1:1 : change le format d'abord.", true); return; }
    const spec = templateSpec();
    if (!spec.images.length) {           // sans image choisie : les illustrations de FilCutPush (comme la galerie)
      delete spec.images;
    }
    const btns = [$("#m-appliquer"), $("#m-fige")];
    btns.forEach((b) => { b.disabled = true; });
    const tname = (S.cfg.templates[spec.modele] || {}).name || spec.modele;
    const w = busy("Dessin du modèle…", tname, { tips: true });
    try {
      const res = await api("/api/miniature/studio/fond", { method: "POST", body: { spec: { ...spec, images: spec.images || [] }, textes: withText, objets: !withText } });
      w.step(withText ? "Pose du modèle…" : "Mise en place des textes…", withText ? tname : "Chaque texte devient un calque modifiable");
      for (const o of canvas.getObjects().filter((x) => x.role === "modele" || x.role === "modele-texte" || x.role === "modele-objet")) canvas.remove(o);
      const t = S.cfg.templates[spec.modele];
      const img = await addImage(res, { pose: "calque", role: "modele", name: `Modèle : ${t ? t.name : spec.modele}`, select: false });
      cover(img);
      canvas.sendObjectToBack(img);
      img.set({ locked: true }); controls(img);
      await templateObjects(img, res.objets || []);
      S.accent = spec.accent; S.badge = spec.badge_color;
      if (!withText) await templateTexts(spec);
      canvas.discardActiveObject();
      canvas.requestRenderAll();
      commit();
      msg(withText ? "Modèle posé tel quel (textes figés). Ajoute tes calques par-dessus." :
        (res.objets || []).length ? "Modèle posé : ses textes et ses objets (flèches, étiquettes, photos, personnes…) sont des calques à part : déplace-les, rogne-les (Cadrage) ou retourne-les (Miroir). Le fond est verrouillé (onglet « Calques » pour le déverrouiller)." :
        "Modèle posé : ses textes sont des calques à part, place-les où tu veux. Le fond est verrouillé (onglet « Calques » pour le déverrouiller).", false, 10000);
    } catch (e) { msg(e.message, true); }
    w.done();
    btns.forEach((b) => { b.disabled = false; });
  }
  /* Objets du modèle (flèches, étiquettes, emojis, personnes détourées, photos encadrées) : un calque chacun, posé
     exactement où le modèle le dessinait (x, y en pixels du fond), à la même échelle que le fond. */
  async function templateObjects(bg, list) {
    const k = bg.scaleX, x0 = bg.left - bg.width * k / 2, y0 = bg.top - bg.height * k / 2;
    for (const o of list) {
      const it = await F.FabricImage.fromURL(o.url, { crossOrigin: "anonymous" });
      it.set({ srcPath: o.path || "", srcT: 0, faces: [], adj: {}, role: "modele-objet", name: o.name,
        scaleX: k, scaleY: k, left: x0 + (o.x + it.width / 2) * k, top: y0 + (o.y + it.height / 2) * k });
      canvas.add(it);
      controls(it);
    }
  }
  async function templateTexts(spec) {
    const fam = S.families[spec.police] || "Anton";
    const up = (t) => spec.majuscules === false ? String(t || "") : String(t || "").toUpperCase();
    const keep = new Set((S.cfg.templates[spec.modele] || {}).garder || []);   // champs restés dans le fond du modèle
    spec = Object.fromEntries(Object.entries(spec).map(([k, v]) => [k, keep.has(k) ? "" : v]));
    const add = async (level, text, over) => { if (String(text || "").trim()) await addText(level, { text, role: "modele-texte", select: false, ...over }); };
    const labels = (S.cfg.templates[spec.modele] || {}).labels || {};
    const lab = (f, d) => String(labels[f] || d).replace(/\s*\(.*\)\s*$/, "");
    await add("titre", up(spec.titre), { fontFamily: fam, name: lab("titre", "Titre") });
    await add("accroche", up(spec.badge), { bg: spec.badge_color, name: lab("badge", "Accroche") });
    await add("legende", spec.bandeau_label, { name: lab("bandeau_label", "Étiquette du bandeau"), x: 0.22, y: 0.8 });
    await add("sous", spec.bandeau, { name: lab("bandeau", "Bandeau"), bg: "rgba(0,0,0,0.75)", bgPad: 12, bgRadius: 4, y: 0.9 });
    await add("legende", spec.label_a, { name: lab("label_a", "Étiquette A"), x: 0.25, y: 0.1 });
    await add("legende", spec.label_b, { name: lab("label_b", "Étiquette B"), x: 0.75, y: 0.1 });
    await add("chiffre", spec.numero, { name: lab("numero", "Chiffre") });
    if (String(spec.emoji || "").trim()) addEmoji(spec.emoji.trim());
  }

  // --------------------------------------------------------------------------- calques
  function layers() {
    const sel = new Set(canvas.getActiveObjects());
    const objs = canvas.getObjects().slice().reverse();
    $("#calques").innerHTML = objs.length ? objs.map((o) => {
      const i = canvas.getObjects().indexOf(o);
      const label = o.name || kindName(o);
      const ico = isText(o) ? (o.role === "emoji" ? "☺" : "T") : isImage(o) ? "🖼" : isOverlay(o) ? "✨" : "◆";
      return `<li data-i="${i}" class="${sel.has(o) ? "actif" : ""} ${o.visible === false ? "cache" : ""}">
        <span aria-hidden="true">${ico}</span><span class="nom" title="${esc(label)}">${esc(label)}</span>
        <button data-l="vis" title="${o.visible === false ? "Afficher" : "Masquer"}" aria-label="${o.visible === false ? "Afficher" : "Masquer"} ${esc(label)}">${o.visible === false ? "◌" : "👁"}</button>
        ${isOverlay(o) ? "" : `<button data-l="lock" title="${o.locked ? "Déverrouiller" : "Verrouiller"}" aria-label="${o.locked ? "Déverrouiller" : "Verrouiller"} ${esc(label)}">${o.locked ? "🔒" : "🔓"}</button>`}
        <button data-l="up" title="Avancer" aria-label="Avancer ${esc(label)}">▲</button>
        <button data-l="down" title="Reculer" aria-label="Reculer ${esc(label)}">▼</button></li>`;
    }).join("") : `<p class="aide">Aucun calque pour l'instant.</p>`;
  }
  $("#calques").addEventListener("click", (e) => {
    const li = e.target.closest("li[data-i]");
    if (!li) return;
    const o = canvas.getObjects()[+li.dataset.i];
    if (!o) return;
    const b = e.target.closest("button[data-l]");
    if (b) {
      const act = b.dataset.l;
      if (act === "vis") { o.visible = o.visible === false; if (!o.visible) canvas.discardActiveObject(); }
      if (act === "lock") {
        o.locked = !o.locked;
        o.set({ selectable: !o.locked, evented: !o.locked });
        if (o.locked && canvas.getActiveObjects().includes(o)) canvas.discardActiveObject();
      }
      if (act === "up") canvas.bringObjectForward(o);
      if (act === "down") canvas.sendObjectBackwards(o);
      canvas.requestRenderAll(); commit(true); props();
      return;
    }
    if (o.selectable !== false && o.visible !== false) { canvas.setActiveObject(o); canvas.requestRenderAll(); props(); layers(); }
    else msg(isOverlay(o) ? "Réglé dans l'onglet « Styles » (finition)." : "Calque verrouillé : clique sur 🔒 pour le déverrouiller.");
  });

  // --------------------------------------------------------------------------- propriétés
  const slider = (p, label, min, max, val, step = 1, unit = "") =>
    `<label class="curseur"><span>${label} <output data-out="${p}">${round(val, 2)}${unit}</output></span><input type="range" data-p="${p}" min="${min}" max="${max}" step="${step}" value="${val}"></label>`;
  const color = (p, label, val) => `<label class="champ ligne"><span>${label}</span><input type="color" data-p="${p}" value="${hexOf(val, "#ffffff")}"></label>`;
  const btn = (act, label, title = "", v = "", pressed = null) =>
    `<button data-act="${act}" data-v="${esc(v)}" title="${esc(title || label)}"${pressed === null ? "" : ` aria-pressed="${pressed}"`}>${label}</button>`;

  function shadowSection(o) {
    const s = o.shadow;
    const u = U();
    return `<details ${s ? "open" : ""}><summary>Ombre et lueur</summary><div>
      <div class="boutons">${btn("ombre", "Aucune", "", "aucune")}${btn("ombre", "Douce", "", "douce")}${btn("ombre", "Portée", "", "portee")}${btn("ombre", "Dure", "", "dure")}${btn("ombre", "Lueur", "", "lueur")}${btn("ombre", "Néon", "", "neon")}</div>
      ${s ? `${color("shColor", "Couleur", s.color)}
      ${slider("shAlpha", "Opacité", 0, 100, Math.round(alphaOf(s.color) * 100), 1, " %")}
      ${slider("shBlur", "Flou", 0, 120, Math.round(s.blur / u))}
      ${slider("shX", "Décalage horizontal", -60, 60, Math.round(s.offsetX / u))}
      ${slider("shY", "Décalage vertical", -60, 60, Math.round(s.offsetY / u))}` : ""}
    </div></details>`;
  }
  function layoutSection(o) {
    const blend = o.globalCompositeOperation || "source-over";
    return `<details open><summary>Disposition</summary><div>
      <div class="grille-3">${btn("aligner", "⇤ Gauche", "Aligner à gauche de la toile", "g")}${btn("aligner", "↔ Centre", "Centrer horizontalement", "ch")}${btn("aligner", "Droite ⇥", "Aligner à droite", "d")}
      ${btn("aligner", "⤒ Haut", "Aligner en haut", "h")}${btn("aligner", "↕ Milieu", "Centrer verticalement", "cv")}${btn("aligner", "Bas ⤓", "Aligner en bas", "b")}</div>
      <div class="grille-2">${btn("ordre", "⇈ Premier plan", "", "front")}${btn("ordre", "⇊ Arrière-plan", "", "back")}${btn("ordre", "↑ Avancer", "", "fwd")}${btn("ordre", "↓ Reculer", "", "bwd")}</div>
      <div class="boutons" style="margin-top:6px">${btn("miroir", "⇋ Miroir", "Retourner horizontalement", "x")}${btn("miroir", "⇵ Retourner", "Retourner verticalement", "y")}${btn("droit", "⟲ Remettre droit", "Rotation à 0°")}</div>
      ${slider("angle", "Rotation", -180, 180, round(o.angle > 180 ? o.angle - 360 : o.angle), 1, "°")}
      ${slider("opacity", "Opacité", 0, 100, Math.round((o.opacity ?? 1) * 100), 1, " %")}
      <label class="champ"><span>Mode de fusion</span><select data-p="blend">${BLENDS.map(([v, l]) => `<option value="${v}" ${v === blend ? "selected" : ""}>${l}</option>`).join("")}</select></label>
    </div></details>`;
  }
  function textSections(o) {
    const isGrad = o.fill && typeof o.fill === "object";
    const stops = isGrad ? o.fill.colorStops : null;
    const fam = o.fontFamily;
    const fonts = S.fonts.includes(fam) ? S.fonts : [fam, ...S.fonts];
    const bgOn = !!o.backgroundColor;
    const u = U();
    return `<details open><summary>Texte</summary><div>
      <label class="champ"><span>Contenu (double-clique dans l'image pour écrire directement)</span><textarea data-p="text" rows="2">${esc(o.text)}</textarea></label>
      <label class="champ"><span>Police</span><select class="police" data-p="fontFamily">${fonts.map((f) => `<option value="${esc(f)}" style="font-family:'${esc(f)}'" ${f === fam ? "selected" : ""}>${esc(f)}</option>`).join("")}</select></label>
      ${slider("fontSize", "Taille", 8, 400, Math.round(o.fontSize / u))}
      <div class="boutons">${btn("graisse", "Normal", "", "400", String(o.fontWeight) === "400" || o.fontWeight === "normal")}${btn("graisse", "<b>Gras</b>", "", "700", String(o.fontWeight) === "700" || o.fontWeight === "bold")}${btn("graisse", "<b>Noir</b>", "Très gras", "900", String(o.fontWeight) === "900")}${btn("italique", "<i>I</i>", "Italique", "", o.fontStyle === "italic")}</div>
      <div class="boutons">${btn("casse", "AA", "MAJUSCULES", "up")}${btn("casse", "aa", "minuscules", "low")}${btn("casse", "Aa", "Première lettre en majuscule", "cap")}
        ${btn("align", "⯇", "Aligné à gauche", "left", o.textAlign === "left")}${btn("align", "≡", "Centré", "center", o.textAlign === "center")}${btn("align", "⯈", "Aligné à droite", "right", o.textAlign === "right")}</div>
      ${slider("charSpacing", "Espacement des lettres", -100, 800, o.charSpacing || 0, 10)}
      ${slider("lineHeight", "Interligne", 0.6, 2, o.lineHeight || 1, 0.01)}
    </div></details>
    ${warpSection(o)}
    <details open><summary>Couleur</summary><div>
      <div class="seg petit" role="group" aria-label="Remplissage" style="margin-bottom:8px">${btn("remplissage", "Unie", "", "unie", !isGrad)}${btn("remplissage", "Dégradé", "", "degrade", !!isGrad)}</div>
      ${isGrad ? `${color("gradA", "Haut / début", stops[0].color)}${color("gradB", "Bas / fin", stops[stops.length - 1].color)}
        <div class="boutons">${btn("gradDir", "↓ Vertical", "", "v")}${btn("gradDir", "→ Horizontal", "", "h")}${btn("gradDir", "↘ Diagonal", "", "d")}</div>`
        : color("fill", "Couleur du texte", o.fill)}
      <div class="couleurs">${[S.accent, S.badge, "#FFFFFF", "#111111", "#FFD60A", "#E53935", "#00E5FF", "#22C55E"].map((c) => `<button class="chip" data-act="chip" data-v="${c}" style="background:${c}" aria-label="Couleur ${c}"></button>`).join("")}</div>
      <label class="champ ligne"><span>Mots sélectionnés <small class="aide">(sélectionne-les en écrivant)</small></span><input type="color" data-p="selFill" value="${hexOf(S.accent)}"></label>
    </div></details>
    <details ${o.stroke && o.strokeWidth ? "open" : ""}><summary>Contour</summary><div>
      ${color("stroke", "Couleur du contour", o.stroke || "#000000")}
      ${slider("strokeWidth", "Épaisseur", 0, 40, Math.round((o.strokeWidth || 0) / u))}
    </div></details>
    <details ${bgOn ? "open" : ""}><summary>Fond du texte</summary><div>
      <label class="champ ligne"><span>Fond</span><input type="checkbox" data-p="bgOn" ${bgOn ? "checked" : ""}></label>
      ${bgOn ? `${color("bgColor", "Couleur", o.backgroundColor)}
      ${slider("bgAlpha", "Opacité", 0, 100, Math.round(alphaOf(o.backgroundColor) * 100), 1, " %")}
      ${slider("bgPad", "Marge", 0, 60, Math.round((o.bgPad || 0) / u))}
      ${slider("bgRadius", "Coins arrondis", 0, 60, Math.round((o.bgRadius || 0) / u))}` : ""}
    </div></details>`;
  }
  function warpSection(o) {
    const w = o.warp && o.warp.type !== "droit" ? o.warp : null, type = w ? w.type : "droit";
    return `<details open><summary>Forme du texte</summary><div>
      <div class="formes-texte">${WARPS.map(([id, label, svg]) => `<button data-act="warp" data-v="${id}" aria-pressed="${id === type}" title="${esc(label)}"><svg viewBox="0 0 60 36" aria-hidden="true">${svg}</svg>${esc(label)}</button>`).join("")}</div>
      ${w ? `${slider("warpV", type === "diagonale" ? "Pente" : "Courbure", -100, 100, Math.round(w.v ?? 50), 1)}
        <div class="boutons">${btn("warpInv", "⇅ Inverser", type === "diagonale" ? "Monter ou descendre" : "Vers le haut ou vers le bas")}</div>
        <p class="aide">Double-clique sur le texte pour l'écrire : il redevient droit le temps de l'écriture.${o.backgroundColor ? " Le fond du texte n'est pas dessiné quand le texte a une forme." : ""}</p>` : ""}
    </div></details>`;
  }
  function imageSections(o) {
    const a = o.adj || {};
    const c = crops(o);
    const faces = (o.faces || []).length;
    return `${isFrame(o) ? frameSections(o) : `<details open><summary>Cadrage</summary><div>${qualityLine(o)}
      <div class="grille-2">${btn("cadrer", "Remplir la toile", "L'image couvre toute la miniature", "cover")}${btn("cadrer", "Image entière", "Toute l'image visible", "contain")}</div>
      ${faces ? `<p class="aide" style="margin-top:8px">Sur le visage (${faces} trouvé${faces > 1 ? "s" : ""}) :</p>
        <div class="grille-3">${btn("visage", "Gros plan", "Visage = 40 % de la hauteur", "gros")}${btn("visage", "Plan moyen", "Visage = 22 % de la hauteur", "moyen")}${btn("visage", "Plan large", "Toute la scène", "large")}</div>
        <div class="seg petit" role="group" aria-label="Côté du visage">${btn("cote", "Tiers gauche", "", "g", S.side === "g")}${btn("cote", "Centre", "", "c", S.side === "c")}${btn("cote", "Tiers droit", "", "d", S.side === "d")}</div>`
        : `<p class="aide" style="margin-top:8px">Aucun visage trouvé : déplace et agrandis l'image à la souris.</p>`}
      ${slider("zoom", "Zoom", 5, 400, Math.round(o.scaleX / Math.max(W() / o.width, Hh() / o.height) * 100), 1, " %")}
      <h3>Recadrer</h3>
      ${slider("cropL", "Gauche", 0, 90, Math.round(c.L), 1, " %")}${slider("cropR", "Droite", 0, 90, Math.round(c.R), 1, " %")}
      ${slider("cropT", "Haut", 0, 90, Math.round(c.T), 1, " %")}${slider("cropB", "Bas", 0, 90, Math.round(c.B), 1, " %")}
      <div class="boutons">${btn("forme", "▭ Aucune", "Forme d'origine", "aucune", !o.fxShape)}${btn("forme", "▢ Arrondie", "Coins arrondis", "arrondi", o.fxShape === "arrondi")}${btn("forme", "◯ Rond", "Découpe ronde (webcam, portrait)", "cercle", o.fxShape === "cercle")}</div>
    </div></details>`}
    <details open><summary>Réglages de l'image</summary><div>
      ${slider("brightness", "Luminosité", -100, 100, a.brightness || 0)}
      ${slider("exposure", "Exposition (éclairage)", -100, 100, a.exposure || 0)}
      ${slider("contrast", "Contraste", -100, 100, a.contrast || 0)}
      ${slider("saturation", "Saturation", -100, 100, a.saturation || 0)}
      ${slider("vibrance", "Vibrance", -100, 100, a.vibrance || 0)}
      ${slider("temp", "Température (froid ↔ chaud)", -100, 100, a.temp || 0)}
      ${slider("hue", "Teinte", -180, 180, a.hue || 0, 1, "°")}
      ${slider("sharpen", "Netteté", 0, 100, a.sharpen || 0)}
      ${slider("blur", "Flou (profondeur de champ)", 0, 100, a.blur || 0)}
      ${slider("noise", "Grain", 0, 100, a.noise || 0)}
      <div class="boutons">${btn("filtre", "Noir et blanc", "", "bw", !!a.bw)}${btn("filtre", "Sépia", "", "sepia", !!a.sepia)}${btn("filtre", "↺ Réinitialiser", "Enlever tous les réglages", "raz")}</div>
    </div></details>
    <details open><summary>Profondeur</summary><div>
      <p class="aide">Détoure la personne et la pose devant les textes ; floute le fond pour l'effet « portrait ».</p>
      <div class="pile">${btn("detourer", "✂ Détourer le sujet (devant le texte)", S.cfg.allowed ? "" : "Demande FilCutPush Pro")}
      ${btn("flou-fond", "◎ Flouter cette image (arrière-plan)", "Flou de profondeur de champ")}</div>
    </div></details>`;
  }
  function frameSections(o) {
    const empty = isEmptyFrame(o), c = o.cadre || {}, [fw, fh] = frameSize(o);
    const [rw] = (S.cfg.formats[S.format] || [])[S.res] || BASE[S.format], k = rw / W();
    const shapes = `<div class="boutons">${btn("cadreForme", "▭ Droit", "Cadre rectangulaire", "", !o.fxShape)}${btn("cadreForme", "▢ Arrondi", "Coins arrondis", "arrondi", o.fxShape === "arrondi")}${btn("cadreForme", "◯ Rond", "Cadre rond", "cercle", o.fxShape === "cercle")}</div>`;
    const ratios = [["1:1", "1:1", "Carré"], ["4:5", "4:5", "Portrait Instagram"], ["3:4", "3:4", "Portrait"], ["16:9", "16:9", "Paysage"],
      ["9:16", "9:16", "Vertical (Shorts)"], ["3:2", "3:2", "Photo classique"]];
    const sizeRatio = `<h3>Taille du cadre</h3>
      ${slider("cadreW", "Largeur", 3, 100, Math.round(fw / W() * 100), 1, " %")}
      ${slider("cadreH", "Hauteur", 3, 100, Math.round(fh / Hh() * 100), 1, " %")}
      <h3>Proportions</h3>
      <div class="grille-3">${ratios.map(([v, l, t]) => btn("cadreRatio", l, t, v)).join("")}</div>
      ${empty ? "" : `<div class="pile" style="margin-top:6px">${btn("cadreRatio", "🖼 Photo entière", "Le cadre prend les proportions de la photo : rien n'est coupé", "photo")}</div>`}`;
    const choose = `<div class="grille-2">${btn("cadreImporter", empty ? "⬆ Importer…" : "⬆ Autre photo…", "Une photo de ton ordinateur")}${btn("cadreMedias", "🖼 Médiathèque", "Choisir dans la médiathèque")}</div>`;
    if (empty) {
      return `<details open><summary>Cadre photo</summary><div>
        <p class="aide">Remplis ce cadre : la photo est recadrée pour le couvrir exactement, sans déformation.</p>
        ${choose}
        <p class="aide" style="margin-top:8px">Ou glisse une photo (de l'ordinateur ou de la médiathèque) sur le cadre, ou double-clique dessus.</p>
        <p class="qualite">Taille à l'export : <b>${Math.round(fw * k)} × ${Math.round(fh * k)} px</b>. Une photo au moins aussi grande sera parfaitement nette.</p>
        <h3>Forme</h3>${shapes}
        ${sizeRatio}
        <div class="pile" style="margin-top:6px">${btn("dupliquer", "⧉ Dupliquer le cadre", "Une copie du cadre, à côté (Ctrl+D)")}</div>
      </div></details>`;
    }
    const panning = S.pan === o, cut = crops(o);
    return `<details open><summary>Photo dans le cadre</summary><div>
      ${qualityLine(o)}
      <div class="pile">${btn("cadreRecadrer", panning ? "✓ Terminer le repositionnement" : "✥ Repositionner à la souris", "Ou double-clique sur la photo", "", panning)}</div>
      ${slider("cadreZ", "Zoom dans le cadre", 100, 400, Math.round((c.z || 1) * 100), 1, " %")}
      ${slider("cadreX", "Position horizontale", 0, 100, Math.round((c.fx ?? 0.5) * 100), 1, " %")}
      ${slider("cadreY", "Position verticale", 0, 100, Math.round((c.fy ?? 0.5) * 100), 1, " %")}
      ${(o.faces || []).length ? `<div class="pile">${btn("cadreVisage", "🙂 Centrer sur le visage")}</div>` : ""}
      ${choose}
      <div class="grille-2" style="margin-top:6px">${btn("dupliquer", "⧉ Dupliquer", "Une copie du cadre avec sa photo, à côté (Ctrl+D)")}${btn("cadreVider", "⌫ Vider le cadre", "Garder le cadre, enlever la photo")}</div>
      <h3>Couper les bords</h3>
      <p class="aide">La photo ne bouge pas : le cadre rétrécit du côté coupé. À la souris : tire la poignée au milieu d'un
        côté (la partie cachée reste visible en transparence) ; les coins agrandissent tout le cadre.</p>
      ${slider("cadreCutL", "Gauche", 0, 90, Math.round(cut.L), 1, " %")}${slider("cadreCutR", "Droite", 0, 90, Math.round(cut.R), 1, " %")}
      ${slider("cadreCutT", "Haut", 0, 90, Math.round(cut.T), 1, " %")}${slider("cadreCutB", "Bas", 0, 90, Math.round(cut.B), 1, " %")}
      ${sizeRatio}
      <h3>Forme</h3>${shapes}
    </div></details>`;
  }
  function shapeSections(o) {
    const isGrad = o.fill && typeof o.fill === "object";
    const stops = isGrad ? o.fill.colorStops : null;
    const u = U();
    return `<details open><summary>Couleur</summary><div>
      <div class="seg petit" role="group" aria-label="Remplissage" style="margin-bottom:8px">${btn("remplissage", "Unie", "", "unie", !isGrad && !!o.fill)}${btn("remplissage", "Dégradé", "", "degrade", !!isGrad)}${btn("remplissage", "Aucun", "Seulement le contour", "aucun", !o.fill)}</div>
      ${isGrad ? `${color("gradA", "Début", stops[0].color)}${slider("gradAlphaA", "Opacité du début", 0, 100, Math.round(alphaOf(stops[0].color) * 100), 1, " %")}
        ${color("gradB", "Fin", stops[stops.length - 1].color)}${slider("gradAlphaB", "Opacité de la fin", 0, 100, Math.round(alphaOf(stops[stops.length - 1].color) * 100), 1, " %")}
        <div class="boutons">${btn("gradDir", "↓ Vertical", "", "v")}${btn("gradDir", "→ Horizontal", "", "h")}${btn("gradDir", "↘ Diagonal", "", "d")}</div>`
        : o.fill ? color("fill", "Remplissage", o.fill) : ""}
      <div class="couleurs">${[S.accent, S.badge, "#FFFFFF", "#111111", "#FFD60A", "#E53935", "#00E5FF", "#22C55E"].map((c) => `<button class="chip" data-act="chip" data-v="${c}" style="background:${c}" aria-label="Couleur ${c}"></button>`).join("")}</div>
      ${color("stroke", "Contour", o.stroke || "#FFFFFF")}
      ${slider("strokeWidth", "Épaisseur du contour", 0, 40, Math.round((o.strokeWidth || 0) / u))}
      ${o instanceof F.Rect ? slider("radius", "Coins arrondis", 0, 200, Math.round((o.rx || 0) / u)) : ""}
    </div></details>`;
  }
  function canvasSection() {
    const bg = canvas.backgroundColor;
    const isGrad = bg && typeof bg === "object";
    const [rw, rh] = S.cfg.formats[S.format][S.res] || BASE[S.format];
    return `<h2>Miniature</h2>
      <p class="aide">Rien n'est sélectionné. Clique sur un élément pour le modifier, ou ajoute-en avec les onglets de gauche.</p>
      <details open><summary>Fond de la toile</summary><div>
        <div class="seg petit" role="group" aria-label="Fond" style="margin-bottom:8px">${btn("toileFond", "Uni", "", "unie", !isGrad)}${btn("toileFond", "Dégradé", "", "degrade", !!isGrad)}</div>
        ${isGrad ? `${color("toileA", "Début", bg.colorStops[0].color)}${color("toileB", "Fin", bg.colorStops[bg.colorStops.length - 1].color)}` : color("toile", "Couleur", bg)}
      </div></details>
      <details open><summary>Export</summary><div>
        <p class="aide">Format ${S.format}${DEST[S.dest] ? ` · ${DEST[S.dest].app} : ${DEST[S.dest].nom}` : " (format libre)"}, exporté en <b>${rw} × ${rh}</b>. JPG : 2 Mo au plus (limite de YouTube).</p>
        ${S.format !== "16:9" ? `<p class="qualite moyen">⚠ Pas une miniature YouTube : YouTube attend du 16:9 (1280 × 720). Ce format y serait recadré ou affiché en très grand. Exporte une version YouTube avec le bouton ci-dessous.</p>` : ""}
        <div class="pile">${btn("plateformes", "📐 Exporter pour les plateformes…", "Une image par plateforme, au bon format et à la bonne taille")}</div>
      </div></details>
      <details${S.format !== "16:9" ? " open" : ""}><summary>Formats conseillés</summary><div>
        <table class="conseils">${DESTS.map((d) => `<tr class="${d.id === S.dest ? "actif" : ""}"><td>${esc(d.app)} · ${esc(d.nom)}</td><td>${d.fmt}</td><td>${d.id === "youtube" ? "1280 × 720 (ou 1920 × 1080)" : `${d.taille[0]} × ${d.taille[1]}`}</td></tr>`).join("")}</table>
        <p class="aide" style="margin-top:6px">YouTube : JPG ou PNG, 2 Mo au plus, 640 px de large au minimum. Une miniature de Shorts reste conseillée en 9:16, mais la recherche YouTube montre aussi du 16:9.</p>
      </div></details>
      <details open><summary>Conseils de composition</summary><div>
        <ul class="aide" style="padding-left:16px;margin:0">
          <li>3 à 5 mots, lisibles même en tout petit (coche « Aperçu YouTube »).</li>
          <li>Un visage expressif sur une ligne des tiers, le texte de l'autre côté.</li>
          <li>Fort contraste : texte clair sur fond sombre, contour ou bandeau.</li>
          <li>Laisse libre le coin en bas à droite : YouTube y affiche la durée.</li>
        </ul>
      </div></details>`;
  }
  function props() {
    const box = $("#proprietes");
    const o = active();
    if (!o) { box.innerHTML = canvasSection(); return; }
    if (o instanceof F.ActiveSelection) {
      const n = o.getObjects().length;
      box.innerHTML = `<div class="titre-sel"><b>${n} éléments</b></div>
        <div class="boutons">${btn("dupliquer", "⧉ Dupliquer")}${btn("supprimer", "🗑 Supprimer")}</div>${layoutSection(o)}`;
      return;
    }
    const name = o.name || kindName(o);
    box.innerHTML = `<div class="titre-sel"><b title="${esc(name)}">${esc(name)}</b>${btn("dupliquer", "⧉", "Dupliquer (Ctrl+D)")}${btn("verrouiller", "🔒", "Verrouiller")}${btn("supprimer", "🗑", "Supprimer (Suppr)")}</div>
      ${isText(o) ? (o.role === "emoji" ? "" : textSections(o)) : isImage(o) ? imageSections(o) : isEmptyFrame(o) ? frameSections(o) : shapeSections(o)}
      ${shadowSection(o)}${layoutSection(o)}`;
  }

  // valeurs des réglages -> objet choisi
  function setter(o, p, el) {
    const u = U();
    const v = el.type === "checkbox" ? el.checked : el.type === "range" || el.type === "number" ? parseFloat(el.value) : el.value;
    const adjKeys = ["brightness", "exposure", "contrast", "saturation", "vibrance", "temp", "hue", "sharpen", "blur", "noise"];
    if (adjKeys.includes(p)) { o.adj = { ...(o.adj || {}), [p]: v }; applyAdj(o); return; }
    switch (p) {
      case "opacity": o.set("opacity", v / 100); break;
      case "angle": o.rotate(v); break;
      case "blend": o.set("globalCompositeOperation", v); break;
      case "text": o.set("text", v); o.initDimensions(); break;
      case "fontFamily": o.set("fontFamily", v); ensureFont(v).then(() => { o.initDimensions(); o.setCoords(); canvas.requestRenderAll(); }); break;
      case "fontSize": o.set("fontSize", v * u); o.initDimensions(); break;
      case "charSpacing": o.set("charSpacing", v); o.initDimensions(); break;
      case "lineHeight": o.set("lineHeight", v); o.initDimensions(); break;
      case "warpV": o.warp = { ...(o.warp || { type: "courbe" }), v }; o.initDimensions(); break;
      case "fill": o.set("fill", v); break;
      case "selFill": {
        const sel = o._msvSel;
        if (sel && sel[1] > sel[0]) o.setSelectionStyles({ fill: v }, sel[0], sel[1]);
        else msg("Double-clique dans le texte et sélectionne les mots à colorer, puis choisis la couleur.");
        o.dirty = true; break;
      }
      case "gradA": case "gradB": case "gradAlphaA": case "gradAlphaB": {
        const st = o.fill.colorStops.map((s) => ({ ...s }));
        const first = p.endsWith("A"), s = first ? st[0] : st[st.length - 1];
        if (p.startsWith("gradAlpha")) s.color = rgba(hexOf(s.color), v / 100);
        else s.color = isText(o) ? v : rgba(v, alphaOf(s.color));
        o.set("fill", new F.Gradient({ type: "linear", gradientUnits: "percentage", coords: o.fill.coords, colorStops: st }));
        break;
      }
      case "stroke": o.set("stroke", v); if (!o.strokeWidth) o.set("strokeWidth", (isText(o) ? 8 : 4) * u); if (isText(o)) o.set("paintFirst", "stroke"); break;
      case "strokeWidth": o.set("strokeWidth", v * u); if (!o.stroke) o.set("stroke", "#000000"); if (isText(o)) { o.set("paintFirst", "stroke"); o.initDimensions(); } break;
      case "radius": o.set({ rx: v * u, ry: v * u }); break;
      case "bgOn": o.set({ backgroundColor: v ? S.badge : "", bgPad: v ? 12 * u : 0, bgRadius: v ? 8 * u : 0 }); props(); break;
      case "bgColor": o.set("backgroundColor", rgba(v, alphaOf(o.backgroundColor))); break;
      case "bgAlpha": o.set("backgroundColor", rgba(hexOf(o.backgroundColor), v / 100)); break;
      case "bgPad": o.set("bgPad", v * u); break;
      case "bgRadius": o.set("bgRadius", v * u); break;
      case "shColor": o.shadow.color = rgba(v, alphaOf(o.shadow.color)); break;
      case "shAlpha": o.shadow.color = rgba(hexOf(o.shadow.color), v / 100); break;
      case "shBlur": o.shadow.blur = v * u; break;
      case "shX": o.shadow.offsetX = v * u; break;
      case "shY": o.shadow.offsetY = v * u; break;
      case "zoom": {
        const base = Math.max(W() / o.width, Hh() / o.height);
        o.set({ scaleX: base * v / 100 * Math.sign(o.scaleX || 1), scaleY: base * v / 100 });
        break;
      }
      case "cadreZ": o.cadre = { ...o.cadre, z: v / 100 }; frameApply(o); break;
      case "cadreX": o.cadre = { ...o.cadre, fx: v / 100 }; frameApply(o); break;
      case "cadreY": o.cadre = { ...o.cadre, fy: v / 100 }; frameApply(o); break;
      case "cadreCutL": frameCut(o, o.flipX ? "R" : "L", v); break;
      case "cadreCutR": frameCut(o, o.flipX ? "L" : "R", v); break;
      case "cadreCutT": frameCut(o, o.flipY ? "B" : "T", v); break;
      case "cadreCutB": frameCut(o, o.flipY ? "T" : "B", v); break;
      case "cadreW": frameResize(o, v / 100 * W(), frameSize(o)[1]); break;
      case "cadreH": frameResize(o, frameSize(o)[0], v / 100 * Hh()); break;
      case "cropL": setCrop(o, "L", v); break;
      case "cropR": setCrop(o, "R", v); break;
      case "cropT": setCrop(o, "T", v); break;
      case "cropB": setCrop(o, "B", v); break;
      case "toile": canvas.backgroundColor = v; break;
      case "toileA": case "toileB": {
        const st = canvas.backgroundColor.colorStops.map((s) => ({ ...s }));
        (p === "toileA" ? st[0] : st[st.length - 1]).color = v;
        canvas.backgroundColor = gradient(st.map((s) => s.color), "d");
        break;
      }
      default: return;
    }
    o.dirty = true;
    if (o.setCoords) o.setCoords();
  }
  $("#proprietes").addEventListener("input", (e) => {
    const el = e.target, p = el.dataset.p;
    if (!p) return;
    const o = active() || canvas;
    setter(o, p, el);
    const out = $(`output[data-out="${p}"]`, $("#proprietes"));
    if (out) out.textContent = el.value + (out.textContent.match(/[ %°]+$/) || [""])[0];
    canvas.requestRenderAll();
    commit();
  });
  $("#proprietes").addEventListener("change", (e) => { if (/^(text|cadreCut|cadreW|cadreH)/.test(e.target.dataset.p || "")) props(); });   // curseurs liés

  const SHADOWS = {
    aucune: null, douce: ["rgba(0,0,0,0.45)", 24, 0, 8], portee: ["rgba(0,0,0,0.6)", 14, 8, 10], dure: ["rgba(0,0,0,0.9)", 0, 8, 8],
    lueur: ["rgba(255,255,255,0.95)", 28, 0, 0], neon: [null, 36, 0, 0],
  };
  const ACTIONS = {
    supprimer: () => removeSelection(),
    dupliquer: () => duplicate(),
    plateformes: () => exportPlatforms(),
    verrouiller: (o) => { o.set({ locked: true, selectable: false, evented: false }); canvas.discardActiveObject(); msg("Calque verrouillé (onglet « Calques » pour le déverrouiller)."); },
    aligner: (o, v) => {
      const r = o.getBoundingRect();
      if (v === "g") o.left += -r.left; if (v === "ch") o.left += W() / 2 - (r.left + r.width / 2); if (v === "d") o.left += W() - (r.left + r.width);
      if (v === "h") o.top += -r.top; if (v === "cv") o.top += Hh() / 2 - (r.top + r.height / 2); if (v === "b") o.top += Hh() - (r.top + r.height);
      o.setCoords();
    },
    ordre: (o, v) => {
      if (v === "front") canvas.bringObjectToFront(o); if (v === "back") canvas.sendObjectToBack(o);
      if (v === "fwd") canvas.bringObjectForward(o); if (v === "bwd") canvas.sendObjectBackwards(o);
    },
    miroir: (o, v) => { if (v === "x") o.set("flipX", !o.flipX); else o.set("flipY", !o.flipY); },
    droit: (o) => o.rotate(0),
    ombre: (o, v) => {
      const d = SHADOWS[v], u = U();
      if (!d) { o.set("shadow", null); return; }
      const c = d[0] || (typeof o.fill === "string" ? o.fill : S.accent);
      o.set("shadow", shadow(c, d[1] * u, d[2] * u, d[3] * u));
    },
    graisse: (o, v) => { o.set("fontWeight", +v); o.initDimensions(); },
    italique: (o) => { o.set("fontStyle", o.fontStyle === "italic" ? "normal" : "italic"); o.initDimensions(); },
    casse: (o, v) => {
      const t = o.text;
      o.set("text", v === "up" ? t.toUpperCase() : v === "low" ? t.toLowerCase() : t.toLowerCase().replace(/(^|[.!?]\s+|\n)(\p{L})/gu, (_m, a, b) => a + b.toUpperCase()));
      o.initDimensions();
    },
    align: (o, v) => { o.set("textAlign", v); o.initDimensions(); },
    warp: (o, v) => {
      if (!isText(o)) return;
      o.warp = v === "droit" ? null : { type: v, v: o.warp && o.warp.type !== "droit" ? o.warp.v : (v === "diagonale" ? 35 : 50) };
      o.initDimensions();
      keepInside(o);
    },
    warpInv: (o) => { if (o.warp) { o.warp = { ...o.warp, v: -(o.warp.v ?? 50) }; o.initDimensions(); } },
    remplissage: (o, v) => {
      const cur = typeof o.fill === "string" && o.fill ? o.fill : S.accent;
      if (v === "unie") o.set("fill", typeof o.fill === "object" && o.fill ? o.fill.colorStops[0].color : cur);
      if (v === "degrade") o.set("fill", isText(o) ? gradient([hexOf(cur, "#FFE14D"), "#FF7A00"]) : gradient([cur, rgba(hexOf(cur), 0)]));
      if (v === "aucun") { o.set("fill", ""); if (!o.strokeWidth) o.set({ stroke: S.accent, strokeWidth: 8 * U() }); }
    },
    gradDir: (o, v) => { const st = o.fill.colorStops.map((s) => s.color); o.set("fill", gradient(st, v)); },
    chip: (o, v) => {
      if (isText(o) && o._msvSel && o._msvSel[1] > o._msvSel[0]) o.setSelectionStyles({ fill: v }, o._msvSel[0], o._msvSel[1]);
      else o.set("fill", v);
    },
    cadrer: (o, v) => cover(o, v),
    visage: (o, v) => { S.plan = v; frameFace(o, v, S.side || "c"); },
    cote: (o, v) => { S.side = v; frameFace(o, S.plan || "moyen", v); },
    forme: (o, v) => setShape(o, v),
    cadreForme: (o, v) => { o.fxShape = v; if (isEmptyFrame(o)) shapeEmpty(o); else frameApply(o); },
    cadreImporter: (o) => { S.fillTarget = o; $("#fichier").click(); return "async"; },
    cadreMedias: () => { tab("medias"); msg("Clique sur une image de la médiathèque : elle remplit le cadre choisi.", false, 7000); return "async"; },
    cadreVider: (o) => { emptyFrameOf(o); return "async"; },
    cadreRatio: (o, v) => frameRatio(o, v),
    cadreRecadrer: (o) => { togglePan(o); return "async"; },
    cadreVisage: (o) => {
      const f = o.faces[0], { width: nw, height: nh } = o.getOriginalSize();
      const cover = Math.max(o.cadre.fw / nw, o.cadre.fh / nh);
      o.cadre = { ...o.cadre, fx: f[0] + f[2] / 2, fy: Math.min(1, f[1] + f[3] * 0.85), z: clamp(o.cadre.fh * 0.38 / (f[3] * nh * cover), 1, 4) };
      frameApply(o);
    },
    filtre: (o, v) => {
      if (v === "raz") o.adj = {};
      else o.adj = { ...(o.adj || {}), [v]: !(o.adj || {})[v] };
      applyAdj(o);
    },
    detourer: (o) => { cutoutSubject(o); return "async"; },
    "flou-fond": (o) => { o.adj = { ...(o.adj || {}), blur: 35 }; applyAdj(o); },
    toileFond: (_o, v) => {
      const bg = canvas.backgroundColor;
      if (v === "degrade") canvas.backgroundColor = gradient([typeof bg === "string" ? bg : "#1b1e25", "#3a0ca3"], "d");
      else canvas.backgroundColor = typeof bg === "object" ? bg.colorStops[0].color : bg;
    },
  };
  $("#proprietes").addEventListener("click", (e) => {
    const b = e.target.closest("button[data-act]");
    if (!b) return;
    const o = active() || canvas;
    const r = ACTIONS[b.dataset.act] && ACTIONS[b.dataset.act](o, b.dataset.v);
    if (r === "async") return;
    if (o.setCoords) { o.dirty = true; o.setCoords(); }
    canvas.requestRenderAll();
    commit();
    props();
  });

  // --------------------------------------------------------------------------- sélection, clavier, copier-coller interne
  function removeSelection() {
    const objs = canvas.getActiveObjects();
    if (!objs.length) return;
    if (S.pan && objs.includes(S.pan)) togglePan(S.pan, false);
    canvas.discardActiveObject();
    for (const o of objs) canvas.remove(o);
    canvas.requestRenderAll();
    commit(); props();
  }
  async function duplicate(src) {
    const o = src || active();
    if (!o) return;
    const c = await o.clone();
    canvas.discardActiveObject();
    c.set({ left: c.left + 24 * U(), top: c.top + 24 * U() });
    if (c instanceof F.ActiveSelection) {
      c.canvas = canvas;
      c.forEachObject((x) => { controls(x); canvas.add(x); });
      c.setCoords();
    } else { controls(c); canvas.add(c); }
    if (isImage(c) && c.adj && Object.keys(c.adj).length) applyAdj(c);
    if (c.cadre) c.cadre = { ...c.cadre, slot: null };              // la copie d'un cadre est libre
    canvas.setActiveObject(c);
    canvas.requestRenderAll();
    commit(); props();
  }
  function nudge(dx, dy) {
    const o = active();
    if (!o) return;
    o.set({ left: o.left + dx, top: o.top + dy });
    o.setCoords();
    canvas.requestRenderAll();
    commit();
  }
  document.addEventListener("keydown", async (e) => {
    const tag = (e.target.tagName || "").toLowerCase();
    const typing = ["input", "textarea", "select"].includes(tag) && !e.target.closest(".canvas-container");
    const o = active();
    if (o && o.isEditing) return;                         // écriture dans un texte de l'image
    const mod = e.ctrlKey || e.metaKey;
    if (mod && e.key.toLowerCase() === "s") { e.preventDefault(); saveProject(); return; }
    if (typing) return;
    if (mod && e.key.toLowerCase() === "z") { e.preventDefault(); if (e.shiftKey) await redo(); else await undo(); return; }
    if (mod && e.key.toLowerCase() === "y") { e.preventDefault(); await redo(); return; }
    if (mod && e.key.toLowerCase() === "d") { e.preventDefault(); duplicate(); return; }
    if (mod && e.key.toLowerCase() === "c") { if (o) { S.clip = await o.clone(); e.preventDefault(); } return; }
    if (mod && e.key.toLowerCase() === "v") { if (S.clip) { e.preventDefault(); duplicate(S.clip); } return; }
    if (e.key === "Delete" || e.key === "Backspace") { if (o) { e.preventDefault(); removeSelection(); } return; }
    if (e.key === "Escape" && S.pan) { togglePan(S.pan, false); return; }
    if (e.key === "Escape") { canvas.discardActiveObject(); canvas.requestRenderAll(); props(); return; }
    const step = e.shiftKey ? 10 : 1;
    const arrows = { ArrowLeft: [-step, 0], ArrowRight: [step, 0], ArrowUp: [0, -step], ArrowDown: [0, step] };
    if (arrows[e.key] && o) { e.preventDefault(); nudge(...arrows[e.key]); }
  });

  // magnétisme : centre et bords de la toile, centres et bords des autres calques
  canvas.on("object:moving", (e) => {
    S.guides = { v: [], h: [] };
    if (!$("#v-aimant").checked) return;
    const o = e.target, r = o.getBoundingRect(), tol = 7 / (S.fit * S.zoom);
    const xs = [0, W() / 2, W()], ys = [0, Hh() / 2, Hh()];
    for (const x of canvas.getObjects()) {
      if (x === o || x.visible === false || isOverlay(x) || x.role === "fond" || x.role === "modele" || canvas.getActiveObjects().includes(x)) continue;
      const b = x.getBoundingRect();
      xs.push(b.left, b.left + b.width / 2, b.left + b.width);
      ys.push(b.top, b.top + b.height / 2, b.top + b.height);
    }
    const snap = (anchors, targets) => {
      let best = null;
      for (const a of anchors) for (const t of targets) { const d = t - a; if (Math.abs(d) <= tol && (!best || Math.abs(d) < Math.abs(best.d))) best = { d, t }; }
      return best;
    };
    const bx = snap([r.left, r.left + r.width / 2, r.left + r.width], xs);
    const by = snap([r.top, r.top + r.height / 2, r.top + r.height], ys);
    if (bx) { o.left += bx.d; S.guides.v.push(bx.t); }
    if (by) { o.top += by.d; S.guides.h.push(by.t); }
    o.setCoords();
  });
  canvas.on("mouse:up", () => { if (S.guides.v.length || S.guides.h.length) { S.guides = { v: [], h: [] }; canvas.requestRenderAll(); } });
  canvas.on("after:render", (e) => {
    const ctx = e.ctx;
    if (!ctx || ctx !== canvas.getContext() || (!S.guides.v.length && !S.guides.h.length)) return;
    ctx.save();
    ctx.strokeStyle = "#ff2bd6"; ctx.lineWidth = 1.5 / (S.fit * S.zoom); ctx.setLineDash([6 / (S.fit * S.zoom), 4 / (S.fit * S.zoom)]);
    for (const x of S.guides.v) { ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, Hh()); ctx.stroke(); }
    for (const y of S.guides.h) { ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W(), y); ctx.stroke(); }
    ctx.restore();
  });
  // cadre rempli : une poignée du milieu d'un côté coupe ce bord (la photo ne bouge pas, côté opposé fixe)
  const EDGE = { ml: ["right", "center"], mr: ["left", "center"], mt: ["center", "bottom"], mb: ["center", "top"] };
  canvas.on("before:transform", (e) => {
    const t = e.transform, o = t && t.target;
    S.edge = null;
    if (!o || o.role !== "cadre" || !EDGE[t.corner] || t.action === "rotate") return;
    const [ox, oy] = EDGE[t.corner];
    S.edge = { o, corner: t.corner, ox, oy, anchor: o.translateToOriginPoint(o.getCenterPoint(), ox, oy),
      cropX: o.cropX, cropY: o.cropY, w: o.width, h: o.height, k: o.scaleX };
  });
  function edgeDrag(o, st) {
    const { width: nw, height: nh } = o.getOriginalSize(), k = st.k, min = 20 / k;
    let { cropX, cropY, w, h } = st;
    if (st.corner === "ml" || st.corner === "mr") {
      const want = o.width * Math.abs(o.scaleX) / k;              // largeur voulue, en px de la photo
      if ((st.corner === "mr") !== !!o.flipX) w = clamp(want, min, nw - st.cropX);
      else { cropX = clamp(st.cropX + st.w - want, 0, st.cropX + st.w - min); w = st.cropX + st.w - cropX; }
    } else {
      const want = o.height * Math.abs(o.scaleY) / k;
      if ((st.corner === "mb") !== !!o.flipY) h = clamp(want, min, nh - st.cropY);
      else { cropY = clamp(st.cropY + st.h - want, 0, st.cropY + st.h - min); h = st.cropY + st.h - cropY; }
    }
    o.set({ cropX, cropY, width: w, height: h, scaleX: k, scaleY: k });
    o.setPositionByOrigin(st.anchor, st.ox, st.oy);
    if (o.fxShape) setShape(o, o.fxShape);
    syncFrame(o);
    o.dirty = true;
    o.setCoords();
    st.live = true;
  }
  // cadres : agrandir par les coins change la taille du cadre, la photo se recadre (jamais déformée)
  canvas.on("object:scaling", (e) => {
    const o = e.target;
    if (!isFrame(o)) return;
    if (S.edge && S.edge.o === o && o.role === "cadre") { edgeDrag(o, S.edge); return; }
    const fw = o.width * Math.abs(o.scaleX), fh = o.height * Math.abs(o.scaleY);
    if (isEmptyFrame(o)) { o.set({ width: fw, height: fh, scaleX: 1, scaleY: 1 }); shapeEmpty(o); o.cadre = { ...o.cadre, slot: null }; }
    else { o.cadre = { ...o.cadre, fw, fh, slot: null }; frameApply(o); }
  });
  canvas.on("object:moving", (e) => { const o = e.target; if (isFrame(o) && o.cadre.slot) o.cadre = { ...o.cadre, slot: null }; });
  canvas.on("mouse:dblclick", (e) => {
    const o = e.target;
    if (isEmptyFrame(o)) { S.fillTarget = o; $("#fichier").click(); }
    else if (o && o.role === "cadre") togglePan(o);
  });
  canvas.on("mouse:down", (e) => {
    if (!S.pan || e.target !== S.pan || (e.transform && e.transform.corner)) return;
    const p = scenePoint(e.e);
    S.panStart = { x: p.x, y: p.y, fx: S.pan.cadre.fx, fy: S.pan.cadre.fy };
  });
  canvas.on("mouse:move", (e) => {
    const st = S.panStart, o = S.pan;
    if (!st || !o || e.e.clientX === undefined) return;
    const p = scenePoint(e.e), a = -o.angle * Math.PI / 180;
    const dx0 = p.x - st.x, dy0 = p.y - st.y;
    const dx = dx0 * Math.cos(a) - dy0 * Math.sin(a), dy = dx0 * Math.sin(a) + dy0 * Math.cos(a);
    const { width: nw, height: nh } = o.getOriginalSize();
    o.cadre = { ...o.cadre, fx: st.fx - dx / o.scaleX / nw * (o.flipX ? -1 : 1), fy: st.fy - dy / o.scaleY / nh * (o.flipY ? -1 : 1) };
    frameApply(o);
    canvas.requestRenderAll();
  });
  canvas.on("mouse:up", () => {
    if (S.edge) { const was = S.edge.live; S.edge = null; if (was) { canvas.requestRenderAll(); props(); } }
    if (S.panStart) { S.panStart = null; commit(); props(); }
  });
  // repositionnement : la photo entière en transparence autour du cadre ; dépôt : le cadre visé en surbrillance
  canvas.on("after:render", (e) => {
    const ctx = e.ctx;
    if (!ctx || ctx !== canvas.getContext()) return;
    const o = S.pan || (S.edge && S.edge.live ? S.edge.o : null);     // bord coupé : la partie cachée en transparence
    if (o && canvas.getObjects().includes(o)) {
      const { width: nw, height: nh } = o.getOriginalSize(), x0 = -o.width / 2 - o.cropX, y0 = -o.height / 2 - o.cropY;
      ctx.save();
      ctx.transform(...o.calcTransformMatrix());
      ctx.beginPath();
      ctx.rect(x0, y0, nw, nh);
      ctx.rect(-o.width / 2, -o.height / 2, o.width, o.height);
      ctx.clip("evenodd");
      ctx.globalAlpha = 0.38;
      ctx.drawImage(o.getElement(), x0, y0, nw, nh);
      ctx.restore();
    }
    const d = S.dropFrame;
    if (d && canvas.getObjects().includes(d)) {
      const pts = d.getCoords();
      ctx.save();
      ctx.beginPath();
      pts.forEach((pt, i) => (i ? ctx.lineTo(pt.x, pt.y) : ctx.moveTo(pt.x, pt.y)));
      ctx.closePath();
      ctx.fillStyle = "rgba(249,115,22,0.22)"; ctx.fill();
      ctx.strokeStyle = "#f97316"; ctx.lineWidth = 5 / (S.fit * S.zoom); ctx.stroke();
      ctx.restore();
    }
  });
  // un texte agrandi par les poignées garde une échelle 1 : la taille de police suit (réglages cohérents)
  canvas.on("object:modified", (e) => {
    const o = e.target;
    if (o && isText(o) && Math.abs(o.scaleX - 1) > 0.001 && Math.abs(o.scaleX - o.scaleY) < 0.01) {
      const k = o.scaleX;
      o.set({ fontSize: o.fontSize * k, width: o.width * k, strokeWidth: (o.strokeWidth || 0) * k, bgPad: (o.bgPad || 0) * k,
        bgRadius: (o.bgRadius || 0) * k, scaleX: 1, scaleY: 1 });
      if (o.shadow) { o.shadow.blur *= k; o.shadow.offsetX *= k; o.shadow.offsetY *= k; }
      o.initDimensions(); o.setCoords();
    }
    commit(); props();
  });
  canvas.on("object:added", () => commit());
  canvas.on("object:removed", () => commit());
  canvas.on("text:changed", () => commit());
  canvas.on("text:selection:changed", (e) => {
    const o = e.target;
    if (o && o.selectionEnd > o.selectionStart) o._msvSel = [o.selectionStart, o.selectionEnd];
  });
  // texte en forme : droit pendant l'écriture (curseur au bon endroit), puis de nouveau en forme
  canvas.on("text:editing:entered", (e) => { const o = e.target; if (o && o.warp) { o.initDimensions(); o.setCoords(); canvas.requestRenderAll(); } });
  canvas.on("text:editing:exited", (e) => {
    const o = e.target;
    if (o && o.warp) { o.initDimensions(); o.setCoords(); canvas.requestRenderAll(); }
    commit(); props();
  });
  for (const ev of ["selection:created", "selection:updated", "selection:cleared"]) {
    canvas.on(ev, () => {
      const o = active();
      if (o instanceof F.ActiveSelection) controls(o);
      if (S.pan && o !== S.pan) togglePan(S.pan, false);
      props(); layers();
    });
  }

  // --------------------------------------------------------------------------- aperçu YouTube
  let prevTimer = 0;
  function preview() {
    if (!$("#v-apercu").checked) return;
    clearTimeout(prevTimer);
    prevTimer = setTimeout(() => {
      S.hideEmpty = true;
      const px = 492 * Math.min(2, Math.max(1, window.devicePixelRatio || 1)) * 1.5;   // aperçu net, même sur écran HiDPI
      try { $("#apercu-img").src = canvas.toDataURL({ format: "jpeg", quality: 0.92, multiplier: px / W() }); } finally { S.hideEmpty = false; }
      $("#apercu-titre").textContent = $("#nom").value || "Titre de ta vidéo";
    }, 350);
  }

  // --------------------------------------------------------------------------- export, projets
  /* Une image par plateforme : la toile prend le format de chaque destination (la mise en page s'adapte, voir
     setFormat), l'image est exportée à la taille conseillée, puis la miniature revient exactement à son état. */
  function pickPlatforms() {
    const dlg = $("#dlg-plateformes");
    $("#pf-liste").innerHTML = DESTS.filter((d) => S.cfg.formats[d.fmt]).map((d) => `<label><input type="checkbox" value="${d.id}"
      ${d.id === "youtube" || d.id === S.dest ? "checked" : ""}> <b>${esc(d.app)}</b> · ${esc(d.nom)}<small>${d.fmt} · ${d.taille[0]} × ${d.taille[1]}</small></label>`).join("");
    return new Promise((resolve) => {
      let ids = [];
      $("#pf-ok").onclick = () => { ids = [...$("#pf-liste").querySelectorAll("input:checked")].map((i) => i.value); dlg.close(); };
      dlg.addEventListener("close", () => resolve(ids), { once: true });
      dlg.showModal();
    });
  }
  /* Rapport largeur/hauteur très différent (ex. une miniature verticale exportée pour YouTube) et pas d'image de
     fond : la composition d'origine est posée entière et centrée, et les côtés reçoivent sa version agrandie et
     floutée, comme le font les plateformes, au lieu de bandes de couleur unie. */
  function blurFit(src, rw, rh) {
    const out = document.createElement("canvas");
    out.width = rw; out.height = rh;
    const ctx = out.getContext("2d");
    ctx.imageSmoothingQuality = "high";
    const s = Math.max(rw / src.width, rh / src.height) * 1.15;   // un peu plus grand : pas de bord flou visible
    ctx.filter = `blur(${Math.round(Math.max(rw, rh) / 50)}px) brightness(.7)`;
    ctx.drawImage(src, (rw - src.width * s) / 2, (rh - src.height * s) / 2, src.width * s, src.height * s);
    ctx.filter = "none";
    const k = Math.min(rw / src.width, rh / src.height), dw = Math.round(src.width * k), dh = Math.round(src.height * k);
    const x = Math.round((rw - dw) / 2), y = Math.round((rh - dh) / 2);
    ctx.save();
    ctx.shadowColor = "rgba(0,0,0,.55)"; ctx.shadowBlur = Math.max(rw, rh) / 40;
    ctx.fillStyle = "#000"; ctx.fillRect(x, y, dw, dh);
    ctx.restore();
    ctx.drawImage(src, x, y, dw, dh);
    return out.toDataURL("image/png");
  }
  async function exportPlatforms() {
    if (!S.cfg.allowed) { msg("L'export demande FilCutPush Pro avec l'extra « Miniatures ». L'aperçu reste disponible.", true, 8000); return; }
    const ids = await pickPlatforms();
    if (!ids.length) return;
    const [nom] = await MSV.nommer([{ name: $("#nom").value || "miniature" }], { titre: "Nom des fichiers exportés",
      texte: "Une image par plateforme : son nom est ajouté à la fin (ex. « _youtube »).", oui: "Exporter" }) || [];
    if (!nom) return;
    if (S.pan) togglePan(S.pan, false);
    const keep = snapshot(), fmtFile = $("#export-format").value;
    const w = busy("Export pour les plateformes…", `${ids.length} image(s)`, { now: true, tips: true });
    const done = [];
    H.mute++;
    try {
      canvas.discardActiveObject(); S.guides = { v: [], h: [] };
      // composition d'origine, en grand, pour les formats où elle est posée sur un fond flou
      const fmt0 = S.format, r0 = W() / Hh();
      const hasFond = canvas.getObjects().some((o) => (o.role === "fond" || o.role === "modele") && o.visible !== false);
      S.hideEmpty = true;
      let src;
      try { canvas.renderAll(); src = canvas.toCanvasElement(Math.min(2, 1920 / Math.max(W(), Hh()))); } finally { S.hideEmpty = false; }
      for (const id of ids) {
        const d = DEST[id];
        S.res = resOf(d.fmt, id);
        let [rw, rh] = S.cfg.formats[d.fmt][S.res];
        if (id === "youtube") [rw, rh] = [1280, 720];       // taille conseillée par YouTube : nette et légère
        const flou = !hasFond && Math.max(r0 / (rw / rh), (rw / rh) / r0) > 1.2;
        const fmt = flou ? fmt0 : d.fmt;                    // fond flou : la composition reste telle quelle
        if (fmt !== S.format) setFormat(fmt, true);
        S.dest = id;
        w.step(`${d.app} · ${d.nom}…`, `${rw} × ${rh}`);
        canvas.renderAll(); await nextFrame();
        const m = Math.min(rw / W(), rh / Hh());           // échelle de la composition dans l'image exportée
        const soft = canvas.getObjects().filter((o) => isImage(o) && o.visible !== false && o.width / Math.max(1,
          (isFrame(o) ? o.cadre.fw : o.width * Math.abs(o.scaleX)) * m) < 0.6).length;
        S.hideEmpty = true;
        let image;
        try { image = flou ? blurFit(src, rw, rh) : canvas.toDataURL({ format: "png", multiplier: rw / W() }); }
        finally { S.hideEmpty = false; }
        const res = await api("/api/miniature/studio/exporter", { method: "POST",
          body: { image, format: id === "youtube" ? "jpg" : fmtFile, nom: `${nom}_${id}`, nom_fichier: `${nom}_${id}` } });
        done.push({ d, res, rw, rh, soft, flou });
      }
    } catch (e) { msg(e.message, true, 9000); }
    finally {
      await restore(keep);
      H.mute--;
      w.done();
      fillFormats(); renderGrids(); fit(); props();
    }
    if (!done.length) return;
    $("#export-res").innerHTML = `<div class="pf-res">${done.map((x) => `<figure><img src="${esc(x.res.url)}" alt="">
      <figcaption><b>${esc(x.d.app)} · ${esc(x.d.nom)}</b><br>${x.rw} × ${x.rh} · ${Math.round(x.res.size / 1024)} Ko${x.flou ? " · côtés en fond flou" : ""}${x.soft ? " · ⚠ photo agrandie, un peu floue" : ""}</figcaption></figure>`).join("")}</div>
      <div class="boutons"><button id="montrer" data-path="${esc(done[0].res.path)}">📁 Afficher dans le dossier</button></div>`;
    $("#dlg-export").showModal();
    msg(`${done.length} image(s) exportée(s), une par plateforme.`);
  }
  async function exportImage() {
    if (!S.cfg.allowed) { msg("L'export demande FilCutPush Pro avec l'extra « Miniatures ». L'aperçu reste disponible.", true, 8000); return; }
    const [rw] = S.cfg.formats[S.format][S.res];
    const fmt = $("#export-format").value;
    const [, rh] = S.cfg.formats[S.format][S.res];
    const empties = canvas.getObjects().filter(isEmptyFrame).length;
    if (empties && !(await ask({ titre: `${empties} cadre(s) photo encore vide(s)`, ico: "▦", oui: "Exporter sans eux",
      texte: "Les cadres vides ne sont pas dans l'image exportée : à leur place, on voit ce qu'il y a dessous." }))) return;
    const blurry = canvas.getObjects().filter((o) => isImage(o) && o.visible !== false && sharpness(o).r < 0.6);
    if (blurry.length && !(await ask({ titre: `${blurry.length} photo(s) un peu petite(s) pour ${rw} px`, ico: "🔍", oui: "Exporter quand même",
      texte: "Elles seront floues à cette résolution. Choisis une photo plus grande, dézoome dans le cadre, ou baisse la résolution." }))) return;
    const [fichier] = await MSV.nommer([{ name: `${$("#nom").value || "miniature"}.${fmt}` }], { titre: "Nom du fichier exporté",
      texte: "Tu peux le changer avant l'export. L'image sera rangée dans le dossier « sorties/miniatures ».", oui: "Exporter" }) || [];
    if (!fichier) return;
    if (S.pan) togglePan(S.pan, false);
    const b = $("#exporter"); b.disabled = true;
    const w = busy("Export de la miniature…", `Rendu en ${rw} × ${rh}`, { now: true, tips: true });
    try {
      canvas.discardActiveObject(); S.guides = { v: [], h: [] }; canvas.renderAll();
      await nextFrame();
      S.hideEmpty = true;
      let image;
      // envoi sans perte (PNG) : pour un JPG, le serveur ne compresse qu'une fois (avant : JPEG du navigateur recompressé)
      try { image = canvas.toDataURL({ format: "png", multiplier: rw / W() }); } finally { S.hideEmpty = false; canvas.requestRenderAll(); }
      w.step("Enregistrement…", fmt === "jpg" ? "Compression JPG (2 Mo au plus pour YouTube)" : "Fichier PNG");
      const res = await api("/api/miniature/studio/exporter", { method: "POST", body: { image, format: fmt, nom: $("#nom").value, nom_fichier: fichier, studio: JSON.parse(snapshot()) } });   // calques gardés dans l'image
      w.done();
      $("#export-res").innerHTML = `<img src="${esc(res.url)}" alt="Miniature exportée">
        <p><b>${esc(res.name)}</b> · ${Math.round(res.size / 1024)} Ko${fmt === "jpg" ? " · prête pour YouTube (2 Mo au plus)" : ""}</p>
        <div class="boutons"><button id="montrer" data-path="${esc(res.path)}">📁 Afficher dans le dossier</button></div>`;
      $("#dlg-export").showModal();
      msg("");
    } catch (e) { msg(e.message, true, 9000); }
    w.done();
    b.disabled = false;
  }
  $("#export-res").addEventListener("click", async (e) => {
    const b = e.target.closest("#montrer");
    if (!b) return;
    try { await api("/api/editeur/montrer", { method: "POST", body: { path: b.dataset.path } }); } catch (err) { msg(err.message, true); }
  });
  async function saveProject() {
    const nom = $("#nom").value.trim() || T("Sans titre");
    const w = busy("Enregistrement du projet…", nom);
    try {
      const apercu = canvas.toDataURL({ format: "jpeg", quality: 0.8, multiplier: 360 / W() });
      // carte en pleine taille (Créer → Bande défilante) : seulement là où l'export est permis
      let rendu = "";
      if (S.cfg.allowed) {
        const [rw] = S.cfg.formats[S.format][S.res], actif = canvas.getActiveObject();
        canvas.discardActiveObject(); S.guides = { v: [], h: [] }; S.hideEmpty = true;
        try { rendu = canvas.toDataURL({ format: "png", multiplier: rw / W() }); }
        finally { S.hideEmpty = false; if (actif) canvas.setActiveObject(actif); canvas.requestRenderAll(); }
      }
      const res = await api("/api/miniature/studio/projets", { method: "POST", body: { nom, studio: JSON.parse(snapshot()), apercu, rendu } });
      $("#nom").value = res.nom;
      msg(res.carte ? `Projet « ${res.nom} » enregistré, carte à jour pour la Bande défilante.` : `Projet « ${res.nom} » enregistré.`);
    } catch (e) { msg(e.message, true); }
    w.done();
  }
  async function openProject(nom) {
    const w = busy("Ouverture du projet…", nom, { now: true });
    try {
      const p = await api("/api/miniature/studio/projet?nom=" + enc(nom));
      w.step("Chargement des images et des polices…", p.nom);
      await restore(JSON.stringify(p.studio));
      $("#nom").value = p.nom;
      resetHistory();
      msg(`Projet « ${p.nom} » ouvert.`);
    } finally { w.done(); }
  }
  /* Image importée : carte exportée par FilCutPush (son projet est rangé dedans) ou proche d'un projet enregistré
     (cartes exportées avant) ? Elle se rouvre alors avec ses calques modifiables. Renvoie true si c'est fait. */
  async function importCard(path) {
    let c;
    try { c = await api("/api/miniature/studio/carte", { method: "POST", body: { path } }); } catch (e) { return false; }
    if (c.source === "image") {
      if (!(await ask({ titre: "Carte faite dans FilCutPush", ico: "✏️", oui: "Ouvrir avec les calques", non: "Simple photo",
        texte: `Cette image garde son projet « ${c.nom_origine} » : la rouvrir avec ses textes, images et formes modifiables ?` }))) return false;
      const w = busy("Ouverture du projet…", c.nom, { now: true });
      try {
        await restore(JSON.stringify(c.studio));
        $("#nom").value = c.nom;
        resetHistory();
      } finally { w.done(); }
      msg(c.nom === c.nom_origine ? `Carte rouverte : chaque élément se modifie. 💾 Enregistrer met à jour le projet « ${c.nom} ».`
        : `Carte rouverte sous le nom « ${c.nom} » : le projet « ${c.nom_origine} » a changé depuis, il n'est pas écrasé.`, false, 12000);
      return true;
    }
    if (c.source !== "ressemble") return false;
    const choix = await pickSimilar(c.proches);
    if (!choix) return false;
    const p = c.proches.find((x) => x.nom === choix);
    try { await openProject(choix); } catch (e) { msg(e.message, true); return false; }
    if (!p.identique && c.nom && c.nom.toLowerCase() !== choix.toLowerCase()) {      // autre carte : nouveau projet
      $("#nom").value = c.nom;
      msg(`Projet « ${choix} » ouvert comme base : change les textes et les images, 💾 Enregistrer crée le projet « ${c.nom} » (« ${choix} » n'est pas touché).`, false, 14000);
    }
    return true;
  }
  function pickSimilar(proches) {
    const dlg = $("#dlg-carte");
    $("#liste-carte").innerHTML = proches.map((p) => `<figure>
      ${p.apercu ? `<img src="${esc(p.apercu)}" alt="">` : `<img alt="">`}
      <figcaption><b>${esc(p.nom)}</b><small class="aide">${p.identique ? "La même carte" : "Même mise en page"}</small>
      <span class="actions"><button data-carte="${esc(p.nom)}" class="primaire">Ouvrir</button></span></figcaption></figure>`).join("");
    return new Promise((resolve) => {
      let res = null;
      $("#liste-carte").onclick = (e) => { const b = e.target.closest("[data-carte]"); if (b) { res = b.dataset.carte; dlg.close(); } };
      $("#carte-photo").onclick = () => dlg.close();
      dlg.addEventListener("close", () => resolve(res), { once: true });
      dlg.showModal();
    });
  }
  async function listProjects() {
    const w = busy("Chargement des projets…");
    try {
      const list = await api("/api/miniature/studio/projets");
      w.done();
      $("#liste-projets").innerHTML = list.length ? list.map((p) => `<figure>
        ${p.apercu ? `<img src="${esc(p.apercu)}" alt="">` : `<img alt="">`}
        <figcaption><b>${esc(p.nom)}</b><small class="aide">${esc(p.modifie)}</small>
        <span class="actions"><button data-ouvrir="${esc(p.nom)}" class="primaire">Ouvrir</button><button data-suppr="${esc(p.nom)}" class="danger" aria-label="Supprimer ${esc(p.nom)}">🗑</button></span></figcaption></figure>`).join("")
        : `<p class="aide">Aucun projet enregistré. Utilise « 💾 Enregistrer ».</p>`;
      $("#dlg-projets").showModal();
    } catch (e) { msg(e.message, true); }
    w.done();
  }
  $("#liste-projets").addEventListener("click", async (e) => {
    const o = e.target.closest("[data-ouvrir]"), d = e.target.closest("[data-suppr]");
    try {
      if (o) {
        $("#dlg-projets").close();
        await openProject(o.dataset.ouvrir);
      }
      if (d && await ask({ titre: "Supprimer ce projet ?", texte: `« ${d.dataset.suppr} » et son aperçu seront supprimés définitivement.`,
        oui: "Supprimer", ico: "🗑", danger: true })) {
        await api("/api/miniature/studio/projet?nom=" + enc(d.dataset.suppr), { method: "DELETE" });
        listProjects();
      }
    } catch (err) { msg(err.message, true); }
  });

  // --------------------------------------------------------------------------- panneaux de gauche
  function renderStatic() {
    const tile = (d) => `<button data-el="${d.id}" title="${esc(d.label)}"><svg viewBox="0 0 60 36" aria-hidden="true">${d.svg}</svg>${esc(d.label)}</button>`;
    $("#bandeaux").innerHTML = BANDS.map(tile).join("");
    $("#formes").innerHTML = SHAPES.map(tile).join("");
    renderGrids();
    $("#cadres-seuls").innerHTML = FREE_FRAMES.map(tile).join("");
    $("#formes-texte").innerHTML = WARPS.filter(([id]) => id !== "droit").map(([id, label, svg]) => `<button data-forme-texte="${id}" title="${esc(label)}"><svg viewBox="0 0 60 36" aria-hidden="true">${svg}</svg>${esc(label)}</button>`).join("");
    $("#emojis").innerHTML = EMOJIS.map((e) => `<button data-emoji="${e}" aria-label="Emoji ${e}">${e}</button>`).join("");
    $("#styles-texte").innerHTML = TEXT_STYLES.map((s) => `<button data-ts="${s.id}" title="Style ${esc(s.label)}"><span style="${s.css}">${esc(s.label)}</span></button>`).join("");
    $("#looks").innerHTML = LOOKS.map((l) => `<button data-look="${l.id}"><i style="background:${l.chip}"></i>${esc(l.label)}</button>`).join("");
    const pals = [...S.cfg.palettes];
    if (S.cfg.charte && S.cfg.charte.accent) pals.unshift([S.cfg.charte.accent, S.cfg.charte.badge_color || S.badge]);
    $("#palettes").innerHTML = pals.map(([a, b], i) => `<button data-pal="${i}" title="${i === 0 && S.cfg.charte && S.cfg.charte.accent ? "Ma charte" : "Palette " + (i + 1)}" aria-label="Palette ${i + 1}"><i style="background:${a}"></i><i style="background:${b}"></i></button>`).join("");
    $("#palettes").onclick = (e) => {
      const b = e.target.closest("[data-pal]");
      if (!b) return;
      [S.accent, S.badge] = pals[+b.dataset.pal];
      $("#m-accent").value = S.accent; $("#m-badge").value = S.badge;
      const o = active();
      if (o && !isImage(o) && !(o instanceof F.ActiveSelection)) { o.set("fill", S.accent); canvas.requestRenderAll(); commit(); props(); }
      msg("Palette choisie : les nouveaux éléments prennent ces couleurs.");
    };
  }
  $("#bandeaux").addEventListener("click", (e) => { const b = e.target.closest("[data-el]"); if (b) addShape(BANDS.find((d) => d.id === b.dataset.el)); });
  $("#formes").addEventListener("click", (e) => { const b = e.target.closest("[data-el]"); if (b) addShape(SHAPES.find((d) => d.id === b.dataset.el)); });
  $("#grilles").addEventListener("click", (e) => { const b = e.target.closest("[data-grille]"); if (b) placeGrid(GRIDS.find((g) => g.id === b.dataset.grille)); });
  $("#cadres-seuls").addEventListener("click", (e) => { const b = e.target.closest("[data-el]"); if (b) addFreeFrame(FREE_FRAMES.find((d) => d.id === b.dataset.el)); });
  $("#g-espace").addEventListener("input", (e) => { $("#o-espace").textContent = e.target.value; setGap(+e.target.value); });
  function syncGap() {
    const f = canvas.getObjects().find((o) => isFrame(o) && o.cadre.slot);
    S.gap = f ? f.cadre.slot.g || 0 : S.gap;
    $("#g-espace").value = S.gap; $("#o-espace").textContent = S.gap;
  }
  $("#formes-texte").addEventListener("click", async (e) => {
    const b = e.target.closest("[data-forme-texte]");
    if (!b) return;
    let o = active();
    if (!o || !isText(o) || o.role === "emoji") o = await addText("titre", { text: T("TEXTE EN FORME") });
    ACTIONS.warp(o, b.dataset.formeTexte);
    o.setCoords();
    canvas.requestRenderAll();
    commit(); props();
  });
  $("#emojis").addEventListener("click", (e) => { const b = e.target.closest("[data-emoji]"); if (b) addEmoji(b.dataset.emoji); });
  $("#styles-texte").addEventListener("click", async (e) => {
    const b = e.target.closest("[data-ts]");
    if (!b) return;
    const st = TEXT_STYLES.find((s) => s.id === b.dataset.ts);
    let o = active();
    if (!o || !isText(o) || o.role === "emoji") o = await addText("titre", { text: "TON TEXTE ICI" });
    await applyTextStyle(o, st);
  });
  $$(".niveaux [data-niveau]").forEach((b) => { b.onclick = () => addText(b.dataset.niveau); });
  $("#looks").addEventListener("click", (e) => { const b = e.target.closest("[data-look]"); if (b) applyLook(LOOKS.find((l) => l.id === b.dataset.look)); });
  function tab(name) {
    $$(".rail [data-onglet]").forEach((x) => x.setAttribute("aria-selected", String(x.dataset.onglet === name)));
    $$("#panneau-gauche [data-panneau]").forEach((sec) => { sec.hidden = sec.dataset.panneau !== name; });
    if (name === "calques") layers();
  }
  function setPose(p) { S.pose = p; $$("[data-pose]").forEach((x) => x.setAttribute("aria-pressed", String(x.dataset.pose === p))); }
  $$(".rail [data-onglet]").forEach((b) => { b.onclick = () => tab(b.dataset.onglet); });
  $$("[data-pose]").forEach((b) => { b.onclick = () => setPose(b.dataset.pose); });
  for (const [id, role] of [["vignette", "vignette"], ["lumiere", "lumiere"], ["teinte", "ambiance"], ["bordure", "bordure"]]) {
    $("#g-" + id).addEventListener("input", (e) => { $("#o-" + id).textContent = e.target.value; setOverlay(role, +e.target.value); });
  }
  $("#g-teinte-couleur").addEventListener("input", () => { const v = +$("#g-teinte").value || 30; $("#g-teinte").value = v; $("#o-teinte").textContent = v; setOverlay("ambiance", v); });
  $("#g-bordure-couleur").addEventListener("input", () => { const v = +$("#g-bordure").value || 12; $("#g-bordure").value = v; $("#o-bordure").textContent = v; setOverlay("bordure", v); });
  $("#g-lumiere-pos").addEventListener("click", (e) => {
    const b = e.target.closest("[data-pos]");
    if (!b) return;
    S.lightPos = b.dataset.pos;
    $$("#g-lumiere-pos button").forEach((x) => x.setAttribute("aria-pressed", String(x === b)));
    const v = +$("#g-lumiere").value || 50; $("#g-lumiere").value = v; $("#o-lumiere").textContent = v;
    setOverlay("lumiere", v);
  });
  let grainTimer = 0;
  $("#g-grain").addEventListener("input", (e) => {
    const v = +e.target.value;
    $("#o-grain").textContent = v;
    clearTimeout(grainTimer);
    grainTimer = setTimeout(() => {
      for (const o of canvas.getObjects().filter(isImage)) { o.adj = { ...(o.adj || {}), noise: v }; applyAdj(o); }
      canvas.requestRenderAll(); commit();
    }, 120);
  });

  // médiathèque
  async function loadMedias() {
    try { S.medias = (await api("/api/editeur/medias")).filter((m) => m.kind === "image" || m.kind === "video"); } catch (e) { S.medias = []; }
    renderMedias();
    fillImageSelects();
  }
  function renderMedias() {
    $("#medias").innerHTML = S.medias.length ? S.medias.slice(0, 80).map((m, i) => `<button data-m="${i}" title="${esc(m.name)}" draggable="true">
      ${m.kind === "image" ? `<img loading="lazy" src="/api/editeur/fichier?path=${enc(m.path)}" alt="">` : `<span class="video" aria-hidden="true">🎬</span>`}
      <small>${esc(m.name)}</small></button>`).join("") : `<p class="aide">La médiathèque est vide : importe une image.</p>`;
  }
  $("#medias").addEventListener("click", (e) => { const b = e.target.closest("[data-m]"); if (b) addMedia(S.medias[+b.dataset.m]); });
  $("#medias").addEventListener("dragstart", (e) => {
    const b = e.target.closest("[data-m]");
    if (!b) return;
    e.dataTransfer.setData("application/x-msv-media", b.dataset.m);
    e.dataTransfer.effectAllowed = "copy";
  });
  $("#importer").onclick = () => { S.pendingNew = null; $("#fichier").click(); };
  $("#fichier").addEventListener("cancel", () => { S.pendingNew = null; S.fillTarget = null; S.pendingThumb = false; });
  $("#importer-miniature").onclick = () => { S.pendingThumb = true; $("#fichier").click(); };
  $("#fichier").onchange = async (e) => {
    const files = [...e.target.files];
    e.target.value = "";
    if (!files.length) return;
    if (S.pendingThumb) {                                 // « Importer une miniature » : elle devient la toile
      S.pendingThumb = false;
      const dlg = $("#dlg-nouveau");
      if (dlg.open) dlg.close();
      const w = busy("Import de la miniature…", files[0].name, { now: true });
      try {
        const m = await upload(files[0], (f) => w.step("Import de la miniature…", `${Math.round(f * 100)} %`));
        w.done();
        if (!(await importCard(m.path))) await openImage(m.path, 0);   // carte de FilCutPush : calques modifiables
        await loadMedias();
      } catch (err) { w.done(); msg(err.message, true, 9000); }
      return;
    }
    let pose = S.pose;
    if (S.pendingNew) { startFresh(S.pendingNew); S.pendingNew = null; pose = "fond"; }     // « Nouvelle miniature » > Importer
    await importFiles(files, pose);
  };
  // glisser-déposer d'images de l'ordinateur sur la toile (fond si la toile n'a pas encore d'image)
  const hasFiles = (e) => [...((e.dataTransfer && e.dataTransfer.types) || [])].includes("Files");
  const hasMedia = (e) => [...((e.dataTransfer && e.dataTransfer.types) || [])].includes("application/x-msv-media");
  let dragDepth = 0;
  const scene = $("#scene");
  const setDropFrame = (f) => {
    if (S.dropFrame === f) return;
    S.dropFrame = f;
    scene.classList.toggle("sur-cadre", !!f);
    canvas.requestRenderAll();
  };
  const endDrag = () => { dragDepth = 0; scene.classList.remove("actif"); setDropFrame(null); };
  scene.addEventListener("dragenter", (e) => { if (hasFiles(e) || hasMedia(e)) { dragDepth++; scene.classList.add("actif"); } });
  scene.addEventListener("dragleave", () => { if (--dragDepth <= 0) endDrag(); });
  scene.addEventListener("dragover", (e) => {
    if (!hasFiles(e) && !hasMedia(e)) return;
    e.preventDefault();
    e.dataTransfer.dropEffect = "copy";
    setDropFrame(frameAt(e));
  });
  // dépôt : sur un cadre, la photo le remplit ; ailleurs, elle devient le fond (toile sans image) ou un calque
  scene.addEventListener("drop", (e) => {
    if (!hasFiles(e) && !hasMedia(e)) return;
    e.preventDefault(); e.stopPropagation();
    const frame = frameAt(e);
    endDrag();
    const pose = canvas.getObjects().some(isImage) ? "calque" : "fond";
    if (hasMedia(e)) { const m = S.medias[+e.dataTransfer.getData("application/x-msv-media")]; if (m) addMedia(m, { frame, pose }); return; }
    S.fillTarget = frame;
    if (!frame) canvas.discardActiveObject();
    importFiles(e.dataTransfer.files, pose);
  });
  for (const ev of ["dragover", "drop"]) document.addEventListener(ev, (e) => { if (hasFiles(e)) e.preventDefault(); });   // pas d'ouverture du fichier par le navigateur

  // barre du haut
  $("#annuler").onclick = undo;
  $("#refaire").onclick = redo;
  $("#format").onchange = (e) => choose(e.target.value);
  $("#resolution").onchange = (e) => { S.res = +e.target.value; commit(); props(); };
  $("#zoom-moins").onclick = () => { S.zoom = clamp(S.zoom / 1.2, 0.2, 5); fit(); };
  $("#zoom-plus").onclick = () => { S.zoom = clamp(S.zoom * 1.2, 0.2, 5); fit(); };
  $("#zoom-ajuster").onclick = () => { S.zoom = 1; fit(); };
  $("#scene").addEventListener("wheel", (e) => {
    if (!e.ctrlKey) {
      if (!S.pan) return;                                   // repositionnement : la molette zoome dans le cadre
      e.preventDefault();
      const o = S.pan;
      o.cadre = { ...o.cadre, z: clamp((o.cadre.z || 1) * (e.deltaY < 0 ? 1.08 : 1 / 1.08), 1, Math.max(8, o.cadre.z || 1)) };
      frameApply(o);
      canvas.requestRenderAll();
      commit();
      return;
    }
    e.preventDefault();
    S.zoom = clamp(S.zoom * (e.deltaY < 0 ? 1.1 : 1 / 1.1), 0.2, 5);
    fit();
  }, { passive: false });
  /* Fenêtre « Nouvelle miniature » : format, puis importer une image, la médiathèque, un modèle ou une toile vide. */
  function openNew(welcome = false) {
    S.nvFormat = S.dest || S.format;
    const libres = Object.keys(BASE).filter((f) => !DESTS.some((d) => d.fmt === f));   // formats sans destination
    $("#nv-formats").innerHTML = [...DESTS.map((d) => [d.id, d.fmt, d.court, d.app]), ...libres.map((f) => [f, f, FMT_NAMES[f], ""])].map(([v, f, nom, app]) => {
      const [w, h] = BASE[f], k = 44 / Math.max(w, h);
      return `<button type="button" data-nvf="${v}" aria-pressed="${v === S.nvFormat}" title="${esc(app ? `${app} · ${f}` : f)}"><i style="width:${Math.round(w * k)}px;height:${Math.round(h * k)}px"></i><b>${esc(nom)}</b><small>${f}</small></button>`;
    }).join("");
    $("#nv-attention").hidden = !canvas.getObjects().length;
    $("#dlg-nouveau-titre").textContent = welcome ? "👋 Bienvenue dans le studio miniature" : "✨ Nouvelle miniature";
    $("#dlg-nouveau").showModal();
    $("#dlg-nouveau .depart.principal").focus();
  }
  function startFresh(v) {                           // v : destination ou format libre
    clearCanvas();
    if (v && v !== (S.dest || S.format)) { choose(v, false); resetHistory(); }
  }
  $("#nv-formats").addEventListener("click", (e) => {
    const b = e.target.closest("[data-nvf]");
    if (!b) return;
    S.nvFormat = b.dataset.nvf;
    $$("#nv-formats button").forEach((x) => x.setAttribute("aria-pressed", String(x === b)));
  });
  $("#nv-garder").onclick = async () => { await saveProject(); $("#nv-attention").hidden = true; };
  $(".departs").addEventListener("click", (e) => {
    const b = e.target.closest("[data-depart]");
    if (!b) return;
    const fmt = S.nvFormat, dep = b.dataset.depart;
    $("#dlg-nouveau").close();
    if (dep === "miniature") { S.pendingThumb = true; $("#fichier").click(); return; }   // format repris de l'image
    if (dep === "importer") { S.pendingNew = fmt; $("#fichier").click(); return; }   // la toile n'est vidée qu'une fois l'image choisie
    startFresh(fmt);
    if (dep === "medias") { setPose("fond"); tab("medias"); msg("Clique sur une image : elle devient le fond de la miniature.", false, 7000); }
    if (dep === "modele") { tab("modele"); msg("Choisis un modèle, puis « Poser le modèle ».", false, 7000); }
    if (dep === "cadres") { tab("cadres"); msg("Choisis une mise en page, puis remplis chaque cadre d'une photo.", false, 7000); }
    if (dep === "vide") { tab("textes"); msg("Toile vide : ajoute textes, formes et images. La couleur du fond se règle à droite.", false, 7000); }
  });
  const depot = $("#nv-depot");
  depot.addEventListener("dragover", (e) => { if (hasFiles(e)) { e.preventDefault(); depot.classList.add("actif"); } });
  depot.addEventListener("dragleave", () => depot.classList.remove("actif"));
  depot.addEventListener("drop", (e) => {
    if (!hasFiles(e)) return;
    e.preventDefault(); e.stopPropagation();
    depot.classList.remove("actif");
    const files = [...e.dataTransfer.files], fmt = S.nvFormat;
    $("#dlg-nouveau").close();
    startFresh(fmt);
    importFiles(files, "fond");
  });
  $("#nouveau").onclick = () => openNew();
  $("#toile-vide").onclick = () => openNew();
  function clearCanvas() {
    H.mute++;
    canvas.discardActiveObject();
    canvas.clear();
    canvas.backgroundColor = "#1b1e25";
    H.mute--;
    $("#nom").value = T("Sans titre");
    syncFinish();
    canvas.requestRenderAll();
    resetHistory(); props();
  }
  $("#projets").onclick = listProjects;
  $("#enregistrer").onclick = saveProject;
  $("#exporter").onclick = exportImage;
  $("#nom").addEventListener("change", () => { commit(); preview(); });
  $$("dialog [data-fermer]").forEach((b) => { b.onclick = () => b.closest("dialog").close(); });
  $("#v-tiers").onchange = (e) => { $("#grille").hidden = !e.target.checked; };
  $("#v-yt").onchange = (e) => { $("#zone-yt").hidden = !e.target.checked; };
  $("#v-apercu").onchange = (e) => { $("#apercu-yt").hidden = !e.target.checked; preview(); };
  $("#m-modele").onchange = fillImageSelects;
  $("#m-appliquer").onclick = () => applyTemplate(false);
  $("#m-fige").onclick = () => applyTemplate(true);
  $("#m-accent").oninput = (e) => { S.accent = e.target.value; };
  $("#m-badge").oninput = (e) => { S.badge = e.target.value; };
  window.addEventListener("resize", fit);
  // changement de langue (menu de l'en-tête) : textes dessinés dans la toile et panneau de droite
  window.addEventListener("msv-langue", () => { canvas.requestRenderAll(); props(); if (S.cfg) fillFormats(); });

  // --------------------------------------------------------------------------- démarrage
  async function start() {
    const w0 = busy("Ouverture du studio…", "Réglages et modèles", { now: true });
    const step = (t, d = "") => w0.step(t, d);
    try { S.cfg = await api("/api/miniature/studio/config"); } catch (e) {
      step("Le studio n'a pas pu s'ouvrir", `${e.message} · Vérifie que FilCutPush est lancé, puis recharge la page (F5).`);
      return;
    }
    step("Chargement des polices…", `${S.cfg.fonts.length} polices pour tes titres`);
    loadFontFaces();
    await Promise.race([Promise.all(["Anton", "Montserrat"].map((f) => document.fonts.load(`64px "${f}"`).catch(() => null))),
      new Promise((r) => setTimeout(r, 4000))]);
    if (S.cfg.charte && S.cfg.charte.accent) { S.accent = S.cfg.charte.accent; S.badge = S.cfg.charte.badge_color || S.badge; }
    $("#verrou").hidden = S.cfg.allowed;
    $("#filigrane").hidden = S.cfg.allowed;
    $("#filigrane").innerHTML = `<span>${"APERÇU · FILCUTPUSH PRO ".repeat(160)}</span>`;
    $("#lien-pro").href = S.cfg.pro_page;
    $("#m-accent").value = S.accent; $("#m-badge").value = S.badge;
    renderStatic();
    fillTemplateTab();
    fillFormats();
    fit();
    step("Lecture de la médiathèque…", "Tes images et tes vidéos");
    await loadMedias();
    let handoff = null, draft = null;
    const q = new URLSearchParams(location.search), imgParam = q.get("image");   // image envoyée par l'éditeur vidéo
    const projParam = q.get("projet");                  // ✏️ Modifier d'une carte de la Bande défilante
    try {
      if (new URLSearchParams(location.search).has("modele")) handoff = JSON.parse(localStorage.getItem("msv-studio-modele") || "null");
      draft = localStorage.getItem("msv-studio-brouillon");
      if (localStorage.getItem("msv-studio-nom")) $("#nom").value = localStorage.getItem("msv-studio-nom");
    } catch (e) { /* stockage indisponible */ }
    if (handoff && handoff.modele && S.cfg.templates[handoff.modele]) {
      S.handoff = handoff;
      if (BASE[handoff.format] && handoff.format !== S.format) setFormat(handoff.format, false);
      $("#m-modele").value = handoff.modele;
      fillImageSelects();
      const imgs = handoff.images || [];
      for (const [i, id] of IMG_SELECTS.entries()) {
        const it = imgs[i];
        if (it && it.path && ![...$(id).options].some((op) => op.value === it.path)) $(id).insertAdjacentHTML("beforeend", `<option value="${esc(it.path)}">${esc(it.path.split(/[\\/]/).pop())}</option>`);
        $(id).value = it ? it.path : "";
      }
      $("#m-titre").value = handoff.titre || "";
      if (handoff.accent) $("#m-accent").value = handoff.accent;
      if (handoff.badge_color) $("#m-badge").value = handoff.badge_color;
      $("#m-recu").hidden = false;
      $("#m-recu").textContent = `Modèle reçu de la page Miniatures : ${S.cfg.templates[handoff.modele].name}.`;
      $("#nom").value = T("Sans titre");
      H.mute++; canvas.clear(); canvas.backgroundColor = "#1b1e25"; H.mute--;
      await applyTemplate(false);
      try { localStorage.removeItem("msv-studio-modele"); } catch (e) { /* rien */ }
      history.replaceState(null, "", location.pathname);
    } else if (imgParam) {
      await openImage(imgParam, parseFloat(q.get("t")) || 0);
      history.replaceState(null, "", location.pathname);
    } else if (projParam) {
      try {
        await openProject(projParam);
        msg("Corrige la carte puis clique 💾 Enregistrer : la Bande défilante prendra la carte à jour.", false, 12000);
      } catch (e) { msg(e.message, true, 9000); }
      history.replaceState(null, "", location.pathname);
    } else if (draft) {
      step("Reprise de ton brouillon…", "Là où tu l'avais laissé");
      try { await restore(draft); msg("Brouillon repris là où tu l'avais laissé."); } catch (e) { clearCanvas(); }
    }
    if ($("#nom").value === "Sans titre") $("#nom").value = T("Sans titre");
    resetHistory();
    props();
    w0.done();
    if (!handoff && !imgParam && !projParam && !canvas.getObjects().length) openNew(true);
  }
  start();
})();
