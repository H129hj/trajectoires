"""Les chiffres publiés se rejouent : chaque étape relancée réécrit sa sortie à l'identique."""
import subprocess
import sys

import pytest

from trajectoires.chemins import RACINE, RESULTS


@pytest.mark.lent
@pytest.mark.parametrize("etape,sortie", [("11_plan_b.py", "planb-sortie.txt"), ("09_galois.py", "galois_resultats.json")])
def test_etape_identique(etape, sortie):
    avant = (RESULTS / sortie).read_bytes()
    subprocess.run([sys.executable, str(RACINE / "pipeline" / etape)], check=True, capture_output=True)
    assert (RESULTS / sortie).read_bytes() == avant
