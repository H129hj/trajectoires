"""Région admissible : lié au Soleil et pas satellite de la Terre."""
import json

import numpy as np

from trajectoires.chemins import PROCESSED
from trajectoires.corps_neuf import admissible


def test_apophis_admissible():
    e = json.load(open(PROCESSED / "etat_2462000.json"))
    assert admissible(np.array([e["x"]]), e["t0"])[0]


def test_vitesse_excessive_non_liee():
    e = json.load(open(PROCESSED / "etat_2462000.json"))
    x = np.array(e["x"])
    x[3:] *= 3.0  # trois fois la vitesse : énergie héliocentrique positive
    assert not admissible(x[None, :], e["t0"])[0]
