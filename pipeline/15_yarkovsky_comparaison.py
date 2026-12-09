# Expérience : d'où viennent les 16 km d'écart au JPL en 2029 ? On refait l'ajustement d'Apophis en IMPOSANT
# le A2 publié par le JPL (SBDB, solution du 25/06/2024 : −2,901766637153165e−14 UA/j², même loi A2/r²),
# 6 paramètres libres. Si la distance 2029 rejoint 38 011,5 km, l'écart venait de Yarkovsky ; sinon, de la pondération.
# Comparaison seulement : le sceau O2 n'est pas touché. Sortie : results/yarkovsky_comparaison.json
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
A2_FIXE = -2.901766637153165e-14
eT = json.load(open(PROCESSED / 'etat_2462000.json')); t0 = eT['t0']
x = np.hstack([eT['x'], A2_FIXE])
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
    dx, *_ = np.linalg.lstsq(J[m][:, :6] / sigma, r0.ravel()[m] / sigma, rcond=None); x[:6] = x[:6] + dx   # A2 tenu fixe
    rms = math.sqrt((r0[garde]**2).mean())
    print(f"it{it}: rms={rms:.4f}\" gardées {garde.sum()} A2={x[6]:.3e} UA/j²", flush=True)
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
res = dict(A2_impose=A2_FIXE, source_A2='JPL SBDB 99942, solution 2024-06-25', distance_2029_km=round(dca, 1), instant_TDB_JD=round(tca, 6),
           rms_arcsec=round(rms, 4), n_obs=int(garde.sum()), distance_JPL_km=38011.5, distance_sceau_km=38027.5)
print(json.dumps(res, ensure_ascii=False, indent=1)); json.dump(res, open(RESULTS / 'yarkovsky_comparaison.json', 'w'), ensure_ascii=False, indent=1)
