"""Les chiffres publiés se rejouent : chaque étape relancée réécrit sa sortie, identique au dernier chiffre près.

Une sortie JSON est comparée nombre par nombre à 1e-9 relatif : l'arithmétique flottante diffère d'une
plateforme à l'autre (macOS et Linux de la CI) au dernier chiffre, sans changer aucun résultat publié.
Une sortie texte reste comparée à l'octet près.
Pour l'étape Galois, `n_types` (nombre de types de cycles vus par Dedekind) est diagnostique : il dépend de
l'arrondi à 12 chiffres des coefficients, qui peut basculer d'une plateforme à l'autre. Ce qui est publié
(irréductibilité, S₈, racines) est comparé.
"""
import json
import math
import subprocess
import sys

import pytest

from trajectoires.chemins import RACINE, RESULTS


DIAGNOSTIQUES = {"n_types"}


def differences(a, b, chemin="", rtol=1e-9):
    if isinstance(a, dict):
        return [d for k in a.keys() | b.keys() if k not in DIAGNOSTIQUES for d in differences(a.get(k), b.get(k), f"{chemin}.{k}", rtol)]
    if isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        return [d for i, (x, y) in enumerate(zip(a, b)) for d in differences(x, y, f"{chemin}[{i}]", rtol)]
    return [] if egaux(a, b, rtol) else [f"{chemin}: {a!r} contre {b!r}"]


def egaux(a, b, rtol=1e-9):
    if isinstance(a, float) or isinstance(b, float):
        return math.isclose(a, b, rel_tol=rtol, abs_tol=1e-12)
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(egaux(a[k], b[k], rtol) for k in a)
    if isinstance(a, list):
        return len(a) == len(b) and all(egaux(x, y, rtol) for x, y in zip(a, b))
    return a == b


@pytest.mark.lent
@pytest.mark.parametrize("etape,sortie", [("11_plan_b.py", "planb-sortie.txt"), ("09_galois.py", "galois_resultats.json")])
def test_etape_identique(etape, sortie):
    avant = (RESULTS / sortie).read_bytes()
    subprocess.run([sys.executable, str(RACINE / "pipeline" / etape)], check=True, capture_output=True)
    apres = (RESULTS / sortie).read_bytes()
    (RESULTS / sortie).write_bytes(avant)  # la sortie versionnée reste celle du dépôt
    if sortie.endswith(".json"):
        d = differences(json.loads(apres), json.loads(avant))
        assert not d, "\n".join(d[:20])
    else:
        assert apres == avant
