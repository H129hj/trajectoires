"""Candidats du tournoi des algorithmes d'orbite (pipeline/40_tournoi_orbites.py).

Module NEUF : il importe les modules scellés (corps_neuf, orbite, yarkovsky, initial) sans en modifier un octet.

Tâche A, une seule nuit : prédire une position et une région d'incertitude.
    extrapolation_lineaire, c.grand_cercle, ajuste_gauss (Gauss + corrections différentielles), covariance linéaire
    (ellipse), Monte-Carlo de VA tirés de cette covariance, ligne de variations (Milani 1999), puis la grille et le MCMC
    du dépôt, appelés tels quels depuis corps_neuf.

Tâche B, plusieurs nuits : cinq estimateurs de la covariance d'un même ajustement.
    covariance_formelle, covariance_cr0 (sandwich par blocs), covariance_cr3 (jackknife par bloc),
    covariance_bootstrap_blocs, et la formelle gonflée d'un facteur appris (facteur_gonflement).

Conventions : O − C en secondes d'arc dans le plan tangent (RA·cosδ, δ) ; J = ∂C/∂x (même signe que pipeline/28) ;
paramètres bruts x = (position UA, vitesse UA/j) ; échelle d'orbite z = (position, vitesse / k) avec k la constante de
Gauss, pour que position et vitesse soient commensurables dans la ligne de variations.
"""
import contextlib
import io
import math
import signal

import numpy as np

from . import corps_neuf as c
from . import initial, orbite
from . import yarkovsky as Y
from .orbite import ARCS, residus

CHI2_95 = 5.991464547107979     # quantile à 95 % d'un χ² à 2 degrés de liberté
CHI2_50 = 1.3862943611198906    # quantile à 50 %
K_GAUSS = 0.01720209895
ECHELLE = np.array([1.0, 1.0, 1.0, K_GAUSS, K_GAUSS, K_GAUSS])   # x = ECHELLE * z


class DelaiDepasse(Exception):
    pass


@contextlib.contextmanager
def silence():
    """Les ajustements de yarkovsky.ajuste7 impriment chaque itération : on les tait."""
    with contextlib.redirect_stdout(io.StringIO()):
        yield


@contextlib.contextmanager
def limite_temps(secondes):
    """Interrompt le bloc au bout de `secondes` (Unix, fil principal). Sans effet ailleurs."""
    def gestionnaire(signum, frame):
        raise DelaiDepasse(f'délai de {secondes} s dépassé')
    try:
        ancien = signal.signal(signal.SIGALRM, gestionnaire)
    except ValueError:      # pas le fil principal
        yield
        return
    signal.alarm(int(math.ceil(secondes)))
    try:
        yield
    finally:
        signal.alarm(0)
        signal.signal(signal.SIGALRM, ancien)


@contextlib.contextmanager
def adoucissement(eps):
    """Adoucissement gravitationnel EPS le temps du bloc (les nuages de VA l'exigent, voir corps_neuf)."""
    ancien, orbite.EPS = orbite.EPS, eps
    try:
        yield
    finally:
        orbite.EPS = ancien


# ----------------------------------------------------------------------------------------------------------------
# Géométrie du ciel
# ----------------------------------------------------------------------------------------------------------------
def vec(ra, de):
    return np.stack([np.cos(de) * np.cos(ra), np.cos(de) * np.sin(ra), np.sin(de)], -1)


def angle_arcsec(a, b):
    """Séparation angulaire (″) entre deux vecteurs unitaires (ou tableaux de vecteurs contre un vecteur)."""
    a = np.atleast_2d(a)
    cr = np.linalg.norm(np.cross(a, b), axis=-1)
    return np.degrees(np.arctan2(cr, a @ b)) * 3600


def extrapolation_lineaire(nuit, t):
    """Candidat 1 : α(t) et δ(t) sont des droites ajustées par moindres carrés sur la fenêtre ; rend le vecteur unitaire."""
    ts = np.array([o[1] for o in nuit])
    ra = np.unwrap(np.array([o[2] for o in nuit])); de = np.array([o[3] for o in nuit])
    A = np.vstack([np.ones_like(ts), ts - ts[0]]).T
    a0, a1 = np.linalg.lstsq(A, ra, rcond=None)[0]
    d0, d1 = np.linalg.lstsq(A, de, rcond=None)[0]
    return vec(a0 + a1 * (t - ts[0]), np.clip(d0 + d1 * (t - ts[0]), -math.pi / 2, math.pi / 2))


# ----------------------------------------------------------------------------------------------------------------
# Ajustement, jacobienne, covariances de l'ajustement
# ----------------------------------------------------------------------------------------------------------------
def jacobienne(t0, x7, obs, R):
    """O − C (n, 2) et J = ∂C/∂x (n, 2, 6) de l'orbite x7 (état à t0, A2 = 0) sur les mesures `obs`."""
    tt = np.array([o[1] for o in obs])
    Ys = np.vstack([x7] + [x7 + np.eye(7)[k] * Y.D[k] for k in range(6)])
    f = Y.integre7(t0, Ys, tt.min() - 1, tt.max() + 1)
    res = residus(f, obs, R)
    r0 = res[:, 0, :]
    J = np.transpose(-(res[:, 1:, :] - res[:, :1, :]) / Y.D[None, :6, None], (0, 2, 1))
    return r0, J


def mesures_gardees(r0):
    """Même rejet robuste que yarkovsky.ajuste7 (3 écarts typiques robustes), évalué à l'orbite finale."""
    chi = np.sqrt((r0 ** 2).sum(1))
    return chi < 3 * max(1.0, 1.4826 * np.median(chi))


def ajuste_gauss(nuit, Rn, iters=6):
    """Candidat 3 : méthode de Gauss sur trois mesures espacées, puis corrections différentielles (moindres carrés
    robustes à 6 paramètres, A2 = 0). Rend (t0, x7, rms). Lève RuntimeError si aucune racine de Gauss ne converge."""
    with silence():
        return initial.orbite_initiale(nuit, Rn, iters=iters)


def sigma_ajustement(r0, garde, plancher):
    """σ de la mesure estimé sur l'ajustement : √(Σr² / (2n − 6)), jamais sous `plancher` (″).
    Sans degré de liberté (2n ≤ 6), σ = plancher."""
    n = int(garde.sum()); ddl = 2 * n - 6
    if ddl < 1:
        return float(plancher)
    return float(max(plancher, math.sqrt((r0[garde] ** 2).sum() / ddl)))


def inverse_normale(Jf, plancher_valeur_propre=1e-15):
    """(JᵀJ)⁻¹ en unités brutes, calculée dans les unités de pas Y.D pour que la conditionnement soit lisible.
    Les valeurs propres sous plancher · λmax sont relevées à ce plancher : la variance reste finie mais énorme dans
    les directions que l'arc ne contraint pas (c'est le sens physique d'un arc trop court). Rend (A, cond)."""
    D = Y.D[:6]
    Js = Jf * D[None, :]
    w, U = np.linalg.eigh(Js.T @ Js)
    if not np.all(np.isfinite(w)) or w.max() <= 0:
        raise RuntimeError('matrice normale non finie')
    cond = float(w.max() / max(w.min(), 1e-300))
    w = np.maximum(w, w.max() * plancher_valeur_propre)
    Ainv = (U / w) @ U.T
    return Ainv * (D[:, None] * D[None, :]), cond


def covariance_formelle(Jf, sigma):
    """Candidat 4 et T-B : V = σ² (JᵀJ)⁻¹, erreurs supposées indépendantes. Rend (V, cond)."""
    A, cond = inverse_normale(Jf)
    return A * sigma ** 2, cond


def blocs_station_nuit(obs, indices):
    """Regroupe les mesures `indices` par (station, nuit) ; la nuit est le jour julien entier (bascule à midi UTC)."""
    b = {}
    for i in indices:
        b.setdefault((obs[i][4], math.floor(obs[i][0])), []).append(i)
    return list(b.values())


def _lignes(J, r0, ix):
    """Lignes (2·|ix|, 6) de J et (2·|ix|,) de r0 d'un bloc."""
    return J[ix].reshape(-1, 6), r0[ix].ravel()


def covariance_cr0(J, r0, blocs, A):
    """Sandwich par blocs sans correction (CR0, 28_honnetete_incertitude) : A (Σ_g s_g s_gᵀ) A, s_g = J_gᵀ r_g."""
    M = np.zeros((6, 6))
    for ix in blocs:
        Jg, rg = _lignes(J, r0, ix)
        s = Jg.T @ rg
        M += np.outer(s, s)
    return A @ M @ A


def covariance_cr3(J, r0, blocs, A, rcond=1e-10):
    """Jackknife par bloc (CR3, MacKinnon-Nielsen-Webb) d'un modèle linéarisé.

    Retirer le bloc g déplace l'estimateur de Δ_g = A J_gᵀ (I − H_gg)⁻¹ r_g, avec H_gg = J_g A J_gᵀ (exact pour un
    modèle linéaire). V = (G − 1)/G · Σ_g Δ_g Δ_gᵀ. La pseudo-inverse protège les blocs de levier 1.
    Avec un seul bloc, rend une matrice infinie (aucune dispersion estimable)."""
    G = len(blocs)
    if G < 2:
        return np.full((6, 6), np.inf)
    V = np.zeros((6, 6))
    for ix in blocs:
        Jg, rg = _lignes(J, r0, ix)
        H = Jg @ A @ Jg.T
        d = A @ Jg.T @ (np.linalg.pinv(np.eye(len(rg)) - H, rcond=rcond) @ rg)
        V += np.outer(d, d)
    return V * (G - 1) / G


def covariance_bootstrap_blocs(J, r0, blocs, B, rng, rang_min=6):
    """Bootstrap par bloc du modèle linéarisé : à chaque tirage on retire G blocs avec remise (lignes de J et résidus
    restent ensemble), puis on résout par moindres carrés le déplacement δ = (J*ᵀJ*)⁻¹ J*ᵀ r*. Les tirages dont la matrice
    normale perd du rang (moins de 6 directions contraintes) sont écartés. Rend (V, part_valide)."""
    G = len(blocs)
    if G < 2:
        return np.full((6, 6), np.inf), 0.0
    D = Y.D[:6]
    lignes = [_lignes(J, r0, ix) for ix in blocs]
    sorties = []
    for _ in range(B):
        k = rng.integers(0, G, G)
        Jb = np.vstack([lignes[i][0] for i in k]) * D[None, :]
        rb = np.concatenate([lignes[i][1] for i in k])
        sv = np.linalg.svd(Jb, compute_uv=False)
        if len(sv) < rang_min or sv[-1] < 1e-12 * sv[0]:
            continue
        sorties.append(D * np.linalg.lstsq(Jb, rb, rcond=None)[0])
    if len(sorties) < max(10, B // 10):
        return np.full((6, 6), np.inf), len(sorties) / B
    d = np.array(sorties)
    return np.cov(d.T, bias=True), len(sorties) / B


def facteur_gonflement(d2_autres, niveau=0.95, seuil=CHI2_95):
    """Candidat « formelle gonflée » : facteur k tel que la part de d²/k² sous le seuil χ² vaille `niveau` sur les
    objets d'APPRENTISSAGE (tous sauf l'objet évalué). k ≥ 1 n'est pas imposé : une formelle trop large se dégonfle."""
    d2 = np.asarray(d2_autres, float)
    d2 = d2[np.isfinite(d2)]
    if len(d2) == 0:
        return float('nan')
    return float(math.sqrt(np.quantile(d2, niveau) / seuil))


def ellipse_stats(J, r0, V, sigma):
    """d² = rᵀ S⁻¹ r et ln det S pour chaque mesure, S = J V Jᵀ + σ² I (σ : bruit de la mesure de vérité).
    J : (n, 2, 6), r0 : (n, 2), V : (6, 6). Rend (d2, logdet)."""
    S = np.einsum('nij,jk,nlk->nil', J, V, J) + np.eye(2)[None] * sigma ** 2
    det = S[:, 0, 0] * S[:, 1, 1] - S[:, 0, 1] ** 2
    inv = np.stack([np.stack([S[:, 1, 1], -S[:, 0, 1]], -1), np.stack([-S[:, 1, 0], S[:, 0, 0]], -1)], -2) / det[:, None, None]
    d2 = np.einsum('ni,nij,nj->n', r0, inv, r0)
    return d2, np.log(det)


def rayon_ellipse(logdet, q=CHI2_95):
    """Rayon (″) du disque de même aire que l'ellipse à `q` : √(q) · det(S)^(1/4)."""
    return np.sqrt(q) * np.exp(logdet / 4)


# ----------------------------------------------------------------------------------------------------------------
# Nuages de VA : tirage gaussien, Monte-Carlo, ligne de variations
# ----------------------------------------------------------------------------------------------------------------
def tire_gaussien(x6, V, n, rng, plancher=1e-15):
    """n tirages de N(x6, V) (positions UA, vitesses UA/j), V relevée comme dans inverse_normale."""
    z = ECHELLE
    Vs = V / (z[:, None] * z[None, :])
    w, U = np.linalg.eigh((Vs + Vs.T) / 2)
    w = np.maximum(w, max(w.max(), 1e-300) * plancher)
    g = rng.normal(size=(n, 6)) * np.sqrt(w)[None, :]
    return x6[None, :] + (g @ U.T) * z[None, :]


def etats_plausibles(X, t0, plage_helio):
    """Filtre MINIMAL (pas d'a priori physique) : état fini, distance héliocentrique dans `plage_helio` (UA).
    Sans lui, l'intégrateur ne peut pas démarrer sur les VA à 10⁸ UA que produit une covariance quasi singulière."""
    ps, _ = orbite.soleil_pv(t0)
    r = np.linalg.norm(X[:, :3] - ps, axis=1)
    return np.all(np.isfinite(X), axis=1) & (r >= plage_helio[0]) & (r <= plage_helio[1])


def direction_faible(Jz, sigma):
    """Vecteur propre de plus petite valeur propre de C = JzᵀJz/σ² (la direction la moins contrainte), et le spectre."""
    w, U = np.linalg.eigh(Jz.T @ Jz / sigma ** 2)
    return U[:, 0], w


def ligne_de_variations(z0, rj, sigma, s_max, n_par_cote, n_corr=3):
    """Ligne de variations de Milani (1999) : courbe de l'espace des orbites qui suit la direction faible de la matrice
    normale, recalculée à chaque pas.

    z0 : solution nominale (n,). rj(z) -> (r, J) avec r = O − C (m,), J = ∂C/∂z (m, n).
    Chaque pas : prédicteur de longueur Δs = s_max / n_par_cote le long de la direction faible, puis `n_corr` itérations
    de Gauss-Newton RESTREINTES à l'hyperplan orthogonal à cette direction (on revient sur la vallée du χ²).
    Rend (s, Z, chi2) triés par abscisse curviligne s, nominal en s = 0 ; chi2 = Σ r² (″²). Un côté s'arrête dès qu'un
    pas échoue (matrice non finie)."""
    z0 = np.asarray(z0, float)
    r, J = rj(z0)
    v0, _ = direction_faible(J, sigma)
    ds = s_max / n_par_cote
    noeuds = [(0.0, z0.copy(), float((r ** 2).sum()))]
    for cote in (+1.0, -1.0):
        z, rz, Jz, tvec, s = z0.copy(), r, J, cote * v0, 0.0
        for _ in range(n_par_cote):
            try:
                v, _ = direction_faible(Jz, sigma)
                if v @ tvec < 0:
                    v = -v
                tvec = v
                zp = z + ds * tvec
                P = np.linalg.svd(tvec[None, :])[2][1:].T       # base orthonormée de l'hyperplan orthogonal à tvec
                for _ in range(n_corr):
                    rp, Jp = rj(zp)
                    dz = P @ np.linalg.lstsq(Jp @ P, rp, rcond=None)[0]
                    if not np.all(np.isfinite(dz)):
                        raise FloatingPointError
                    zp = zp + dz
                rp, Jp = rj(zp)
                if not (np.all(np.isfinite(zp)) and np.all(np.isfinite(rp)) and np.all(np.isfinite(Jp))):
                    raise FloatingPointError
            except (FloatingPointError, np.linalg.LinAlgError, RuntimeError, ValueError):
                break
            s += cote * ds; z, rz, Jz = zp, rp, Jp
            noeuds.append((s, zp.copy(), float((rp ** 2).sum())))
    noeuds.sort(key=lambda q: q[0])
    return np.array([q[0] for q in noeuds]), np.array([q[1] for q in noeuds]), np.array([q[2] for q in noeuds])


def tire_sur_lov(s, Z, chi2, sigma, n, rng, n_fin=4000):
    """n points de la ligne : abscisse tirée avec le poids exp(−(χ² − χ²min)/2σ²) sur une grille fine, état interpolé
    linéairement entre nœuds. C'est le tirage 1D de Milani : la dispersion transverse (5 autres directions) est ignorée."""
    sg = np.linspace(s[0], s[-1], n_fin)
    Zg = np.stack([np.interp(sg, s, Z[:, k]) for k in range(Z.shape[1])], 1)
    cg = np.interp(sg, s, chi2)
    lw = -(cg - cg.min()) / (2 * sigma ** 2)
    w = np.exp(lw - lw.max()); w /= w.sum()
    return Zg[rng.choice(n_fin, size=n, p=w)]


def lov_orbite(t0, x7, obs_fit, R_fit, sigma, n, rng, sigma_max, n_par_cote, portee_max_ua, n_corr=3):
    """LOV de l'orbite ajustée (x7 à t0) : rend n états bruts (n, 6) et un dictionnaire de diagnostics."""
    def rj(z):
        r0, J = jacobienne(t0, np.hstack([ECHELLE * z, x7[6]]), obs_fit, R_fit)
        return r0.ravel(), J.reshape(-1, 6) * ECHELLE[None, :]
    z0 = np.asarray(x7[:6]) / ECHELLE
    r, J = rj(z0)
    v, w = direction_faible(J, sigma)
    sig_faible = 1.0 / math.sqrt(max(w[0], 1e-300))
    s_max = min(sigma_max * sig_faible, portee_max_ua)
    s, Z, chi2 = ligne_de_variations(z0, rj, sigma, s_max, n_par_cote, n_corr)
    Zt = tire_sur_lov(s, Z, chi2, sigma, n, rng)
    return Zt * ECHELLE[None, :], dict(sigma_faible_ua=float(sig_faible), s_max=float(s_max), n_noeuds=int(len(s)),
                                      s_min_atteint=float(s[0]), s_max_atteint=float(s[-1]))


# ----------------------------------------------------------------------------------------------------------------
# Région d'un nuage : couverture par le rang (corps_neuf.rang_noyau), taille de la région à 95 %
# ----------------------------------------------------------------------------------------------------------------
def rayon_region(U, niveau=0.95, cellules_max=60000):
    """Rayon (″) du disque de même aire que la région de plus forte densité (noyau gaussien de rang_noyau) contenant
    `niveau` du nuage. Aire mesurée sur une grille du plan tangent au centre du nuage ; au-delà de `cellules_max`, la
    maille s'élargit. Approximation plane : valable tant que le nuage tient sur quelques dizaines de degrés."""
    n = len(U)
    cm = U.mean(0); cm = cm / np.linalg.norm(cm)
    d = np.linalg.norm(U - cm, axis=1)
    h = max(1.06 * np.std(d) * n ** -0.2, 1e-9)
    D2 = ((U[:, None, :] - U[None, :, :]) ** 2).sum(-1)
    dens = np.exp(-D2 / (2 * h * h)).mean(1)
    seuil = np.quantile(dens, 1 - niveau)
    e1 = np.cross(cm, [0.0, 0.0, 1.0])
    if np.linalg.norm(e1) < 1e-9:
        e1 = np.cross(cm, [1.0, 0.0, 0.0])
    e1 /= np.linalg.norm(e1); e2 = np.cross(cm, e1)
    P = np.stack([U @ e1, U @ e2], 1)
    lo, hi = P.min(0) - 3 * h, P.max(0) + 3 * h
    pas = max(h / 2, math.sqrt(float(np.prod(hi - lo)) / cellules_max))
    gx = np.arange(lo[0], hi[0], pas) + pas / 2; gy = np.arange(lo[1], hi[1], pas) + pas / 2
    G = np.stack(np.meshgrid(gx, gy, indexing='ij'), -1).reshape(-1, 2)
    dedans = 0
    for k in range(0, len(G), 4000):
        g = G[k:k + 4000]
        dg = np.exp(-(((g[:, None, :] - P[None, :, :]) ** 2).sum(-1)) / (2 * h * h)).mean(1)
        dedans += int((dg >= seuil).sum())
    aire = dedans * pas * pas * ARCS ** 2
    return math.sqrt(aire / math.pi)


def mesures_region(ra, de, ra0, de0, rng, sigma_verite, avec_taille=True):
    """Couverture et taille d'un nuage (ra, de) de prédictions pour la vérité (ra0, de0).

    La loi prédictive d'une OBSERVATION est le nuage convolué avec le bruit de la mesure : chaque point reçoit un
    bruit gaussien d'écart type `sigma_verite` (″) dans le plan tangent. Rend le dictionnaire des métriques ;
    `rang` est celui de corps_neuf.rang_noyau (calibré : uniforme sur [0, 1])."""
    bon = np.isfinite(ra) & np.isfinite(de)
    ra, de = ra[bon], de[bon]
    u = vec(ra0, de0)
    U0 = vec(ra, de)
    e = rng.normal(0, sigma_verite / ARCS, (len(ra), 2))
    U = vec(ra + e[:, 0] / np.cos(de), de + e[:, 1])
    rang = c.rang_noyau(U, u)
    cm = U0.mean(0); cm = cm / np.linalg.norm(cm)
    return dict(rang=round(float(rang), 4), rang_sans_bruit=round(float(c.rang_noyau(U0, u)), 4),
                err_centre=float(angle_arcsec(cm, u)[0]), taille95=float(rayon_region(U)) if avec_taille else None,
                n_points=int(len(ra)))


def evalue_nuage(f, cibles, rng, sigma_verite, masque=None):
    """Propage les métriques de région sur chaque cible. f : intégrale d'un jeu d'états dont la ligne 0 est l'orbite
    nominale ; cibles : liste de (obs, ro) (mesure d'observation et position de l'observateur). `masque` (booléen,
    longueur du nuage) restreint le nuage évalué."""
    sorties = []
    for (o, ro) in cibles:
        t, ra0, de0 = o[1], o[2], o[3]
        ra, de = c.radec_nuage(f, t, ro)
        nom = vec(ra[:1], de[:1])[0]
        ra, de = ra[1:], de[1:]
        if masque is not None:
            ra, de = ra[masque], de[masque]
        if np.isfinite(ra).sum() < 50:
            raise RuntimeError('moins de 50 points finis dans le nuage')
        m = mesures_region(ra, de, ra0, de0, rng, sigma_verite)
        m['err_nominal'] = float(angle_arcsec(nom, vec(ra0, de0))[0])
        sorties.append(m)
    return sorties


# ----------------------------------------------------------------------------------------------------------------
# Orchestration de la tâche A : chaque fonction rend une liste de métriques, une par cible
# ----------------------------------------------------------------------------------------------------------------
def predit_lineaire(nuit, cibles):
    return [dict(err_centre=float(angle_arcsec(extrapolation_lineaire(nuit, o[1]), vec(o[2], o[3]))[0])) for o, _ in cibles]


def predit_grand_cercle(nuit, cibles):
    return [dict(err_centre=float(angle_arcsec(c.grand_cercle(nuit, o[1]), vec(o[2], o[3]))[0])) for o, _ in cibles]


def ajuste_dc(nuit, Rn, iters, plancher_sigma):
    """Gauss + corrections différentielles sur la nuit, puis covariance formelle linéaire (6 × 6). Rend un dictionnaire."""
    t0, x7, rms = ajuste_gauss(nuit, Rn, iters)
    r0, J = jacobienne(t0, x7, nuit, Rn)
    garde = mesures_gardees(r0)
    sigma = sigma_ajustement(r0, garde, plancher_sigma)
    V, cond = covariance_formelle(J[garde].reshape(-1, 6), sigma)
    if not np.all(np.isfinite(V)):
        raise RuntimeError('covariance non finie')
    return dict(t0=t0, x7=x7, rms=float(rms), sigma=sigma, V=V, cond=cond, n_gardees=int(garde.sum()),
                obs_fit=[o for o, g in zip(nuit, garde) if g], R_fit=Rn[garde])


def predit_dc(dc, cibles):
    """Sorties du candidat 3 (centre seul) et du candidat 4 (centre + ellipse linéaire) sur les cibles."""
    r0, J = jacobienne(dc['t0'], dc['x7'], [o for o, _ in cibles], np.array([r for _, r in cibles]))
    d2, logdet = ellipse_stats(J, r0, dc['V'], dc['sigma'])
    if not (np.all(np.isfinite(r0)) and np.all(np.isfinite(d2))):
        raise RuntimeError('prédiction non finie')
    err = np.sqrt((r0 ** 2).sum(1))
    nominal = [dict(err_centre=float(e), err_nominal=float(e)) for e in err]
    ellipse = [dict(err_centre=float(e), err_nominal=float(e), d2=float(d), couvert50=bool(d <= CHI2_50), couvert95=bool(d <= CHI2_95),
                    taille95=float(rayon_ellipse(ld)), logdet=float(ld)) for e, d, ld in zip(err, d2, logdet)]
    return nominal, ellipse


def _tmax(cibles):
    return max(o[1] for o, _ in cibles) + 0.1


def predit_mc(dc, cibles, n_va, plage_helio, eps, rtol, rng):
    """Candidat 5 : n_va VA tirés de N(x, V) (covariance du candidat 4), propagés NON linéairement.
    Rend (tous les VA plausibles, seulement les VA admissibles : liés au Soleil, non satellites de la Terre) ;
    la seconde sortie est une variante d'ABLATION (a priori physique de la grille, appliqué après coup)."""
    t0 = dc['t0']
    X = tire_gaussien(dc['x7'][:6], dc['V'], n_va, rng)
    X = X[etats_plausibles(X, t0, plage_helio)]
    if len(X) < 50:
        raise RuntimeError(f'seulement {len(X)} VA plausibles sur {n_va}')
    adm = c.admissible(X, t0)
    with adoucissement(eps):
        f = c.integre(t0, np.vstack([dc['x7'][:6], X]), t0, _tmax(cibles), rtol=rtol)
        tous = evalue_nuage(f, cibles, rng, dc['sigma'])
        sous = evalue_nuage(f, cibles, rng, dc['sigma'], masque=adm) if adm.sum() >= 50 else None
    diag = dict(part_plausibles=round(len(X) / n_va, 3), part_admissibles=round(float(adm.mean()), 3))
    return tous, sous, diag


def predit_lov(dc, cibles, n_va, plage_helio, eps, rtol, rng, sigma_max, n_par_cote, portee_max_ua, n_corr):
    """Candidat 6 : n_va VA tirés sur la ligne de variations (1D), propagés non linéairement. Rend aussi la variante
    d'ablation « seulement les VA admissibles »."""
    t0 = dc['t0']
    with adoucissement(eps):
        X, diag = lov_orbite(t0, dc['x7'], dc['obs_fit'], dc['R_fit'], dc['sigma'], n_va, rng, sigma_max, n_par_cote,
                             portee_max_ua, n_corr)
        X = X[etats_plausibles(X, t0, plage_helio)]
        if len(X) < 50:
            raise RuntimeError(f'seulement {len(X)} VA plausibles sur {n_va}')
        adm = c.admissible(X, t0)
        f = c.integre(t0, np.vstack([dc['x7'][:6], X]), t0, _tmax(cibles), rtol=rtol)
        tous = evalue_nuage(f, cibles, rng, dc['sigma'])
        sous = evalue_nuage(f, cibles, rng, dc['sigma'], masque=adm) if adm.sum() >= 50 else None
    diag['part_admissibles'] = round(float(adm.mean()), 3)
    return tous, sous, diag


def predit_nuage_depuis(t0, X, best, sigma, cibles, eps, rtol, rng, sous_echantillon=None):
    """Propage un nuage (X : états à t0, best : orbite de poids maximal) et évalue les régions. Sert à la grille et au MCMC
    du dépôt. `sous_echantillon` : évalue en plus sur les premiers points seulement (ablation de la taille du nuage)."""
    with adoucissement(eps):
        f = c.integre(t0, np.vstack([best, X]), t0, _tmax(cibles), rtol=rtol)
        tous = evalue_nuage(f, cibles, rng, sigma)
        sous = None
        if sous_echantillon:
            m = np.zeros(len(X), bool); m[:sous_echantillon] = True
            sous = evalue_nuage(f, cibles, rng, sigma, masque=m)
    return tous, sous


# ----------------------------------------------------------------------------------------------------------------
# Statistiques : intervalles bootstrap sur les OBJETS, Holm, quantile pondéré
# ----------------------------------------------------------------------------------------------------------------
def ic_bootstrap_objets(valeurs, objets, stat, B, rng, niveau=0.95):
    """Intervalle bootstrap (percentiles) d'une statistique sur des valeurs groupées par OBJET : à chaque tirage, on
    retire les objets avec remise et on garde toutes leurs valeurs. Les valeurs non finies sont écartées.
    Rend (estimation, bas, haut, n_objets, n_valeurs)."""
    v = np.asarray(valeurs, float); o = np.asarray(objets)
    bon = np.isfinite(v)
    v, o = v[bon], o[bon]
    if len(v) == 0:
        return (float('nan'),) * 3 + (0, 0)
    noms = np.unique(o)
    groupes = [v[o == n] for n in noms]
    est = float(stat(v))
    sorties = []
    for _ in range(B):
        k = rng.integers(0, len(noms), len(noms))
        sorties.append(stat(np.concatenate([groupes[i] for i in k])))
    a = (1 - niveau) / 2
    bas, haut = np.quantile(sorties, [a, 1 - a])
    return est, float(bas), float(haut), int(len(noms)), int(len(v))


def holm(pvaleurs):
    """Correction de Holm (contrôle du taux d'erreur de la famille) : rend les p ajustées dans l'ordre d'entrée."""
    p = np.asarray(pvaleurs, float)
    ordre = np.argsort(p)
    m = len(p)
    aj = np.empty(m)
    courant = 0.0
    for rang, i in enumerate(ordre):
        courant = max(courant, (m - rang) * p[i])
        aj[i] = min(1.0, courant)
    return aj


def quantile_pondere(x, poids, q):
    x = np.asarray(x, float); w = np.asarray(poids, float)
    o = np.argsort(x); x, w = x[o], w[o]
    cw = (np.cumsum(w) - 0.5 * w) / w.sum()
    return float(np.interp(q, cw, x))
