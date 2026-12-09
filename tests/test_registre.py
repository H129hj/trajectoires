"""Le registre ne se réécrit jamais : chaque fichier garde l'empreinte publiée le jour du scellement."""
import hashlib

import pytest

from trajectoires.chemins import REGISTRY

SCEAUX = {
    "prereg_2026-12-09.json": "2c4022b473372853255dccf70be295ee69998a62d45a7a627731ccdd888bdc4d",
    "apophis_2029_scelle.json": "3d349597867c9ec2035dce0124bc782251912f93eef8b25a0af03f134ea5f2d4",
    "prereg_iter4_2026-12-09.json": "a7b8f4469747dd79e711766ca04e832ffa431cea9d68de6a17c729abfca055c8",
    "verdict_O3_2026-12-09.json": "9337edacb3a3f96c66ce6e6ee71bdc053eaae37a09e2aa9f47a5d80d977a38ae",
}


@pytest.mark.parametrize("nom,empreinte", SCEAUX.items())
def test_empreinte(nom, empreinte):
    assert hashlib.sha256((REGISTRY / nom).read_bytes()).hexdigest() == empreinte
