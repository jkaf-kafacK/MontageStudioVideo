"use strict";
/* Écran d'attente et questions communs aux pages de FilCutPush : studio miniature, page Miniatures, éditeur, page Pro.

   const w = MSV.attente("Export…", "Rendu en 1920 × 1080", { now: true, astuces: true });
   w.step("Enregistrement…", "Compression JPG"); w.progress(0.4); w.done();
   if (await MSV.question({ titre: "Supprimer ?", texte: "…", oui: "Supprimer", ico: "🗑", danger: true })) …
   const [nom] = await MSV.nommer([{ name: "Projet.mp4" }], { titre: "Nom du fichier exporté", oui: "Exporter" }) || [];
   const [nom] = await MSV.nommer([{ name: "Voix.wav" }], { titre: "…", texte: "…", oui: "Garder", non: "Jeter" }) || [];

   L'écran n'apparaît qu'après 180 ms (pas de clignotement pour ce qui est presque instantané), sauf avec now: true.
   Une seule attente à la fois : la plus récente remplace la précédente. Le style (editeur/attente.css) est ajouté
   tout seul à la page. Les textes sont donnés par la page (elle les traduit si elle est multilingue). */
(() => {
  const M = (window.MSV = window.MSV || {});
  const TIPS = [
    "Les 3 premières secondes décident si on regarde la suite : commence par le moment fort.",
    "Un visage expressif sur la miniature attire plus de clics qu'un paysage.",
    "Ajoute des sous-titres : beaucoup regardent sans le son.",
    "Pense au format : 9:16 pour les Shorts, 16:9 pour YouTube.",
    "Laisse libre le coin en bas à droite des miniatures : YouTube y affiche la durée.",
    "Enregistre ton projet de temps en temps : Ctrl+S.",
  ];
  const W = { id: 0, tips: 0, show: 0, first: 0 };
  let root = null, dlg = null, dlgNom = null;

  function style() {
    if (document.querySelector("link[data-msv-attente]")) return;
    const l = document.createElement("link");
    l.rel = "stylesheet"; l.href = "/editeur/attente.css"; l.dataset.msvAttente = "";
    document.head.appendChild(l);
  }
  function el(cls, parent) { return parent.querySelector("." + cls); }
  function build() {
    if (root) return root;
    style();
    root = document.createElement("div");
    root.className = "msv-attente";
    root.hidden = true;
    root.setAttribute("role", "status");
    root.setAttribute("aria-live", "polite");
    root.innerHTML = '<div class="msv-attente-carte"><div class="msv-chargeur" aria-hidden="true"><span></span><span></span>'
      + '<span></span><span></span></div><b class="msv-at-titre"></b><small class="msv-at-detail"></small>'
      + '<div class="msv-at-barre" hidden><i></i></div><small class="msv-at-astuce"></small></div>';
    document.body.appendChild(root);
    return root;
  }

  M.attente = function attente(title, detail = "", opt = {}) {
    const box = build(), id = ++W.id;
    clearInterval(W.tips); clearTimeout(W.show); clearTimeout(W.first);
    let cur = [String(title || ""), String(detail || "")];
    const paint = () => { el("msv-at-titre", box).textContent = cur[0]; el("msv-at-detail", box).textContent = cur[1]; };
    const show = () => {
      if (W.id !== id) return;
      paint();
      el("msv-at-barre", box).hidden = true;
      el("msv-at-barre", box).firstElementChild.style.width = "0";
      el("msv-at-astuce", box).textContent = "";
      box.hidden = false;
    };
    if (opt.now) show(); else W.show = setTimeout(show, 180);
    const tips = Array.isArray(opt.astuces) ? opt.astuces : opt.astuces ? TIPS : null;
    if (tips && tips.length) {
      let i = Math.floor(Math.random() * tips.length);
      const next = () => { if (W.id === id) el("msv-at-astuce", box).textContent = (opt.prefixe ?? "💡 ") + tips[i++ % tips.length]; };
      W.first = setTimeout(next, 1200);
      W.tips = setInterval(next, 3800);
    }
    return {
      step(t, d = "") { if (W.id !== id) return; cur = [String(t || ""), String(d || "")]; paint(); },
      progress(f) {
        if (W.id !== id) return;
        const bar = el("msv-at-barre", box);
        bar.hidden = false;
        bar.firstElementChild.style.width = Math.round(Math.max(0, Math.min(1, Number(f) || 0)) * 100) + "%";
      },
      done() {
        if (W.id !== id) return;
        clearInterval(W.tips); clearTimeout(W.show); clearTimeout(W.first);
        box.hidden = true;
      },
    };
  };

  /* Question dans une fenêtre de FilCutPush (au lieu de celle du navigateur) ; promesse vraie si « oui ». */
  M.question = function question({ titre, texte = "", oui = "OK", non = "Annuler", ico = "❓", danger = false } = {}) {
    if (!dlg) {
      style();
      dlg = document.createElement("dialog");
      dlg.className = "msv-question";
      dlg.innerHTML = '<form method="dialog"><div class="msv-q-ico" aria-hidden="true"></div><h2></h2><p></p>'
        + '<div class="msv-q-pied"><button value="non" class="msv-q-non"></button><button value="oui" class="msv-q-oui"></button></div></form>';
      document.body.appendChild(dlg);
    }
    el("msv-q-ico", dlg).textContent = ico;
    dlg.querySelector("h2").textContent = titre || "";
    dlg.querySelector("p").textContent = texte || "";
    el("msv-q-oui", dlg).textContent = oui;
    el("msv-q-non", dlg).textContent = non;
    dlg.classList.toggle("msv-risque", !!danger);
    dlg.returnValue = "";
    return new Promise((resolve) => {
      dlg.addEventListener("close", () => resolve(dlg.returnValue === "oui"), { once: true });
      dlg.showModal();
      el(danger ? "msv-q-non" : "msv-q-oui", dlg).focus();
    });
  };

  /* Nom de fichiers à choisir (export, enregistrement au micro) : un champ par fichier, prérempli avec son nom actuel
     (l'extension est gardée telle quelle). Promesse : liste des noms (sans extension), ou null si c'est annulé. */
  const stem = (n) => String(n || "").replace(/\.[^.]+$/, "");
  const ext = (n) => (String(n || "").match(/\.[^.]+$/) || [""])[0].toLowerCase();
  M.nommer = function nommer(files, opts = {}) {
    const list = [...(files || [])];
    if (!list.length) return Promise.resolve([]);
    if (!dlgNom) {
      style();
      dlgNom = document.createElement("dialog");
      dlgNom.classList.add("msv-question", "msv-nommer");
      dlgNom.innerHTML = '<form method="dialog"><div class="msv-q-ico" aria-hidden="true">✏️</div><h2></h2><p></p>'
        + '<div class="msv-n-liste"></div>'
        + '<div class="msv-q-pied"><button value="non" class="msv-q-non" formnovalidate>Annuler</button>'
        + '<button value="oui" class="msv-q-oui">Importer</button></div></form>';
      document.body.appendChild(dlgNom);
    }
    const many = list.length > 1;
    dlgNom.querySelector("h2").textContent = opts.titre || (many ? "Nom des fichiers" : "Nom du fichier");
    dlgNom.querySelector("p").textContent = opts.texte || "Tu peux le changer avant l'import. Il sera rangé sous ce nom dans la médiathèque.";
    dlgNom.querySelector(".msv-q-oui").textContent = opts.oui || "Importer";
    dlgNom.querySelector(".msv-q-non").textContent = opts.non || "Annuler";
    const box = el("msv-n-liste", dlgNom);
    box.innerHTML = "";
    const inputs = list.map((f, i) => {
      const row = document.createElement("label");
      row.className = "msv-n-ligne";
      const inp = document.createElement("input");
      inp.type = "text"; inp.value = stem(f.name); inp.maxLength = 120; inp.spellcheck = false;
      inp.setAttribute("aria-label", many ? `Nom du fichier ${i + 1}` : "Nom du fichier");
      const x = document.createElement("span");
      x.className = "msv-n-ext"; x.textContent = ext(f.name); x.setAttribute("translate", "no");
      row.append(inp, x);
      box.appendChild(row);
      return inp;
    });
    dlgNom.returnValue = "";
    return new Promise((resolve) => {
      dlgNom.addEventListener("close", () => {
        resolve(dlgNom.returnValue === "oui" ? inputs.map((inp, i) => inp.value.trim() || stem(list[i].name)) : null);
      }, { once: true });
      dlgNom.showModal();
      inputs[0].focus(); inputs[0].select();
    });
  };
})();
