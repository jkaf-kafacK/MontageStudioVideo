"""Bibliothèque de modèles de miniature : 39 modèles de plus que ceux de core/miniature.py (59 en tout).

Chaque modèle a son propre dessin, mais reprend les outils de miniature.py : cadrage sur le visage, image ravivée, titre
ajusté avec les *mots en couleur*, réglages « Personnaliser », badge et calques libres.

  viral        question, zoom en 3 étapes, cercle rouge, mème, prix choc, réaction à l'écran, chrono
  actu         une de journal, documentaire, enquête, chiffre géant
  business     interview, conseil business, crypto
  tuto / tech  test produit, unboxing, checklist, code, tableau noir, espace
  lifestyle    carte postale, sport, beauté, magazine, pochette musique
  gaming       rétro années 80, tier list, boss
  minimaliste  bicolore, calme (lofi, ASMR)
  d'après des miniatures réelles : mot encadré (pop), débat TV, visite (lieu épinglé), motivation, blog
               à panneau coloré, moodboard, affiche à titre centré, titre manuscrit (concert), fait divers
               (archive : coupure de journal, bandeau rouge, mot géant, polaroïd, post-it)
"""
from __future__ import annotations

import math
import re
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageOps

WHITE, BLACK = (255, 255, 255), (0, 0, 0)

TEMPLATES = {
    # ------------------------------------------------------------------ viral
    "question": {"name": "Question · énigme", "ico": "❓", "images": 1,
                 "desc": "Un énorme point d'interrogation lumineux, la question en gros, le visage de l'autre côté.",
                 "fields": ["titre", "badge"],
                 "example": {"titre": "QUE S'EST-IL *VRAIMENT* PASSÉ ?", "badge": ""}},
    "zoom": {"name": "Zoom · 3 étapes", "ico": "🔍", "images": 1,
             "desc": "La même image en trois cases, de plus en plus zoomée, avec un cercle rouge sur le détail.",
             "fields": ["titre", "badge"],
             "example": {"titre": "REGARDE *BIEN*", "badge": ""}},
    "cercle_rouge": {"name": "Détail · cercle rouge", "ico": "⭕", "images": 1,
                     "desc": "L'image entière, un cercle rouge tracé à la main et une flèche vers ce qu'il faut voir.",
                     "fields": ["titre", "badge", "emoji"],
                     "example": {"titre": "TU L'AS *VU* ?", "emoji": "😳", "badge": ""}},
    "meme": {"name": "Mème · haut et bas", "ico": "😂", "images": 1,
             "desc": "Le mème classique : une phrase en haut, la chute en bas, lettres blanches bordées de noir.",
             "fields": ["titre", "bandeau"],
             "labels": {"titre": "Texte du haut", "bandeau": "Texte du bas"},
             "example": {"titre": "QUAND TU OUVRES LE FRIGO", "bandeau": "ET QU'IL EST VIDE"}},
    "prix_choc": {"name": "Prix · étiquette", "ico": "🏷", "images": 1,
                  "desc": "Une grosse étiquette de prix penchée, façon sticker, et le titre en dessous.",
                  "fields": ["numero", "titre", "badge"], "labels": {"numero": "Prix"},
                  "example": {"numero": "9 999 €", "titre": "J'AI ACHETÉ LE *PLUS CHER*", "badge": ""}},
    "reaction_ecran": {"name": "Réaction · écran", "ico": "📺", "images": 2,
                       "sources": ["Toi (ton visage)", "La vidéo que tu regardes"],
                       "desc": "La vidéo regardée dans un lecteur, ton visage dans un rond lumineux à côté.",
                       "fields": ["titre", "badge", "emoji"],
                       "example": {"titre": "JE N'Y CROIS *PAS*", "emoji": "🤯", "badge": ""}},
    "chrono": {"name": "Chrono · compte à rebours", "ico": "⏱", "images": 1,
               "desc": "Un chronomètre avec la durée du défi (24H, 60 S…), le visage de l'autre côté.",
               "fields": ["numero", "titre", "badge"], "labels": {"numero": "Durée"},
               "example": {"numero": "24H", "titre": "SURVIVRE *SANS ARGENT*", "badge": "DÉFI"}},
    # ------------------------------------------------------------------ actu / docu
    "journal": {"name": "Journal · une", "ico": "📰", "images": 1,
                "desc": "La une d'un journal : nom du journal, gros titre, photo en noir et blanc, colonnes de texte.",
                "fields": ["titre", "bandeau", "badge"], "labels": {"bandeau": "Nom du journal"},
                "example": {"titre": "LA FIN D'UNE *ÉPOQUE*", "bandeau": "LE QUOTIDIEN", "badge": "ÉDITION SPÉCIALE"}},
    "documentaire": {"name": "Documentaire · cinéma", "ico": "🎬", "images": 1,
                     "desc": "Bandes noires de cinéma, couleurs bleu-orangé, titre sobre au centre.",
                     "fields": ["titre", "badge", "bandeau"], "labels": {"bandeau": "Texte dans la bande du bas"},
                     "example": {"titre": "L'OCÉAN *OUBLIÉ*", "badge": "DOCUMENTAIRE", "bandeau": "BIENTÔT"}},
    "enquete": {"name": "Enquête · dossier", "ico": "🕵", "images": 2, "sources": ["Photo 1", "Photo 2"],
                "desc": "Deux photos punaisées sur un tableau en liège, reliées par un fil rouge, tampon CONFIDENTIEL.",
                "fields": ["titre", "badge"], "labels": {"badge": "Tampon"},
                "example": {"titre": "L'AFFAIRE *NON RÉSOLUE*", "badge": "CONFIDENTIEL"}},
    "chiffre_geant": {"name": "Chiffre · statistique", "ico": "📊", "images": 1,
                      "desc": "Un chiffre énorme sur un panneau de couleur, l'image coupée en biais à côté.",
                      "fields": ["numero", "titre", "badge"], "labels": {"numero": "Chiffre"},
                      "example": {"numero": "97 %", "titre": "DES GENS FONT *CETTE ERREUR*", "badge": ""}},
    # ------------------------------------------------------------------ business
    "interview": {"name": "Interview · citation", "ico": "💬", "images": 1,
                  "desc": "Grands guillemets, la phrase marquante, le nom de l'invité ; portrait en noir et blanc.",
                  "fields": ["titre", "bandeau", "badge"], "labels": {"titre": "Citation", "bandeau": "Nom · rôle"},
                  "example": {"titre": "J'AI *TOUT* RECOMMENCÉ À ZÉRO", "bandeau": "NOM · FONDATRICE", "badge": ""}},
    "business": {"name": "Business · conseil", "ico": "💼", "images": 1,
                 "desc": "Style entreprise : fond clair, bloc bleu marine, portrait dans un rond, mots surlignés.",
                 "fields": ["titre", "badge", "bandeau"],
                 "example": {"titre": "5 ERREURS QUI *COÛTENT CHER*", "badge": "ENTREPRENEUR", "bandeau": ""}},
    "crypto": {"name": "Crypto · bourse", "ico": "📈", "images": 1,
               "desc": "Fond sombre quadrillé, bougies de bourse qui montent, pourcentage en vert lumineux.",
               "fields": ["numero", "titre", "badge"], "labels": {"numero": "Pourcentage ou montant"},
               "example": {"numero": "+300 %", "titre": "LA CRYPTO *QUI EXPLOSE*", "badge": ""}},
    # ------------------------------------------------------------------ tuto / tech
    "tech": {"name": "Tech · test produit", "ico": "📱", "images": 1,
             "desc": "Le produit sous un projecteur, avec son reflet ; une image PNG détourée est posée telle quelle.",
             "fields": ["numero", "titre", "badge"], "labels": {"numero": "Étiquette (NOUVEAU, prix…)"},
             "example": {"numero": "NOUVEAU", "titre": "IL A *TOUT* CHANGÉ", "badge": "TEST"}},
    "unboxing": {"name": "Unboxing · déballage", "ico": "📦", "images": 1,
                 "desc": "Un carton qui s'ouvre, l'image qui en sort dans un éclat de lumière.",
                 "fields": ["titre", "badge", "emoji"],
                 "example": {"titre": "J'AI REÇU *ÇA* ?!", "emoji": "😍", "badge": "UNBOXING"}},
    "checklist": {"name": "Checklist · 3 points", "ico": "☑", "images": 1,
                  "desc": "Une carte blanche avec le titre et trois points cochés en vert.",
                  "fields": ["titre", "label_a", "label_b", "bandeau"],
                  "labels": {"label_a": "Point 1", "label_b": "Point 2", "bandeau": "Point 3"},
                  "example": {"titre": "AVANT DE *PARTIR*", "label_a": "PASSEPORT", "label_b": "ASSURANCE",
                              "bandeau": "BAGAGE CABINE"}},
    "code": {"name": "Code · programmation", "ico": "💻", "images": 1,
             "desc": "Une fenêtre d'éditeur de code avec des lignes colorées, ton visage dans un rond.",
             "fields": ["titre", "badge"], "labels": {"badge": "Langage"},
             "example": {"titre": "CRÉE TON SITE *EN 1H*", "badge": "PYTHON"}},
    "tableau_noir": {"name": "Cours · tableau noir", "ico": "🧑‍🏫", "images": 1,
                     "desc": "Un tableau noir encadré de bois, le titre écrit à la craie, le professeur à côté.",
                     "fields": ["titre", "badge", "bandeau"], "labels": {"bandeau": "Niveau"},
                     "example": {"titre": "LES FRACTIONS *EN 5 MIN*", "badge": "COURS", "bandeau": "NIVEAU 6E"}},
    "espace": {"name": "Science · espace", "ico": "🔭", "images": 1,
               "desc": "Ciel étoilé et nébuleuses, l'image dans un rond comme une planète avec son atmosphère.",
               "fields": ["titre", "badge"],
               "example": {"titre": "CE QU'IL Y A *AU-DELÀ*", "badge": "SCIENCE"}},
    # ------------------------------------------------------------------ lifestyle
    "carte_postale": {"name": "Voyage · carte postale", "ico": "✉", "images": 1,
                      "desc": "Carte postale à grosses lettres : le nom du lieu rempli par l'image, un timbre.",
                      "fields": ["titre", "badge", "bandeau"],
                      "labels": {"titre": "Lieu (grosses lettres)", "badge": "Au-dessus", "bandeau": "Timbre"},
                      "example": {"titre": "LISBONNE", "badge": "BONJOUR DE", "bandeau": "PORTUGAL"}},
    "sport": {"name": "Sport · match", "ico": "⚽", "images": 1,
              "desc": "Bandes de vitesse en diagonale, tableau de score, titre penché.",
              "fields": ["numero", "titre", "badge", "detourer"], "labels": {"numero": "Score"},
              "example": {"numero": "3 - 0", "titre": "LA *REMONTADA* HISTORIQUE", "badge": "RÉSUMÉ"}},
    "beaute": {"name": "Beauté · mode", "ico": "💄", "images": 1,
               "desc": "Fond rose poudré, l'image dans une arche dorée, texte élégant et paillettes.",
               "fields": ["titre", "badge"],
               "example": {"titre": "Mon maquillage *naturel*", "badge": "GLOW UP"}},
    "magazine": {"name": "Magazine · couverture", "ico": "📖", "images": 1,
                 "desc": "Couverture de magazine : grand nom en haut, titres sur le côté, pastille et code-barres.",
                 "fields": ["titre", "bandeau", "badge"], "labels": {"bandeau": "Nom du magazine", "badge": "Pastille"},
                 "example": {"titre": "LES *TENDANCES* DE L'ÉTÉ", "bandeau": "STYLE", "badge": "EXCLU"}},
    "musique": {"name": "Musique · pochette", "ico": "🎵", "images": 1,
                "desc": "La pochette d'album avec son disque vinyle qui dépasse, sur l'image floutée.",
                "fields": ["titre", "bandeau", "badge"], "labels": {"bandeau": "Artiste"},
                "example": {"titre": "NOUVEL *ALBUM*", "bandeau": "NOM DE L'ARTISTE", "badge": ""}},
    # ------------------------------------------------------------------ gaming
    "retro": {"name": "Rétro · années 80", "ico": "🕹", "images": 1,
              "desc": "Soleil rayé façon synthwave (l'image dedans), sol quadrillé néon, titre lumineux.",
              "fields": ["titre", "badge"],
              "example": {"titre": "LES *ANNÉES 80*", "badge": ""}},
    "tier_list": {"name": "Tier list · classement", "ico": "🏅", "images": 2,
                  "sources": ["Image du rang S", "Image du rang A"],
                  "desc": "Les rangées S, A, B, C, D de couleur, tes images dans les meilleurs rangs.",
                  "fields": ["titre"],
                  "example": {"titre": "MA TIER LIST *ULTIME*"}},
    "boss": {"name": "Gaming · boss", "ico": "👹", "images": 1,
             "desc": "Image rouge et dramatique, barre de vie du boss en haut, braises, titre lumineux.",
             "fields": ["titre", "bandeau", "badge", "detourer"], "labels": {"bandeau": "Nom du boss"},
             "example": {"titre": "LE BOSS *IMPOSSIBLE*", "bandeau": "SEIGNEUR DES OMBRES", "badge": ""}},
    # ------------------------------------------------------------------ minimaliste
    "bicolore": {"name": "Minimal · bicolore", "ico": "◧", "images": 1,
                 "desc": "Moitié couleur unie, moitié image ; texte simple et aéré.",
                 "fields": ["titre", "badge"],
                 "example": {"titre": "Moins mais *mieux*", "badge": "PODCAST"}},
    "calme": {"name": "Calme · lofi, ASMR", "ico": "🌙", "images": 1,
              "desc": "Image teintée bleu nuit et lavande, lune, texte doux et lumineux : musique, étude, sommeil.",
              "fields": ["titre", "badge"],
              "example": {"titre": "musique pour *étudier*", "badge": "1 HEURE"}},
    # ------------------------------------------------------------------ d'après des miniatures réelles
    "pop": {"name": "Pop · mot encadré", "ico": "✨", "images": 1,
            "desc": "Fond flou orangé et bulles de lumière, le visage d'un côté, le titre de l'autre avec les *mots* "
                    "en couleur dans un cadre jaune.",
            "fields": ["titre", "badge", "detourer"],
            "example": {"titre": "La miniature *parfaite* en 5 min", "badge": "NOUVEAU"}},
    "debat": {"name": "Débat · plateau TV", "ico": "🎙", "images": 2, "sources": ["Invité de gauche", "Invité de droite"],
              "desc": "Deux invités en bas, chacun avec sa phrase entre guillemets, la capture d'un article au centre "
                      "et le thème du débat.",
              "fields": ["titre", "bandeau", "label_a", "label_b", "badge", "detourer"],
              "labels": {"titre": "Phrase de gauche", "bandeau": "Phrase de droite", "label_a": "Titre de l'article",
                         "label_b": "Nom du média", "badge": "Thème"},
              "example": {"titre": "Pas question de *négocier*", "bandeau": "Le pays y *perdrait*",
                          "label_a": "Faut-il ouvrir le dialogue ? Les experts sont divisés", "label_b": "INFO 24",
                          "badge": "DÉBAT"}},
    "visite": {"name": "Visite · lieu épinglé", "ico": "📍", "images": 2, "sources": ["Le lieu", "Toi (ta photo)"],
               "desc": "Le lieu en grand, toi devant, la ville épinglée en haut et une flèche rouge vers un encart photo.",
               "fields": ["titre", "badge", "detourer"],
               "labels": {"titre": "Texte de l'encart", "badge": "Lieu épinglé"},
               "example": {"titre": "LE GRAND MARCHÉ", "badge": "Dakar"}},
    "motivation": {"name": "Motivation · sport", "ico": "⚡", "images": 1,
                   "desc": "L'image en grand, un énorme titre en italique et des éclairs dessinés à la main.",
                   "fields": ["titre", "badge"],
                   "example": {"titre": "Motivation du *matin*", "badge": ""}},
    "blog": {"name": "Blog · panneau coloré", "ico": "🍪", "images": 1,
             "desc": "Un panneau orange avec le nom de la chaîne et le titre, la photo à côté, des autocollants "
                     "gourmands (la couleur du badge remplace l'orange).",
             "fields": ["titre", "bandeau"], "labels": {"bandeau": "Nom de la chaîne"},
             "example": {"titre": "Les meilleurs conseils en cuisine", "bandeau": "Le vlog du pâtissier"}},
    "moodboard": {"name": "Moodboard · collage", "ico": "🛍", "images": 4,
                  "sources": ["Grande case (au centre)", "Case de droite (ou du bas)", "Petite case en haut à gauche",
                              "Petite case en bas à gauche (ou en haut à droite)"],
                  "desc": "Quatre cases de photos façon moodboard (une image par case), un titre manuscrit au centre : "
                          "mode, shopping, déco.",
                  "fields": ["titre"],
                  "example": {"titre": "Shopping des soldes"}},
    "affiche": {"name": "Affiche · titre centré", "ico": "🅰", "images": 1,
                "desc": "L'image assombrie, un surtitre espacé, un énorme titre au centre et un sous-titre fin.",
                "fields": ["bandeau", "titre", "badge"], "labels": {"bandeau": "Surtitre", "badge": "Sous-titre"},
                "example": {"bandeau": "Invitez vos abonnés à partager", "titre": "Contenus", "badge": "visuels"}},
    "manuscrit": {"name": "Concert · manuscrit", "ico": "🎤", "images": 1,
                  "desc": "L'image en grand, le titre écrit à la main en bas : chanson, concert, poésie.",
                  "fields": ["titre", "badge"],
                  "example": {"titre": "Titre de la chanson – Artiste", "badge": "LIVE"}},
    "fait_divers": {"name": "Fait divers · archive", "ico": "🗞", "images": 2,
                    "sources": ["La scène (image principale)", "Photo d'archive (encart)"],
                    "desc": "Histoire vraie façon documentaire : image sépia, coupure de journal, bandeau rouge, le "
                            "*dernier mot* du titre en géant jaune, une photo d'archive fléchée et un post-it.",
                    "fields": ["titre", "label_b", "bandeau", "label_a", "bandeau_label", "badge"],
                    "labels": {"titre": "Titre (*dernier mot* = en géant)", "label_b": "Nom du journal",
                               "bandeau": "Gros titre du journal", "label_a": "Sous-titre du journal",
                               "bandeau_label": "Légende de la photo",
                               "badge": "Post-it (· pour aller à la ligne)"},
                    "example": {"titre": "La vague de mélasse qui a tué 21 personnes à *Boston*",
                                "label_b": "The Boston Post", "bandeau": "Molasses flood kills 21 in Boston",
                                "label_a": "Tank bursts in North End",
                                "bandeau_label": "Une fuite cachée sous la peinture",
                                "badge": "21 morts · 150 blessés"}},
}
CUTOUT = {"sport", "boss", "pop", "debat", "visite"}


# --------------------------------------------------------------------------- petits outils

def _v(W: int, H: int) -> bool:
    return H > W * 1.2


def _full(im, face, W, H, fx=0.5, fy=0.4, frac=0.3) -> Image.Image:
    return M._pop(M._cover(im, W, H, face, fx, fy, frac)).convert("RGBA")


def _flat(im: Image.Image, bg=(30, 30, 36)) -> Image.Image:
    """Image sans transparence (une image détourée est posée sur un fond uni)."""
    if not M._has_alpha(im):
        return im
    base = Image.new("RGBA", im.size, bg + (255,))
    base.alpha_composite(im)
    return base


def _round_mask(w: int, h: int, r: float) -> Image.Image:
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radius=r, fill=255)
    return m


def _photo(im, face, w, h, r=0.0, fx=0.5, fy=0.42, frac=0.35) -> Image.Image:
    """Image recadrée w×h, coins arrondis de rayon r."""
    w, h = max(1, int(w)), max(1, int(h))
    p = M._pop(M._cover(_flat(im), w, h, face, fx, fy, frac)).convert("RGBA")
    if r:
        p.putalpha(_round_mask(w, h, r))
    return p


def _disc(im, face, d, fx=0.5, fy=0.45, frac=0.5) -> Image.Image:
    d = max(2, int(d))
    p = _photo(im, face, d, d, 0, fx, fy, frac)
    m = Image.new("L", (d, d), 0)
    ImageDraw.Draw(m).ellipse((0, 0, d - 1, d - 1), fill=255)
    p.putalpha(m)
    return p


def _ring(canvas, cx, cy, r, color, width, glow=0.0) -> None:
    layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer).ellipse((cx - r, cy - r, cx + r, cy + r), outline=color, width=max(1, int(width)))
    if glow:
        canvas.alpha_composite(layer.filter(ImageFilter.GaussianBlur(glow)))
    canvas.alpha_composite(layer)


def _font(size, name=None, weight=800):
    return M.load_font(name or M.UI_FONT, max(6, int(size)), weight)


def _fit_font(text: str, max_w: float, size: float, name=None, max_h: float | None = None):
    while True:
        f = _font(size, name, 900)
        cap = -f.getbbox("H", anchor="ls")[1]
        if (f.getlength(text) <= max_w and (max_h is None or cap <= max_h)) or size < 8:
            return f
        size *= 0.92


def _spaced(d, cx, y, text, f, fill, sp) -> float:
    """Texte centré en cx, lettres espacées de sp (y = ligne de base). Renvoie la largeur."""
    widths = [f.getlength(ch) for ch in text]
    total = sum(widths) + sp * max(0, len(text) - 1)
    x = cx - total / 2
    for ch, w in zip(text, widths):
        d.text((x, y), ch, font=f, fill=fill, anchor="ls")
        x += w + sp
    return total


def _noise(W, H, sigma, seed, k=2) -> Image.Image:
    rng = np.random.default_rng(seed)
    a = rng.normal(128, sigma, (max(1, H // k), max(1, W // k))).clip(0, 255).astype(np.uint8)
    return Image.fromarray(a, "L").resize((W, H), Image.BILINEAR)


def _gradient(W, H, top, bottom) -> Image.Image:
    t = np.linspace(0, 1, H)[:, None, None]
    arr = np.array(top, float) * (1 - t) + np.array(bottom, float) * t
    return Image.fromarray(np.ascontiguousarray(np.broadcast_to(arr, (H, W, 3))).astype(np.uint8), "RGB").convert("RGBA")


def _duo(img, dark, light, k=1.0, mid=None) -> Image.Image:
    rgb = img.convert("RGB")
    d = ImageOps.colorize(ImageOps.grayscale(rgb), black=dark, white=light, mid=mid)
    return Image.blend(rgb, d, k).convert("RGBA")


def _second(srcs):
    if len(srcs) > 1:
        im, found = srcs[1]
        return im, (found[0] if found else None)
    return M._placeholder(2), None


def _side_shade(c, W, H, left, stops, color=BLACK) -> None:
    """Assombrit le côté du texte (à droite si le visage est à gauche)."""
    m = M._ramp(W, H, stops, "x")
    M._shade(c, m.transpose(Image.FLIP_LEFT_RIGHT) if left else m, color)


def _badge(c, s, u, x, y, max_w, fill=None, ink="#FFFFFF", h=48, align="left", text=None):
    txt = s["badge"] if text is None else text
    if not txt.strip():
        return None
    b = M._pill(txt, u * h, fill or s["badge_color"], ink=ink, max_w=max_w)
    x = x - b.width if align == "right" else (x - b.width / 2 if align == "center" else x)
    M._paste(c, b, x, y, shadow=u * 5)
    return b


def _title(c, s, box, u, start=150, **kw):
    kw.setdefault("stroke", u * 4)
    kw.setdefault("shadow", u * 7)
    return M._text(c, s["titre"], box, font=s["police"], start=u * start, accent=s["accent"], **kw)


def _soft_font(s) -> str:
    """Police des modèles élégants : Montserrat, sauf si une autre police que celle par défaut est choisie."""
    return M.UI_FONT if s["police"] == M.TITLE_FONT else s["police"]


# --------------------------------------------------------------------------- viral

def _question(s, W, H, u, srcs):
    im, face = M._pick(srcs, 0)
    if not _v(W, H):
        img, _pos, left = M._side(im, W, H, face, 0.4, s["miroir"])
        c = M._pop(img).convert("RGBA")
        _side_shade(c, W, H, left, [(0, 0.85), (0.45, 0.62), (0.66, 0), (1, 0)])
        qbox = (W * 0.74, H * 0.03, W * 0.99, H * 0.97) if left else (W * 0.01, H * 0.03, W * 0.26, H * 0.97)
        tbox = (W * 0.44, H * 0.14, W * 0.76, H * 0.86) if left else (W * 0.24, H * 0.14, W * 0.56, H * 0.86)
        al, bx = ("right" if left else "left"), (W * 0.96 if left else W * 0.04)
    else:
        c = _full(im, face, W, H, 0.42, 0.36, 0.24)
        M._shade(c, M._ramp(W, H, [(0, 0), (0.45, 0.1), (0.7, 0.82), (1, 0.92)], "y"))
        qbox, tbox, al, bx = (W * 0.62, H * 0.02, W * 0.98, H * 0.26), (W * 0.05, H * 0.64, W * 0.95, H * 0.94), "center", W * 0.3
    M._text(c, "?", qbox, font=M.TITLE_FONT, start=u * 700, accent=s["accent"], color=M._rgb(s["accent"]), stroke=u * 7,
            max_lines=1, angle=-10, glow=s["accent"], pitch_k=1.0)
    _title(c, s, tbox, u, 190, stroke=u * 5, shadow=u * 8, align=al, max_lines=4)
    _badge(c, s, u, bx, H * 0.05, W * 0.4, align="right" if al == "right" else ("center" if al == "center" else "left"))
    return c


def _zoom_crop(im, face, z, w, h) -> Image.Image:
    iw, ih = im.size
    cx, cy = (face[0] + face[2] / 2, face[1] + face[3] / 2) if face else (iw * 0.5, ih * 0.45)
    bw = min(iw, ih * w / h)
    cw, ch = bw / z, bw / z * h / w
    x0, y0 = min(max(cx - cw / 2, 0), iw - cw), min(max(cy - ch / 2, 0), ih - ch)
    return im.crop((round(x0), round(y0), round(x0 + cw), round(y0 + ch))).resize((max(1, int(w)), max(1, int(h))),
                                                                                  Image.LANCZOS)


def _zoom(s, W, H, u, srcs):
    im, face = M._pick(srcs, 0)
    im = _flat(im)
    v = _v(W, H)
    c = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    M._backdrop(c, W / 2, s["badge_color"], im)
    g, m = u * 12, W * 0.03
    if not v:
        pw, ph = (W - 2 * m - 2 * g) / 3, H * 0.66
        cells = [(m + i * (pw + g), H * 0.3) for i in range(3)]
        tbox = (W * 0.04, H * 0.03, W * 0.96, H * 0.27)
    else:
        pw, ph = W - 2 * m, (H * 0.76 - 2 * g) / 3
        cells = [(m, H * 0.21 + i * (ph + g)) for i in range(3)]
        tbox = (W * 0.05, H * 0.03, W * 0.95, H * 0.18)
    for i, (x, y) in enumerate(cells):
        p = M._pop(_zoom_crop(im, face, (1, 2.2, 4.5)[i], pw, ph)).convert("RGBA")
        frame = Image.new("RGBA", (int(pw + u * 10), int(ph + u * 10)), (0, 0, 0, 0))
        ImageDraw.Draw(frame).rounded_rectangle((0, 0, frame.width - 1, frame.height - 1), radius=u * 18,
                                                fill=WHITE if i < 2 else M._rgb("#E53935"))
        p.putalpha(_round_mask(p.width, p.height, u * 14))
        M._paste(c, frame, x - u * 5, y - u * 5, shadow=u * 8)
        M._paste(c, p, x, y)
        lab = M._pill(f"×{(1, 2, 5)[i]}", u * 44, "#111111", ink=s["accent"])
        M._paste(c, lab, x + u * 12, y + ph - lab.height - u * 12)
    lx, ly = cells[2]
    r = min(pw, ph) * 0.3
    _ring(c, lx + pw / 2, ly + ph / 2, r, (235, 30, 30), u * 9, glow=u * 5)
    _title(c, s, tbox, u, 160, stroke=u * 5, shadow=u * 8, max_lines=2)
    _badge(c, s, u, W * 0.96, cells[0][1] - u * 60 if not v else H * 0.18, W * 0.4, align="right")
    return c


def _cercle_rouge(s, W, H, u, srcs):
    im, face = M._pick(srcs, 0)
    v = _v(W, H)
    left_text = not s["miroir"]
    img, pos = M._place(_flat(im), W, H, face, (0.64 if left_text else 0.36) if not v else 0.5, 0.42 if not v else 0.34, 0.22)
    c = M._pop(img).convert("RGBA")
    if pos:
        cx, cy, r = pos[0] + pos[2] / 2, pos[1] + pos[3] / 2, max(pos[2], pos[3]) * 0.85
    else:
        cx, cy, r = (W * (0.66 if left_text else 0.34), H * 0.42, min(W, H) * 0.17) if not v else (W * 0.5, H * 0.34, W * 0.2)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    red = (235, 30, 30)
    d.ellipse((cx - r * 1.1, cy - r * 0.94, cx + r * 1.04, cy + r * 1.0), outline=red, width=max(3, int(u * 11)))
    d.ellipse((cx - r * 1.0, cy - r * 1.06, cx + r * 1.12, cy + r * 0.92), outline=red, width=max(2, int(u * 6)))
    c.alpha_composite(layer.filter(ImageFilter.GaussianBlur(u * 6)))
    c.alpha_composite(layer)
    if not v:
        M._shade(c, M._ramp(W, H, [(0, 0), (0.5, 0.05), (0.8, 0.7), (1, 0.85)], "y"))
        tip = (cx - r * 1.15, cy + r * 0.45) if left_text else (cx + r * 1.15, cy + r * 0.45)
        M._arrow_to(c, u, "#E53935", tip, 25 if left_text else 155)
        box = (W * 0.04, H * 0.58, W * 0.56, H * 0.95) if left_text else (W * 0.44, H * 0.58, W * 0.96, H * 0.95)
        _title(c, s, box, u, 170, stroke=u * 5, shadow=u * 8, align="left" if left_text else "right", valign="bottom",
               max_lines=2)
    else:
        M._shade(c, M._ramp(W, H, [(0, 0), (0.55, 0.05), (0.78, 0.8), (1, 0.9)], "y"))
        M._arrow_to(c, u, "#E53935", (cx, cy + r * 1.12), 90)
        _title(c, s, (W * 0.05, H * 0.7, W * 0.95, H * 0.95), u, 170, stroke=u * 5, shadow=u * 8, max_lines=3)
    e = M._emoji(s["emoji"], u * 130, -10)
    if e:
        M._paste(c, e, min(W - e.width, cx + r * 0.8), max(0, cy - r * 1.4 - e.height * 0.4), shadow=u * 6)
    _badge(c, s, u, W * 0.04, H * 0.05, W * 0.4)
    return c


def _meme(s, W, H, u, srcs):
    im, face = M._pick(srcs, 0)
    v = _v(W, H)
    c = _full(_flat(im), face, W, H, 0.5, 0.45, 0.32)
    M._shade(c, M._ramp(W, H, [(0, 0.45), (0.25, 0), (0.75, 0), (1, 0.45)], "y"))
    n = 3 if v else 2
    top = (W * 0.03, H * 0.02, W * 0.97, H * (0.3 if not v else 0.22))
    bot = (W * 0.03, H * (0.7 if not v else 0.78), W * 0.97, H * 0.98)
    _title(c, s, top, u, 170, stroke=u * 8, shadow=0, valign="top", max_lines=n)
    M._text(c, s["bandeau"], bot, font=s["police"], start=u * 170, accent=s["accent"], stroke=u * 8, valign="bottom",
            max_lines=n)
    return c


def _tag(text: str, h: float, fill: str, max_w: float) -> Image.Image:
    """Étiquette de prix (trou et encoche), contour blanc, penchée."""
    size = h * 0.56
    while True:
        f = _font(size, M.TITLE_FONT, 900)
        notch = h * 0.42
        w = int(f.getlength(text) + notch + h * 0.7)
        if w <= max_w or size < 10:
            break
        size *= 0.92
    img = Image.new("RGBA", (w, int(h)), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.polygon([(notch, 0), (w - 1, 0), (w - 1, h - 1), (notch, h - 1), (0, h / 2)], fill=M._rgb(fill))
    r = h * 0.085
    hx = notch * 0.62
    d.ellipse((hx - r * 1.6, h / 2 - r * 1.6, hx + r * 1.6, h / 2 + r * 1.6), fill=(255, 255, 255, 255))
    d.ellipse((hx - r, h / 2 - r, hx + r, h / 2 + r), fill=(0, 0, 0, 0))
    cap = -f.getbbox("H", anchor="ls")[1]
    d.text((notch + (w - notch) / 2 + h * 0.05, (h + cap) / 2), text, font=f, fill=WHITE, anchor="ms",
           stroke_width=max(1, int(h * 0.02)), stroke_fill=(0, 0, 0))
    return M._edge(img, max(3, int(h * 0.045))).rotate(-12, Image.BICUBIC, expand=True)


def _prix_choc(s, W, H, u, srcs):
    im, face = M._pick(srcs, 0)
    price = s["numero"].strip() or "9 999 €"
    if not _v(W, H):
        img, _pos, left = M._side(_flat(im), W, H, face, 0.4, s["miroir"])
        c = M._pop(img).convert("RGBA")
        _side_shade(c, W, H, left, [(0, 0.82), (0.45, 0.55), (0.65, 0), (1, 0)])
        x0, x1 = (W * 0.48, W * 0.96) if left else (W * 0.04, W * 0.52)
        tag = _tag(price, u * 150, s["badge_color"], (x1 - x0) * 0.95)
        M._paste(c, tag, (x0 + x1) / 2 - tag.width / 2, H * 0.04, shadow=u * 10)
        _title(c, s, (x0, H * 0.04 + tag.height + u * 6, x1, H * 0.95), u, 150, stroke=u * 5, shadow=u * 8,
               align="right" if left else "left", max_lines=3)
        _badge(c, s, u, W * 0.04 if left else W * 0.96, H * 0.92 - u * 48, W * 0.4, align="left" if left else "right")
    else:
        c = _full(im, face, W, H, 0.5, 0.3, 0.26)
        M._shade(c, M._ramp(W, H, [(0, 0), (0.4, 0.1), (0.65, 0.8), (1, 0.92)], "y"))
        tag = _tag(price, u * 170, s["badge_color"], W * 0.9)
        M._paste(c, tag, (W - tag.width) / 2, H * 0.5 - tag.height / 2, shadow=u * 10)
        _title(c, s, (W * 0.05, H * 0.66, W * 0.95, H * 0.95), u, 150, stroke=u * 5, shadow=u * 8, max_lines=3)
        _badge(c, s, u, W / 2, H * 0.04, W * 0.8, align="center")
    return c


def _player(scr: Image.Image, u: float) -> None:
    """Barre de lecteur vidéo en bas de l'image : lecture, progression rouge, durée."""
    sw, sh = scr.size
    bh = int(u * 36)
    scr.alpha_composite(Image.new("RGBA", (sw, bh), (0, 0, 0, 160)), (0, sh - bh))
    d = ImageDraw.Draw(scr)
    y = sh - bh
    d.polygon([(u * 16, y + bh * 0.3), (u * 16, y + bh * 0.72), (u * 30, y + bh * 0.51)], fill=WHITE)
    d.rectangle((0, y - u * 5, sw, y), fill=(120, 120, 120))
    d.rectangle((0, y - u * 5, sw * 0.62, y), fill=(255, 0, 0))
    r = u * 8
    d.ellipse((sw * 0.62 - r, y - u * 2.5 - r, sw * 0.62 + r, y - u * 2.5 + r), fill=(255, 0, 0))
    d.text((u * 46, y + bh / 2), "6:12 / 10:07", font=_font(u * 18, weight=600), fill=WHITE, anchor="lm")


def _reaction_ecran(s, W, H, u, srcs):
    me, my_face = M._pick(srcs, 0)
    sub, sub_face = _second(srcs)
    sub = _flat(sub)
    v = _v(W, H)
    mir = s["miroir"]
    c = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    M._backdrop(c, W * (0.35 if not mir else 0.65), s["badge_color"], sub)
    if not v:
        sx0, sy0, sx1, sy1 = (W * 0.04, H * 0.06, W * 0.62, H * 0.66)
        D = min(H * 0.66, W * 0.34)
        fcx, fcy = W * 0.96 - D / 2 - u * 10, H * 0.54
        tbox = (W * 0.04, H * 0.69, W * 0.62, H * 0.96)
        if mir:
            sx0, sx1, fcx = W - sx1, W - sx0, W - fcx
            tbox = (W * 0.38, tbox[1], W * 0.96, tbox[3])
    else:
        sx0, sy0, sx1, sy1 = W * 0.05, H * 0.05, W * 0.95, H * 0.38
        fcx, fcy, D = W * 0.5, H * 0.58, W * 0.62
        tbox = (W * 0.05, H * 0.76, W * 0.95, H * 0.96)
    sw, sh = int(sx1 - sx0), int(sy1 - sy0)
    scr = M._pop(M._cover(sub, sw, sh, sub_face, 0.5, 0.45, 0.35)).convert("RGBA")
    _player(scr, u)
    scr.putalpha(_round_mask(sw, sh, u * 16))
    frame = Image.new("RGBA", (sw + int(u * 14), sh + int(u * 14)), (0, 0, 0, 0))
    ImageDraw.Draw(frame).rounded_rectangle((0, 0, frame.width - 1, frame.height - 1), radius=u * 22, fill=(18, 18, 22))
    M._paste(c, frame, sx0 - u * 7, sy0 - u * 7, shadow=u * 12)
    M._paste(c, scr, sx0, sy0)
    if M._has_alpha(me):
        M._put_person(c, M._isolate(me, my_face), fcx, H * (0.9 if not v else 0.5), s["accent"],
                      None if not v else H * 0.76)
    else:
        _ring(c, fcx, fcy, D / 2 + u * 8, M._rgb(s["accent"]), u * 12, glow=u * 12)
        disc = _disc(me, my_face, D, 0.5, 0.42, 0.55)
        M._paste(c, disc, fcx - D / 2, fcy - D / 2, shadow=u * 10)
    _title(c, s, tbox, u, 150, stroke=u * 5, shadow=u * 8, align=("left" if not mir else "right") if not v else "center",
           max_lines=2)
    e = M._emoji(s["emoji"], u * 140, 12)
    if e:
        M._paste(c, e, fcx - D * 0.55 - e.width * 0.3, fcy - D * 0.6, shadow=u * 6)
    _badge(c, s, u, sx0 + u * 14, sy0 + u * 14, sw * 0.6)
    return c


def _timer(text: str, D: float, accent: str) -> Image.Image:
    D = int(D)
    knob = int(D * 0.12)
    img = Image.new("RGBA", (D, D + knob), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((D * 0.42, 0, D * 0.58, knob * 1.4), radius=knob * 0.3, fill=(230, 230, 236))
    d.rectangle((D * 0.47, knob * 0.9, D * 0.53, knob * 1.8), fill=(200, 200, 208))
    y0 = knob
    d.ellipse((0, y0, D - 1, y0 + D - 1), fill=(244, 244, 248))
    m = D * 0.07
    d.ellipse((m, y0 + m, D - m, y0 + D - m), fill=(16, 16, 20))
    w = max(3, int(D * 0.065))
    m2 = m + D * 0.05
    d.arc((m2, y0 + m2, D - m2, y0 + D - m2), 0, 360, fill=(60, 60, 70), width=w)
    d.arc((m2, y0 + m2, D - m2, y0 + D - m2), -90, 180, fill=M._rgb(accent), width=w)
    f = _fit_font(text, D * 0.56, D * 0.34, M.TITLE_FONT, D * 0.3)
    cap = -f.getbbox("H", anchor="ls")[1]
    d.text((D / 2, y0 + (D + cap) / 2), text, font=f, fill=WHITE, anchor="ms")
    return img


def _chrono(s, W, H, u, srcs):
    im, face = M._pick(srcs, 0)
    t = s["numero"].strip() or "24H"
    if not _v(W, H):
        img, _pos, left = M._side(_flat(im), W, H, face, 0.4, s["miroir"])
        c = M._pop(img).convert("RGBA")
        _side_shade(c, W, H, left, [(0, 0.82), (0.45, 0.6), (0.66, 0), (1, 0)])
        x0, x1 = (W * 0.5, W * 0.96) if left else (W * 0.04, W * 0.5)
        tm = _timer(t, H * 0.5, s["accent"])
        M._paste(c, tm, (x0 + x1) / 2 - tm.width / 2, H * 0.04, shadow=u * 10)
        _title(c, s, (x0, H * 0.64, x1, H * 0.95), u, 130, align="center", max_lines=2)
        _badge(c, s, u, x1 if left else x0, H * 0.05, W * 0.3, align="right" if left else "left")
    else:
        c = _full(im, face, W, H, 0.5, 0.26, 0.24)
        M._shade(c, M._ramp(W, H, [(0, 0), (0.35, 0.1), (0.6, 0.8), (1, 0.92)], "y"))
        tm = _timer(t, W * 0.5, s["accent"])
        M._paste(c, tm, (W - tm.width) / 2, H * 0.4, shadow=u * 10)
        _title(c, s, (W * 0.05, H * 0.74, W * 0.95, H * 0.95), u, 140, max_lines=3)
        _badge(c, s, u, W / 2, H * 0.04, W * 0.8, align="center")
    return c


# --------------------------------------------------------------------------- actu / docu

def _text_lines(d, x0, y0, x1, y1, u, color, seed) -> None:
    """Lignes grises imitant des colonnes de texte."""
    rng = np.random.default_rng(seed)
    y = y0
    while y + u * 7 <= y1:
        w = (x1 - x0) * (1.0 if rng.random() > 0.15 else rng.uniform(0.35, 0.8))
        d.rectangle((x0, y, x0 + w, y + u * 6), fill=color)
        y += u * 15


def _journal(s, W, H, u, srcs):
    im, face = M._pick(srcs, 0)
    v = _v(W, H)
    paper, ink = (244, 239, 226), (22, 20, 18)
    c = Image.new("RGBA", (W, H), paper + (255,))
    M._shade(c, _noise(W, H, 14, 4).point(lambda a: max(0, a - 118)), (150, 130, 100))
    d = ImageDraw.Draw(c)
    mast = (s["bandeau"].strip() or "LE QUOTIDIEN").upper()
    mh = H * (0.17 if not v else 0.1)
    M._text(c, mast, (W * 0.04, H * 0.02, W * 0.96, mh), font=M.TITLE_FONT, start=u * 140, accent=s["accent"],
            color=ink, max_lines=1, pitch_k=1.0)
    d.rectangle((W * 0.04, mh + u * 6, W * 0.96, mh + u * 11), fill=ink)
    d.rectangle((W * 0.04, mh + u * 16, W * 0.96, mh + u * 18), fill=ink)
    f = _font(u * 17, weight=700)
    d.text((W * 0.04, mh + u * 40), "N° 2027", font=f, fill=(90, 84, 76), anchor="ls")
    d.text((W * 0.96, mh + u * 40), "ÉDITION DU JOUR · 2,50 €", font=f, fill=(90, 84, 76), anchor="rs")
    top = mh + u * 56
    if not v:
        hb, ib = (W * 0.04, top, W * 0.52, H * 0.7), (W * 0.55, top, W * 0.96, H * 0.95)
    else:
        hb, ib = (W * 0.05, top, W * 0.95, H * 0.42), (W * 0.05, H * 0.44, W * 0.95, H * 0.8)
    _ty, by = M._text(c, s["titre"], hb, font=s["police"], start=u * 140, accent=s["accent"], color=ink,
                      hl_ink="#B71C1C", align="left", valign="top", max_lines=4, pitch_k=1.18)
    iw, ih = int(ib[2] - ib[0]), int(ib[3] - ib[1])
    photo = M._cover(_flat(im), iw, ih, face, 0.5, 0.4, 0.35).convert("RGB")
    photo = ImageEnhance.Contrast(ImageOps.grayscale(photo)).enhance(1.3)
    photo = ImageOps.colorize(photo, black=(28, 24, 22), white=paper).convert("RGBA")
    c.alpha_composite(photo, (int(ib[0]), int(ib[1])))
    d.rectangle(ib, outline=ink, width=max(1, int(u * 2)))
    if not v:
        mid = (hb[0] + hb[2]) / 2
        _text_lines(d, hb[0], by + u * 22, mid - u * 10, H * 0.95, u, (150, 144, 134), 1)
        _text_lines(d, mid + u * 10, by + u * 22, hb[2], H * 0.95, u, (150, 144, 134), 2)
    else:
        _text_lines(d, W * 0.05, H * 0.83, W * 0.47, H * 0.96, u, (150, 144, 134), 1)
        _text_lines(d, W * 0.53, H * 0.83, W * 0.95, H * 0.96, u, (150, 144, 134), 2)
    if s["badge"].strip():
        b = M._pill(s["badge"], u * 46, "#B71C1C", radius=0.08, max_w=iw * 0.9).rotate(6, Image.BICUBIC, expand=True)
        M._paste(c, b, ib[2] - b.width - u * 10, ib[1] + u * 10, shadow=u * 5)
    return c


def _documentaire(s, W, H, u, srcs):
    im, face = M._pick(srcs, 0)
    v = _v(W, H)
    img = M._cover(_flat(im), W, H, face, 0.5 if not s["miroir"] else 0.4, 0.42, 0.3).convert("RGB")
    graded = _duo(img, (6, 32, 40), (255, 206, 150), 0.5, mid=(80, 110, 112))
    c = ImageEnhance.Contrast(graded.convert("RGB")).enhance(1.12).convert("RGBA")
    M._vignette(c, 0.55)
    M._shade(c, M._ramp(W, H, [(0, 0.1), (0.35, 0.35), (0.65, 0.35), (1, 0.1)], "y"))
    bar = H * (0.11 if not v else 0.07)
    d = ImageDraw.Draw(c)
    d.rectangle((0, 0, W, bar), fill=BLACK)
    d.rectangle((0, H - bar, W, H), fill=BLACK)
    box = (W * 0.08, H * 0.36, W * 0.92, H * 0.68) if not v else (W * 0.06, H * 0.38, W * 0.94, H * 0.62)
    ty, by = M._text(c, s["titre"], box, font=s["police"], start=u * 150, accent=s["accent"], shadow=u * 12,
                     max_lines=2)
    d = ImageDraw.Draw(c)
    if s["badge"].strip():
        _spaced(d, W / 2, ty - u * 26, s["badge"].upper(), _font(u * 24, weight=700), M._rgb(s["accent"]), u * 9)
    d.rectangle((W / 2 - W * 0.06, by + u * 22, W / 2 + W * 0.06, by + u * 26), fill=M._rgb(s["accent"]))
    if s["bandeau"].strip():
        _spaced(d, W / 2, H - bar / 2 + u * 8, s["bandeau"].upper(), _font(u * 22, weight=600), (225, 225, 225), u * 7)
    return c


def _polaroid(img, face, w, h, u, angle):
    pad, bottom = u * 14, u * 50
    ph = _photo(img, face, w, h, 0, 0.5, 0.42, 0.4)
    card = Image.new("RGBA", (int(w + 2 * pad), int(h + pad + bottom)), (250, 248, 242, 255))
    card.alpha_composite(ph, (int(pad), int(pad)))
    return card.rotate(angle, Image.BICUBIC, expand=True), card.height


def _stamp_text(text: str, h: float, color) -> Image.Image:
    """Tampon encreur (CONFIDENTIEL), encre irrégulière."""
    f = _font(h * 0.58, M.TITLE_FONT, 900)
    w, h = int(f.getlength(text) + h * 0.8), int(h)
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((2, 2, w - 3, h - 3), radius=h * 0.1, outline=color, width=max(2, int(h * 0.07)))
    cap = -f.getbbox("H", anchor="ls")[1]
    d.text((w / 2, (h + cap) / 2), text, font=f, fill=color, anchor="ms")
    a = np.asarray(img.getchannel("A"), np.float32) * (0.6 + 0.4 * np.random.default_rng(2).random((h, w)))
    img.putalpha(Image.fromarray(a.astype(np.uint8), "L"))
    return img.rotate(12, Image.BICUBIC, expand=True)


def _enquete(s, W, H, u, srcs):
    (a, fa), (b, fb) = M._two(srcs)
    v = _v(W, H)
    rng = np.random.default_rng(9)
    sh, sw = max(1, H // 3), max(1, W // 3)
    base = np.array([168, 118, 72], float)[None, None, :] + rng.normal(0, 16, (sh, sw, 1))
    spots = (rng.random((sh, sw, 1)) < 0.05) * rng.uniform(-50, -20, (sh, sw, 1))
    cork = Image.fromarray((base + spots).clip(0, 255).astype(np.uint8), "RGB").resize((W, H), Image.BILINEAR)
    c = cork.convert("RGBA")
    M._vignette(c, 0.45)
    ImageDraw.Draw(c).rectangle((0, 0, W - 1, H - 1), outline=(92, 58, 28), width=max(4, int(u * 18)))
    if not v:
        pw = H * 0.46
        spots_ = [((W * 0.24, H * 0.4), -6, a, fa), ((W * 0.6, H * 0.43), 5, b, fb)]
        tb, st = (W * 0.08, H * 0.75, W * 0.74, H * 0.93), (W * 0.86, H * 0.18)
    else:
        pw = W * 0.56
        spots_ = [((W * 0.36, H * 0.22), -6, a, fa), ((W * 0.62, H * 0.5), 5, b, fb)]
        tb, st = (W * 0.07, H * 0.74, W * 0.93, H * 0.92), (W * 0.74, H * 0.68)
    pins = []
    for (cx, cy), ang, img, face in spots_:
        card, ch = _polaroid(img, face, pw, pw * 0.82, u, ang)
        M._paste(c, card, cx - card.width / 2, cy - card.height / 2, shadow=u * 10)
        oy = -ch / 2 + u * 16
        t = math.radians(ang)
        pins.append((cx + oy * math.sin(t), cy + oy * math.cos(t)))
    d = ImageDraw.Draw(c)
    (x1, y1), (x2, y2) = pins
    d.line([(x1, y1), ((x1 + x2) / 2, max(y1, y2) + u * 40), (x2, y2)], fill=(200, 24, 30), width=max(2, int(u * 5)),
           joint="curve")
    for x, y in pins:
        r = u * 13
        d.ellipse((x - r, y - r, x + r, y + r), fill=(210, 30, 36), outline=(110, 10, 14), width=max(1, int(u * 2)))
        d.ellipse((x - r * 0.45, y - r * 0.55, x - r * 0.05, y - r * 0.15), fill=(255, 150, 150))
    if s["badge"].strip():
        stamp = _stamp_text(s["badge"].upper(), u * 76, (205, 25, 30))
        M._paste(c, stamp, min(st[0] - stamp.width / 2, W - stamp.width - u * 20), st[1] - stamp.height / 2)
    if s["titre"].strip():
        strip = Image.new("L", (W, H), 0)
        ImageDraw.Draw(strip).polygon([(tb[0] - u * 16, tb[1] - u * 8), (tb[2] + u * 16, tb[1] - u * 22),
                                       (tb[2] + u * 16, tb[3] + u * 4), (tb[0] - u * 16, tb[3] + u * 18)], fill=255)
        M._shade(c, strip.filter(ImageFilter.GaussianBlur(u * 8)).point(lambda x: x // 2))
        M._shade(c, strip, (246, 240, 222))
        M._text(c, s["titre"], tb, font=s["police"], start=u * 120, accent=s["accent"], color=(24, 22, 20),
                hl_ink="#C62828", max_lines=2, angle=1.2)
    return c


def _chiffre_geant(s, W, H, u, srcs):
    im, face = M._pick(srcs, 0)
    v = _v(W, H)
    mir = s["miroir"]
    acc = M._rgb(s["accent"])
    if not v:
        c = _full(im, face, W, H, 0.3 if mir else 0.74, 0.4, 0.34)
        poly = [(0, 0), (W * 0.56, 0), (W * 0.48, H), (0, H)]
        nb, tb, al = (W * 0.04, H * 0.05, W * 0.48, H * 0.6), (W * 0.04, H * 0.63, W * 0.46, H * 0.95), "left"
        if mir:
            poly = [(W - x, y) for x, y in poly]
            nb, tb, al = (W * 0.52, nb[1], W * 0.96, nb[3]), (W * 0.54, tb[1], W * 0.96, tb[3]), "right"
    else:
        c = _full(im, face, W, H, 0.5, 0.25, 0.24)
        poly = [(0, H * 0.5), (W, H * 0.44), (W, H), (0, H)]
        nb, tb, al = (W * 0.05, H * 0.5, W * 0.95, H * 0.75), (W * 0.05, H * 0.77, W * 0.95, H * 0.95), "center"
    sh = Image.new("L", (W, H), 0)
    ImageDraw.Draw(sh).polygon([(x + u * 12, y) for x, y in poly], fill=160)
    M._shade(c, sh.filter(ImageFilter.GaussianBlur(u * 12)))
    ImageDraw.Draw(c).polygon(poly, fill=acc)
    M._text(c, s["numero"] or "97 %", nb, font=s["police"], start=u * 420, accent=s["accent"], color=(17, 17, 17),
            align=al, max_lines=1, pitch_k=1.0)
    _title(c, s, tb, u, 110, stroke=0, shadow=0, line_box="#111111", align=al, max_lines=3, pitch_k=1.42)
    bx = (W * 0.96 if not mir else W * 0.04) if not v else W / 2
    _badge(c, s, u, bx, H * 0.05, W * 0.4, fill="#111111", ink=s["accent"],
           align=("right" if not mir else "left") if not v else "center")
    return c


# --------------------------------------------------------------------------- business

def _interview(s, W, H, u, srcs):
    im, face = M._pick(srcs, 0)
    bg = (18, 18, 22)
    acc = M._rgb(s["accent"])
    qf = _font(u * 300, M.TITLE_FONT, 900)
    if not _v(W, H):
        img, _pos, left = M._side(_flat(im), W, H, face, 0.42, s["miroir"])
        g = ImageEnhance.Contrast(ImageOps.grayscale(img.convert("RGB"))).enhance(1.25)
        c = g.convert("RGBA")
        _side_shade(c, W, H, left, [(0, 1), (0.42, 0.96), (0.64, 0), (1, 0)], bg)
        x0, x1 = (W * 0.5, W * 0.95) if left else (W * 0.05, W * 0.5)
        al = "left"
        tb = (x0, H * 0.32, x1, H * 0.76)
        qx, qy = x0 - u * 6, H * 0.44
    else:
        img = M._cover(_flat(im), W, H, face, 0.5, 0.28, 0.24).convert("RGB")
        c = ImageEnhance.Contrast(ImageOps.grayscale(img)).enhance(1.25).convert("RGBA")
        M._shade(c, M._ramp(W, H, [(0, 0), (0.38, 0.1), (0.55, 0.96), (1, 1)], "y"), bg)
        x0, x1, al = W * 0.07, W * 0.93, "left"
        tb = (x0, H * 0.58, x1, H * 0.84)
        qx, qy = x0 - u * 6, H * 0.64
    d = ImageDraw.Draw(c)
    d.text((qx, qy), "“", font=qf, fill=acc, anchor="ls")
    _ty, by = M._text(c, s["titre"], tb, font=s["police"], start=u * 120, accent=s["accent"], align=al, max_lines=4,
                      pitch_k=1.25)
    d = ImageDraw.Draw(c)
    d.rectangle((x0, by + u * 20, x0 + u * 80, by + u * 27), fill=acc)
    if s["bandeau"].strip():
        f = _fit_font(s["bandeau"].upper(), x1 - x0, u * 34)
        d.text((x0, by + u * 72), s["bandeau"].upper(), font=f, fill=(235, 235, 235), anchor="ls")
    _badge(c, s, u, x0, H * 0.05, W * 0.4)
    return c


def _business(s, W, H, u, srcs):
    im, face = M._pick(srcs, 0)
    v = _v(W, H)
    light, navy = (245, 247, 251), (18, 34, 72)
    c = Image.new("RGBA", (W, H), light + (255,))
    d = ImageDraw.Draw(c)
    mir = s["miroir"]
    if not v:
        poly = [(W * 0.6, 0), (W, 0), (W, H), (W * 0.52, H)]
        D = min(H * 0.68, W * 0.4)
        cx, cy = W * 0.96 - D / 2 - u * 14, H * 0.5
        tb, bx, by_ = (W * 0.05, H * 0.2, W * 0.5, H * 0.8), W * 0.05, H * 0.07
        if mir:
            poly, cx = [(W - x, y) for x, y in poly], W - cx
            tb, bx = (W * 0.5, tb[1], W * 0.95, tb[3]), W * 0.5
        dots = (W * 0.9 if not mir else W * 0.04, H * 0.06)
    else:
        poly = [(0, 0), (W, 0), (W, H * 0.46), (0, H * 0.52)]
        D, cx, cy = W * 0.6, W * 0.5, H * 0.26
        tb, bx, by_ = (W * 0.07, H * 0.6, W * 0.93, H * 0.88), W * 0.07, H * 0.54
        dots = (W * 0.06, H * 0.03)
    d.polygon(poly, fill=navy)
    for i in range(4):                                       # petit motif de points
        for j in range(3):
            r = u * 4
            x, y = dots[0] + i * u * 22, dots[1] + j * u * 22
            d.ellipse((x - r, y - r, x + r, y + r), fill=(90, 110, 160))
    _ring(c, cx, cy, D / 2 + u * 10, M._rgb(s["accent"]), u * 10)
    M._paste(c, _disc(im, face, D, 0.5, 0.42, 0.5), cx - D / 2, cy - D / 2, shadow=u * 12)
    _ty, by = M._text(c, s["titre"], tb, font=s["police"], start=u * 130, accent=s["accent"], color=navy,
                      hl_box=s["accent"], hl_ink="#122248", align="left", max_lines=4, pitch_k=1.34)
    _badge(c, s, u, bx, by_, W * 0.4, fill="#122248")
    if s["bandeau"].strip():
        ImageDraw.Draw(c).text((tb[0], min(H * 0.95, by + u * 50)), s["bandeau"].upper(), font=_font(u * 26),
                               fill=(110, 118, 134), anchor="ls")
    return c


def _candles(d, box, u, n=14, seed=5) -> None:
    """Bougies de bourse qui montent (vert / rouge)."""
    rng = np.random.default_rng(seed)
    vals = [0.0]
    for _i in range(n):
        vals.append(vals[-1] + rng.normal(0.4, 0.75))
    bars = []
    for i in range(n):
        o, cl = vals[i], vals[i + 1]
        bars.append((o, cl, max(o, cl) + abs(rng.normal(0, 0.35)), min(o, cl) - abs(rng.normal(0, 0.35))))
    lo, hi = min(b[3] for b in bars), max(b[2] for b in bars)
    x0, y0, x1, y1 = box
    def ys(val: float) -> float:
        return y1 - (val - lo) / max(1e-6, hi - lo) * (y1 - y0)
    cw = (x1 - x0) / n
    for i, (o, cl, h, low) in enumerate(bars):
        col = (34, 197, 94) if cl >= o else (239, 68, 68)
        cx = x0 + cw * (i + 0.5)
        d.line([(cx, ys(h)), (cx, ys(low))], fill=col, width=max(1, int(u * 3)))
        d.rectangle((cx - cw * 0.3, min(ys(o), ys(cl)), cx + cw * 0.3, max(ys(o), ys(cl)) + 1), fill=col)


def _crypto(s, W, H, u, srcs):
    im, face = M._pick(srcs, 0)
    dark = (9, 11, 20)
    green = "#22C55E"
    if not _v(W, H):
        img, _pos, left = M._side(_flat(im), W, H, face, 0.38, s["miroir"])
        c = M._pop(img).convert("RGBA")
        _side_shade(c, W, H, left, [(0, 0.97), (0.42, 0.9), (0.64, 0), (1, 0)], dark)
        x0, x1 = (W * 0.48, W * 0.96) if left else (W * 0.04, W * 0.52)
        nb, chart, tb, al = (x0, H * 0.06, x1, H * 0.36), (x0, H * 0.4, x1, H * 0.66), (x0, H * 0.7, x1, H * 0.95), \
            ("right" if left else "left")
    else:
        c = _full(im, face, W, H, 0.5, 0.26, 0.24)
        M._shade(c, M._ramp(W, H, [(0, 0), (0.36, 0.15), (0.5, 0.95), (1, 1)], "y"), dark)
        nb, chart, tb, al = (W * 0.05, H * 0.5, W * 0.95, H * 0.64), (W * 0.08, H * 0.66, W * 0.92, H * 0.8), \
            (W * 0.05, H * 0.82, W * 0.95, H * 0.96), "center"
    grid = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dg = ImageDraw.Draw(grid)
    for i in range(1, 16):
        dg.line([(W * i / 16, 0), (W * i / 16, H)], fill=(120, 160, 255, 26), width=max(1, int(u)))
    for j in range(1, 9):
        dg.line([(0, H * j / 9), (W, H * j / 9)], fill=(120, 160, 255, 26), width=max(1, int(u)))
    c.alpha_composite(grid)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    _candles(ImageDraw.Draw(layer), chart, u)
    c.alpha_composite(layer.filter(ImageFilter.GaussianBlur(u * 6)))
    c.alpha_composite(layer)
    M._text(c, s["numero"] or "+300 %", nb, font=s["police"], start=u * 240, accent=green, color=M._rgb(green),
            stroke=u * 4, align=al, max_lines=1, glow=green, pitch_k=1.05)
    _title(c, s, tb, u, 110, align=al, max_lines=2)
    _badge(c, s, u, W * 0.96 if al != "right" else W * 0.04, H * 0.05 if not _v(W, H) else H * 0.44, W * 0.4,
           align="right" if al != "right" else "left")
    return c


# --------------------------------------------------------------------------- tuto / tech

def _spotlight(W, H, cx, cy, color) -> Image.Image:
    sw, sh = max(2, W // 8), max(2, H // 8)
    y, x = np.ogrid[0:sh, 0:sw]
    t = np.clip(np.sqrt(((x - cx / 8) / sw) ** 2 + ((y - cy / 8) / sh) ** 2) / 0.75, 0, 1)[..., None]
    col = np.array(color, float) * 0.55 * (1 - t) ** 1.5 + np.array([10, 10, 14], float)
    return Image.fromarray(col.clip(0, 255).astype(np.uint8), "RGB").resize((W, H), Image.BICUBIC).convert("RGBA")


def _with_reflection(c, prod, x, bottom, u) -> None:
    """Pose le produit (bas sur `bottom`) avec son reflet qui s'efface en dessous."""
    M._paste(c, prod, x, bottom - prod.height, shadow=u * 14)
    ref = prod.transpose(Image.FLIP_TOP_BOTTOM)
    a = np.asarray(ref.getchannel("A"), np.float32)
    n = a.shape[0]
    a *= np.clip(np.linspace(0.32, -0.1, n), 0, 1)[:, None]
    ref.putalpha(Image.fromarray(a.astype(np.uint8), "L"))
    M._alpha_at(c, ref, round(x), round(bottom + u * 6))


def _tech(s, W, H, u, srcs):
    im, face = M._pick(srcs, 0)
    v = _v(W, H)
    mir = s["miroir"]
    pcx = (W * (0.3 if mir else 0.7)) if not v else W / 2
    bottom = H * (0.76 if not v else 0.5)
    c = _spotlight(W, H, pcx, bottom - H * 0.25, M._rgb(s["accent"]))
    ph = H * (0.62 if not v else 0.36)
    if M._has_alpha(im):
        box = im.getchannel("A").getbbox() or (0, 0, im.width, im.height)
        prod = im.crop(box)
        k = ph / max(1, prod.height)
        if prod.width * k > W * (0.5 if not v else 0.86):
            k = W * (0.5 if not v else 0.86) / max(1, prod.width)
        prod = M._pop(prod.resize((max(1, round(prod.width * k)), max(1, round(prod.height * k))), Image.LANCZOS))
    else:
        side = min(ph, W * (0.4 if not v else 0.8))
        prod = _photo(im, face, side * 1.0, side, u * 28)
        edge = Image.new("RGBA", prod.size, (0, 0, 0, 0))
        ImageDraw.Draw(edge).rounded_rectangle((0, 0, prod.width - 1, prod.height - 1), radius=u * 28,
                                               outline=(255, 255, 255, 90), width=max(1, int(u * 3)))
        prod.alpha_composite(edge)
    _with_reflection(c, prod, pcx - prod.width / 2, bottom, u)
    if not v:
        x0, x1 = (W * 0.54, W * 0.96) if mir else (W * 0.05, W * 0.48)
        tb, al, ny = (x0, H * 0.3, x1, H * 0.86), ("right" if mir else "left"), H * 0.12
    else:
        x0, x1 = W * 0.06, W * 0.94
        tb, al, ny = (x0, H * 0.64, x1, H * 0.92), "center", H * 0.57
    _title(c, s, tb, u, 150, align=al, max_lines=3)
    if s["numero"].strip():
        n = M._pill(s["numero"], u * 52, s["accent"], ink="#111111", max_w=(x1 - x0))
        nx = x0 if al == "left" else (x1 - n.width if al == "right" else (W - n.width) / 2)
        M._paste(c, n, nx, ny, shadow=u * 5)
    _badge(c, s, u, W * 0.96 if (v or not mir) else W * 0.04, H * 0.05, W * 0.3,
           align="right" if (v or not mir) else "left")
    return c


def _unboxing(s, W, H, u, srcs):
    im, face = M._pick(srcs, 0)
    im = _flat(im)
    v = _v(W, H)
    mir = s["miroir"]
    bg = M._cover(im, W, H, face, 0.5, 0.45, 0.4).convert("RGB")
    small = bg.resize((max(1, W // 8), max(1, H // 8)), Image.BILINEAR).filter(ImageFilter.GaussianBlur(3))
    c = M._tint(ImageEnhance.Brightness(small.resize((W, H), Image.BICUBIC)).enhance(0.75), s["accent"], 0.22)
    if not v:
        bcx, bw, top = W * (0.32 if mir else 0.68), W * 0.42, H * 0.64
        tb, al = ((W * 0.56, H * 0.12, W * 0.96, H * 0.88), "right") if mir else ((W * 0.04, H * 0.12, W * 0.46, H * 0.88), "left")
    else:
        bcx, bw, top = W / 2, W * 0.8, H * 0.6
        tb, al = (W * 0.05, H * 0.04, W * 0.95, H * 0.26), "center"
    rays = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(rays)
    R = max(W, H) * 1.2
    for k in range(18):
        a0, a1 = math.radians(k * 20), math.radians(k * 20 + 9)
        dr.polygon([(bcx, top), (bcx + R * math.cos(a0), top - R * math.sin(a0)),
                    (bcx + R * math.cos(a1), top - R * math.sin(a1))], fill=(255, 238, 170, 70))
    c.alpha_composite(rays.filter(ImageFilter.GaussianBlur(u * 6)))
    d = ImageDraw.Draw(c)
    x0, x1 = bcx - bw / 2, bcx + bw / 2
    fh = bw * 0.22
    d.polygon([(x0, top), (x0 + bw * 0.08, top - fh), (bcx, top - fh * 0.6), (bcx, top)], fill=(150, 104, 62))   # rabats du fond
    d.polygon([(x1, top), (x1 - bw * 0.08, top - fh), (bcx, top - fh * 0.6), (bcx, top)], fill=(140, 96, 56))
    cw = bw * 0.8
    card = _photo(im, face, cw, cw * 0.72, u * 18, 0.5, 0.42, 0.4)
    frame = Image.new("RGBA", (card.width + int(u * 12), card.height + int(u * 12)), (0, 0, 0, 0))
    ImageDraw.Draw(frame).rounded_rectangle((0, 0, frame.width - 1, frame.height - 1), radius=u * 22, fill=WHITE)
    cy = top + H * 0.08 - card.height
    M._paste(c, frame, bcx - frame.width / 2, cy - u * 6, shadow=u * 12)
    M._paste(c, card, bcx - card.width / 2, cy)
    d = ImageDraw.Draw(c)
    d.rectangle((x0, top, x1, H + 2), fill=(196, 148, 96))                                  # face avant du carton
    d.rectangle((bcx - bw * 0.06, top, bcx + bw * 0.06, H + 2), fill=(222, 192, 142))      # scotch
    d.polygon([(x0, top), (x0 - bw * 0.12, top + fh * 0.7), (x0 + bw * 0.36, top + fh * 0.7), (x0 + bw * 0.42, top)],
              fill=(214, 166, 112))                                                          # rabats de devant
    d.polygon([(x1, top), (x1 + bw * 0.12, top + fh * 0.7), (x1 - bw * 0.36, top + fh * 0.7), (x1 - bw * 0.42, top)],
              fill=(206, 158, 104))
    _title(c, s, tb, u, 170, stroke=u * 5, shadow=u * 8, align=al, max_lines=3)
    e = M._emoji(s["emoji"], u * 130, -12)
    if e:
        M._paste(c, e, bcx + card.width / 2 - e.width * 0.5, cy - e.height * 0.5, shadow=u * 6)
    _badge(c, s, u, (tb[0] if al != "right" else tb[2]) if not v else W / 2,
           H * 0.04 if not v else H * 0.285, W * 0.4, align="center" if v else al)
    return c


def _check(d, x, y, size, color) -> None:
    d.rounded_rectangle((x, y, x + size, y + size), radius=size * 0.22, fill=color)
    w = max(2, int(size * 0.14))
    d.line([(x + size * 0.22, y + size * 0.52), (x + size * 0.42, y + size * 0.72), (x + size * 0.78, y + size * 0.3)],
           fill=WHITE, width=w, joint="curve")


def _checklist(s, W, H, u, srcs):
    im, face = M._pick(srcs, 0)
    if not _v(W, H):
        img, _pos, left = M._side(_flat(im), W, H, face, 0.4, s["miroir"])
        c = M._pop(img).convert("RGBA")
        _side_shade(c, W, H, left, [(0, 0.5), (0.5, 0.3), (0.62, 0), (1, 0)])
        card = (W * 0.5, H * 0.07, W * 0.96, H * 0.93) if left else (W * 0.04, H * 0.07, W * 0.5, H * 0.93)
    else:
        c = _full(im, face, W, H, 0.5, 0.22, 0.22)
        card = (W * 0.05, H * 0.44, W * 0.95, H * 0.96)
    sh = Image.new("L", (W, H), 0)
    ImageDraw.Draw(sh).rounded_rectangle((card[0], card[1] + u * 8, card[2], card[3] + u * 8), radius=u * 26, fill=150)
    M._shade(c, sh.filter(ImageFilter.GaussianBlur(u * 12)))
    d = ImageDraw.Draw(c)
    d.rounded_rectangle(card, radius=u * 26, fill=(255, 255, 255, 255))
    pad = u * 28
    ch = card[3] - card[1]
    _ty, by = M._text(c, s["titre"], (card[0] + pad, card[1] + pad, card[2] - pad, card[1] + ch * 0.4), font=s["police"],
                      start=u * 120, accent=s["accent"], color=(20, 20, 26), hl_box=s["accent"], hl_ink="#141418",
                      align="left", valign="top", max_lines=2, pitch_k=1.34)
    items = [t for t in (s["label_a"], s["label_b"], s["bandeau"]) if t.strip()] or ["POINT 1", "POINT 2", "POINT 3"]
    y0 = max(by + u * 24, card[1] + ch * 0.44)
    step = (card[3] - pad - y0) / 3
    size = min(step * 0.66, u * 64)
    d = ImageDraw.Draw(c)
    for i, t in enumerate(items[:3]):
        y = y0 + i * step + (step - size) / 2
        _check(d, card[0] + pad, y, size, (34, 160, 80))
        f = _fit_font(t.upper(), card[2] - card[0] - 2 * pad - size * 1.4, size * 0.72)
        cap = -f.getbbox("H", anchor="ls")[1]
        d.text((card[0] + pad + size * 1.35, y + (size + cap) / 2), t.upper(), font=f, fill=(30, 30, 38), anchor="ls")
    return c


def _code_lines(d, box, u, seed=3) -> None:
    x0, y0, x1, y1 = box
    rng = np.random.default_rng(seed)
    cols = [(198, 120, 221), (152, 195, 121), (97, 175, 239), (171, 178, 191), (229, 192, 123)]
    indent = [0, 1, 1, 2, 2, 1, 0, 0, 1, 2, 3, 2, 1, 0]
    lh = u * 30
    f = _font(u * 17, weight=600)
    y, i = y0, 0
    while y + lh * 0.7 < y1:
        d.text((x0, y + lh * 0.5), str(i + 1), font=f, fill=(90, 98, 110), anchor="lm")
        x = x0 + u * 44 + indent[i % len(indent)] * u * 30
        for _k in range(int(rng.integers(1, 4))):
            w = rng.uniform(0.08, 0.26) * (x1 - x0)
            if x + w > x1:
                break
            d.rounded_rectangle((x, y + lh * 0.3, x + w, y + lh * 0.68), radius=lh * 0.18,
                                fill=cols[int(rng.integers(len(cols)))])
            x += w + u * 12
        y += lh
        i += 1


def _code(s, W, H, u, srcs):
    im, face = M._pick(srcs, 0)
    v = _v(W, H)
    mir = s["miroir"]
    c = Image.new("RGBA", (W, H), (13, 17, 23, 255))
    M._shade(c, M._ramp(W, H, [(0, 0), (1, 0.5)], "y"), (4, 6, 10))
    if not v:
        win = (W * 0.46, H * 0.1, W * 0.96, H * 0.9)
        D, cx, cy = H * 0.42, W * 0.46, H * 0.72
        tb, al, bx = (W * 0.04, H * 0.18, W * 0.42, H * 0.52), "left", W * 0.04
        if mir:
            win, cx = (W - win[2], win[1], W - win[0], win[3]), W - cx
            tb, al, bx = (W * 0.58, tb[1], W * 0.96, tb[3]), "right", W * 0.96
    else:
        win = (W * 0.05, H * 0.05, W * 0.95, H * 0.44)
        D, cx, cy = W * 0.42, W * 0.5, H * 0.52
        tb, al, bx = (W * 0.05, H * 0.71, W * 0.95, H * 0.95), "center", W / 2
    sh = Image.new("L", (W, H), 0)
    ImageDraw.Draw(sh).rounded_rectangle((win[0], win[1] + u * 10, win[2], win[3] + u * 10), radius=u * 18, fill=170)
    M._shade(c, sh.filter(ImageFilter.GaussianBlur(u * 14)))
    d = ImageDraw.Draw(c)
    d.rounded_rectangle(win, radius=u * 18, fill=(22, 27, 34), outline=(48, 54, 61), width=max(1, int(u * 2)))
    bar = u * 44
    d.rounded_rectangle((win[0], win[1], win[2], win[1] + bar), radius=u * 18, fill=(32, 38, 46))
    d.rectangle((win[0], win[1] + bar * 0.5, win[2], win[1] + bar), fill=(32, 38, 46))
    for k, col in enumerate(((255, 95, 86), (255, 189, 46), (39, 201, 63))):
        r = u * 8
        x = win[0] + u * 24 + k * u * 26
        d.ellipse((x - r, win[1] + bar / 2 - r, x + r, win[1] + bar / 2 + r), fill=col)
    _code_lines(d, (win[0] + u * 20, win[1] + bar + u * 16, win[2] - u * 20, win[3] - u * 12), u)
    _ring(c, cx, cy, D / 2 + u * 8, M._rgb(s["accent"]), u * 9, glow=u * 10)
    M._paste(c, _disc(im, face, D, 0.5, 0.42, 0.55), cx - D / 2, cy - D / 2, shadow=u * 10)
    _title(c, s, tb, u, 150, align=al, max_lines=3)
    _badge(c, s, u, bx, H * 0.07 if not v else H * 0.65, W * 0.4, fill=s["accent"], ink="#111111",
           align=al if al != "center" else "center")
    return c


def _tableau_noir(s, W, H, u, srcs):
    im, face = M._pick(srcs, 0)
    v = _v(W, H)
    c = Image.new("RGBA", (W, H), (122, 80, 44, 255))
    m = min(W, H) * 0.035
    board = (int(m), int(m), int(W - m), int(H - m))
    bw_, bh_ = board[2] - board[0], board[3] - board[1]
    green = Image.new("RGBA", (bw_, bh_), (38, 64, 52, 255))
    M._shade(green, _noise(bw_, bh_, 10, 6, 3).point(lambda a: max(0, a - 120) * 2), (90, 120, 104))
    smudge = Image.new("L", (bw_ // 8 + 1, bh_ // 8 + 1), 0)
    ds = ImageDraw.Draw(smudge)
    rng = np.random.default_rng(12)
    for _i in range(10):
        x, y, r = rng.uniform(0, smudge.width), rng.uniform(0, smudge.height), rng.uniform(4, 14)
        ds.ellipse((x - r * 2, y - r, x + r * 2, y + r), fill=int(rng.uniform(15, 40)))
    M._shade(green, smudge.filter(ImageFilter.GaussianBlur(5)).resize((bw_, bh_), Image.BILINEAR), (200, 210, 204))
    if not v:
        pw = int(bw_ * 0.42)
        pic = _photo(im, face, pw, bh_, 0, 0.5, 0.4, 0.4)
        mx = 0 if s["miroir"] else bw_ - pw
        ramp = M._ramp(pw, bh_, [(0, 0), (0.25, 1), (1, 1)], "x")
        green.paste(pic, (mx, 0), ramp.transpose(Image.FLIP_LEFT_RIGHT) if s["miroir"] else ramp)
        tb = (W * (0.46 if s["miroir"] else 0.08), H * 0.2, W * (0.94 if s["miroir"] else 0.58), H * 0.78)
        al = "left"
    else:
        ph = int(bh_ * 0.46)
        pic = _photo(im, face, bw_, ph, 0, 0.5, 0.4, 0.4)
        green.paste(pic, (0, bh_ - ph), M._ramp(bw_, ph, [(0, 0), (0.25, 1), (1, 1)], "y"))
        tb, al = (W * 0.09, H * 0.12, W * 0.91, H * 0.46), "center"
    c.alpha_composite(green, board[:2])
    d = ImageDraw.Draw(c)
    d.rectangle((board[0], board[3] - u * 4, board[2], board[3] + m * 0.5), fill=(150, 104, 62))   # rebord à craie
    d.rounded_rectangle((W * 0.16, board[3] - u * 12, W * 0.16 + u * 70, board[3] - u * 2), radius=u * 4,
                        fill=(240, 240, 232))
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    chalk = (242, 242, 232)
    _ty, by = M._text(layer, s["titre"], tb, font=s["police"], start=u * 150, accent=s["accent"], color=chalk,
                      align=al, max_lines=3, pitch_k=1.3)
    dl = ImageDraw.Draw(layer)
    wx0 = tb[0] if al == "left" else W * 0.3
    pts = [(wx0 + k * u * 22, by + u * 26 + (u * 8 if k % 2 else -u * 2)) for k in range(int((W * 0.32) / (u * 22)))]
    if len(pts) > 1:
        dl.line(pts, fill=M._rgb(s["accent"]), width=max(2, int(u * 6)), joint="curve")
    f = _font(u * 46, weight=700)
    sx = W * (0.08 if s["miroir"] else 0.5) if not v else W * 0.7
    for k, ch in enumerate(("+", "÷", "=", "×")):
        dl.text((sx + k * u * 60, H * 0.12 + (k % 2) * u * 20 if not v else H * 0.515), ch, font=f,
                fill=(240, 240, 232, 110), anchor="mm")
    if s["badge"].strip():
        bf = _fit_font(s["badge"].upper(), W * 0.3, u * 30)
        bwid = bf.getlength(s["badge"].upper()) + u * 36
        x = tb[0] if al == "left" else (W - bwid) / 2
        dl.rounded_rectangle((x, tb[1] - u * 70, x + bwid, tb[1] - u * 22), radius=u * 10, outline=chalk + (255,),
                             width=max(2, int(u * 3)))
        dl.text((x + bwid / 2, tb[1] - u * 46), s["badge"].upper(), font=bf, fill=chalk, anchor="mm")
    if s["bandeau"].strip():
        dl.text((tb[0] if al == "left" else W / 2, min(by + u * 90, board[3] - u * 30)), s["bandeau"].upper(),
                font=_font(u * 30, weight=700), fill=chalk + (220,), anchor="ls" if al == "left" else "ms")
    a = np.asarray(layer.getchannel("A"), np.float32)
    a *= 0.7 + 0.3 * np.random.default_rng(8).random(a.shape)                                 # grain de la craie
    layer.putalpha(Image.fromarray(a.astype(np.uint8), "L"))
    c.alpha_composite(layer)
    return c


def _espace(s, W, H, u, srcs):
    im, face = M._pick(srcs, 0)
    v = _v(W, H)
    c = _gradient(W, H, (4, 5, 18), (24, 8, 42))
    neb = Image.new("RGBA", (max(2, W // 8), max(2, H // 8)), (0, 0, 0, 0))
    dn = ImageDraw.Draw(neb)
    for (fx, fy, fr), col in (((0.2, 0.3, 0.22), s["accent"]), ((0.75, 0.75, 0.25), s["badge_color"]),
                              ((0.5, 0.1, 0.18), "#7C4DFF")):
        r = fr * neb.width
        dn.ellipse((fx * neb.width - r, fy * neb.height - r * 0.6, fx * neb.width + r, fy * neb.height + r * 0.6),
                   fill=M._rgb(col) + (70,))
    c.alpha_composite(neb.filter(ImageFilter.GaussianBlur(max(2, neb.width // 14))).resize((W, H), Image.BICUBIC))
    d = ImageDraw.Draw(c)
    rng = np.random.default_rng(21)
    for _i in range(int(260 * (W * H) / (1280 * 720 * 4) + 120)):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        r = rng.choice([0.6, 1.0, 1.0, 1.6, 2.4]) * u
        b = int(rng.uniform(150, 255))
        d.ellipse((x - r, y - r, x + r, y + r), fill=(b, b, min(255, b + 20)))
    mir = s["miroir"]
    if not v:
        D = min(H * 0.78, W * 0.46)
        cx, cy = W * (0.28 if mir else 0.72), H * 0.54
        tb, al = ((W * 0.52, H * 0.22, W * 0.96, H * 0.8), "right") if mir else ((W * 0.05, H * 0.22, W * 0.5, H * 0.8), "left")
    else:
        D, cx, cy = W * 0.8, W / 2, H * 0.32
        tb, al = (W * 0.06, H * 0.62, W * 0.94, H * 0.9), "center"
    _ring(c, cx, cy, D / 2 + u * 4, M._rgb(s["accent"]), u * 18, glow=u * 26)
    planet = _disc(im, face, D, 0.5, 0.45, 0.5)
    pw = planet.width                                                                        # côté nuit de la planète
    yy, xx = np.ogrid[0:pw, 0:pw]
    t = np.clip(((xx - pw * 0.15) + (yy - pw * 0.15)) / (pw * 1.6), 0, 1) ** 1.4
    shade = Image.fromarray((t * 200).astype(np.uint8), "L")
    dark = Image.new("RGBA", planet.size, (0, 0, 8, 255))
    dark.putalpha(Image.fromarray(np.minimum(np.asarray(shade), np.asarray(planet.getchannel("A"))), "L"))
    planet.alpha_composite(dark)
    M._paste(c, planet, cx - D / 2, cy - D / 2)
    _title(c, s, tb, u, 160, stroke=u * 4, shadow=u * 6, align=al, max_lines=3, glow=s["accent"])
    _badge(c, s, u, tb[0] if al == "left" else (tb[2] if al == "right" else W / 2), H * 0.08 if not v else H * 0.56,
           W * 0.4, align=al)
    return c


# --------------------------------------------------------------------------- lifestyle

def _postage(text: str, h: float, color: str) -> Image.Image:
    """Timbre-poste à bord dentelé."""
    w, hh = int(h * 0.82), int(h)
    img = Image.new("RGBA", (w, hh), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, w - 1, hh - 1), fill=(255, 255, 255, 255))
    r = h * 0.035
    for x in np.arange(r * 1.6, w, r * 3.2):
        d.ellipse((x - r, -r, x + r, r), fill=(0, 0, 0, 0))
        d.ellipse((x - r, hh - r, x + r, hh + r), fill=(0, 0, 0, 0))
    for y in np.arange(r * 1.6, hh, r * 3.2):
        d.ellipse((-r, y - r, r, y + r), fill=(0, 0, 0, 0))
        d.ellipse((w - r, y - r, w + r, y + r), fill=(0, 0, 0, 0))
    m = h * 0.09
    d.rectangle((m, m, w - m, hh - m), fill=M._rgb(color))
    f = _fit_font(text.upper(), w - m * 2.6, h * 0.2, M.TITLE_FONT)
    d.text((w / 2, hh * 0.52), text.upper(), font=f, fill=WHITE, anchor="mm")
    d.text((m * 1.4, hh - m * 1.5), "2,00 €", font=_font(h * 0.09, weight=700), fill=WHITE, anchor="ls")
    return img.rotate(8, Image.BICUBIC, expand=True)


def _carte_postale(s, W, H, u, srcs):
    im, face = M._pick(srcs, 0)
    im = _flat(im)
    v = _v(W, H)
    bg = M._cover(im, W, H, face, 0.5, 0.45, 0.35).convert("RGB")
    bg = bg.resize((max(1, W // 4), max(1, H // 4)), Image.BILINEAR).filter(ImageFilter.GaussianBlur(2)).resize((W, H))
    c = Image.blend(bg.convert("RGBA"), Image.new("RGBA", (W, H), (255, 246, 230, 255)), 0.35)
    box = (W * 0.04, H * 0.26, W * 0.96, H * 0.86) if not v else (W * 0.05, H * 0.3, W * 0.95, H * 0.72)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    M._text(layer, s["titre"] or "LISBONNE", box, font=s["police"], start=u * 420, accent=s["accent"],
            max_lines=1 if not v else 2, pitch_k=1.04)
    mask = layer.getchannel("A")
    bbox = mask.getbbox()
    if bbox:
        depth = Image.new("RGBA", (W, H), M._rgb(s["badge_color"]) + (0,))                    # relief des lettres
        depth.putalpha(mask)
        for k in range(1, 6):
            M._alpha_at(c, depth, int(u * k * 2), int(u * k * 2))
        fill = ImageEnhance.Color(M._pop(M._cover(im, W, H, face, 0.5, 0.45, 0.3)).convert("RGB")).enhance(1.25)
        fill = fill.convert("RGBA")
        fill.putalpha(mask)
        px = max(4, int(u * 7))
        letters = M._edge(fill.crop(bbox), px)
        pad = px * 2 + 4
        M._alpha_at(c, letters, bbox[0] - pad, bbox[1] - pad)
        top = bbox[1]
    else:
        top = box[1]
    if s["badge"].strip():
        M._text(c, s["badge"], (W * 0.05, max(0, top - H * 0.2), W * 0.6, top - H * 0.01), font=M.UI_FONT,
                start=u * 70, accent=s["accent"], color=M._rgb(s["accent"]), stroke=u * 3, stroke_color=WHITE,
                align="left", valign="bottom", max_lines=1, angle=5, shadow=u * 4)
    if s["bandeau"].strip():
        st = _postage(s["bandeau"], u * (150 if not v else 170), s["badge_color"])
        M._paste(c, st, W * 0.96 - st.width, H * 0.04, shadow=u * 6)
    return c


def _sport(s, W, H, u, srcs):
    im, face = M._pick(srcs, 0)
    v = _v(W, H)
    mir = s["miroir"]
    c = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    if M._has_alpha(im):
        cx = W * (0.3 if mir else 0.7) if not v else W / 2
        M._cutout_scene(c, im, cx, H * (0.95 if not v else 0.6), s["badge_color"], s["accent"], face,
                        s.get("_behind", [None])[0], None if not v else H * 0.7)
    else:
        c.paste(_full(im, face, W, H, (0.32 if mir else 0.68) if not v else 0.5, 0.4 if not v else 0.3, 0.32))
    stripes = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(stripes)
    for off, col, w in ((0.0, s["accent"], 0.07), (0.1, s["badge_color"], 0.05), (0.18, "#FFFFFF", 0.015)):
        if not v:
            x = W * (0.3 + off)
            poly = [(x, 0), (x + W * w, 0), (x + W * w - W * 0.16, H), (x - W * 0.16, H)]
            if mir:
                poly = [(W - px, py) for px, py in poly]
        else:
            y = H * (0.66 + off * 0.4)
            poly = [(0, y), (W, y - H * 0.08), (W, y - H * 0.08 + H * w * 0.6), (0, y + H * w * 0.6)]
        d.polygon(poly, fill=M._rgb(col) + (210,))
    if not v:
        _side_shade(c, W, H, mir, [(0, 0.75), (0.4, 0.45), (0.6, 0), (1, 0)])
    else:
        M._shade(c, M._ramp(W, H, [(0, 0), (0.55, 0.15), (0.8, 0.85), (1, 0.92)], "y"))
    c.alpha_composite(stripes)
    if not v:
        x0, x1 = (W * 0.44, W * 0.96) if mir else (W * 0.04, W * 0.56)
        tb, al, sy = (x0, H * 0.42, x1, H * 0.94), ("right" if mir else "left"), H * 0.06
    else:
        x0, x1 = W * 0.05, W * 0.95
        tb, al, sy = (x0, H * 0.74, x1, H * 0.95), "center", H * 0.04
    score = s["numero"].strip()
    if score:
        f = _fit_font(score, (x1 - x0) * 0.8, u * 92, M.TITLE_FONT)
        bw_, bh_ = f.getlength(score) + u * 60, u * 120
        sb = Image.new("RGBA", (int(bw_), int(bh_)), (0, 0, 0, 0))
        ds = ImageDraw.Draw(sb)
        ds.rounded_rectangle((0, 0, bw_ - 1, bh_ - 1), radius=u * 14, fill=(14, 14, 18, 235))
        ds.rectangle((u * 14, bh_ - u * 14, bw_ - u * 14, bh_ - u * 8), fill=M._rgb(s["accent"]))
        cap = -f.getbbox("H", anchor="ls")[1]
        ds.text((bw_ / 2, (bh_ - u * 10 + cap) / 2), score, font=f, fill=WHITE, anchor="ms")
        sx = x0 if al == "left" else (x1 - bw_ if al == "right" else (W - bw_) / 2)
        M._paste(c, sb, sx, sy, shadow=u * 8)
    _title(c, s, tb, u, 160, stroke=u * 5, shadow=u * 8, align=al, valign="bottom", max_lines=3,
           angle=0 if v else (-3 if mir else 3))
    _badge(c, s, u, (x1 if al == "left" else x0) if not v else W / 2, H * 0.06 if not v else H * 0.15, W * 0.3,
           align=("right" if al == "left" else "left") if not v else "center")
    return c


def _arch_mask(w: int, h: int) -> Image.Image:
    m = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(m)
    d.ellipse((0, 0, w - 1, w - 1), fill=255)
    d.rectangle((0, w / 2, w - 1, h - 1), fill=255)
    return m


def _sparkle(d, cx, cy, r, fill) -> None:
    k = 0.22
    d.polygon([(cx, cy - r), (cx + r * k, cy - r * k), (cx + r, cy), (cx + r * k, cy + r * k), (cx, cy + r),
               (cx - r * k, cy + r * k), (cx - r, cy), (cx - r * k, cy - r * k)], fill=fill)


def _beaute(s, W, H, u, srcs):
    im, face = M._pick(srcs, 0)
    v = _v(W, H)
    c = _gradient(W, H, (252, 233, 237), (240, 214, 232))
    gold, plum = (206, 168, 86), (88, 34, 70)
    if not v:
        aw, ah = int(min(H * 0.6, W * 0.4)), int(H * 0.84)
        ax = int(W * (0.06 if s["miroir"] else 0.94) - (0 if s["miroir"] else aw))
        ay = int(H * 0.08)
        tb = (ax + aw + u * 50, H * 0.26, W * 0.94, H * 0.78) if s["miroir"] else (W * 0.06, H * 0.26, ax - u * 40, H * 0.78)
    else:
        aw, ah = int(W * 0.7), int(H * 0.5)
        ax, ay = int((W - aw) / 2), int(H * 0.06)
        tb = (W * 0.08, H * 0.64, W * 0.92, H * 0.88)
    outline = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    do = ImageDraw.Draw(outline)
    off, lw = u * 18, max(2, int(u * 3))
    do.arc((ax + off, ay + off, ax + off + aw, ay + off + aw), 180, 360, fill=gold, width=lw)
    do.line([(ax + off, ay + off + aw / 2), (ax + off, ay + off + ah)], fill=gold, width=lw)
    do.line([(ax + off + aw, ay + off + aw / 2), (ax + off + aw, ay + off + ah)], fill=gold, width=lw)
    do.line([(ax + off, ay + off + ah), (ax + off + aw, ay + off + ah)], fill=gold, width=lw)
    c.alpha_composite(outline)
    photo = _photo(im, face, aw, ah, 0, 0.5, 0.4, 0.34)
    photo.putalpha(_arch_mask(aw, ah))
    M._paste(c, photo, ax, ay, shadow=u * 14)
    d = ImageDraw.Draw(c)
    for fx, fy, r in ((0.02, 0.06, 26), (0.96, 0.3, 18), (0.1, 0.92, 14)):
        _sparkle(d, ax + aw * fx, ay + ah * fy, u * r, gold)
    al = "left" if not v else "center"
    ty, by = M._text(c, s["titre"], tb, font=_soft_font(s), start=u * 110, accent=s["accent"], color=plum,
                     hl_ink="#C2185B", align=al, max_lines=3, pitch_k=1.28)
    d = ImageDraw.Draw(c)
    if s["badge"].strip():
        f = _font(u * 24, weight=700)
        if al == "left":
            d.text((tb[0], ty - u * 24), s["badge"].upper(), font=f, fill=(170, 110, 140), anchor="ls")
        else:
            _spaced(d, W / 2, ty - u * 24, s["badge"].upper(), f, (170, 110, 140), u * 4)
    lx = tb[0] if al == "left" else W / 2 - u * 40
    d.rectangle((lx, by + u * 18, lx + u * 80, by + u * 22), fill=gold)
    return c


def _burst(text: str, r: float, fill: str) -> Image.Image:
    D = int(2 * r)
    img = Image.new("RGBA", (D, D), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    pts = [(r + (r if i % 2 == 0 else r * 0.82) * math.cos(i * math.pi / 16),
            r + (r if i % 2 == 0 else r * 0.82) * math.sin(i * math.pi / 16)) for i in range(32)]
    d.polygon(pts, fill=M._rgb(fill))
    words = text.upper().split()
    lines = [" ".join(words[: max(1, len(words) // 2)]), " ".join(words[max(1, len(words) // 2):])] if len(words) > 1 \
        else words
    lines = [ln for ln in lines if ln]
    f = min((_fit_font(ln, r * 1.2, r * 0.5, M.TITLE_FONT) for ln in lines), key=lambda f_: f_.size)
    cap = -f.getbbox("H", anchor="ls")[1]
    total = cap * 1.25 * len(lines) - cap * 0.25
    for k, ln in enumerate(lines):
        d.text((r, r - total / 2 + cap + k * cap * 1.25), ln, font=f, fill=WHITE, anchor="ms")
    return img.rotate(-12, Image.BICUBIC, expand=True)


def _magazine(s, W, H, u, srcs):
    im, face = M._pick(srcs, 0)
    v = _v(W, H)
    c = _full(_flat(im), face, W, H, 0.6 if not s["miroir"] else 0.4, 0.42, 0.3)
    M._shade(c, M._ramp(W, H, [(0, 0.45), (0.25, 0), (0.6, 0), (1, 0.6)], "y"))
    mast = (s["bandeau"].strip() or "STYLE").upper()
    mb = (W * 0.03, H * 0.0, W * 0.97, H * 0.22) if not v else (W * 0.03, H * 0.01, W * 0.97, H * 0.14)
    _t, mbot = M._text(c, mast, mb, font=M.TITLE_FONT, start=u * 320, accent=s["accent"], color=WHITE, shadow=u * 8,
                       max_lines=1, pitch_k=1.0)
    d = ImageDraw.Draw(c)
    f = _font(u * 20, weight=700)
    d.text((W * 0.04, mbot + u * 30), "NUMÉRO SPÉCIAL", font=f, fill=WHITE, anchor="ls")
    d.text((W * 0.96, mbot + u * 30), "N° 12 · 4,90 €", font=f, fill=WHITE, anchor="rs")
    left = not s["miroir"]
    if not v:
        tb = (W * 0.04, H * 0.46, W * 0.46, H * 0.94) if left else (W * 0.54, H * 0.46, W * 0.96, H * 0.94)
    else:
        tb = (W * 0.06, H * 0.66, W * 0.94, H * 0.9)
    _title(c, s, tb, u, 120, stroke=u * 3, shadow=u * 8, align=("left" if left else "right") if not v else "center",
           valign="bottom", max_lines=4)
    if s["badge"].strip():
        b = _burst(s["badge"], u * 86, s["badge_color"])
        bx = (W * (0.84 if left else 0.16)) if not v else W * 0.8
        M._paste(c, b, bx - b.width / 2, H * (0.62 if not v else 0.52) - b.height / 2, shadow=u * 8)
    bw_, bh_ = u * 110, u * 64                                                                # code-barres
    x0 = W * 0.96 - bw_ if left or v else W * 0.04
    y0 = H * 0.95 - bh_ if not v else H * 0.97 - bh_
    d = ImageDraw.Draw(c)
    d.rectangle((x0, y0, x0 + bw_, y0 + bh_), fill=WHITE)
    rng = np.random.default_rng(4)
    x = x0 + u * 8
    while x < x0 + bw_ - u * 10:
        w = rng.choice([1, 1, 2, 3]) * u * 1.6
        d.rectangle((x, y0 + u * 8, x + w, y0 + bh_ - u * 8), fill=BLACK)
        x += w + rng.choice([1, 2]) * u * 1.6
    return c


def _vinyl(R: float, accent: str) -> Image.Image:
    D = int(2 * R)
    img = Image.new("RGBA", (D, D), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse((0, 0, D - 1, D - 1), fill=(14, 14, 16))
    for k in range(4, 14):
        rr = R * k / 14
        d.ellipse((R - rr, R - rr, R + rr, R + rr), outline=(34, 34, 38), width=max(1, int(R / 120)))
    lr = R * 0.33
    d.ellipse((R - lr, R - lr, R + lr, R + lr), fill=M._rgb(accent))
    hr = R * 0.04
    d.ellipse((R - hr, R - hr, R + hr, R + hr), fill=(14, 14, 16))
    d.arc((R * 0.25, R * 0.25, R * 1.75, R * 1.75), 200, 250, fill=(90, 90, 96), width=max(1, int(R * 0.03)))
    return img


def _musique(s, W, H, u, srcs):
    im, face = M._pick(srcs, 0)
    im = _flat(im)
    wide = W > H * 1.4
    bg = M._cover(im, W, H, face, 0.5, 0.45, 0.4).convert("RGB")
    bg = bg.resize((max(1, W // 10), max(1, H // 10)), Image.BILINEAR).filter(ImageFilter.GaussianBlur(3))
    c = M._tint(ImageEnhance.Brightness(bg.resize((W, H), Image.BICUBIC)).enhance(0.45), s["accent"], 0.12)
    if wide:
        S = H * 0.66
        x, y = W * 0.05, (H - S) / 2
        tx0, al = x + S * 0.82 + S * 0.47 + W * 0.03, "left"
        tb = (tx0, H * 0.26, W * 0.96, H * 0.64)
    else:
        S = min(W * 0.62, H * 0.42)
        x, y = (W - S) / 2 - S * 0.14, H * 0.06
        tb, al = (W * 0.06, y + S + H * 0.05, W * 0.94, y + S + H * 0.05 + H * 0.2), "center"
    R = S * 0.47
    M._paste(c, _vinyl(R, s["badge_color"]), x + S * 0.82 - R, y + S / 2 - R, shadow=u * 10)
    M._paste(c, _photo(im, face, S, S, u * 6, 0.5, 0.42, 0.4), x, y, shadow=u * 18)
    _ty, by = _title(c, s, tb, u, 150, stroke=u * 3, shadow=u * 8, align=al, max_lines=3)
    d = ImageDraw.Draw(c)
    if s["bandeau"].strip():
        f = _fit_font(s["bandeau"].upper(), tb[2] - tb[0], u * 36)
        d.text((tb[0] if al == "left" else W / 2, by + u * 56), s["bandeau"].upper(), font=f,
               fill=M._rgb(s["accent"]), anchor="ls" if al == "left" else "ms")
    _badge(c, s, u, tb[0] if al == "left" else W / 2, (tb[1] - u * 64) if wide else H * 0.02, W * 0.4,
           align="left" if al == "left" else "center")
    return c


# --------------------------------------------------------------------------- gaming

def _retro(s, W, H, u, srcs):
    im, face = M._pick(srcs, 0)
    v = _v(W, H)
    hz = H * (0.62 if not v else 0.5)
    sky = _gradient(W, int(hz) + 1, (26, 8, 58), (255, 84, 150))
    c = Image.new("RGBA", (W, H), (22, 4, 38, 255))
    c.alpha_composite(sky.crop((0, 0, W, int(hz))), (0, 0))
    D = int(H * 0.56 if not v else W * 0.7)
    scx, scy = W / 2, hz - D * 0.36
    halo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(halo).ellipse((scx - D * 0.62, scy - D * 0.62, scx + D * 0.62, scy + D * 0.62), fill=(255, 60, 170, 90))
    c.alpha_composite(halo.filter(ImageFilter.GaussianBlur(u * 30)))
    sun = _duo(M._cover(_flat(im), D, D, face, 0.5, 0.45, 0.45), (120, 10, 92), (255, 226, 120))
    sun = Image.blend(sun, _gradient(D, D, (255, 230, 90), (255, 40, 150)), 0.35)
    mask = Image.new("L", (D, D), 0)
    dm = ImageDraw.Draw(mask)
    dm.ellipse((0, 0, D - 1, D - 1), fill=255)
    for k in range(6):                                       # bandes du soleil synthwave
        y = D * (0.56 + k * 0.075)
        dm.rectangle((0, y, D, y + D * (0.012 + k * 0.007)), fill=0)
    sun.putalpha(mask)
    c.alpha_composite(sun, (int(scx - D / 2), int(scy - D / 2)))
    floor = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    df = ImageDraw.Draw(floor)
    col = (255, 50, 210)
    df.rectangle((0, hz, W, H), fill=(22, 4, 38, 255))
    for k in range(1, 11):
        t = (k / 10) ** 2
        y = hz + (H - hz) * t
        df.line([(0, y), (W, y)], fill=col, width=max(1, int(u * (1 + 2.5 * t))))
    for i in range(-14, 15):
        df.line([(W / 2 + i * W * 0.02, hz), (W / 2 + i * W * 0.12, H)], fill=col, width=max(1, int(u * 2)))
    df.line([(0, hz), (W, hz)], fill=(255, 190, 240), width=max(2, int(u * 3)))
    c.alpha_composite(floor.filter(ImageFilter.GaussianBlur(u * 6)))
    c.alpha_composite(floor)
    tb = (W * 0.04, H * 0.58, W * 0.96, H * 0.92) if not v else (W * 0.05, H * 0.54, W * 0.95, H * 0.8)
    M._text(c, s["titre"], tb, font=s["police"], start=u * 190, accent=s["accent"], color=(255, 244, 255),
            stroke=u * 4, shadow=u * 6, max_lines=2, glow="#FF2BD6")
    _badge(c, s, u, W * 0.04, H * 0.05, W * 0.4, fill="#00E5FF", ink="#1A0433")
    return c


TIERS = [("S", (255, 127, 127)), ("A", (255, 191, 127)), ("B", (255, 223, 127)), ("C", (255, 255, 127)),
         ("D", (191, 255, 127))]


def _tier_list(s, W, H, u, srcs):
    (a, fa), (b, fb) = M._two(srcs)
    v = _v(W, H)
    c = Image.new("RGBA", (W, H), (22, 22, 26, 255))
    tb = (W * 0.04, H * 0.02, W * 0.96, H * 0.17) if not v else (W * 0.05, H * 0.03, W * 0.95, H * 0.15)
    _title(c, s, tb, u, 120, max_lines=1 if not v else 2)
    y0, y1, m = H * (0.2 if not v else 0.17), H * 0.97, W * 0.03
    g = u * 6
    rh = (y1 - y0 - 4 * g) / 5
    lw = rh * 1.15
    tile = rh - u * 10
    tiles = {"S": [(a, fa, 1.0), (a, fa, 1.7), (a, fa, 2.6)], "A": [(b, fb, 1.0), (b, fb, 1.7), (b, fb, 2.6)],
             "B": [None, None, None], "C": [None, None], "D": [None]}
    d = ImageDraw.Draw(c)
    lf = _fit_font("S", lw * 0.6, rh * 0.62, M.TITLE_FONT)
    for i, (name, col) in enumerate(TIERS):
        y = y0 + i * (rh + g)
        d.rectangle((m, y, W - m, y + rh), fill=(40, 40, 46))
        d.rectangle((m, y, m + lw, y + rh), fill=col)
        d.text((m + lw / 2, y + rh / 2), name, font=lf, fill=(28, 28, 30), anchor="mm")
        x = m + lw + u * 8
        for item in tiles.get(name, []):
            if x + tile > W - m:
                break
            if item is None:
                d.rounded_rectangle((x, y + u * 5, x + tile, y + u * 5 + tile), radius=u * 6, fill=(62, 62, 70))
                d.text((x + tile / 2, y + u * 5 + tile / 2), "?", font=_font(tile * 0.5, M.TITLE_FONT),
                       fill=(120, 120, 130), anchor="mm")
            else:
                img, face, z = item
                t = M._pop(_zoom_crop(_flat(img), face, z, tile, tile)).convert("RGBA")
                t.putalpha(_round_mask(t.width, t.height, u * 6))
                c.alpha_composite(t, (int(x), int(y + u * 5)))
            x += tile + u * 8
    return c


def _boss(s, W, H, u, srcs):
    im, face = M._pick(srcs, 0)
    v = _v(W, H)
    c = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    if M._has_alpha(im):
        M._cutout_scene(c, im, W / 2, H * (0.92 if not v else 0.6), "#B71C1C", "#FF1744", face,
                        s.get("_behind", [None])[0], None if not v else H * 0.68)
    else:
        img = M._cover(im, W, H, face, 0.5 if not s["miroir"] else 0.4, 0.42 if not v else 0.34, 0.32)
        red = _duo(img, (20, 0, 0), (255, 120, 90), 0.45)
        c.paste(ImageEnhance.Contrast(red.convert("RGB")).enhance(1.25).convert("RGBA"))
    M._vignette(c, 0.7)
    embers = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    de = ImageDraw.Draw(embers)
    rng = np.random.default_rng(13)
    for _i in range(70):
        x, y = rng.uniform(0, W), rng.uniform(H * 0.25, H)
        r = rng.uniform(1.5, 5) * u
        de.ellipse((x - r, y - r, x + r, y + r), fill=(255, int(rng.uniform(110, 190)), 40, int(rng.uniform(140, 255))))
    c.alpha_composite(embers.filter(ImageFilter.GaussianBlur(u * 4)))
    c.alpha_composite(embers)
    bx0, bx1 = (W * 0.2, W * 0.8) if not v else (W * 0.08, W * 0.92)
    by0 = H * (0.1 if not v else 0.07)
    bh = u * 30
    d = ImageDraw.Draw(c)
    name = (s["bandeau"].strip() or "BOSS").upper()
    d.text((bx0, by0 - u * 10), name, font=_fit_font(name, bx1 - bx0, u * 30), fill=WHITE, anchor="ls",
           stroke_width=max(1, int(u * 2)), stroke_fill=BLACK)
    d.rectangle((bx0, by0, bx1, by0 + bh), fill=(40, 0, 0), outline=WHITE, width=max(2, int(u * 3)))
    inner = (bx0 + u * 4, by0 + u * 4, bx0 + (bx1 - bx0) * 0.83, by0 + bh - u * 4)
    d.rectangle(inner, fill=(220, 20, 30))
    d.rectangle((inner[0], inner[1], inner[2], inner[1] + (inner[3] - inner[1]) * 0.35), fill=(255, 90, 90))
    for k in range(1, 10):
        x = bx0 + (bx1 - bx0) * k / 10
        d.line([(x, by0 + u * 4), (x, by0 + bh - u * 4)], fill=(60, 0, 0), width=max(1, int(u * 2)))
    tb = (W * 0.05, H * 0.62, W * 0.95, H * 0.94) if not v else (W * 0.05, H * 0.7, W * 0.95, H * 0.94)
    _title(c, s, tb, u, 180, stroke=u * 5, shadow=u * 8, max_lines=2, glow="#FF1744")
    _badge(c, s, u, W / 2, by0 + bh + u * 20, W * 0.4, fill="#B71C1C", align="center")
    return c


# --------------------------------------------------------------------------- minimaliste

def _bicolore(s, W, H, u, srcs):
    im, face = M._pick(srcs, 0)
    v = _v(W, H)
    col = M._rgb(s["badge_color"])
    c = Image.new("RGBA", (W, H), col + (255,))
    mir = s["miroir"]
    if not v:
        pw = W // 2
        c.paste(_photo(im, face, pw, H, 0, 0.5, 0.42, 0.34), (0 if mir else W - pw, 0))
        tb = (W * (0.56 if mir else 0.06), H * 0.24, W * (0.94 if mir else 0.44), H * 0.78)
    else:
        ph = int(H * 0.56)
        c.paste(_photo(im, face, W, ph, 0, 0.5, 0.42, 0.3), (0, 0))
        tb = (W * 0.08, H * 0.62, W * 0.92, H * 0.88)
    ty, by = M._text(c, s["titre"], tb, font=_soft_font(s), start=u * 110, accent=s["accent"], color=WHITE,
                     align="left", max_lines=3, pitch_k=1.28)
    d = ImageDraw.Draw(c)
    if s["badge"].strip():
        d.text((tb[0], ty - u * 26), s["badge"].upper(), font=_font(u * 24, weight=700), fill=(255, 255, 255, 210),
               anchor="ls")
    d.rectangle((tb[0], by + u * 20, tb[0] + u * 64, by + u * 25), fill=WHITE)
    return c


def _calme(s, W, H, u, srcs):
    im, face = M._pick(srcs, 0)
    v = _v(W, H)
    img = M._cover(_flat(im), W, H, face, 0.5, 0.45, 0.3).convert("RGB")
    c = _duo(img, (10, 12, 40), (232, 214, 255), 1.0, mid=(78, 64, 148))
    soft = c.resize((max(1, W // 6), max(1, H // 6)), Image.BILINEAR).filter(ImageFilter.GaussianBlur(2))
    c = Image.blend(c, soft.resize((W, H), Image.BICUBIC), 0.45)
    M._shade(c, _noise(W, H, 18, 5).point(lambda a: max(0, a - 128)), (255, 255, 255))
    M._vignette(c, 0.55)
    M._shade(c, M._ramp(W, H, [(0, 0.15), (0.5, 0.35), (1, 0.15)], "y"), (8, 8, 30))
    mx, my, r = W / 2, H * (0.2 if not v else 0.26), u * 40
    moon = Image.new("RGBA", (int(r * 6), int(r * 6)), (0, 0, 0, 0))
    dm = ImageDraw.Draw(moon)
    o = r * 3
    dm.ellipse((o - r, o - r, o + r, o + r), fill=(246, 242, 255, 255))
    dm.ellipse((o - r + r * 0.55, o - r - r * 0.25, o + r + r * 0.55, o + r - r * 0.25), fill=(0, 0, 0, 0))
    M._paste(c, moon.filter(ImageFilter.GaussianBlur(r * 0.4)), mx - o, my - o)
    M._paste(c, moon, mx - o, my - o)
    tb = (W * 0.1, H * 0.34, W * 0.9, H * 0.72) if not v else (W * 0.08, H * 0.36, W * 0.92, H * 0.66)
    _ty, by = M._text(c, s["titre"], tb, font=_soft_font(s), start=u * 110, accent=s["accent"], color=(244, 240, 255),
                      hl_ink="#D1C4E9", max_lines=3, pitch_k=1.3, glow="#B39DDB")
    if s["badge"].strip():
        d = ImageDraw.Draw(c)
        _spaced(d, W / 2, by + u * 56, f"·  {s['badge'].upper()}  ·", _font(u * 24, weight=600), (214, 200, 245), u * 4)
    return c


# --------------------------------------------------------------------------- d'après des miniatures réelles

SCRIPT_FONTS = [                                       # polices manuscrites du système (aucune n'est livrée avec FilCutPush)
    "C:/Windows/Fonts/segoescb.ttf", "C:/Windows/Fonts/segoesc.ttf", "C:/Windows/Fonts/BRUSHSCI.TTF",
    "/System/Library/Fonts/Supplemental/SnellRoundhand.ttc", "/System/Library/Fonts/Supplemental/Brush Script.ttf",
    "/Library/Fonts/Brush Script.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif-BoldItalic.ttf", "/usr/share/fonts/TTF/DejaVuSerif-BoldItalic.ttf",
]
_SCRIPT_HINTS = ("script", "hand", "pacifico", "dancing", "satisfy", "caveat", "brush", "allura", "sacramento")


def _script_font(s) -> str:
    """Police manuscrite : celle choisie dans la page (si ce n'est pas celle par défaut), sinon une police manuscrite
    du dossier fonts/ (Pacifico, Dancing Script…) ou du système (Segoe Script, Snell Roundhand…), sinon Montserrat."""
    if s["police"] != M.TITLE_FONT:
        return s["police"]
    for f in M.list_fonts():
        if any(h in f.lower() for h in _SCRIPT_HINTS):
            return f
    for p in SCRIPT_FONTS:
        if Path(p).is_file():
            return p
    return M.UI_FONT


def _fit_w(text: str, max_w: float, size: float, weight: int, sp_k: float = 0.0):
    """Police de graisse `weight` où le texte (lettres espacées de sp_k × taille) tient dans max_w."""
    while True:
        f = _font(size, weight=weight)
        if f.getlength(text) + sp_k * size * max(0, len(text) - 1) <= max_w or size < 8:
            return f
        size *= 0.92


def _faded(im, face, w, h, fx=0.5, fy=0.36, frac=0.36, top=0.0, side=None) -> Image.Image:
    """Photo w×h dont le haut (top = part de la hauteur) et un côté (side = "left" / "right") s'effacent en fondu."""
    w, h = max(2, int(w)), max(2, int(h))
    p = _photo(im, face, w, h, 0, fx, fy, frac)
    a = np.ones((h, w), np.float32)
    if top:
        a *= np.clip(np.linspace(0, 1 / top, h), 0, 1)[:, None]
    if side:
        ramp = np.clip(np.linspace(0, 1 / 0.22, w), 0, 1)
        a *= (ramp if side == "left" else ramp[::-1])[None, :]
    p.putalpha(Image.fromarray((a * 255).astype(np.uint8), "L"))
    return p


def _guest(c, im, face, box, accent, side=None, top=0.18) -> None:
    """Une personne dans box : détourée (posée en bas de box) ou photo qui s'efface vers le reste de l'image."""
    x0, y0, x1, y1 = box
    if M._has_alpha(im):
        M._put_person(c, M._isolate(im, face), (x0 + x1) / 2, (y1 - y0) * 0.98, accent,
                      None if y1 >= c.height - 1 else y1)
    else:
        M._paste(c, _faded(im, face, x1 - x0, y1 - y0, 0.5, 0.36, 0.36, top, side), x0, y0)


def _part(im: Image.Image, box) -> Image.Image:
    """Morceau de l'image (box en fractions de la largeur et de la hauteur)."""
    w, h = im.size
    return im.crop((int(w * box[0]), int(h * box[1]), max(int(w * box[0]) + 2, int(w * box[2])),
                    max(int(h * box[1]) + 2, int(h * box[3]))))


def _bokeh(img: Image.Image, u: float, warm=(255, 170, 60), seed=21) -> Image.Image:
    """Fond très flou, teinté chaud, avec des bulles de lumière."""
    W, H = img.size
    small = img.convert("RGB").resize((max(1, W // 10), max(1, H // 10)), Image.BILINEAR)
    c = small.filter(ImageFilter.GaussianBlur(4)).resize((W, H), Image.BICUBIC)
    c = _duo(c, (40, 8, 0), warm, 0.65)
    dots = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(dots)
    rng = np.random.default_rng(seed)
    for _i in range(26):
        x, y, r = rng.uniform(0, W), rng.uniform(0, H), rng.uniform(18, 70) * u
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, int(rng.uniform(170, 235)), 120, int(rng.uniform(40, 110))))
    c.alpha_composite(dots.filter(ImageFilter.GaussianBlur(u * 3)))
    return c


def _pop_cadre(s, W, H, u, srcs):
    im, face = M._pick(srcs, 0)
    v = _v(W, H)
    mir = s["miroir"]
    if M._has_alpha(im):                                  # personne détourée sur le fond flou
        behind = (s.get("_behind") or [None])[0]
        c = _bokeh(M._cover(_flat(behind if behind is not None else im), W, H, face, 0.5, 0.4, 0.3), u)
        if not v:
            M._put_person(c, M._isolate(im, face), W * (0.28 if mir else 0.72), H * 0.98, s["accent"])
        else:
            M._put_person(c, M._isolate(im, face), W / 2, H * 0.6, s["accent"])
        left = mir
    elif not v:
        img, _pos, left = M._side(im, W, H, face, 0.42, mir)
        c = M._pop(img).convert("RGBA")
        bg = _bokeh(c, u)
        m = M._ramp(W, H, [(0, 1), (0.42, 1), (0.62, 0), (1, 0)], "x")
        c.paste(bg, (0, 0), m.transpose(Image.FLIP_LEFT_RIGHT) if left else m)
    else:
        c = _full(im, face, W, H, 0.5, 0.62, 0.24)
        c.paste(_bokeh(c, u), (0, 0), M._ramp(W, H, [(0, 1), (0.36, 1), (0.55, 0), (1, 0)], "y"))
        left = False
    if not v:
        x0, x1 = (W * 0.46, W * 0.96) if left else (W * 0.04, W * 0.54)
        tb, al = (x0, H * 0.1, x1, H * 0.84), ("right" if left else "left")
        by = H * 0.87
    else:
        x0, x1 = W * 0.05, W * 0.95
        tb, al, by = (x0, H * 0.05, x1, H * 0.36), "center", H * 0.38
    _title(c, s, tb, u, 160, stroke=u * 5, shadow=u * 8, align=al, max_lines=3, hl_box=s["accent"], hl_ink="#111111")
    _badge(c, s, u, x0 if al == "left" else (x1 if al == "right" else W / 2), by, W * 0.4, fill="#111111", h=40,
           align=al)
    return c


def _article(s, u, w, h) -> Image.Image:
    """Capture d'un article : bloc de couleur du média, titre de l'article en minuscules."""
    w, h = max(2, int(w)), max(2, int(h))
    card = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(card)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=u * 10, fill=(250, 250, 250, 255))
    media = (s["label_b"].strip() or "INFO").upper()
    f = _fit_font(media, w * 0.5, u * 44, M.TITLE_FONT)
    mw, mh, my = f.getlength(media) + u * 36, u * 68, u * 16
    mx = (w - mw) / 2
    d.rectangle((mx, my, mx + mw, my + mh), fill=(240, 90, 30))
    cap = -f.getbbox("H", anchor="ls")[1]
    d.text((mx + mw / 2, my + (mh + cap) / 2), media, font=f, fill=WHITE, anchor="ms")
    head = s["label_a"].strip()
    if head:
        M._text(card, head, (u * 22, my + mh + u * 18, w - u * 22, h - u * 18), font=M.UI_FONT, start=u * 52,
                accent=s["accent"], hl_ink="#D84315", color=(25, 25, 30), align="left", valign="top", max_lines=4,
                pitch_k=1.3, upper=False)
    return card


def _debat(s, W, H, u, srcs):
    (a, fa), (b, fb) = people = M._two(srcs)
    if s["miroir"]:
        (a, fa), (b, fb) = people[1], people[0]
    v = _v(W, H)
    c = Image.new("RGBA", (W, H), (8, 12, 24, 255))

    def ghost(im, f, w, h):                               # décor : les invités flous, sombres et bleutés
        g = M._cover(_flat(im), w, h, f, 0.5, 0.3, 0.3).convert("RGB")
        g = g.resize((max(1, w // 8), max(1, h // 8)), Image.BILINEAR).filter(ImageFilter.GaussianBlur(1.5))
        return _duo(g.resize((w, h), Image.BICUBIC), (6, 10, 22), (110, 130, 170), 0.75)

    if not v:
        hw = W // 2
        c.paste(ghost(a, fa, hw, H), (0, 0))
        c.paste(ghost(b, fb, W - hw, H), (hw, 0))
        M._shade(c, Image.new("L", (W, H), 70), (8, 12, 24))
        _guest(c, a, fa, (0, H * 0.14, W * 0.42, H), s["accent"], "right")
        _guest(c, b, fb, (W * 0.58, H * 0.14, W, H), s["accent"], "left")
        card = _article(s, u, W * 0.36, H * 0.42).rotate(1.5, Image.BICUBIC, expand=True)
        M._paste(c, card, (W - card.width) / 2, H * 0.05, shadow=u * 10)
        M._shade(c, M._ramp(W, H, [(0, 0), (0.5, 0), (0.75, 0.5), (1, 0.8)], "y"))
        boxes, by = ((W * 0.02, H * 0.6, W * 0.47, H * 0.97), (W * 0.53, H * 0.6, W * 0.98, H * 0.97)), H * 0.53
    else:
        c.paste(ghost(a, fa, W, H // 2), (0, 0))
        c.paste(ghost(b, fb, W, H - H // 2), (0, H // 2))
        M._shade(c, Image.new("L", (W, H), 70), (8, 12, 24))
        _guest(c, a, fa, (0, H * 0.2, W, H * 0.61), s["accent"], None, 0.2)
        _guest(c, b, fb, (0, H * 0.6, W, H), s["accent"], None, 0.12)
        M._shade(c, M._ramp(W, H, [(0, 0), (0.4, 0), (0.58, 0.65), (0.63, 0.3), (0.74, 0), (0.86, 0.55), (1, 0.85)],
                            "y"))
        card = _article(s, u, W * 0.88, H * 0.19).rotate(1, Image.BICUBIC, expand=True)
        M._paste(c, card, (W - card.width) / 2, H * 0.025, shadow=u * 10)
        boxes, by = ((W * 0.05, H * 0.46, W * 0.95, H * 0.59), (W * 0.05, H * 0.84, W * 0.95, H * 0.97)), H * 0.605
    for text, box in ((s["titre"], boxes[0]), (s["bandeau"], boxes[1])):
        M._text(c, text, box, font=s["police"], start=u * 120, accent=s["accent"], stroke=u * 5, shadow=u * 8,
                max_lines=3, quotes=True)
    _badge(c, s, u, W / 2, by, W * 0.3, fill="#E53935", h=42, align="center")
    return c


def _pin(text: str, h: float) -> Image.Image:
    """Étiquette blanche avec une épingle rouge (« 📍 Dakar »), sans capitales forcées."""
    h = max(8, int(h))
    f = _font(h * 0.5, weight=800)
    w = int(f.getlength(text) + h * 1.3)
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=h * 0.22, fill=(255, 255, 255, 245))
    cx, cy, r = h * 0.5, h * 0.4, h * 0.2
    d.polygon([(cx - r * 0.86, cy + r * 0.5), (cx + r * 0.86, cy + r * 0.5), (cx, h * 0.84)], fill=(229, 57, 53))
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(229, 57, 53))
    d.ellipse((cx - r * 0.4, cy - r * 0.4, cx + r * 0.4, cy + r * 0.4), fill=WHITE)
    cap = -f.getbbox("H", anchor="ls")[1]
    d.text((h * 0.92, (h + cap) / 2), text, font=f, fill=(25, 25, 30), anchor="ls")
    return img


def _curved_arrow(c, p0, p1, ctrl, u, color="#E53935") -> None:
    """Flèche courbe (bord blanc) de p0 à p1, en passant près de ctrl."""
    layer = Image.new("RGBA", c.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    pts = [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * ctrl[0] + t * t * p1[0],
            (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * ctrl[1] + t * t * p1[1]) for t in np.linspace(0, 0.86, 40)]
    tail = pts[-1]
    ang = math.atan2(p1[1] - tail[1], p1[0] - tail[0])
    ca, sa = math.cos(ang), math.sin(ang)
    for col, wd, k in ((WHITE, u * 24, 1.35), (M._rgb(color), u * 13, 1.0)):
        L, hw = u * 50 * k, u * 32 * k
        tip = (p1[0] + ca * u * 6 * (k - 1), p1[1] + sa * u * 6 * (k - 1))
        d.line(pts, fill=col, width=max(2, int(wd)), joint="curve")
        d.polygon([tip, (tip[0] - L * ca + hw * sa, tip[1] - L * sa - hw * ca),
                   (tip[0] - L * ca - hw * sa, tip[1] - L * sa + hw * ca)], fill=col)
    sh = Image.new("RGBA", c.size, (0, 0, 0, 0))
    sh.putalpha(layer.getchannel("A").filter(ImageFilter.GaussianBlur(u * 5)).point(lambda a: int(a * 0.5)))
    c.alpha_composite(sh)
    c.alpha_composite(layer)


def _visite(s, W, H, u, srcs):
    v = _v(W, H)
    mir = s["miroir"]
    place, pf = M._pick(srcs, 0)
    if M._has_alpha(place) and s.get("_behind"):
        place = s["_behind"][0]                           # le lieu : l'image entière, pas détourée
    person, ff = _second(srcs)
    c = _full(_flat(place), pf, W, H, 0.5, 0.45, 0.3)
    if not v:
        m = M._ramp(W, H, [(0, 0.35), (0.45, 0), (1, 0)], "x")
        M._shade(c, m.transpose(Image.FLIP_LEFT_RIGHT) if mir else m)
        px = W * 0.73 if mir else W * 0.27
        _guest(c, person, ff, (px - W * 0.23, 0, px + W * 0.23, H), s["accent"], "left" if mir else "right", 0)
        ins = (W * 0.03, H * 0.58, W * 0.35, H * 0.94) if mir else (W * 0.65, H * 0.58, W * 0.97, H * 0.94)
        p0 = (W * 0.57, H * 0.5) if mir else (W * 0.43, H * 0.5)
        p1 = (ins[2] + u * 6 if mir else ins[0] - u * 6, ins[1] + (ins[3] - ins[1]) * 0.35)
        ctrl = (W * 0.5, H * 0.82)
    else:
        _guest(c, person, ff, (0, H * 0.42, W * 0.8, H), s["accent"], "right", 0.22)
        ins = (W * 0.42, H * 0.17, W * 0.95, H * 0.38)
        p0, p1, ctrl = (W * 0.62, H * 0.62), (W * 0.7, ins[3] + u * 8), (W * 0.9, H * 0.55)
    _curved_arrow(c, p0, p1, ctrl, u)
    iw, ih, bd = int(ins[2] - ins[0]), int(ins[3] - ins[1]), max(2, int(u * 7))
    frame = Image.new("RGBA", (iw, ih), (0, 0, 0, 0))
    ImageDraw.Draw(frame).rounded_rectangle((0, 0, iw - 1, ih - 1), radius=u * 14, fill=WHITE)
    detail = _part(_flat(place), (0.3, 0.15, 0.85, 0.75))
    frame.alpha_composite(_photo(detail, None, iw - 2 * bd, ih - 2 * bd, u * 10), (bd, bd))
    M._paste(c, frame, ins[0], ins[1], shadow=u * 10)
    if s["titre"].strip():
        band = (ins[0] + bd, ins[1] + ih * 0.6, ins[2] - bd, ins[1] + ih * 0.86)
        ImageDraw.Draw(c).rectangle(band, fill=(255, 255, 255, 235))
        M._text(c, s["titre"], (band[0] + u * 10, band[1] + u * 4, band[2] - u * 10, band[3] - u * 4), font=s["police"],
                start=u * 80, accent="#111111", color=(229, 57, 53), max_lines=1)
    if s["badge"].strip():
        pin = _pin(s["badge"].strip(), u * 58)
        M._paste(c, pin, (W - W * 0.03 - pin.width) if (mir and not v) else W * 0.03, H * (0.05 if not v else 0.04),
                 shadow=u * 6)
    return c


_BOLT = [(0.55, 0), (0.12, 0.56), (0.45, 0.56), (0.28, 1), (0.88, 0.38), (0.55, 0.38), (0.78, 0)]


def _bolts(c, spots, u) -> None:
    """Éclairs dessinés au trait blanc, avec trois petits traits d'énergie."""
    d = ImageDraw.Draw(c)
    w = max(2, int(u * 5))
    for x, y, sz in spots:
        pts = [(x + px * sz * 0.6, y + py * sz) for px, py in _BOLT]
        d.line(pts + [pts[0]], fill=WHITE, width=w, joint="curve")
        for k in (-1, 0, 1):
            a = math.radians(-60 + k * 28)
            r0, r1 = sz * 0.55, sz * 0.75
            ox, oy = x + sz * 0.62, y + sz * 0.12
            d.line([(ox + r0 * math.cos(a) * 0.5, oy + r0 * math.sin(a) * 0.5),
                    (ox + r1 * math.cos(a) * 0.5, oy + r1 * math.sin(a) * 0.5)], fill=WHITE, width=w)


def _motivation(s, W, H, u, srcs):
    im, face = M._pick(srcs, 0)
    v = _v(W, H)
    mir = s["miroir"]
    c = _full(im, face, W, H, (0.32 if mir else 0.68) if not v else 0.5, 0.36 if not v else 0.28, 0.3)
    M._shade(c, M._ramp(W, H, [(0, 0), (0.45, 0.08), (1, 0.7)], "y"))
    if not v:
        _side_shade(c, W, H, mir, [(0, 0.45), (0.5, 0.12), (0.75, 0), (1, 0)])
        spots = []
        for x, y, sz in ((0.45, 0.08, 0.2), (0.87, 0.12, 0.22), (0.9, 0.5, 0.12)):
            bw = sz * H * 0.6 / W                         # largeur de l'éclair (part de la largeur)
            spots.append(((1 - x - bw) * W if mir else x * W, y * H, sz * H))
        _bolts(c, spots, u)
        tb, al = ((W * 0.24, H * 0.4, W * 0.94, H * 0.95), "right") if mir else ((W * 0.06, H * 0.4, W * 0.76, H * 0.95), "left")
    else:
        _bolts(c, [(W * 0.06, H * 0.05, H * 0.1), (W * 0.8, H * 0.07, H * 0.11), (W * 0.84, H * 0.4, H * 0.06)], u)
        tb, al = (W * 0.07, H * 0.58, W * 0.93, H * 0.95), "center"
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    top, bot = M._text(layer, s["titre"], tb, font=s["police"], start=u * 200, accent=s["accent"], align=al,
                       valign="bottom", max_lines=3, shadow=u * 6, pitch_k=1.06)
    k = 0.2                                               # italique : le haut du titre penche vers la droite
    cy = (top + bot) / 2
    c.alpha_composite(layer.transform((W, H), Image.AFFINE, (1, k, -k * cy, 0, 1, 0), Image.BICUBIC))
    _badge(c, s, u, W * 0.04 if not (mir and not v) else W * 0.96, H * 0.05, W * 0.4,
           align="right" if (mir and not v) else "left")
    return c


def _cookie(r: float) -> Image.Image:
    d0 = max(4, int(2 * r))
    img = Image.new("RGBA", (d0, d0), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse((0, 0, d0 - 1, d0 - 1), fill=(205, 145, 75))
    d.ellipse((d0 * 0.08, d0 * 0.08, d0 * 0.92, d0 * 0.92), fill=(222, 168, 98))
    rng = np.random.default_rng(4)
    for _i in range(9):
        a, rr = rng.uniform(0, 2 * math.pi), rng.uniform(0, 0.32) * d0
        x, y, cr = d0 / 2 + rr * math.cos(a), d0 / 2 + rr * math.sin(a), d0 * rng.uniform(0.05, 0.08)
        d.ellipse((x - cr, y - cr, x + cr, y + cr), fill=(78, 44, 26))
    return img


def _cake(sz: float) -> Image.Image:
    w, h = max(4, int(sz * 1.1)), max(4, int(sz))
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    def P(pts):
        return [(x * w, y * h) for x, y in pts]

    d.polygon(P([(0.05, 0.55), (0.95, 0.35), (0.95, 0.92), (0.05, 0.92)]), fill=(246, 214, 160))
    d.line(P([(0.05, 0.74), (0.95, 0.62)]), fill=(255, 250, 245), width=max(2, int(h * 0.07)))
    d.polygon(P([(0.02, 0.53), (0.95, 0.31), (0.98, 0.4), (0.05, 0.62)]), fill=(240, 120, 150))
    d.ellipse(P([(0.68, 0.12), (0.9, 0.36)]), fill=(225, 35, 55))
    d.polygon(P([(0.72, 0.14), (0.79, 0.04), (0.86, 0.14)]), fill=(70, 160, 70))
    return img


def _sticker(c, img, cx, cy, u, angle=0) -> None:
    e = M._edge(img.rotate(angle, Image.BICUBIC, expand=True) if angle else img, max(3, int(u * 7)))
    M._paste(c, e, cx - e.width / 2, cy - e.height / 2)


def _blog(s, W, H, u, srcs):
    im, face = M._pick(srcs, 0)
    v = _v(W, H)
    mir = s["miroir"]
    custom = s["badge_color"] != M.DEFAULTS["badge_color"]
    col = M._rgb(s["badge_color"]) if custom else (242, 125, 48)
    c = Image.new("RGBA", (W, H), col + (255,))
    if not v:
        pw = int(W * 0.42)
        c.paste(_photo(im, face, W - pw, H, 0, 0.5, 0.42, 0.34), (0 if mir else pw, 0))
        x0 = W - pw if mir else 0
        panel = (x0, 0, x0 + pw, H)
        tb, sy = (x0 + W * 0.035, H * 0.3, x0 + pw - W * 0.035, H * 0.8), H * 0.22
        cookie, cake = (x0 + u * 40, u * 30), ((x0 if mir else x0 + pw), H * 0.86)
    else:
        ph = int(H * 0.55)
        c.paste(_photo(im, face, W, ph, 0, 0.5, 0.42, 0.3), (0, 0))
        panel = (0, ph, W, H)
        tb, sy = (W * 0.07, H * 0.64, W * 0.93, H * 0.9), H * 0.61
        cookie, cake = (W * 0.06, ph), (W * 0.88, H * 0.95)
    d = ImageDraw.Draw(c)
    pcx, pw_ = (panel[0] + panel[2]) / 2, panel[2] - panel[0]
    if s["bandeau"].strip():
        txt = s["bandeau"].strip().upper()
        _spaced(d, pcx, sy, txt, _fit_w(txt, pw_ * 0.84, u * 26, 700, 0.12), WHITE, u * 3)
    M._text(c, s["titre"], tb, font=s["police"], start=u * 130, accent=s["accent"], color=WHITE, max_lines=4,
            shadow=u * 4, pitch_k=1.12)
    _sticker(c, _cookie(u * 62), cookie[0], cookie[1], u, 15)
    _sticker(c, _cake(u * 110), cake[0], cake[1], u, -8)
    return c


def _moodboard(s, W, H, u, srcs):
    """Une image par case : 1 = grande case, 2 = case de droite (du bas en vertical), 3 et 4 = petites cases.
    Une petite case sans image reprend un morceau de la 1re ou de la 2e image (comme avant)."""
    v = _v(W, H)
    a, fa = M._pick(srcs, 0)
    b, fb = M._pick(srcs, 1) if len(srcs) > 1 else (a, fa)
    c3 = M._pick(srcs, 2) if len(srcs) > 2 else None
    c4 = M._pick(srcs, 3) if len(srcs) > 3 else None
    if s["miroir"]:
        (a, fa), (b, fb) = (b, fb), (a, fa)
    small1 = c3 or (_part(_flat(b), (0, 0, 0.6, 0.6)), None)
    small2 = c4 or (_part(_flat(a), (0.4, 0.4, 1, 1)), None)
    c = Image.new("RGBA", (W, H), (246, 246, 246, 255))
    g = max(2, int(u * 4))
    if not v:
        x1, x2 = int(W * 0.27), int(W * 0.66)
        tiles = [(*small1, (0, 0, x1, H // 2)), (*small2, (0, H // 2, x1, H)),
                 (a, fa, (x1, 0, x2, H)), (b, fb, (x2, 0, W, H))]
        tb = (W * 0.18, H * 0.3, W * 0.82, H * 0.66)
    else:
        y1, y2 = int(H * 0.3), int(H * 0.68)
        tiles = [(*small1, (0, 0, W // 2, y1)), (*small2, (W // 2, 0, W, y1)),
                 (a, fa, (0, y1, W, y2)), (b, fb, (0, y2, W, H))]
        tb = (W * 0.06, H * 0.36, W * 0.94, H * 0.6)
    for im, f, (x0, y0, x1_, y1_) in tiles:
        x0, y0 = x0 + (g if x0 else 0), y0 + (g if y0 else 0)
        c.paste(_photo(im, f, x1_ - x0, y1_ - y0, 0, 0.5, 0.4, 0.34), (int(x0), int(y0)))
    halo = Image.new("L", (W, H), 0)                      # lumière blanche douce derrière le titre manuscrit
    ImageDraw.Draw(halo).ellipse(tb, fill=170)
    M._shade(c, halo.filter(ImageFilter.GaussianBlur(u * 40)), WHITE)
    M._text(c, s["titre"], tb, font=_script_font(s), start=u * 150, accent=s["accent"], color=(18, 18, 18),
            glow="#FFFFFF", max_lines=2, angle=-6, pitch_k=1.5, upper=False)
    return c


def _affiche(s, W, H, u, srcs):
    im, face = M._pick(srcs, 0)
    v = _v(W, H)
    c = _full(im, face, W, H, 0.5, 0.45, 0.3)
    M._shade(c, Image.new("L", (W, H), 90))
    M._vignette(c, 0.5)
    tb = (W * 0.08, H * 0.36, W * 0.92, H * 0.62) if not v else (W * 0.06, H * 0.4, W * 0.94, H * 0.58)
    ty, by = M._text(c, s["titre"], tb, font=_soft_font(s), start=u * 190, accent=s["accent"], max_lines=2,
                     shadow=u * 8, pitch_k=1.12)
    d = ImageDraw.Draw(c)
    tw = tb[2] - tb[0]
    if s["bandeau"].strip():
        txt = s["bandeau"].strip().upper()
        f = _fit_w(txt, tw * 0.8, u * 30, 700, 0.2)
        _spaced(d, W / 2, ty - u * 26, txt, f, WHITE, f.size * 0.2)
    if s["badge"].strip():
        txt = s["badge"].strip().upper()
        f = _fit_w(txt, tw * 0.8, u * 92, 300, 0.12)
        cap = -f.getbbox("H", anchor="ls")[1]
        _spaced(d, W / 2, by + u * 26 + cap, txt, f, WHITE, f.size * 0.12)
    return c


def _manuscrit(s, W, H, u, srcs):
    im, face = M._pick(srcs, 0)
    v = _v(W, H)
    c = _full(im, face, W, H, 0.5, 0.34 if not v else 0.3, 0.3)
    M._shade(c, M._ramp(W, H, [(0, 0), (0.5, 0), (0.8, 0.45), (1, 0.72)], "y"))
    M._vignette(c, 0.45)
    tb = (W * 0.06, H * 0.64, W * 0.94, H * 0.95) if not v else (W * 0.06, H * 0.7, W * 0.94, H * 0.93)
    ty, _by = M._text(c, s["titre"], tb, font=_script_font(s), start=u * 120, accent=s["accent"], max_lines=2,
                      shadow=u * 5, pitch_k=1.45, upper=False, valign="bottom")
    if s["badge"].strip():
        d = ImageDraw.Draw(c)
        _spaced(d, W / 2, ty - u * 18, s["badge"].strip().upper(), _font(u * 24, weight=700), WHITE, u * 6)
    return c


SERIF_FONTS = [                                        # textes du journal : une police à empattements du système
    "C:/Windows/Fonts/georgiab.ttf", "C:/Windows/Fonts/timesbd.ttf",
    "/System/Library/Fonts/Supplemental/Georgia Bold.ttf", "/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", "/usr/share/fonts/TTF/DejaVuSerif-Bold.ttf",
]
GOTHIC_FONTS = [                                       # nom du journal en lettres gothiques (aucune n'est livrée avec FilCutPush)
    "C:/Windows/Fonts/OLDENGL.TTF", "/Library/Fonts/Old English Text MT.ttf",
    "/usr/share/fonts/truetype/unifraktur/UnifrakturMaguntia.ttf", "/usr/share/fonts/truetype/unifraktur/UnifrakturCook.ttf",
]
_GOTHIC_HINTS = ("fraktur", "blackletter", "oldengl", "old english", "gothique", "cloister", "engravers")


def _serif_font() -> str:
    return next((p for p in SERIF_FONTS if Path(p).is_file()), M.TITLE_FONT)


def _gothic_font() -> str:
    """Lettres gothiques (« The Boston Post ») : une police du dossier fonts/ (UnifrakturMaguntia…) ou du système
    (Old English Text MT, livrée avec Office), sinon une police à empattements."""
    for f in M.list_fonts():
        if any(h in f.lower() for h in _GOTHIC_HINTS):
            return f
    return next((p for p in GOTHIC_FONTS if Path(p).is_file()), _serif_font())


def _clipping(s, u, w, h, photo) -> Image.Image:
    """Coupure de journal jaunie : nom du journal en gothique, gros titre, sous-titre, photo grise, colonnes de texte,
    bord bas déchiré."""
    w, h = max(8, int(w)), max(8, int(h))
    paper, ink = (234, 224, 198), (28, 24, 20)
    card = Image.new("RGBA", (w, h), paper + (255,))
    M._shade(card, _noise(w, h, 16, 7).point(lambda a: max(0, a - 120)), (140, 110, 70))
    M._vignette(card, 0.3)
    d = ImageDraw.Draw(card)
    m = w * 0.06
    name = s["label_b"].strip() or "The Daily News"
    f = _fit_font(name, w - 2 * m, u * 70, _gothic_font(), max_h=h * 0.12)
    y = m * 0.7 - f.getbbox("H", anchor="ls")[1]
    d.text((w / 2, y), name, font=f, fill=ink, anchor="ms")
    y += u * 9
    d.line((m, y, w - m, y), fill=ink, width=max(1, int(u * 3)))
    d.line((m, y + u * 6, w - m, y + u * 6), fill=ink, width=max(1, int(u * 1.5)))
    y += u * 16
    if s["bandeau"].strip():
        _t, y = M._text(card, s["bandeau"], (m, y, w - m, y + h * 0.34), font=M.TITLE_FONT, start=u * 70,
                        accent="#8B1A1A", color=ink, align="left", valign="top", max_lines=3, pitch_k=1.08)
        y += u * 8
    if s["label_a"].strip():                              # sous-titre en petites capitales à empattements
        sub = s["label_a"].strip().upper()
        fs = _fit_font(sub, w - 2 * m, u * 20, _serif_font())
        cap = -fs.getbbox("H", anchor="ls")[1]
        d.text((m, y + cap), sub, font=fs, fill=(60, 52, 44), anchor="ls")
        y += cap + u * 8
        d.line((m, y, w - m, y), fill=(60, 52, 44), width=max(1, int(u)))
        y += u * 8
    col = (w - 2 * m - u * 12) / 2
    pw, ph = int(col), int(h * 0.9 - y)
    if ph > u * 30:
        g = ImageEnhance.Contrast(ImageOps.grayscale(_photo(photo, None, pw, ph).convert("RGB"))).enhance(1.3)
        card.alpha_composite(ImageOps.colorize(g, black=(40, 34, 28), white=paper).convert("RGBA"), (int(w - m - pw), int(y)))
    _text_lines(d, m, y, m + col, h * 0.93, u, (125, 114, 98), 3)
    rng = np.random.default_rng(11)                       # bord bas déchiré
    pts, x = [(0, 0), (w, 0)], float(w)
    while x > 0:
        pts.append((x, h - rng.uniform(0, u * 14)))
        x -= rng.uniform(u * 6, u * 16)
    pts.append((0, h - rng.uniform(0, u * 14)))
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).polygon(pts, fill=255)
    card.putalpha(mask)
    return card


def _archive_photo(s, u, im, face, w, caption) -> Image.Image:
    """Photo d'archive sépia dans un cadre blanc, légende manuscrite dessous."""
    w = max(16, int(w))
    b = max(2, int(w * 0.05))
    pw = w - 2 * b
    ph = int(pw * 0.7)
    h = b + ph + (int(w * 0.3) if caption.strip() else b * 3)
    card = Image.new("RGBA", (w, h), (248, 245, 236, 255))
    card.alpha_composite(_duo(_photo(im, face, pw, ph), (35, 24, 16), (240, 220, 185), 0.7), (b, b))
    if caption.strip():
        M._text(card, caption, (b, b + ph + b * 0.4, w - b, h - b * 0.6), font=_script_font(s), start=u * 40,
                accent=s["accent"], hl_ink="#B71C1C", color=(40, 30, 24), max_lines=3, pitch_k=1.25, upper=False)
    return card


def _postit(s, u, w, h) -> Image.Image:
    """Post-it crème scotché, texte manuscrit (« · » ou « / » = à la ligne)."""
    w, h = max(16, int(w)), max(16, int(h))
    t = int(u * 14)
    img = Image.new("RGBA", (w, h + t), (0, 0, 0, 0))
    note = Image.new("RGBA", (w, h), (247, 238, 200, 255))
    M._shade(note, M._ramp(w, h, [(0, 0), (0.7, 0), (1, 0.14)], "y"), (120, 90, 40))
    text = re.sub(r"\s*·\s*|\s+/\s+", "\n", s["badge"].strip())
    M._text(note, text, (w * 0.08, h * 0.1, w * 0.92, h * 0.92), font=_script_font(s), start=u * 64,
            accent=s["accent"], hl_ink="#B71C1C", color=(35, 28, 22), max_lines=3, pitch_k=1.2, upper=False)
    img.alpha_composite(note, (0, t))
    ImageDraw.Draw(img).rectangle((w * 0.32, 0, w * 0.68, t * 2.2), fill=(255, 255, 250, 150))   # scotch
    return img


_SPLIT_WORDS = {"qui", "que", "qu", "dont", "où", "ou", "quand", "après", "avant", "pour", "avec", "sans", "mais",
                "car", "parce", "lorsque", "pendant", "contre", "who", "that", "which", "when", "after", "before"}


def _split_title(text: str) -> tuple[str, str]:
    """Coupe le texte du bandeau en deux lignes : au retour à la ligne s'il y en a un, sinon devant « qui », « que »,
    « dont »… (ou après une virgule) le plus près du milieu, sinon là où les deux lignes sont les plus égales."""
    text = text.strip()
    if "\n" in text:
        a, b = text.split("\n", 1)
        return a.strip(), " ".join(b.split())
    words = text.split()
    if len(words) < 3:
        return text, ""
    total = len(text)

    def cut(i):
        return " ".join(words[:i]), " ".join(words[i:])

    def gap(i):
        return abs(len(cut(i)[0]) - total * 0.45)

    near = [i for i in range(2, len(words) - 1)
            if (re.split(r"['’]", words[i].lower())[0] in _SPLIT_WORDS or words[i - 1].endswith(","))
            and 0.3 * total <= len(cut(i)[0]) <= 0.7 * total]
    return cut(min(near or range(1, len(words)), key=gap))


def _brush(w: float, h: float, u: float, fill, seed: int) -> Image.Image:
    """Aplat façon coup de pinceau : bords haut et bas irréguliers, bouts effilochés."""
    w, h = max(8, int(w)), max(8, int(h))
    rng = np.random.default_rng(seed)
    n = max(8, int(w / (u * 30)))
    top = [(x, rng.uniform(0, h * 0.08)) for x in np.linspace(0, w, n)]
    bot = [(x, h - rng.uniform(0, h * 0.08)) for x in np.linspace(w, 0, n)]
    left = [(rng.uniform(0, u * 26), y) for y in np.linspace(h * 0.9, h * 0.1, 6)]
    right = [(w - rng.uniform(0, u * 26), y) for y in np.linspace(h * 0.1, h * 0.9, 6)]
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.polygon(top[1:-1] + right + bot[1:-1] + left, fill=fill)
    for _i in range(int(h / (u * 9))):                    # traînées du pinceau, un peu plus claires
        y = rng.uniform(h * 0.1, h * 0.9)
        x0 = rng.uniform(0, w * 0.3)
        d.line((x0, y, x0 + rng.uniform(w * 0.3, w * 0.7), y), fill=tuple(min(255, k + 14) for k in fill[:3]) + (fill[3],),
               width=max(1, int(u * 1.5)))
    a = img.getchannel("A").filter(ImageFilter.GaussianBlur(max(1, u * 1.2)))
    img.putalpha(a)
    return img


def _ruban(s, u, text, w, h) -> Image.Image:
    """Bandeau de la couleur du badge (coup de pinceau, bord bas plus sombre), texte blanc sur deux lignes, la
    première plus grande."""
    w, h = max(16, int(w)), max(16, int(h))
    col = M._rgb(s["badge_color"])
    img = _brush(w, h, u, tuple(int(k * 0.55) for k in col) + (255,), 5)
    img.alpha_composite(_brush(w, h - u * 7, u, col + (255,), 5))
    top, bot = _split_title(text)
    x0, x1, y0, y1 = w * 0.05, w * 0.95, h * 0.07, h - u * 7 - h * 0.07
    if bot:
        mid = y0 + (y1 - y0) * 0.55
        M._text(img, top, (x0, y0, x1, mid), font=s["police"], start=u * 200, accent=s["accent"], stroke=u * 2,
                shadow=u * 3, max_lines=1, pitch_k=1.0)
        M._text(img, bot, (x0, mid + u * 2, x1, y1), font=s["police"], start=u * 160, accent=s["accent"],
                stroke=u * 2, shadow=u * 3, max_lines=1, pitch_k=1.0)
    else:
        M._text(img, top, (x0, y0, x1, y1), font=s["police"], start=u * 200, accent=s["accent"], stroke=u * 2,
                shadow=u * 3, max_lines=2, pitch_k=1.05)
    return img


def _mix(a, b, k: float) -> tuple:
    return tuple(int(x + (y - x) * k) for x, y in zip(a, b, strict=True))


def _giant_word(s, u, text, bw, bh) -> Image.Image:
    """Mot géant : dégradé de l'accent (jaune) vers l'orange, gros contour noir, ombre, trait rouge dessous."""
    bw, bh, pad = int(bw), int(bh), int(u * 40)
    size = (bw + 2 * pad, bh + 2 * pad + int(u * 30))
    box = (pad, pad, pad + bw, pad + bh)
    acc = M._rgb(s["accent"])
    layer = Image.new("RGBA", size, (0, 0, 0, 0))
    kw = {"font": s["police"], "start": u * 420, "accent": s["accent"], "max_lines": 1, "pitch_k": 1.0}
    M._text(layer, text, box, color=acc, stroke=u * 12, shadow=u * 10, **kw)
    fill = Image.new("RGBA", size, (0, 0, 0, 0))          # forme des lettres seules (sans contour) : le dégradé
    M._text(fill, text, box, color=WHITE, **kw)
    bb = fill.getchannel("A").getbbox()
    if not bb:
        return layer
    grad = _gradient(size[0], bb[3] - bb[1], _mix(acc, WHITE, 0.25), _mix(acc, (235, 95, 0), 0.6))
    full = Image.new("RGBA", size, (0, 0, 0, 0))
    full.paste(grad, (0, bb[1]))
    layer.paste(full, (0, 0), fill.getchannel("A"))
    d = ImageDraw.Draw(layer)                             # trait rouge, plus épais au milieu
    col = M._rgb(s["badge_color"])
    y = bb[3] + u * 16
    pts_t, pts_b = [], []
    for t in np.linspace(0, 1, 24):
        x = bb[0] - u * 6 + (bb[2] - bb[0] + u * 16) * t
        yy = y - u * 8 * t + u * 4 * math.sin(math.pi * t)
        th = u * 3 + u * 9 * math.sin(math.pi * t)
        pts_t.append((x, yy - th / 2))
        pts_b.append((x, yy + th / 2))
    d.polygon(pts_t + pts_b[::-1], fill=col, outline=BLACK, width=max(1, int(u * 2)))
    return layer


def _fait_divers(s, W, H, u, srcs):
    im, face = M._pick(srcs, 0)
    if M._has_alpha(im) and s.get("_behind"):
        im = s["_behind"][0]
    if len(srcs) > 1:
        arch, af = M._pick(srcs, 1)
    else:                                                 # une seule image : un morceau de la scène
        arch, af = _part(_flat(im), (0.5, 0.45, 1, 1)), None
    tall, v, mir = H > W * 1.2, H >= W * 0.95, s["miroir"]
    # cadrage large : la personne et la scène autour (le visage ne prend qu'une petite part de la hauteur)
    fx, fy, frac = (0.4, 0.27, 0.13) if tall else ((0.4, 0.28, 0.16) if v else (0.44, 0.32, 0.22))
    c = _full(_flat(im), face, W, H, 1 - fx if mir else fx, fy, frac)
    c = ImageEnhance.Contrast(_duo(c, (30, 18, 8), (255, 226, 176), 0.68).convert("RGB")).enhance(1.1).convert("RGBA")
    M._vignette(c, 0.55)
    M._shade(c, M._ramp(W, H, [(0, 0), (0.5, 0.08), (1, 0.4)], "y"))
    # (x, y, largeur, hauteur) en parts de W et H ; angles en degrés
    if tall:
        L = {"news": (0.47, 0.015, 0.5, 0.27, 4), "band": (-0.03, 0.505, 1.06, 0.125, 3),
             "giant": (0.03, 0.605, 0.94, 0.165, 3), "pola": (0.03, 0.785, 0.36, 3),
             "arrow": ((0.54, 0.78), (0.35, 0.818), (0.5, 0.818)), "note": (0.6, 0.85, 0.36, 0.12, -4)}
    elif v:
        L = {"news": (0.55, 0.02, 0.42, 0.37, 4), "band": (-0.03, 0.41, 1.06, 0.145, 3),
             "giant": (0.04, 0.535, 0.92, 0.185, 3), "pola": (0.03, 0.74, 0.24, 3),
             "arrow": ((0.43, 0.745), (0.27, 0.79), (0.4, 0.795)), "note": (0.66, 0.79, 0.3, 0.17, -4)}
    else:
        L = {"news": (0.66, 0.03, 0.31, 0.5, 4), "band": (-0.03, 0.43, 0.72, 0.25, 3),
             "giant": (0.02, 0.66, 0.64, 0.27, 3), "pola": (0.74, 0.55, 0.22, -4),
             "arrow": ((0.665, 0.93), (0.755, 0.72), (0.68, 0.76)), "note": (0.02, 0.04, 0.17, 0.2, -5)}

    def X(fx, fw=0.0):                                    # abscisse à gauche, retournée en miroir
        return W * (1 - fx - fw) if mir else W * fx

    def A(a):
        return -a if mir else a

    def put(img, x, y, fw, fh, a, shadow=0.0):           # centré sur la place prévue, après rotation
        img = img.rotate(A(a), Image.BICUBIC, expand=True)
        M._paste(c, img, X(x, fw) + W * fw / 2 - img.width / 2, H * (y + fh / 2) - img.height / 2, shadow=shadow)

    x, y, fw, fh, a = L["news"]
    news = _clipping(s, u, W * fw, H * fh, im).rotate(A(a), Image.BICUBIC, expand=True)
    M._paste(c, news, X(x, fw), H * y, shadow=u * 10)
    ruban, geant = s["titre"].strip(), ""
    m = re.match(r"^(.*?)\s*\*([^*]+)\*\s*$", ruban, re.S)       # le dernier *mot* du titre passe en géant
    if m:
        ruban, geant = m.group(1).strip(), m.group(2).strip()
    bx, by, bfw, bfh, ba = L["band"]
    gx, gy, gfw, gfh, ga = L["giant"]
    if ruban or geant:                                    # aplat noir au pinceau derrière le titre
        top = by + bfh * 0.45 if ruban else gy
        put(_brush(W * bfw * 0.97, H * (gy + gfh + 0.02 - top), u, (14, 10, 8, 235), 9), bx + bfw * 0.015, top,
            bfw * 0.97, gy + gfh + 0.02 - top, ba)
    if ruban:
        put(_ruban(s, u, ruban, W * bfw, H * bfh), bx, by, bfw, bfh, ba, u * 8)
    if geant:
        g = _giant_word(s, u, geant, W * gfw, H * gfh).rotate(A(ga), Image.BICUBIC, expand=True)
        cx, cy = X(gx, gfw) + W * gfw / 2, H * (gy + gfh / 2) + u * 15     # le calque a 30 px de plus en bas
        M._paste(c, g, cx - g.width / 2, cy - g.height / 2)
    x, y, fw, a = L["pola"]
    pola = _archive_photo(s, u, arch, af, W * fw, s["bandeau_label"]).rotate(A(a), Image.BICUBIC, expand=True)
    M._paste(c, pola, X(x, fw), H * y, shadow=u * 10)
    p0, p1, ctrl = ((W - W * px if mir else W * px, H * py) for px, py in L["arrow"])
    _curved_arrow(c, p0, p1, ctrl, u * 0.85)
    if s["badge"].strip():
        x, y, fw, fh, a = L["note"]
        note = _postit(s, u, W * fw, H * fh).rotate(A(a), Image.BICUBIC, expand=True)
        M._paste(c, note, X(x, fw), H * y, shadow=u * 8)
    return c


RENDERERS = {
    "question": _question, "zoom": _zoom, "cercle_rouge": _cercle_rouge, "meme": _meme, "prix_choc": _prix_choc,
    "reaction_ecran": _reaction_ecran, "chrono": _chrono, "journal": _journal, "documentaire": _documentaire,
    "enquete": _enquete, "chiffre_geant": _chiffre_geant, "interview": _interview, "business": _business,
    "crypto": _crypto, "tech": _tech, "unboxing": _unboxing, "checklist": _checklist, "code": _code,
    "tableau_noir": _tableau_noir, "espace": _espace, "carte_postale": _carte_postale, "sport": _sport,
    "beaute": _beaute, "magazine": _magazine, "musique": _musique, "retro": _retro, "tier_list": _tier_list,
    "boss": _boss, "bicolore": _bicolore, "calme": _calme,
    "pop": _pop_cadre, "debat": _debat, "visite": _visite, "motivation": _motivation, "blog": _blog,
    "moodboard": _moodboard, "affiche": _affiche, "manuscrit": _manuscrit, "fait_divers": _fait_divers,
}

# Importé en dernier : core/miniature.py importe ce module à sa fin (les outils de dessin sont alors définis).
from . import miniature as M  # noqa: E402
