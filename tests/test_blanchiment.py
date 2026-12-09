"""Le blanchiment par bloc donne exactement le χ² généralisé rᵀC⁻¹r, avec C = σ²I + b²11ᵀ par bloc station-nuit."""
import numpy as np

from trajectoires.corps_neuf5 import blanchit, coefs


def test_chi2_generalise():
    rng = np.random.default_rng(1)
    nuit = [(2460000.2 + 0.01 * i, 0, 0, 0, st) for i, st in enumerate(["F51"] * 4 + ["G96"] * 3 + ["F51"] * 2)]
    nuit[-1] = (2460001.3, 0, 0, 0, "F51")                       # autre nuit : autre bloc
    sig, b = 0.5, 0.206
    co, num = coefs(nuit, sig, b)
    E = rng.normal(size=(3, len(nuit), 2))
    chi_w = (blanchit(E, co, num) ** 2).sum((1, 2)) / sig**2
    C = sig**2 * np.eye(len(nuit))
    for k in np.unique(num):
        ix = np.where(num == k)[0]
        C[np.ix_(ix, ix)] += b**2
    Ci = np.linalg.inv(C)
    ref = np.array([sum(E[j, :, q] @ Ci @ E[j, :, q] for q in range(2)) for j in range(3)])
    assert np.allclose(chi_w, ref)
