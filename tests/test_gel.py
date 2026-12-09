"""Gel du code : un script ou un module nommé dans le registre ne change pas sans un nouveau sceau.

Chaque fichier cité avec son empreinte dans registry/ doit avoir aujourd'hui l'une des empreintes scellées pour lui
(le préenregistrement, ou un correctif ou additif ajouté ensuite). Les trois modules du cœur n'ont qu'une empreinte
permise : ils ne bougent jamais.
"""
import hashlib
import json
import re

import pytest

from trajectoires.chemins import RACINE, REGISTRY

COEUR = ("src/trajectoires/corps_neuf.py", "src/trajectoires/orbite.py", "src/trajectoires/yarkovsky.py")
MOTIFS = (re.compile(r'"((?:pipeline|src)/[\w/.]+\.py)"\s*:\s*"([0-9a-f]{64})"'),
          re.compile(r'((?:pipeline|src)/[\w/.]+\.py), sha256 ([0-9a-f]{64})'))


def sceaux():
    vus = {}
    for f in sorted(REGISTRY.glob("*.json")):
        texte = f.read_text()
        json.loads(texte)  # un fichier du registre illisible doit casser le test, pas passer en silence
        for motif in MOTIFS:
            for chemin, empreinte in motif.findall(texte):
                vus.setdefault(chemin, set()).add(empreinte)
    return vus


SCEAUX = sceaux()


def test_registre_cite_des_fichiers():
    assert len(SCEAUX) >= 10, "le motif ne trouve plus les empreintes : le test ne vérifierait plus rien"


@pytest.mark.parametrize("chemin", sorted(SCEAUX))
def test_fichier_scelle(chemin):
    f = RACINE / chemin
    assert f.exists(), f"{chemin} est scellé mais a disparu"
    assert hashlib.sha256(f.read_bytes()).hexdigest() in SCEAUX[chemin], f"{chemin} a changé sans nouveau sceau"


@pytest.mark.parametrize("chemin", COEUR)
def test_coeur_une_seule_empreinte(chemin):
    assert len(SCEAUX[chemin]) == 1, f"{chemin} a été scellé sous plusieurs versions"
