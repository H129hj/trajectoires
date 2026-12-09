# Sensibilité de 2029 au catalogue (hypothèse A4 de docs/decouvertes.md). ANALYSE CIRCULAIRE, à lire comme telle.
# Passe 1 : ajustement à 7 paramètres, poids uniformes (identique à l'étape 12).
# Passe 2 : on retire à chaque mesure le décalage moyen O−C de son catalogue (colonne 72), mesuré sur les résidus de la
# passe 1, et on écarte la station 217 (+1,39″ en AD, voir docs/eda.md) ; puis on réajuste.
# Les décalages sont relatifs à NOTRE orbite : cela aligne les catalogues entre eux, ce n'est pas un vrai débiaisage
# (tables d'Eggl et al. 2020). Si 2029 bouge de plusieurs km, le catalogue est un levier réel. Sortie : results/yarkovsky_debiaise.json
import json, math, numpy as np
from collections import defaultdict
from scipy.integrate import solve_ivp
from trajectoires import orbite
from trajectoires.orbite import *
from trajectoires import ajuste as A
from trajectoires.chemins import *
assert orbite.EPS == 0.0

def rhs7(t, y):
    Y = y.reshape(-1, 7); a2 = Y[:, 6]
    base = rhs(t, Y[:, :6].ravel()).reshape(-1, 6)
    ps, vs = soleil_pv(t); r = Y[:, :3] - ps; v = Y[:, 3:6] - vs
    tt = np.cross(np.cross(r, v), r); tt /= np.linalg.norm(tt, axis=1)[:, None]
    base[:, 3:] += (a2 / np.linalg.norm(r, axis=1)**2)[:, None] * tt
    return np.hstack([base, np.zeros((len(Y), 1))]).ravel()

def integre7(t0, Y0, tmin, tmax):
    y0 = np.asarray(Y0).ravel(); n = len(y0) // 7; sols = []
    for b in ((t0, tmax), (t0, tmin)):
        if b[1] != t0: sols.append(solve_ivp(rhs7, b, y0, method='DOP853', rtol=1e-11, atol=1e-14, dense_output=True))
    def f(t):
        for s in sols:
            lo, hi = sorted((s.t[0], s.t[-1]))
            if lo <= t <= hi: return s.sol(t).reshape(n, 7)[:, :3]
    return f

D = np.array([1e-7] * 3 + [1e-9] * 3 + [1e-15])

def ajuste7(x, obs, R, iters=7):
    t_all = np.array([o[1] for o in obs]); garde = np.ones(len(obs), bool)
    for it in range(iters):
        Y = np.vstack([x] + [x + np.eye(7)[k] * D[k] for k in range(7)])
        f = integre7(t0, Y, t_all.min() - 1, t_all.max() + 1)
        res = residus(f, obs, R); r0 = res[:, 0, :]
        J = np.transpose(-(res[:, 1:, :] - res[:, :1, :]) / D[None, :, None], (0, 2, 1)).reshape(-1, 7)
        chi = np.sqrt((r0**2).sum(1))
        if it >= 2: garde = chi < 3 * max(1.0, 1.4826 * np.median(chi))
        m = np.repeat(garde, 2)
        dx, *_ = np.linalg.lstsq(J[m], r0.ravel()[m], rcond=None); x = x + dx
        rms = math.sqrt((r0[garde]**2).mean())
        print(f"  it{it}: rms={rms:.4f}\" gardées {garde.sum()} A2={x[6]:.3e}", flush=True)
    cov = np.linalg.inv(J[m].T @ J[m]) * rms**2
    return x, garde, rms, r0, math.sqrt(cov[6, 6])

def approche(x):
    f = integre7(t0, x[None, :], t0, 2462242.5)
    dist = lambda t: np.linalg.norm(f(t)[0] - terre(t)) * AU
    ts = np.linspace(2462240.30, 2462240.50, 20001); k = np.argmin([dist(t) for t in ts]); lo, hi = ts[k - 2], ts[k + 2]
    for _ in range(60):
        m1, m2 = lo + (hi - lo) / 3, hi - (hi - lo) / 3
        if dist(m1) < dist(m2): hi = m2
        else: lo = m1
    return (lo + hi) / 2, dist((lo + hi) / 2)

# catalogue de chaque mesure lue (même filtre que lire_obs80, ligne par ligne)
oc = lire_obscodes()
lignes = json.load(open(RAW / 'apophis_obs.json'))[0]['OBS80'].splitlines()
cat_de = {}
for l in lignes:
    o = lire_obs80([l], oc)
    if o: cat_de[o[0]] = l[71:72]
obs, R = list(A.obs), A.R
cats = np.array([cat_de[o] for o in obs]); st = np.array([o[4] for o in obs])

eT = json.load(open(PROCESSED / 'etat_2462000.json')); t0 = eT['t0']
print('passe 1 : poids uniformes')
x1, g1, rms1, r1, s1 = ajuste7(np.hstack([eT['x'], 0.0]), obs, R)
tca1, d1 = approche(x1)

biais = {}
for c in set(cats):
    k = g1 & (cats == c) & (st != '217')
    if k.sum() >= 30: biais[c] = r1[k].mean(0)          # O−C moyen (″) : AD·cos δ, δ
garde_obs = st != '217'
obs2, R2 = [], []
for o, ro, c, ok in zip(obs, R, cats, garde_obs):
    if not ok: continue
    b = biais.get(c, np.zeros(2))
    obs2.append((o[0], o[1], o[2] - b[0] / ARCS / math.cos(o[3]), o[3] - b[1] / ARCS, o[4])); R2.append(ro)
R2 = np.array(R2)
print(f'passe 2 : {len(biais)} catalogues recentrés, station 217 écartée ({(~garde_obs).sum()} mesures)')
x2, g2, rms2, r2, s2 = ajuste7(x1.copy(), obs2, R2)
tca2, d2 = approche(x2)
res = dict(analyse='sensibilité circulaire : catalogues recentrés sur nos propres résidus, station 217 écartée',
           passe1=dict(A2=float('%.4g' % x1[6]), sigma_A2=float('%.3g' % s1), rms=round(rms1, 4), distance_2029_km=round(d1, 1)),
           passe2=dict(A2=float('%.4g' % x2[6]), sigma_A2=float('%.3g' % s2), rms=round(rms2, 4), n_obs=int(g2.sum()), distance_2029_km=round(d2, 1), instant_TDB_JD=round(tca2, 6)),
           biais_catalogues_arcsec={c: [round(float(v[0]), 3), round(float(v[1]), 3)] for c, v in sorted(biais.items())},
           distance_JPL_km=38011.5, A2_JPL=-2.901766637153165e-14)
print(json.dumps(res, ensure_ascii=False, indent=1)); json.dump(res, open(RESULTS / 'yarkovsky_debiaise.json', 'w'), ensure_ascii=False, indent=1)
