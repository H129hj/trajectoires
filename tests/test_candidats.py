"""Tests rapides des candidats du tournoi (src/trajectoires/candidats.py) : outils vérifiés sur des cas dont on connaît la réponse."""
import math

import numpy as np

from trajectoires import candidats as K
from trajectoires.corps_neuf import rang_noyau


# ---------- ligne de variations sur un cas jouet : la vallée du χ² est une parabole ----------
S_FIN, L_FAIBLE, COURBURE = 0.01, 1.0, 0.1


def _jouet(z):
    """Deux mesures de deux paramètres : l'une fixe z1 − 0,1·z0² à 0,01 près (vallée courbe), l'autre z0 à 1 près."""
    c = np.array([(z[1] - COURBURE * z[0] ** 2) / S_FIN, z[0] / L_FAIBLE])
    J = np.array([[-2 * COURBURE * z[0] / S_FIN, 1 / S_FIN], [1 / L_FAIBLE, 0.0]])
    return -c, J        # r = O − C avec O = 0 ; J = ∂C/∂z


def test_lov_suit_la_vallee_courbe():
    s, Z, chi2 = K.ligne_de_variations(np.zeros(2), _jouet, 1.0, s_max=3.0, n_par_cote=30)
    assert len(s) == 61 and np.all(np.diff(s) > 0) and s[0] < -2.9 and s[-1] > 2.9
    ecart_vallee = np.abs(Z[:, 1] - COURBURE * Z[:, 0] ** 2)
    assert ecart_vallee.max() < 1e-3                       # tous les nœuds sont dans la vallée
    droite = np.abs(COURBURE * Z[:, 0] ** 2).max()         # une ligne droite le long de la direction faible s'en écarte de ≈ 0,9
    assert droite > 0.7
    assert np.all(np.diff(Z[:, 0]) > 0)                    # la direction ne se retourne jamais


def test_lov_tirage_suit_la_densite():
    s, Z, chi2 = K.ligne_de_variations(np.zeros(2), _jouet, 1.0, s_max=3.0, n_par_cote=30)
    T = K.tire_sur_lov(s, Z, chi2, 1.0, 4000, np.random.default_rng(1))
    assert abs(T[:, 0].mean()) < 0.1
    assert 0.85 < T[:, 0].std() < 1.1                      # N(0, 1) tronquée à ±3
    assert np.abs(T[:, 1] - COURBURE * T[:, 0] ** 2).max() < 2e-3


# ---------- CR3 : exact sur une régression linéaire (jackknife par refonte) ----------
def _regression(rng, G=12, par_bloc=4, p=6):
    n = G * par_bloc
    X = rng.normal(size=(n, 2, p))
    beta = rng.normal(size=p)
    bloc = np.repeat(np.arange(G), par_bloc)
    y = X @ beta + (rng.normal(size=G)[bloc])[:, None] * np.array([1.0, 0.5]) + 0.3 * rng.normal(size=(n, 2))
    blocs = [np.where(bloc == g)[0] for g in range(G)]
    return X, y, blocs


def test_cr3_egale_le_jackknife_par_refonte():
    rng = np.random.default_rng(7)
    X, y, blocs = _regression(rng)
    Xp, yp = X.reshape(-1, 6), y.ravel()
    A = np.linalg.inv(Xp.T @ Xp)
    b = A @ Xp.T @ yp
    r = (y - X @ b)                                         # (n, 2)
    G = len(blocs)
    jack = []
    for ix in blocs:
        garde = np.setdiff1d(np.arange(len(X)), ix)
        bg = np.linalg.lstsq(X[garde].reshape(-1, 6), y[garde].ravel(), rcond=None)[0]
        jack.append(bg - b)
    attendu = (G - 1) / G * sum(np.outer(d, d) for d in jack)
    obtenu = K.covariance_cr3(X, r, blocs, A)
    assert np.allclose(obtenu, attendu, rtol=1e-6, atol=1e-12)


def test_estimateurs_de_blocs_retrouvent_la_formelle_sans_correlation():
    rng = np.random.default_rng(11)
    n = 400
    X = rng.normal(size=(n, 2, 6)); beta = rng.normal(size=6); sig = 0.7
    y = X @ beta + sig * rng.normal(size=(n, 2))
    Xp = X.reshape(-1, 6); A = np.linalg.inv(Xp.T @ Xp)
    b = A @ Xp.T @ y.ravel(); r = y - X @ b
    blocs = [np.array([i]) for i in range(n)]              # un bloc par mesure : aucune corrélation exploitée
    formelle = A * (r ** 2).sum() / (2 * n - 6)
    for V in (K.covariance_cr0(X, r, blocs, A), K.covariance_cr3(X, r, blocs, A)):
        assert 0.7 < np.trace(V) / np.trace(formelle) < 1.4
    Vb, part = K.covariance_bootstrap_blocs(X, r, blocs, 400, np.random.default_rng(2))
    assert part > 0.9 and 0.7 < np.trace(Vb) / np.trace(formelle) < 1.4


def test_cr0_et_cr3_voient_la_correlation_dans_un_bloc():
    rng = np.random.default_rng(5)
    G, m = 30, 6
    n = G * m
    X = rng.normal(size=(n, 2, 6)); beta = rng.normal(size=6)
    X[..., 0] = 1.0 + 0.1 * X[..., 0]                      # une constante : le décalage commun d'un bloc se répercute sur β0
    bloc = np.repeat(np.arange(G), m)
    y = X @ beta + 1.0 * rng.normal(size=G)[bloc][:, None] + 0.2 * rng.normal(size=(n, 2))
    Xp = X.reshape(-1, 6); A = np.linalg.inv(Xp.T @ Xp)
    b = A @ Xp.T @ y.ravel(); r = y - X @ b
    blocs = [np.where(bloc == g)[0] for g in range(G)]
    formelle = A * (r ** 2).sum() / (2 * n - 6)
    cr0, cr3 = K.covariance_cr0(X, r, blocs, A), K.covariance_cr3(X, r, blocs, A)
    assert cr0[0, 0] > 8 * formelle[0, 0]                  # la formelle ignore l'erreur commune du bloc, pas les sandwichs
    assert cr3[0, 0] > cr0[0, 0]                           # CR3 ≥ CR0 (correction de levier)


# ---------- couverture : si la vérité suit le modèle, le rang est uniforme ----------
def test_couverture_d_un_tirage_calibre():
    rng = np.random.default_rng(3)
    ra0, de0, sc, sv = 1.0, 0.3, 5.0, 1.0                  # nuage de 5″, bruit de vérité de 1″
    rangs = []
    for _ in range(300):
        ra = ra0 + rng.normal(0, sc / K.ARCS, 301) / math.cos(de0); de = de0 + rng.normal(0, 0.4 * sc / K.ARCS, 301)
        # la vérité vient de la loi prédictive : nuage + bruit de mesure, comme le suppose mesures_region
        vr = ra0 + rng.normal(0, sc / K.ARCS) / math.cos(de0) + rng.normal(0, sv / K.ARCS) / math.cos(de0)
        vd = de0 + rng.normal(0, 0.4 * sc / K.ARCS) + rng.normal(0, sv / K.ARCS)
        rangs.append(K.mesures_region(ra, de, vr, vd, rng, sv, avec_taille=False)['rang'])
    r = np.array(rangs)
    assert 0.40 <= np.mean(r <= 0.5) <= 0.60
    assert 0.90 <= np.mean(r <= 0.95) <= 0.99


def test_ellipse_calibree_couvre_a_95():
    rng = np.random.default_rng(4)
    J = rng.normal(size=(4000, 2, 6)); V = np.diag([2.0, 1.0, 0.5, 0.3, 0.2, 0.1]); sig = 0.5
    S = np.einsum('nij,jk,nlk->nil', J, V, J) + np.eye(2)[None] * sig ** 2
    r = np.array([np.linalg.cholesky(s) @ rng.normal(size=2) for s in S])
    d2, logdet = K.ellipse_stats(J, r, V, sig)
    assert abs(np.mean(d2 <= K.CHI2_95) - 0.95) < 0.015
    assert abs(np.mean(d2 <= K.CHI2_50) - 0.50) < 0.025
    assert np.all(np.isfinite(logdet))


def test_facteur_gonflement_retrouve_le_facteur():
    rng = np.random.default_rng(8)
    d2 = 4.0 * rng.chisquare(2, 20000)                      # une formelle trop étroite d'un facteur 2
    assert abs(K.facteur_gonflement(d2) - 2.0) < 0.06


def test_taille_de_region_d_un_nuage_gaussien():
    rng = np.random.default_rng(6)
    ra0, de0, sig = 2.0, -0.2, 3.0
    ra = ra0 + rng.normal(0, sig / K.ARCS, 800) / math.cos(de0); de = de0 + rng.normal(0, sig / K.ARCS, 800)
    r = K.rayon_region(K.vec(ra, de))
    attendu = math.sqrt(K.CHI2_95) * sig                    # disque de même aire que l'ellipse à 95 % : √5,99 · σ
    assert 0.8 * attendu < r < 1.3 * attendu


def test_holm_et_bootstrap_objets():
    aj = K.holm([0.01, 0.04, 0.03])
    assert np.allclose(aj, [0.03, 0.06, 0.06])             # Holm : (m − rang) · p, rendu monotone
    rng = np.random.default_rng(0)
    obj = np.repeat(np.arange(20), 3)
    v = np.repeat(rng.normal(5, 1, 20), 3)
    est, bas, haut, n_obj, n = K.ic_bootstrap_objets(v, obj, np.mean, 400, rng)
    assert bas < est < haut and n_obj == 20 and n == 60 and haut - bas < 1.2
