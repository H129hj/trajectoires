"""L'orbite de départ par Gauss converge là où le départ d'une solution de 3 h divergeait (2025 UF10, arc de 4 jours)."""
import json

import numpy as np
import pytest

from trajectoires.chemins import RAW


@pytest.mark.lent
def test_uf10_converge():
    from trajectoires import corps_neuf as c
    from trajectoires.initial import orbite_initiale
    if not (RAW / 'obs_2025_UF10.json').exists():
        pytest.skip('observations de 2025 UF10 absentes')
    o, R = c.obs_objet('2025 UF10')
    t = np.array([x[1] for x in o])
    idx = np.where(t <= t[0] + 4)[0]
    t0, x, rms = orbite_initiale([o[i] for i in idx], R[idx])
    assert rms < 1.0, rms
