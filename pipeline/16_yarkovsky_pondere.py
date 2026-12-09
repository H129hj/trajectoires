# Expérience : la pondération explique-t-elle l'écart de 2029 au JPL ? Deux passes depuis le même départ que le sceau.
# Passe 1 : poids uniformes (comme l'étape 12). Passe 2 : σ par station estimé sur les résidus de la passe 1
# (écart robuste 1,4826 × MAD, plancher 0,1″, au moins 10 mesures, sinon σ global), multiplié par √(N/4) quand une
# station fait N > 4 mesures dans la même nuit (Vereš et al. 2017). Comparaison seulement. Sortie : results/yarkovsky_pondere.json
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
W = np.ones(len(obs)); ITERS = 7

x = np.hstack([eT['x'], -2.9e-14 * 0])   # départ : A2 = 0 (aucune valeur publiée n'est utilisée)
idx = np.arange(len(obs)); d = np.array([1e-7] * 3 + [1e-9] * 3 + [1e-15]); sigma = 1.0
garde = np.ones(len(idx), bool)
for it in range(ITERS):
    Y = np.vstack([x] + [x + np.eye(7)[k] * d[k] for k in range(7)])
    f = integre7(t0, Y, t_all.min() - 1, t_all.max() + 1)
    res = residus(f, list(obs), R)
    r0 = res[:, 0, :]; J = np.transpose(-(res[:, 1:, :] - res[:, :1, :]) / d[None, :, None], (0, 2, 1)).reshape(-1, 7)
    chi = np.sqrt((r0**2).sum(1))
    if it >= 2: garde = chi / W < 3 * max(1.0, 1.4826 * np.median(chi / W))
    m = np.repeat(garde, 2)
    w2 = np.repeat(W, 2)[m]
    dx, *_ = np.linalg.lstsq(J[m] / w2[:, None], r0.ravel()[m] / w2, rcond=None); x = x + dx
    rms = math.sqrt((r0[garde]**2).mean())
    print(f"it{it}: rms={rms:.4f}\" gardées {garde.sum()} A2={x[6]:.3e} UA/j²", flush=True)
Jw = J[m] / np.repeat(W, 2)[m][:, None]; cov = np.linalg.inv(Jw.T @ Jw)
sA2 = math.sqrt(cov[6, 6])
# --- poids par station et par série de nuit ---
x1, garde1, rms1, A2_1 = x.copy(), garde.copy(), rms, x[6]
chi_all = np.sqrt((r0**2).sum(1)) / math.sqrt(2)          # résidu par coordonnée, ″
st = np.array([o[4] for o in obs]); nuit = np.floor(np.array([o[0] for o in obs]) + 0.5).astype(int)
sig_glob = 1.4826 * np.median(chi_all[garde1])
sig_st = {}
for s_ in set(st):
    k_ = (st == s_) & garde1
    sig_st[s_] = max(0.1, 1.4826 * np.median(chi_all[k_])) if k_.sum() >= 10 else sig_glob
W = np.array([sig_st[s_] for s_ in st])
from collections import Counter
cnt = Counter(zip(st, nuit)); W = W * np.array([math.sqrt(max(1.0, cnt[(a, b)] / 4)) for a, b in zip(st, nuit)])
x = x1.copy(); garde = np.ones(len(obs), bool); ITERS = 6
idx = np.arange(len(obs)); d = np.array([1e-7] * 3 + [1e-9] * 3 + [1e-15]); sigma = 1.0
for it in range(ITERS):
    Y = np.vstack([x] + [x + np.eye(7)[k] * d[k] for k in range(7)])
    f = integre7(t0, Y, t_all.min() - 1, t_all.max() + 1)
    res = residus(f, list(obs), R)
    r0 = res[:, 0, :]; J = np.transpose(-(res[:, 1:, :] - res[:, :1, :]) / d[None, :, None], (0, 2, 1)).reshape(-1, 7)
    chi = np.sqrt((r0**2).sum(1))
    if it >= 2: garde = chi / W < 3 * max(1.0, 1.4826 * np.median(chi / W))
    m = np.repeat(garde, 2)
    w2 = np.repeat(W, 2)[m]
    dx, *_ = np.linalg.lstsq(J[m] / w2[:, None], r0.ravel()[m] / w2, rcond=None); x = x + dx
    rms = math.sqrt((r0[garde]**2).mean())
    print(f"it{it}: rms={rms:.4f}\" gardées {garde.sum()} A2={x[6]:.3e} UA/j²", flush=True)
Jw = J[m] / np.repeat(W, 2)[m][:, None]; cov = np.linalg.inv(Jw.T @ Jw)
sA2 = math.sqrt(cov[6, 6])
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
res = dict(passe1=dict(A2=float('%.4g' % A2_1), rms=round(rms1, 4)), passe2=dict(A2=float('%.4g' % x[6]), sigma_A2=float('%.3g' % sA2), n_obs=int(garde.sum())),
           distance_2029_km=round(dca, 1), instant_TDB_JD=round(tca, 6), distance_JPL_km=38011.5, distance_sceau_km=38027.5, A2_JPL=-2.901766637153165e-14,
           sigma_station_median=round(float(np.median(list(sig_st.values()))), 3), n_stations=len(sig_st), sigma_global=round(float(sig_glob), 3))
print(json.dumps(res, ensure_ascii=False, indent=1)); json.dump(res, open(RESULTS / 'yarkovsky_pondere.json', 'w'), ensure_ascii=False, indent=1)
