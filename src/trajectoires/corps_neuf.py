# Méthode « corps neuf » : prédire où sera un objet dont on n'a qu'une nuit d'observations.
# Une nuit ne fixe pas la distance : on n'estime pas UNE orbite, on construit un NUAGE d'orbites possibles
# (balayage en distance ρ et vitesse radiale ρ̇, contrainte « lié au Soleil », poids = accord avec la nuit),
# puis on propage le nuage et on prédit une RÉGION du ciel. La validation est un test de calibration :
# la vérité doit tomber dans la région à 95 % environ 95 fois sur 100.
import json, math, sys, time, subprocess, numpy as np
from .orbite import *
from . import orbite
from .chemins import *
orbite.EPS = 2e-5      # ~3 000 km : aucune orbite admissible ne traverse la Terre ou la Lune
orbite.ATOL = 1e-12

rng = np.random.default_rng(2026)
oc = lire_obscodes()

def obs_objet(des):
    f = RAW / f"obs_{des.replace(' ', '_')}.json"
    try: d = json.load(open(f))
    except FileNotFoundError:
        txt = subprocess.run(['curl', '-s', '-X', 'GET', 'https://data.minorplanetcenter.net/api/get-obs',
                              '-H', 'Content-Type: application/json', '-d', json.dumps({"desigs": [des], "output_format": ["OBS80"]})],
                             capture_output=True, text=True).stdout
        open(f, 'w').write(txt); d = json.loads(txt)
    o = sorted(lire_obs80(d[0]['OBS80'].splitlines(), oc), key=lambda x: x[1])
    return o, observateurs(o, oc)

def unit(ra, de): return np.array([math.cos(de) * math.cos(ra), math.cos(de) * math.sin(ra), math.sin(de)])

def acc(t, r):
    P = pos_corps(t); a = np.zeros_like(r)
    for b in CORPS:
        d = P[b] - r; a += GM[b] * d / np.linalg.norm(d, axis=1)[:, None]**3
    return a

def radec_nuage(f, t, ro):
    """RA, Dec astrométriques de chaque orbite du nuage vues depuis ro à l'instant t (temps de lumière inclus)."""
    S = f.etat(t); p, v = S[:, :3], S[:, 3:]
    tau = np.linalg.norm(p - ro, axis=1) / C
    d = p - v * tau[:, None] - ro
    return np.arctan2(d[:, 1], d[:, 0]) % (2 * math.pi), np.arcsin(d[:, 2] / np.linalg.norm(d, axis=1))

def ecart(ra, de, ra0, de0):
    dra = (ra - ra0 + math.pi) % (2 * math.pi) - math.pi
    return np.stack([dra * math.cos(de0), de - de0], -1) * ARCS     # secondes d'arc, plan tangent

def nuage(nuit, Rn, n=3000, sigma=0.6, rho=(1e-3, 5.0), rdot=0.03, plat=False):
    A, B = 0, len(nuit) - 1
    tA, tB = nuit[A][1], nuit[B][1]; dt = tB - tA
    lr = rng.uniform(math.log(rho[0]), math.log(rho[1]), n); rA = np.exp(lr)
    rB = rA + rng.uniform(-rdot, rdot, n) * dt
    def bruit(o): return o[2] + rng.normal(0, sigma / ARCS, n) / math.cos(o[3]), o[3] + rng.normal(0, sigma / ARCS, n)
    raA, deA = bruit(nuit[A]); raB, deB = bruit(nuit[B])
    uA = np.stack([np.cos(deA) * np.cos(raA), np.cos(deA) * np.sin(raA), np.sin(deA)], -1)
    uB = np.stack([np.cos(deB) * np.cos(raB), np.cos(deB) * np.sin(raB), np.sin(deB)], -1)
    pA = Rn[A] + rA[:, None] * uA; pB = Rn[B] + rB[:, None] * uB
    eA, eB = tA - rA / C, tB - rB / C                       # instants d'émission
    v = (pB - pA) / (eB - eA)[:, None]
    v = v - 0.5 * acc(tA, pA) * (eB - eA)[:, None]           # Taylor : v(eA) = corde - a·Δt/2
    x = np.hstack([pA + v * (tA - eA)[:, None], v])           # état ramené à l'instant commun tA
    # admissibilité : lié au Soleil, pas satellite de la Terre
    ps, vs = soleil_pv(tA); rh, vh = x[:, :3] - ps, x[:, 3:] - vs
    Eh = 0.5 * (vh**2).sum(1) - GM[10] / np.linalg.norm(rh, axis=1)
    rg = x[:, :3] - terre(tA)
    ok = (Eh < 0) & ~((0.5 * ((x[:, 3:] - (terre(tA + 1e-3) - terre(tA - 1e-3)) / 2e-3)**2).sum(1)
                       - GM[399] / np.linalg.norm(rg, axis=1) < 0))
    x = x[ok]
    # poids : accord avec toutes les observations de la nuit
    f = integre(tA, x, tA, nuit[-1][1] + 1e-3, rtol=1e-9)
    chi2 = np.zeros(len(x))
    for o, ro in zip(nuit, Rn):
        ra, de = radec_nuage(f, o[1], ro)
        chi2 += (ecart(ra, de, o[2], o[3])**2).sum(1) / sigma**2
    w = np.ones(len(x)) if plat else np.exp(-(chi2 - chi2.min()) / 2)   # plat : tirages de l'a priori seul
    k = rng.choice(len(x), size=min(1000, len(x)), p=w / w.sum())
    return tA, x[k], x[np.argmin(chi2)], dict(admissibles=int(ok.sum()), tires=n, chi2_min=float(chi2.min()))

def rang_densite(pts, vrai, k=10):
    """Fraction du nuage plus dense que la vérité (densité par k plus proches voisins). Calibré -> uniforme."""
    def dk(q):
        d = np.sort(np.linalg.norm(pts - q, axis=1)); return d[k]
    dens_pts = np.array([np.sort(np.linalg.norm(pts - p, axis=1))[k + 1] for p in pts])
    return float(np.mean(dens_pts < dk(vrai)))

def teste(des, horizons=(1, 3, 7, 30)):
    o, R = obs_objet(des)
    t = np.array([x[1] for x in o])
    i1 = np.where(t <= t[0] + 1.0)[0]
    if len(i1) < 3: return None
    nuit = [o[i] for i in i1]
    t0, X, best, info = nuage(nuit, R[i1])
    cibles = []
    for h in horizons:
        j = np.where(t >= t[0] + h)[0]
        if len(j) and t[j[0]] < t[0] + h * 1.5 + 1: cibles.append(j[0])
    if not cibles: return None
    f = integre(t0, np.vstack([best, X]), t0, t[cibles].max() + 0.1, rtol=1e-9)
    res = []
    for j in cibles:
        ra, de = radec_nuage(f, o[j][1], R[j])
        pts = ecart(ra[1:], de[1:], o[j][2], o[j][3])            # vérité à l'origine
        c = ecart(ra[1:], de[1:], np.median(ra[1:]), np.median(de[1:]))
        r = rang_densite(pts, np.zeros(2))
        e95 = np.percentile(np.linalg.norm(pts - np.median(pts, 0), axis=1), 95) / 60
        best_err = float(np.linalg.norm(ecart(ra[:1], de[:1], o[j][2], o[j][3]))) / 60
        res.append(dict(jours=round(o[j][1] - t[0], 2), rang=r, rayon95_arcmin=round(e95, 2), err_meilleure_arcmin=round(best_err, 2)))
    return dict(des=des, n_nuit=len(nuit), arc_nuit_h=round((nuit[-1][1] - nuit[0][1]) * 24, 2), **info, cibles=res)

if __name__ == '__main__':
    liste = json.load(open(RAW / 'neo_recents.json'))['data']
    tirage = rng.choice(len(liste), size=int(sys.argv[1]) if len(sys.argv) > 1 else 20, replace=False)
    sortie = []
    for k in tirage:
        des = liste[k][0]; T = time.time()
        try: r = teste(des)
        except Exception as e: r = dict(des=des, erreur=str(e)[:200])
        if r: sortie.append(r); print(json.dumps(r, ensure_ascii=False), f"{time.time()-T:.0f} s", flush=True)
        json.dump(sortie, open(RESULTS / 'corps_neuf_resultats.json', 'w'), ensure_ascii=False, indent=1)

# ================= Itération 2 : balayage -> moindres carrés -> MCMC =================
def chi2_nuage(x, nuit, Rn, t0):
    """χ² (non normalisé, en arcsec²) de chaque orbite x (n,6) définie à t0 sur les observations de la nuit."""
    f = integre(t0, x, min(o[1] for o in nuit) - 1e-3, max(o[1] for o in nuit) + 1e-3, rtol=1e-9)
    c = np.zeros(len(x)); R = []
    for o, ro in zip(nuit, Rn):
        ra, de = radec_nuage(f, o[1], ro); e = ecart(ra, de, o[2], o[3]); c += (e**2).sum(1); R.append(e)
    return c, np.stack(R, 1)          # (n,), (n, nobs, 2)

def admissible(x, t0):
    ps, vs = soleil_pv(t0)
    Eh = 0.5 * ((x[:, 3:] - vs)**2).sum(1) - GM[10] / np.linalg.norm(x[:, :3] - ps, axis=1)
    vt = (terre(t0 + 1e-3) - terre(t0 - 1e-3)) / 2e-3
    Eg = 0.5 * ((x[:, 3:] - vt)**2).sum(1) - GM[399] / np.linalg.norm(x[:, :3] - terre(t0), axis=1)
    return (Eh < 0) & (Eg > 0)

def moindres_carres(x0, nuit, Rn, t0, iters=10):
    """Levenberg-Marquardt depuis plusieurs départs à la fois (x0 : (K,6))."""
    K = len(x0); x = x0.copy(); lam = np.full(K, 1e-3); d = np.array([1e-8] * 3 + [1e-10] * 3)
    for _ in range(iters):
        Y = np.concatenate([x[:, None, :]] + [x[:, None, :] + np.eye(6)[k] * d[k] for k in range(6)], 1).reshape(-1, 6)
        c, E = chi2_nuage(Y, nuit, Rn, t0); E = E.reshape(K, 7, -1)
        r0 = E[:, 0]; J = (E[:, 1:] - E[:, :1]) / d[None, :, None]        # dE/dx  (K,6,m)
        for k in range(K):
            A = J[k] @ J[k].T; g = J[k] @ r0[k]
            dx = -np.linalg.solve(A + lam[k] * np.diag(np.diag(A)) + 1e-30 * np.eye(6), g)
            x[k] = x[k] + dx
    c, E = chi2_nuage(x, nuit, Rn, t0)
    Y = np.concatenate([x[:, None, :]] + [x[:, None, :] + np.eye(6)[k] * d[k] for k in range(6)], 1).reshape(-1, 6)
    _, E2 = chi2_nuage(Y, nuit, Rn, t0); E2 = E2.reshape(K, 7, -1)
    J = (E2[:, 1:] - E2[:, :1]) / d[None, :, None]
    return x, c, J

def mcmc(nuit, Rn, chaines=256, pas=40, graine_nuage=None):
    t0, X, best, info = nuage(nuit, Rn)
    # départs : 8 orbites distinctes du balayage (quantiles de distance) + la meilleure
    rho = np.linalg.norm(X[:, :3] - Rn[0], axis=1); q = np.argsort(rho)[np.linspace(0, len(X) - 1, 8).astype(int)]
    x_opt, c_opt, J = moindres_carres(np.vstack([best, X[q]]), nuit, Rn, t0)
    ok = admissible(x_opt, t0) & np.isfinite(c_opt)
    if not ok.any(): ok[:] = np.isfinite(c_opt)
    k = np.where(ok)[0][np.argmin(c_opt[ok])]
    m = 2 * len(nuit)
    sig = max(0.3, math.sqrt(c_opt[k] / max(m - 6, 1)))          # erreur de mesure estimée sur l'objet lui-même
    A = J[k] @ J[k].T / sig**2
    S = np.linalg.pinv(A + 1e-6 * np.diag(np.diag(A)))
    L = np.linalg.cholesky(S + 1e-24 * np.eye(6))
    x = x_opt[k] + (L @ rng.normal(size=(6, chaines))).T
    # la moitié des chaînes part du nuage de balayage : garde les autres solutions possibles
    x[: chaines // 2] = X[rng.choice(len(X), chaines // 2)]
    c, _ = chi2_nuage(x, nuit, Rn, t0); lp = np.where(admissible(x, t0), -c / (2 * sig**2), -np.inf)
    acc = 0; garde = []
    for s in range(pas):
        y = x + 0.97 * (L @ rng.normal(size=(6, chaines))).T * (2.38 / math.sqrt(6))
        cy, _ = chi2_nuage(y, nuit, Rn, t0); ly = np.where(admissible(y, t0), -cy / (2 * sig**2), -np.inf)
        a = np.log(rng.uniform(size=chaines)) < ly - lp
        x[a], lp[a] = y[a], ly[a]; acc += a.mean()
        if s >= pas // 2: garde.append(x.copy())
    ech = np.vstack(garde)
    ech = ech[np.isfinite(np.concatenate([lp] * len(garde)))] if np.isfinite(lp).any() else ech
    return t0, ech, x_opt[k], dict(sigma_estimee=round(sig, 3), chi2_red=round(c_opt[k] / max(m - 6, 1), 2),
                                   acceptation=round(acc / pas, 3), n_ech=len(ech), **info)

def teste2(des, fenetre=1.0, horizons=(1, 3, 7, 30)):
    o, R = obs_objet(des)
    t = np.array([x[1] for x in o])
    i1 = np.where(t <= t[0] + fenetre)[0]
    if len(i1) < 3: return None
    nuit = [o[i] for i in i1]
    t0, X, best, info = mcmc(nuit, R[i1])
    cibles = []
    for h in horizons:
        j = np.where(t >= t[0] + max(h, fenetre + 0.5))[0]
        if len(j) and t[j[0]] < t[0] + h * 1.5 + 1 and j[0] not in cibles: cibles.append(j[0])
    if not cibles: return None
    sub = X[rng.choice(len(X), min(1200, len(X)), replace=False)]
    f = integre(t0, np.vstack([best, sub]), t0, t[cibles].max() + 0.1, rtol=1e-9)
    res = []
    for j in cibles:
        ra, de = radec_nuage(f, o[j][1], R[j])
        pts = ecart(ra[1:], de[1:], o[j][2], o[j][3])
        r = rang_densite(pts, np.zeros(2))
        e95 = np.percentile(np.linalg.norm(pts - np.median(pts, 0), axis=1), 95) / 60
        best_err = float(np.linalg.norm(ecart(ra[:1], de[:1], o[j][2], o[j][3]))) / 60
        res.append(dict(jours=round(o[j][1] - t[0], 2), rang=round(r, 3), rayon95_arcmin=round(e95, 3), err_meilleure_arcmin=round(best_err, 3)))
    return dict(des=des, fenetre_j=fenetre, n_nuit=len(nuit), arc_h=round((nuit[-1][1] - nuit[0][1]) * 24, 2), **info, cibles=res)

# ================= Itération 3 : corrections issues de la contre-validation par six regards =================
# - densité par noyau sur la SPHÈRE (vecteurs unitaires, distance de corde) : valable pour les grandes régions,
#   insensible aux doublons d'une chaîne qui refuse (plus de distance nulle) ;
# - chaînes plus longues (120 pas, chauffe 60) ;
# - nuage sauvegardé par cible pour l'analyse hors ligne (recalibration apprise, scores) ;
# - référence naïve : mouvement uniforme sur un grand cercle ajusté sur la fenêtre.
import os
def vec(ra, de): return np.stack([np.cos(de) * np.cos(ra), np.cos(de) * np.sin(ra), np.sin(de)], -1)

def rang_noyau(U, u):
    """Rang de la vérité u (3,) dans le nuage U (n,3) : part des points plus denses qu'elle (noyau gaussien, Scott)."""
    c = U.mean(0); c /= np.linalg.norm(c)
    d = np.linalg.norm(U - c, axis=1); h = max(1.06 * np.std(d) * len(U) ** -0.2, 1e-9)
    D2 = ((U[:, None, :] - U[None, :, :])**2).sum(-1)
    K = np.exp(-D2 / (2 * h * h)); np.fill_diagonal(K, 0)
    dens = K.sum(1) / (len(U) - 1)
    du = np.exp(-((U - u)**2).sum(1) / (2 * h * h)).mean()
    return float(np.mean(dens > du))

def grand_cercle(nuit, t):
    """Référence naïve : direction géocentrique en rotation uniforme autour d'un axe fixe (ajustée sur la fenêtre)."""
    V = np.array([unit(o[2], o[3]) for o in nuit]); ts = np.array([o[1] for o in nuit])
    a, b = V[0], V[-1]; ax = np.cross(a, b); ax /= np.linalg.norm(ax)
    w = math.acos(np.clip(a @ b, -1, 1)) / (ts[-1] - ts[0])
    ang = w * (t - ts[0]); e2 = np.cross(ax, a)
    return math.cos(ang) * a + math.sin(ang) * e2

def teste3(des, fenetre=1.0, horizons=(1, 3, 7, 30), dossier=INTERIM / 'banc3_nuages'):
    global mcmc_pas
    os.makedirs(dossier, exist_ok=True)
    o, R = obs_objet(des)
    t = np.array([x[1] for x in o])
    i1 = np.where(t <= t[0] + fenetre)[0]
    if len(i1) < 3: return None
    nuit = [o[i] for i in i1]
    t0, X, best, info = mcmc3(nuit, R[i1])
    cibles = []
    for h in horizons:
        j = np.where(t >= t[0] + max(h, fenetre + 0.5))[0]
        if len(j) and t[j[0]] < t[0] + h * 1.5 + 1 and j[0] not in cibles: cibles.append(j[0])
    if not cibles: return None
    sub = X[rng.choice(len(X), min(1200, len(X)), replace=False)]
    f = integre(t0, np.vstack([best, sub]), t0, t[cibles].max() + 0.1, rtol=1e-9)
    res = []
    for j in cibles:
        ra, de = radec_nuage(f, o[j][1], R[j])
        U = vec(ra[1:], de[1:]); u = unit(o[j][2], o[j][3])
        np.save(f"{dossier}/{des.replace(' ', '_')}_{fenetre}_{j}.npy", np.vstack([u, vec(ra[:1], de[:1]), U]))
        cmed = U.mean(0); cmed /= np.linalg.norm(cmed)
        ray = np.degrees(np.arccos(np.clip(U @ cmed, -1, 1))) * 60
        err = lambda v: float(np.degrees(np.arccos(np.clip(v @ u, -1, 1))) * 60)
        res.append(dict(jours=round(o[j][1] - t[0], 2), rang=round(rang_noyau(U, u), 3),
                        rayon95_arcmin=round(float(np.percentile(ray, 95)), 3),
                        err_meilleure_arcmin=round(err(vec(ra[:1], de[:1])[0]), 3),
                        err_centre_arcmin=round(err(cmed), 3),
                        err_grand_cercle_arcmin=round(err(grand_cercle(nuit, o[j][1])), 3),
                        doublons=round(1 - len(np.unique(U.round(12), axis=0)) / len(U), 3)))
    return dict(des=des, fenetre_j=fenetre, n_nuit=len(nuit), arc_h=round((nuit[-1][1] - nuit[0][1]) * 24, 2), **info, cibles=res)

def mcmc3(nuit, Rn, chaines=256, pas=120):
    """MCMC à UN a priori explicite : log ρ uniforme sur [1e-3, 5] UA, ρ̇ et angles uniformes (coordonnées
    attribuables). En cartésien, cela fait une densité ∝ ρ^-5 (jacobien dx = ρ⁴ cos²δ d(attribuable)).
    Erreur de mesure : max(0,5″, estimée) ; 0,8″ si moins de 4 degrés de liberté."""
    t0, X, best, info = nuage(nuit, Rn)
    o0 = Rn[0]
    def logprior(x):
        rho = np.linalg.norm(x[:, :3] - o0, axis=1)
        ok = admissible(x, t0) & (rho > 1e-3) & (rho < 5)
        return np.where(ok, -5 * np.log(np.maximum(rho, 1e-12)), -np.inf)
    rho = np.linalg.norm(X[:, :3] - o0, axis=1); q = np.argsort(rho)[np.linspace(0, len(X) - 1, 8).astype(int)]
    x_opt, c_opt, J = moindres_carres(np.vstack([best, X[q]]), nuit, Rn, t0)
    ok = np.isfinite(c_opt) & np.isfinite(logprior(x_opt))
    if not ok.any(): ok = np.isfinite(c_opt)
    k = np.where(ok)[0][np.argmin(c_opt[ok])]
    m = 2 * len(nuit); ddl = m - 6
    sig = 0.8 if ddl < 4 else max(0.5, math.sqrt(c_opt[k] / ddl))
    A = J[k] @ J[k].T / sig**2
    L = np.linalg.cholesky(np.linalg.pinv(A + 1e-6 * np.diag(np.diag(A))) + 1e-24 * np.eye(6))
    x = x_opt[k] + (L @ rng.normal(size=(6, chaines))).T
    x[: chaines // 2] = X[rng.choice(len(X), chaines // 2)]
    def logpost(y):
        lp = logprior(y); c, _ = chi2_nuage(y, nuit, Rn, t0)
        return np.where(np.isfinite(lp), lp - c / (2 * sig**2), -np.inf)
    lp = logpost(x); acc = 0; garde, gl = [], []
    for s in range(pas):
        y = x + (L @ rng.normal(size=(6, chaines))).T * (2.38 / math.sqrt(6))
        ly = logpost(y)
        a = np.isfinite(ly) & (~np.isfinite(lp) | (np.log(rng.uniform(size=chaines)) < ly - np.where(np.isfinite(lp), lp, 0)))
        x[a], lp[a] = y[a], ly[a]; acc += a.mean()
        if s >= pas // 2: garde.append(x.copy()); gl.append(lp.copy())
    ech = np.vstack(garde)[np.isfinite(np.concatenate(gl))]
    # diagnostic de mélange : R-hat sur log ρ entre les deux moitiés de départ
    lr = np.log(np.linalg.norm(np.stack(garde)[:, :, :3] - o0, axis=2))   # (pas, chaines)
    g1, g2 = lr[:, : chaines // 2], lr[:, chaines // 2:]
    W = 0.5 * (g1.var() + g2.var()); Bm = 0.5 * (g1.mean() - g2.mean())**2 * 2
    rhat = float(math.sqrt((W + Bm) / W)) if W > 0 else float('nan')
    return t0, ech, x_opt[k], dict(sigma=round(sig, 3), ddl=ddl, acceptation=round(acc / pas, 3), rhat_log_rho=round(rhat, 3),
                                   n_ech=len(ech), **info)

# ================= Méthode GRILLE (objectifs O1 et O3) =================
# Une nuit fixe l'« attribuable » (α, δ, α̇, δ̇) ; la distance ρ et la vitesse radiale ρ̇ restent libres.
# On balaie une grille en (log ρ, ρ̇) ; à chaque nœud, on ajuste les 4 paramètres de l'attribuable par moindres carrés ;
# le poids du nœud = a priori × vraisemblance intégrée (Laplace : exp(−χ²/2σ²)·√det Σ₄). Deux passes : grossière puis zoom.
# A priori : log ρ uniforme sur [1e-3, 5] UA, ρ̇ uniforme sur [−0,03, 0,03] UA/j, attribuable uniforme ; lié au Soleil,
# pas satellite de la Terre (support à élargir plus tard pour les hyperboliques et les mini-lunes : limite connue).
def _u(a, d):
    ca, sa, cd, sd = np.cos(a), np.sin(a), np.cos(d), np.sin(d)
    return (np.stack([cd * ca, cd * sa, sd], -1), np.stack([-cd * sa, cd * ca, 0 * a], -1), np.stack([-sd * ca, -sd * sa, cd], -1))

def etat_attr(att, rho, rdot, t0, O, Ov):
    """att (n,4) = α, δ, α̇, δ̇ à t0 ; renvoie l'état barycentrique (n,6) ramené à t0 (temps de lumière inclus)."""
    u, ua, ud = _u(att[:, 0], att[:, 1])
    r = O + rho[:, None] * u
    v = Ov + rdot[:, None] * u + rho[:, None] * (att[:, 2:3] * ua + att[:, 3:4] * ud)
    return np.hstack([r + v * (rho / C)[:, None], v])

def attr_initial(nuit):
    t = np.array([o[1] for o in nuit]); t0 = t[0]
    ra = np.unwrap(np.array([o[2] for o in nuit])); de = np.array([o[3] for o in nuit])
    A = np.vstack([np.ones_like(t), t - t0]).T
    (a0, a1), (d0, d1) = np.linalg.lstsq(A, ra, rcond=None)[0], np.linalg.lstsq(A, de, rcond=None)[0]
    return np.array([a0, d0, a1, d1])

def grille(nuit, Rn, n1=(36, 31), n2=(40, 40), iters=4, n_ech=1200):
    t0 = nuit[0][1]; O = Rn[0]; Ov = (terre(t0 + 1e-3) - terre(t0 - 1e-3)) / 2e-3
    att0 = attr_initial(nuit); m = 2 * len(nuit)
    d = np.array([1e-7, 1e-7, 1e-6, 1e-6])
    def passe(lr, rd):
        LR, RD = np.meshgrid(lr, rd, indexing='ij'); rho, rdot = np.exp(LR.ravel()), RD.ravel(); N = len(rho)
        att = np.tile(att0, (N, 1))
        for _ in range(iters):
            A5 = np.concatenate([att[:, None]] + [att[:, None] + np.eye(4)[k] * d[k] for k in range(4)], 1).reshape(-1, 4)
            X = etat_attr(A5, np.repeat(rho, 5), np.repeat(rdot, 5), t0, O, Ov)
            c2, E = chi2_nuage(X, nuit, Rn, t0); E = E.reshape(N, 5, -1)
            J = (E[:, 1:] - E[:, :1]) / d[None, :, None]; r0 = E[:, 0]
            H = np.einsum('nim,njm->nij', J, J); g = np.einsum('nim,nm->ni', J, r0)
            att = att - np.linalg.solve(H + 1e-9 * np.eye(4), g[..., None])[..., 0]
        X = etat_attr(att, rho, rdot, t0, O, Ov)
        c2, _ = chi2_nuage(X, nuit, Rn, t0)
        ok = admissible(X, t0) & np.isfinite(c2)
        return rho, rdot, att, c2, H, ok, X
    lr = np.linspace(np.log(1e-3), np.log(5.0), n1[0]); rd = np.linspace(-0.03, 0.03, n1[1])
    rho, rdot, att, c2, H, ok, X = passe(lr, rd)
    ddl = m - 6; cmin = c2[ok].min() if ok.any() else c2.min()
    sig = 0.8 if ddl < 4 else max(0.5, math.sqrt(cmin / ddl))
    def poids(c2, H, ok):
        ld = -0.5 * np.linalg.slogdet(H / sig**2 + 1e-12 * np.eye(4))[1]
        lw = np.where(ok, -c2 / (2 * sig**2) + ld, -np.inf); return lw - lw.max()
    lw = poids(c2, H, ok)
    sel = lw > -25
    lrs, rds = np.log(rho[sel]), rdot[sel]
    pad_l = (lr[1] - lr[0]); pad_r = (rd[1] - rd[0])
    lr2 = np.linspace(max(lrs.min() - pad_l, lr[0]), min(lrs.max() + pad_l, lr[-1]), n2[0])
    rd2 = np.linspace(max(rds.min() - pad_r, rd[0]), min(rds.max() + pad_r, rd[-1]), n2[1])
    rho, rdot, att, c2, H, ok, X = passe(lr2, rd2)
    lw = poids(c2, H, ok); w = np.exp(lw); w /= w.sum()
    # tirages : nœud selon son poids, jitter uniforme dans la cellule, attribuable ~ N(att, σ² H⁻¹)
    k = rng.choice(len(w), size=n_ech, p=w)
    dl, dr = lr2[1] - lr2[0], rd2[1] - rd2[0]
    rho_s = np.exp(np.log(rho[k]) + rng.uniform(-dl / 2, dl / 2, n_ech)); rdot_s = rdot[k] + rng.uniform(-dr / 2, dr / 2, n_ech)
    cov = np.linalg.inv(H[k] / sig**2 + 1e-12 * np.eye(4))
    L = np.linalg.cholesky(cov + 1e-30 * np.eye(4))
    att_s = att[k] + np.einsum('nij,nj->ni', L, rng.normal(size=(n_ech, 4)))
    Xs = etat_attr(att_s, rho_s, rdot_s, t0, O, Ov)
    keep = admissible(Xs, t0); Xs = Xs[keep]
    ib = np.argmax(w)
    info = dict(sigma=round(sig, 3), ddl=ddl, chi2_min=round(float(cmin), 2), n_ech=int(keep.sum()),
                zoom=[float(np.exp(lr2[0])), float(np.exp(lr2[-1])), float(rd2[0]), float(rd2[-1])],
                rho_med=float(np.median(rho_s[keep])), part_admissible=round(float(keep.mean()), 3))
    grille.dernier = dict(rho=rho, rdot=rdot, w=w, ok=ok, lr=lr2, rd=rd2)       # pour les visuels
    return t0, Xs, X[ib], info

def teste_grille(des, fenetre=1.0, horizons=(1, 3, 7, 30), dossier=INTERIM / 'grille_nuages', vrai_obs=None):
    os.makedirs(dossier, exist_ok=True)
    o, R = obs_objet(des)
    t = np.array([x[1] for x in o])
    i1 = np.where(t <= t[0] + fenetre)[0]
    if len(i1) < 3: return None
    nuit = [o[i] for i in i1] if vrai_obs is None else vrai_obs
    t0, X, best, info = grille(nuit, R[i1])
    cibles = []
    for h in horizons:
        j = np.where(t >= t[0] + max(h, fenetre + 0.5))[0]
        if len(j) and t[j[0]] < t[0] + h * 1.5 + 1 and j[0] not in cibles: cibles.append(j[0])
    if not cibles: return None
    f = integre(t0, np.vstack([best, X]), t0, t[cibles].max() + 0.1, rtol=1e-9)
    res = []
    for j in cibles:
        ra, de = radec_nuage(f, o[j][1], R[j])
        U = vec(ra[1:], de[1:]); u = unit(o[j][2], o[j][3])
        np.save(f"{dossier}/{des.replace(' ', '_')}_{fenetre}_{j}.npy", np.vstack([u, vec(ra[:1], de[:1]), U]))
        cm = U.mean(0); cm /= np.linalg.norm(cm)
        ray = np.degrees(np.arccos(np.clip(U @ cm, -1, 1))) * 60
        err = lambda v: float(np.degrees(np.arccos(np.clip(v @ u, -1, 1))) * 60)
        res.append(dict(jours=round(o[j][1] - t[0], 2), rang=round(rang_noyau(U, u), 3), rayon95_arcmin=round(float(np.percentile(ray, 95)), 3),
                        err_meilleure_arcmin=round(err(vec(ra[:1], de[:1])[0]), 3), err_centre_arcmin=round(err(cm), 3),
                        err_grand_cercle_arcmin=round(err(grand_cercle(nuit, o[j][1])), 3)))
    return dict(des=des, fenetre_j=fenetre, n_nuit=len(nuit), arc_h=round((nuit[-1][1] - nuit[0][1]) * 24, 2), methode='grille', **info, cibles=res)


def grille_adaptative(nuit, Rn, sig0=0.5, n1=(36, 31), n2=(30, 30), iters=6, ess_min=30, zooms_max=6, n_ech=1200):
    """Itération 4 de la méthode grille (décision D-15).

    Deux corrections, diagnostiquées sur la porte O3 réfutée :
    1. σ = max(sig0, √(χ²min/ddl)) (gonflé seulement si le χ² l'exige, à la Birge), avec le χ²min de la grille LA PLUS FINE.
       La version 3 prenait le χ² de la grille grossière, très loin du minimum à 24 h.
       Avec moins de 4 degrés de liberté, σ = sig0.
    2. Zoom adaptatif : on raffine autour des nœuds de log-poids > −25 tant que la taille d'échantillon
       effective 1/Σw² reste sous ess_min, au plus zooms_max fois.
    sig0 = 0,5″ : bruit a priori d'une mesure (ordre de grandeur de l'astrométrie moderne ; rms d'Apophis 0,38″).
    """
    t0 = nuit[0][1]; O = Rn[0]; Ov = (terre(t0 + 1e-3) - terre(t0 - 1e-3)) / 2e-3
    att0 = attr_initial(nuit); m = 2 * len(nuit); ddl = m - 6
    d = np.array([1e-7, 1e-7, 1e-6, 1e-6])

    def passe(lr, rd):
        LR, RD = np.meshgrid(lr, rd, indexing='ij'); rho, rdot = np.exp(LR.ravel()), RD.ravel(); N = len(rho)
        att = np.tile(att0, (N, 1))
        for _ in range(iters):
            A5 = np.concatenate([att[:, None]] + [att[:, None] + np.eye(4)[k] * d[k] for k in range(4)], 1).reshape(-1, 4)
            X = etat_attr(A5, np.repeat(rho, 5), np.repeat(rdot, 5), t0, O, Ov)
            c2, E = chi2_nuage(X, nuit, Rn, t0); E = E.reshape(N, 5, -1)
            J = (E[:, 1:] - E[:, :1]) / d[None, :, None]; r0 = E[:, 0]
            H = np.einsum('nim,njm->nij', J, J); g = np.einsum('nim,nm->ni', J, r0)
            att = att - np.linalg.solve(H + 1e-9 * np.eye(4), g[..., None])[..., 0]
        X = etat_attr(att, rho, rdot, t0, O, Ov)
        c2, _ = chi2_nuage(X, nuit, Rn, t0)
        ok = admissible(X, t0) & np.isfinite(c2)
        return rho, rdot, att, c2, H, ok, X

    def poids(c2, H, ok, sig):
        ld = -0.5 * np.linalg.slogdet(H / sig**2 + 1e-12 * np.eye(4))[1]
        lw = np.where(ok, -c2 / (2 * sig**2) + ld, -np.inf); return lw - lw.max()

    def bruit(c2, ok):
        cmin = float(c2[ok].min() if ok.any() else c2.min())
        return cmin, (sig0 if ddl < 4 else max(sig0, math.sqrt(cmin / ddl)))   # χ² en arcsec² : √(χ²/ddl) estime σ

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
    k = rng.choice(len(w), size=n_ech, p=w)
    dl, dr = lr[1] - lr[0], rd[1] - rd[0]
    rho_s = np.exp(np.log(rho[k]) + rng.uniform(-dl / 2, dl / 2, n_ech)); rdot_s = rdot[k] + rng.uniform(-dr / 2, dr / 2, n_ech)
    cov = np.linalg.inv(H[k] / sig**2 + 1e-12 * np.eye(4))
    L = np.linalg.cholesky(cov + 1e-30 * np.eye(4))
    att_s = att[k] + np.einsum('nij,nj->ni', L, rng.normal(size=(n_ech, 4)))
    Xs = etat_attr(att_s, rho_s, rdot_s, t0, O, Ov)
    keep = admissible(Xs, t0); Xs = Xs[keep]
    ib = np.argmax(w)
    info = dict(methode='grille4', sigma=round(sig, 3), ddl=ddl, chi2_min=round(cmin, 2), zooms=zooms, ess=round(float(ess), 1),
                n_ech=int(keep.sum()), zoom=[float(np.exp(lr[0])), float(np.exp(lr[-1])), float(rd[0]), float(rd[-1])],
                rho_med=float(np.median(rho_s[keep])), part_admissible=round(float(keep.mean()), 3))
    grille_adaptative.dernier = dict(rho=rho, rdot=rdot, w=w, ok=ok, lr=lr, rd=rd)
    return t0, Xs, X[ib], info
