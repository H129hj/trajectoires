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

def nuage(nuit, Rn, n=3000, sigma=0.6, rho=(1e-3, 5.0), rdot=0.03):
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
    w = np.exp(-(chi2 - chi2.min()) / 2)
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
