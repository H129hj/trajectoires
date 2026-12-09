"""Thermomètre : si la vérité est tirée de la même loi que le nuage, son rang est uniforme sur [0, 1]."""
import numpy as np

from trajectoires.corps_neuf import rang_noyau


def _nuage(rng, n, sig):
    x = rng.normal(0, sig, n)
    y = rng.normal(0, sig * 0.2, n)
    v = np.stack([np.ones(n), x, y], -1)
    return v / np.linalg.norm(v, axis=1)[:, None]


def test_rang_uniforme():
    rng = np.random.default_rng(3)
    rangs = []
    for _ in range(200):
        U = _nuage(rng, 401, 3e-4)
        rangs.append(rang_noyau(U[1:], U[0]))
    r = np.array(rangs)
    assert 0.38 <= np.mean(r <= 0.5) <= 0.62
    assert 0.89 <= np.mean(r <= 0.95) <= 0.99
