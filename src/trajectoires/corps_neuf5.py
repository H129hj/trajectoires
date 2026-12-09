"""Itération 5 de la méthode corps neuf : erreurs systématiques par station et par nuit (décision D-18).

Hypothèse M9 (docs/decouvertes.md) : à 24 h, les régions deviennent plus fines que les biais réels des télescopes.
Modèle d'erreur : pour les n mesures d'une même station dans une même nuit, covariance σ²·I + b²·11ᵀ par coordonnée
(un décalage commun au bloc, tiré avec un écart type b). Le χ² généralisé rᵀC⁻¹r s'obtient en « blanchissant » le bloc :
    r_w = r − c·moyenne(r),   c = 1 − √(σ²/(σ² + n·b²)),   χ² = Σ r_w²   (en arcsec², comme chi2_nuage).
b = B_SYS = 0,206″ : RMS des biais moyens par station d'Apophis (61 stations à au moins 30 mesures, toutes incluses,
results/eda/eda_resume.json), un objet indépendant des bancs et du test à l'aveugle.
corps_neuf.py reste gelé (registry/prereg_iter4_2026-12-09.json) ; ce module l'importe sans le modifier.
"""
import math
import numpy as np
from . import corps_neuf as c
from .orbite import terre

B_SYS = 0.206
SIG0 = 0.5


def blocs(nuit):
    """Indices des mesures regroupées par (station, nuit) ; la nuit est le jour julien entier (bascule à midi UTC)."""
    cle = {}
    for i, o in enumerate(nuit):
        cle.setdefault((o[4], math.floor(o[0])), []).append(i)
    return [np.array(v) for v in cle.values()]


def coefs(nuit, sig=SIG0, b=B_SYS):
    """Coefficient c de chaque mesure (celui de son bloc) et numéro de bloc."""
    co = np.zeros(len(nuit)); num = np.zeros(len(nuit), int)
    for k, ix in enumerate(blocs(nuit)):
        co[ix] = 1 - math.sqrt(sig**2 / (sig**2 + len(ix) * b**2)); num[ix] = k
    return co, num


def blanchit(E, co, num):
    """E (n, nobs, 2) -> résidus blanchis de même forme."""
    Ew = E.copy()
    for k in np.unique(num):
        ix = np.where(num == k)[0]
        Ew[:, ix, :] -= co[ix][None, :, None] * E[:, ix, :].mean(1, keepdims=True)
    return Ew


def grille_systematique(nuit, Rn, sig0=SIG0, b=B_SYS, n1=(36, 31), n2=(30, 30), iters=6, ess_min=30, zooms_max=6, n_ech=1200):
    """Même algorithme que corps_neuf.grille_adaptative, avec le χ² généralisé du modèle d'erreur ci-dessus.
    Les degrés de liberté effectifs ne changent pas (2n − 6) ; σ = max(sig0, √(χ²_w/ddl)) sur la grille la plus fine."""
    t0 = nuit[0][1]; O = Rn[0]; Ov = (terre(t0 + 1e-3) - terre(t0 - 1e-3)) / 2e-3
    att0 = c.attr_initial(nuit); m = 2 * len(nuit); ddl = m - 6
    d = np.array([1e-7, 1e-7, 1e-6, 1e-6])
    co, num = coefs(nuit, sig0, b)

    def passe(lr, rd):
        LR, RD = np.meshgrid(lr, rd, indexing='ij'); rho, rdot = np.exp(LR.ravel()), RD.ravel(); N = len(rho)
        att = np.tile(att0, (N, 1))
        for _ in range(iters):
            A5 = np.concatenate([att[:, None]] + [att[:, None] + np.eye(4)[k] * d[k] for k in range(4)], 1).reshape(-1, 4)
            X = c.etat_attr(A5, np.repeat(rho, 5), np.repeat(rdot, 5), t0, O, Ov)
            _, E = c.chi2_nuage(X, nuit, Rn, t0); E = blanchit(E, co, num).reshape(N, 5, -1)
            J = (E[:, 1:] - E[:, :1]) / d[None, :, None]; r0 = E[:, 0]
            H = np.einsum('nim,njm->nij', J, J); g = np.einsum('nim,nm->ni', J, r0)
            att = att - np.linalg.solve(H + 1e-9 * np.eye(4), g[..., None])[..., 0]
        X = c.etat_attr(att, rho, rdot, t0, O, Ov)
        _, E = c.chi2_nuage(X, nuit, Rn, t0); c2 = (blanchit(E, co, num)**2).sum((1, 2))
        ok = c.admissible(X, t0) & np.isfinite(c2)
        return rho, rdot, att, c2, H, ok, X

    def poids(c2, H, ok, sig):
        ld = -0.5 * np.linalg.slogdet(H / sig**2 + 1e-12 * np.eye(4))[1]
        lw = np.where(ok, -c2 / (2 * sig**2) + ld, -np.inf); return lw - lw.max()

    def bruit(c2, ok):
        cmin = float(c2[ok].min() if ok.any() else c2.min())
        return cmin, (sig0 if ddl < 4 else max(sig0, math.sqrt(cmin / ddl)))

    lo_l, hi_l, lo_r, hi_r = np.log(1e-3), np.log(5.0), -0.03, 0.03
    lr = np.linspace(lo_l, hi_l, n1[0]); rd = np.linspace(lo_r, hi_r, n1[1])
    rho, rdot, att, c2, H, ok, X = passe(lr, rd)
    cmin, sig = bruit(c2, ok)
    lw = poids(c2, H, ok, sig); w = np.exp(lw); w /= w.sum()
    zooms = 0
    while zooms < zooms_max and (zooms == 0 or 1.0 / (w**2).sum() < ess_min):
        sel = lw > -25
        lrs, rds = np.log(rho[sel]), rdot[sel]
        pl, pr = lr[1] - lr[0], rd[1] - rd[0]
        lr = np.linspace(max(lrs.min() - pl, lo_l), min(lrs.max() + pl, hi_l), n2[0])
        rd = np.linspace(max(rds.min() - pr, lo_r), min(rds.max() + pr, hi_r), n2[1])
        rho, rdot, att, c2, H, ok, X = passe(lr, rd)
        cmin, sig = bruit(c2, ok)
        lw = poids(c2, H, ok, sig); w = np.exp(lw); w /= w.sum()
        zooms += 1
    ess = 1.0 / (w**2).sum()
    k = c.rng.choice(len(w), size=n_ech, p=w)
    dl, dr = lr[1] - lr[0], rd[1] - rd[0]
    rho_s = np.exp(np.log(rho[k]) + c.rng.uniform(-dl / 2, dl / 2, n_ech)); rdot_s = rdot[k] + c.rng.uniform(-dr / 2, dr / 2, n_ech)
    cov = np.linalg.inv(H[k] / sig**2 + 1e-12 * np.eye(4))
    L = np.linalg.cholesky(cov + 1e-30 * np.eye(4))
    att_s = att[k] + np.einsum('nij,nj->ni', L, c.rng.normal(size=(n_ech, 4)))
    Xs = c.etat_attr(att_s, rho_s, rdot_s, t0, O, Ov)
    keep = c.admissible(Xs, t0); Xs = Xs[keep]
    ib = np.argmax(w)
    info = dict(methode='grille5', b_sys=b, n_blocs=int(num.max() + 1), sigma=round(sig, 3), ddl=ddl, chi2_min=round(cmin, 2), zooms=zooms,
                ess=round(float(ess), 1), n_ech=int(keep.sum()), rho_med=float(np.median(rho_s[keep])), part_admissible=round(float(keep.mean()), 3))
    return t0, Xs, X[ib], info
