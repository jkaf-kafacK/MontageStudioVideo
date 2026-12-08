"use strict";
/* Page « Publier sur YouTube » (core/youtube.py) : compte, vidéo, informations, miniature, visibilité, envoi suivi.
   Les textes sont en français ; editeur/langue.js les traduit à l'affichage. */
(() => {
  const $ = (s) => document.querySelector(s);
  const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const S = { st: null, files: { videos: [], images: [] }, info: null, autoTitle: "", job: null, waitLogin: 0 };
  const params = new URLSearchParams(location.search);

  async function api(url, body) {
    const opt = body === undefined ? { cache: "no-store" }
      : { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) };
    const r = await fetch(url, opt);
    const data = await r.json().catch(() => ({}));
    if (!r.ok) throw new Error(typeof data.detail === "string" ? data.detail : `Erreur ${r.status}`);
    return data;
  }
  const fileUrl = (p) => `/api/youtube/fichier?path=${encodeURIComponent(p)}`;
  const mo = (n) => (n / 1e6).toFixed(n < 1e7 ? 1 : 0).replace(".", ",");
  const fmtT = (s) => { s = Math.round(s || 0); return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`; };
  const PRIVACY = { private: "Privée", unlisted: "Non répertoriée", public: "Publique" };

  // ------------------------------------------------------------------------------------------- compte
  function renderAccount(st) {
    S.st = st;
    $("#sans-client").hidden = st.client;
    $("#sans-connexion").hidden = !st.client || st.connected;
    $("#connecte").hidden = !st.connected;
    const ch = st.channel || {};
    $("#chaine-nom").textContent = ch.title || "YouTube";
    $("#chaine-img").hidden = !ch.image;
    if (ch.image) $("#chaine-img").src = ch.image;
    $("#client-info").hidden = !st.client;
    $("#client-texte").textContent = st.client_source === "fourni" ? "Fichier client fourni avec FilCutPush."
      : "Fichier client importé : ton propre projet Google Cloud.";
    if (st.login === "erreur" && st.login_error) setMsg("#connexion-msg", st.login_error, true);
    updateAudit(); updateLock();
  }

  function setMsg(sel, text, bad) { const el = $(sel); el.textContent = text; el.classList.toggle("erreur", !!bad); }

  async function importClient(input) {
    const f = input.files[0];
    input.value = "";
    if (!f) return;
    try {
      let doc;
      try { doc = JSON.parse(await f.text()); } catch { throw new Error("Ce fichier n'est pas un fichier client OAuth de Google."); }
      renderAccount(await api("/api/youtube/client", doc));
      setMsg("#connexion-msg", "Fichier client importé. Connecte maintenant ta chaîne.");
    } catch (e) { alertBox(e.message); }
  }

  async function connect() {
    $("#connecter").disabled = true;
    try {
      const { url } = await api("/api/youtube/connexion", {});
      const msg = $("#connexion-msg");
      msg.classList.remove("erreur");
      msg.innerHTML = `La page de Google s'est ouverte dans ton navigateur : choisis ta chaîne et accepte. <a href="${esc(url)}" target="_blank" rel="noopener">Rouvrir la page de Google</a>`;
      const t0 = Date.now(), id = ++S.waitLogin;
      for (;;) {
        await new Promise((r) => setTimeout(r, 1500));
        if (id !== S.waitLogin) return;
        const st = await api("/api/youtube/etat");
        if (st.login !== "attente" || Date.now() - t0 > 610000) {
          renderAccount(st);
          if (st.connected) setMsg("#connexion-msg", "");
          return;
        }
      }
    } catch (e) { setMsg("#connexion-msg", e.message, true); }
    finally { $("#connecter").disabled = false; }
  }

  async function disconnect() {
    S.waitLogin++;
    renderAccount(await api("/api/youtube/deconnexion", {}));
  }

  // ------------------------------------------------------------------------------------------- vidéo
  function fillVideos(selected) {
    const sel = $("#video");
    const list = S.files.videos.slice();
    if (selected && !list.some((v) => v.path === selected)) list.unshift({ path: selected, name: selected.split(/[\\/]/).pop(), date: "" });
    sel.innerHTML = list.length ? "" : "<option value=''>Aucune vidéo exportée pour l'instant</option>";
    for (const v of list) {
      const o = document.createElement("option");
      o.value = v.path;
      o.textContent = `${v.name}${v.date ? " · " + v.date : ""}${v.published ? " · ✓ déjà publiée" : ""}`;
      sel.append(o);
    }
    if (selected) sel.value = selected;
    pickVideo();
  }

  async function pickVideo() {
    const path = $("#video").value;
    S.info = null;
    $("#apercu").removeAttribute("src"); $("#video-info").textContent = ""; $("#deja").hidden = true;
    updateLock();
    if (!path) return;
    try {
      const i = S.info = await api(`/api/youtube/info?path=${encodeURIComponent(path)}`);
      $("#apercu").src = fileUrl(path);
      $("#video-info").innerHTML = `<span>${fmtT(i.duration)} · ${i.width} × ${i.height} · ${mo(i.size)} Mo</span>`
        + (i.short ? " · <b>sera publiée comme Short (verticale, 3 min au plus)</b>" : "");
      const t = $("#titre");
      if (!t.value || t.value === S.autoTitle) { t.value = params.get("titre") && !S.autoTitle ? params.get("titre") : i.title; S.autoTitle = t.value; }
      count();
      if (i.published) {
        const p = i.published;
        $("#deja").innerHTML = `⚠ Ce fichier a déjà été publié le ${esc(p.date)} : <a href="https://youtu.be/${esc(p.id)}" target="_blank" rel="noopener">${esc(p.titre)}</a>`;
        $("#deja").hidden = false;
      }
    } catch (e) { $("#video-info").textContent = e.message; }
    updateLock();
  }

  // ------------------------------------------------------------------------------------------- miniatures
  function fillThumbs(selected) {
    const box = $("#miniatures");
    const items = [{ path: "", name: "Aucune" }].concat(S.files.images);
    box.innerHTML = items.map((m, k) => `<label class="${m.too_big ? "trop-lourde" : ""}" title="${m.too_big ? "Plus de 2 Mo : trop lourde pour YouTube" : esc(m.name)}">
      <input type="radio" name="miniature" value="${esc(m.path)}" ${m.too_big ? "disabled" : ""} ${(selected ? m.path === selected : k === 0) ? "checked" : ""}>
      ${m.path ? `<img src="${fileUrl(m.path)}" alt="" loading="lazy">` : "<div class='aucune'>Aucune</div>"}
      <span translate="${m.path ? "no" : "yes"}">${m.path ? esc(m.name) : "Choisie par YouTube"}</span></label>`).join("");
  }

  // ------------------------------------------------------------------------------------------- formulaire
  function count() {
    const t = $("#titre").value.length, d = new TextEncoder().encode($("#description").value).length;
    $("#titre-n").textContent = `${t} / 100`; $("#titre-n").classList.toggle("trop", t > 100);
    $("#desc-n").textContent = `${d} / 5000`; $("#desc-n").classList.toggle("trop", d > 5000);
  }

  const privacy = () => document.querySelector('input[name="visibilite"]:checked').value;
  const kids = () => { const k = document.querySelector('input[name="enfants"]:checked'); return k ? k.value === "oui" : null; };

  function updateAudit() {
    const scheduled = $("#programmer").checked;
    for (const r of document.querySelectorAll('input[name="visibilite"]')) r.disabled = scheduled;
    $("#audit").hidden = !(S.st && S.st.client_source === "perso" && (privacy() !== "private" || scheduled));
  }

  function why() {
    if (!S.st || !S.st.connected) return "Connecte d'abord ta chaîne YouTube (étape 1).";
    if (!$("#video").value) return "Choisis la vidéo à publier (étape 2).";
    if (!$("#titre").value.trim()) return "Écris un titre (étape 3).";
    if (kids() === null) return "Indique si la vidéo est conçue pour les enfants (étape 5).";
    if ($("#programmer").checked && !$("#date").value) return "Choisis la date de mise en ligne.";
    return "";
  }

  function updateLock() {
    const w = S.job ? "" : why();
    $("#verrou").textContent = w; $("#verrou").hidden = !w;
    $("#publier").disabled = !!w || !!S.job;
  }

  function alertBox(text) { $("#verrou").textContent = text; $("#verrou").hidden = false; }

  function defaultDate() {          // demain, 18 h (heure de l'ordinateur)
    const d = new Date(Date.now() + 864e5); d.setHours(18, 0, 0, 0);
    const p = (n) => String(n).padStart(2, "0");
    return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())}T18:00`;
  }

  // ------------------------------------------------------------------------------------------- envoi
  async function publish() {
    const w = why();
    if (w) { alertBox(w); return; }
    const scheduled = $("#programmer").checked;
    const body = {
      video: $("#video").value, title: $("#titre").value, description: $("#description").value, tags: $("#tags").value,
      category: $("#categorie").value, language: $("#langue").value, privacy: scheduled ? "private" : privacy(),
      publish_at: scheduled ? new Date($("#date").value).toISOString() : "", notify: $("#prevenir").checked,
      kids: kids(), synthetic: $("#synthetique").checked,
      thumbnail: (document.querySelector('input[name="miniature"]:checked') || {}).value || "",
    };
    $("#resultat").hidden = true;
    try {
      const { id } = await api("/api/youtube/publier", body);
      S.job = id; updateLock();
      $("#suivi").hidden = false; $("#suivi-annuler").disabled = false;
      $("#suivi-barre").value = 0; $("#suivi-msg").textContent = "Préparation de l'envoi…";
      for (;;) {
        await new Promise((r) => setTimeout(r, 1000));
        const st = await api(`/api/youtube/publier/${id}`);
        $("#suivi-barre").value = st.progress || 0;
        $("#suivi-msg").textContent = st.message || "";
        if (st.state === "fini") { showResult(st, body); break; }
        if (st.state === "erreur") { $("#suivi").hidden = true; alertBox("La publication a échoué : " + st.error); break; }
      }
    } catch (e) { alertBox(e.message); }
    S.job = null; $("#suivi").hidden = true; updateLock();
    loadHistory();
  }

  function showResult(st, body) {
    const when = body.publish_at ? new Date(body.publish_at).toLocaleString(document.documentElement.lang || "fr",
      { dateStyle: "long", timeStyle: "short" }) : "";
    const r = $("#resultat");
    r.innerHTML = `<p class="ok">✓ Publiée sur YouTube</p>
      ${when ? `<p>Mise en ligne prévue le ${esc(when)}.</p>` : ""}
      <div class="boutons"><a class="bouton primaire" href="${esc(st.url)}" target="_blank" rel="noopener">▶ Voir sur YouTube</a>
        <a class="bouton" href="${esc(st.studio)}" target="_blank" rel="noopener">✎ Ouvrir dans YouTube Studio</a></div>
      <p class="note">YouTube traite encore la vidéo quelques minutes (qualité HD un peu plus tard).</p>
      ${st.warning ? `<p class="alerte">${esc(st.warning)}</p>` : ""}`;
    r.hidden = false;
    r.scrollIntoView({ behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth", block: "center" });
  }

  async function loadHistory() {
    const { items } = await api("/api/youtube/historique").catch(() => ({ items: [] }));
    $("#historique-zone").hidden = !items.length;
    $("#historique").innerHTML = items.slice(0, 10).map((h) => `<li><a href="https://youtu.be/${esc(h.id)}" target="_blank" rel="noopener" translate="no">${esc(h.titre)}</a>
      <small>${esc(h.date)}</small> <small>${PRIVACY[h.visibilite] || esc(h.visibilite)}</small>${h.programmee ? " <small>programmée</small>" : ""}</li>`).join("");
  }

  // ------------------------------------------------------------------------------------------- démarrage
  async function init() {
    const [st, files] = await Promise.all([api("/api/youtube/etat"), api("/api/youtube/fichiers")]);
    S.files = files;
    $("#categorie").innerHTML = st.categories.map((c) => `<option value="${esc(c.id)}">${esc(c.label)}</option>`).join("");
    $("#langue").value = ["fr", "en", "it", "es"].includes(st.lang) ? st.lang : "fr";
    renderAccount(st);
    fillVideos(params.get("video") || "");
    fillThumbs(params.get("miniature") || "");
    $("#date").value = defaultDate();
    count(); loadHistory();
  }

  $("#client-fichier").onchange = (e) => importClient(e.target);
  $("#client-fichier-2").onchange = (e) => importClient(e.target);
  $("#client-changer").onclick = () => $("#client-fichier-2").click();
  $("#connecter").onclick = connect;
  $("#deconnecter").onclick = disconnect;
  $("#video").onchange = pickVideo;
  $("#titre").oninput = () => { count(); updateLock(); };
  $("#description").oninput = count;
  $("#programmer").onchange = () => { $("#date-zone").hidden = !$("#programmer").checked; updateAudit(); updateLock(); };
  $("#date").oninput = updateLock;
  for (const r of document.querySelectorAll('input[name="visibilite"]')) r.onchange = updateAudit;
  for (const r of document.querySelectorAll('input[name="enfants"]')) r.onchange = updateLock;
  $("#publier").onclick = publish;
  $("#suivi-annuler").onclick = async () => {
    if (!S.job) return;
    $("#suivi-annuler").disabled = true;
    await api(`/api/youtube/publier/${S.job}/annuler`, {}).catch(() => {});
  };
  window.addEventListener("msv-langue", async () => {   // catégories : traduites par le serveur, à recharger
    const keep = $("#categorie").value;
    const st = await api("/api/youtube/etat").catch(() => null);
    if (!st) return;
    $("#categorie").innerHTML = st.categories.map((c) => `<option value="${esc(c.id)}">${esc(c.label)}</option>`).join("");
    $("#categorie").value = keep;
  });
  init().catch((e) => alertBox("Impossible de charger la page : " + e.message));
})();
