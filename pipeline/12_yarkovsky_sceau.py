# O2 : Apophis avec l'effet Yarkovsky en 7e paramètre (accélération transverse A2·(1 UA / r)², sens du mouvement).
# Ajustement sur toutes les observations optiques, puis approche du 13/04/2029, scellée par SHA-256.
import json, math, hashlib, datetime, numpy as np
from scipy.integrate import solve_ivp
from trajectoires import orbite
from trajectoires.orbite import *
from trajectoires import ajuste as A
from trajectoires.chemins import *
assert orbite.EPS == 0.0
obs, R, t_all = A.obs, A.R, A.t_all
def rhs7(t, y):
    Y = y.reshape(-1, 7); a2 = Y[:, 6]
    base = rhs(t, Y[:, :6].ravel()).reshape(-1, 6)
    ps, vs = soleil_pv(t); r = Y[:, :3] - ps; v = Y[:, 3:6] - vs
    h = np.cross(r, v); tt = np.cross(h, r); tt /= np.linalg.norm(tt, axis=1)[:, None]
    n = np.linalg.norm(r, axis=1)
    base[:, 3:] += (a2 / n**2)[:, None] * tt
    return np.hstack([base, np.zeros((len(Y), 1))]).ravel()
def integre7(t0, Y0, tmin, tmax):
    y0 = np.asarray(Y0).ravel(); n = len(y0) // 7; sols = []
    for b in ((t0, tmax), (t0, tmin)):
        if b[1] != t0: sols.append(solve_ivp(rhs7, b, y0, method='DOP853', rtol=1e-11, atol=1e-14, dense_output=True))
    def f(t):
        for s in sols:
            lo, hi = sorted((s.t[0], s.t[-1]))
            if lo <= t <= hi: return s.sol(t).reshape(n, 7)[:, :3]
    f.sols = sols; f.n = n; return f
eT = json.load(open(PROCESSED / 'etat_2462000.json')); t0 = eT['t0']
x = np.hstack([eT['x'], -2.9e-14 * 0])   # départ : A2 = 0 (aucune valeur publiée n'est utilisée)
idx = np.arange(len(obs)); d = np.array([1e-7] * 3 + [1e-9] * 3 + [1e-15]); sigma = 1.0
garde = np.ones(len(idx), bool)
for it in range(7):
    Y = np.vstack([x] + [x + np.eye(7)[k] * d[k] for k in range(7)])
    f = integre7(t0, Y, t_all.min() - 1, t_all.max() + 1)
    res = residus(f, list(obs), R)
    r0 = res[:, 0, :]; J = np.transpose(-(res[:, 1:, :] - res[:, :1, :]) / d[None, :, None], (0, 2, 1)).reshape(-1, 7)
    chi = np.sqrt((r0**2).sum(1))
    if it >= 2: garde = chi < 3 * max(1.0, 1.4826 * np.median(chi))
    m = np.repeat(garde, 2)
    dx, *_ = np.linalg.lstsq(J[m] / sigma, r0.ravel()[m] / sigma, rcond=None); x = x + dx
    rms = math.sqrt((r0[garde]**2).mean())
    print(f"it{it}: rms={rms:.4f}\" gardées {garde.sum()} A2={x[6]:.3e} UA/j²", flush=True)
cov = np.linalg.inv(J[m].T @ J[m])
sA2 = math.sqrt(cov[6, 6]) * math.sqrt(max(rms**2, 1e-6))
# approche 2029
Y = np.vstack([x] + [x + np.eye(7)[k] * d[k] for k in range(7)])
f = integre7(t0, Y, t0, 2462242.5)
def dist(t, j=0): return np.linalg.norm(f(t)[j] - terre(t)) * AU
ts = np.linspace(2462240.30, 2462240.50, 20001); ds = np.array([dist(tt) for tt in ts]); k = ds.argmin()
lo, hi = ts[k - 2], ts[k + 2]
for _ in range(60):
    m1, m2 = lo + (hi - lo) / 3, hi - (hi - lo) / 3
    if dist(m1) < dist(m2): hi = m2
    else: lo = m1
tca = (lo + hi) / 2; dca = dist(tca)
grad = np.array([(dist(tca, j + 1) - dist(tca)) / d[j] for j in range(7)])
sd = math.sqrt(grad @ cov @ grad) * max(rms, 1e-3)
pred = dict(objet='99942 Apophis', evenement='approche terrestre de 2029', date_scellement_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'),
            distance_centre_terre_km=round(dca, 1), sigma_km=round(sd, 1), instant_TDB_JD=round(tca, 6), A2_UA_j2=float('%.4g' % x[6]), sigma_A2=float('%.3g' % sA2),
            n_obs=int(garde.sum()), rms_arcsec=round(rms, 4), modele='Soleil, 8 planètes, Lune, Pluton, relativité du Soleil, Yarkovsky transverse A2/r² ; optique seule, poids uniformes, sans débiaisage',
            juge='mesures de 2029 (astrométrie et radar), pas le JPL')
txt = json.dumps(pred, ensure_ascii=False, indent=1, sort_keys=True)
sceau = REGISTRY / 'apophis_2029_scelle.json'
if sceau.exists():   # un sceau ne se réécrit jamais : la relance écrit à côté, pour comparaison
    sceau = RESULTS / 'apophis_2029_rejeu.json'
open(sceau, 'w').write(txt)
print(txt); print('SHA-256', hashlib.sha256(txt.encode()).hexdigest())
