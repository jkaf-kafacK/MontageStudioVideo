"""Styles de texte tout prêts de la bibliothèque de l'éditeur (police, couleurs, contour, ombre, bandeau,
majuscules, animation d'entrée). Appliquer un style copie ses valeurs dans le texte : tout reste modifiable.

Les polices viennent du dossier « fonts » (licences libres OFL / Apache, fichiers LICENSE à côté).
Les noms (clés) sont en français et traduits à l'affichage.
"""
from __future__ import annotations

from .i18n import _

_BASE = {"font": "Montserrat.ttf", "color": "#FFFFFF", "stroke_color": "#000000", "stroke_width": 6, "shadow": True,
         "box": False, "box_color": "#000000", "uppercase": False}

STYLES: dict[str, dict] = {
    "classique": {"animation": "montée"},
    "titre choc": {"font": "Anton-Regular.ttf", "color": "#FFD60A", "stroke_width": 10, "uppercase": True,
                   "size": 110, "animation": "zoom"},
    "sous-titre réseaux": {"stroke_width": 9, "uppercase": True, "size": 72, "animation": "pulsation"},
    "bandeau noir": {"stroke_width": 0, "shadow": False, "box": True, "animation": "montée"},
    "bandeau jaune": {"color": "#111111", "stroke_width": 0, "shadow": False, "box": True, "box_color": "#FFD60A",
                      "uppercase": True, "animation": "révélation douce"},
    "alerte info": {"font": "BebasNeue-Regular.ttf", "stroke_width": 0, "shadow": False, "box": True,
                    "box_color": "#EF4444", "uppercase": True, "size": 96, "animation": "flash"},
    "néon": {"font": "RussoOne-Regular.ttf", "color": "#5EEAD4", "stroke_color": "#7C3AED", "stroke_width": 5,
             "shadow": False, "animation": "flash"},
    "bande dessinée": {"font": "Bangers-Regular.ttf", "stroke_width": 9, "uppercase": True, "size": 100,
                       "animation": "rebond"},
    "manuscrit": {"font": "Caveat.ttf", "stroke_width": 0, "size": 96, "animation": "fondu"},
    "marqueur": {"font": "PermanentMarker-Regular.ttf", "color": "#FBBF24", "stroke_width": 5, "animation": "balancement"},
    "élégant": {"font": "PlayfairDisplay.ttf", "stroke_width": 0, "size": 88, "animation": "révélation douce"},
    "cinéma": {"font": "BebasNeue-Regular.ttf", "stroke_width": 0, "uppercase": True, "size": 110, "animation": "fondu"},
    "rétro jeu vidéo": {"font": "PressStart2P-Regular.ttf", "color": "#FBBF24", "stroke_color": "#1E1B4B",
                        "stroke_width": 6, "size": 52, "animation": "flash"},
    "gothique": {"font": "UnifrakturMaguntia-Book.ttf", "stroke_width": 4, "size": 96, "animation": "fondu"},
    "minimal": {"font": "Inter.ttf", "stroke_width": 0, "shadow": False, "size": 64, "animation": "fondu"},
}


def style(name: str) -> dict:
    """Valeurs complètes d'un style (KeyError si inconnu)."""
    return {**_BASE, **STYLES[name]}


def presets() -> list[dict]:
    """Styles pour l'éditeur : identifiant, nom traduit et valeurs."""
    return [{"id": k, "label": _(k), **style(k)} for k in STYLES]
