"""Chemins du dépôt, en un seul endroit.

RACINE vaut la racine du dépôt (deux niveaux au-dessus de ce fichier), ou la variable
d'environnement TRAJECTOIRES_RACINE si elle est posée.
"""
import os
from pathlib import Path

RACINE = Path(os.environ.get("TRAJECTOIRES_RACINE", Path(__file__).resolve().parents[2]))
RAW = RACINE / "data" / "raw"              # mesures brutes téléchargées, jamais modifiées à la main
EXTERNAL = RACINE / "data" / "external"    # éphémérides JPL (hors dépôt, `make data`)
INTERIM = RACINE / "data" / "interim"      # nuages de points .npy (hors dépôt, régénérables)
PROCESSED = RACINE / "data" / "processed"  # états ajustés (etat_*.json)
RESULTS = RACINE / "results"               # sorties de chaque étape du pipeline
REGISTRY = RACINE / "registry"             # préenregistrement et sceaux : jamais réécrits
CONFIGS = RACINE / "configs"               # paramètres de chaque expérience (un JSON par expérience, voir config.py)
