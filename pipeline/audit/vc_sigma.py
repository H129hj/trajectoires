import json, math, numpy as np, sys
nom = sys.argv[1]; sys.argv=[sys.argv[0]]
from trajectoires.orbite import residus
from trajectoires import ajuste as A
from trajectoires.chemins import *
from trajectoires import yarkovsky as Y
obs, R = list(A.obs), A.R
annee = np.array([2000 + (o[0] - 2451545.0) / 365.25 for o in obs])
APP = {'A': (2004, 2009), 'B': (2011, 2016), 'C': (2019, 2022)}
a0, a1 = APP[nom]; vu = ~((annee >= a0) & (annee < a1))
ov, Rv = [o for o, k in zip(obs, vu) if k], R[vu]
eT = json.load(open(PROCESSED / 'etat_2462000.json')); t0 = eT['t0']
x, g, rms = Y.ajuste7(t0, np.hstack([eT['x'], 0.0]), ov, Rv, journal=nom)
D = Y.D; Ys = np.vstack([x] + [x + np.eye(7)[k] * D[k] for k in range(7)])
t = np.array([o[1] for o in ov]); f = Y.integre7(t0, Ys, t.min() - 1, t.max() + 1)
res = residus(f, ov, Rv); r0 = res[:, 0, :]
J = np.transpose(-(res[:, 1:, :] - res[:, :1, :]) / D[None, :, None], (0, 2, 1))
Jg = J[g].reshape(-1, 7); JtJi = np.linalg.inv(Jg.T @ Jg); s = math.sqrt(JtJi[6, 6]) * math.sqrt((r0[g]**2).mean())
idx = {}
for i in np.where(g)[0]: idx.setdefault((ov[i][4], math.floor(ov[i][0])), []).append(i)
M = np.zeros((7, 7))
for ix in idx.values():
    v = J[ix].reshape(-1, 7).T @ r0[ix].ravel(); M += np.outer(v, v)
sc = math.sqrt((JtJi @ M @ JtJi)[6, 6])
print(f'cachee {nom}: A2={x[6]:.3e} sigma_formel={s:.2e} sigma_cluster={sc:.2e}  ecart a -2.75e-14 : {(x[6]+2.75e-14)/s:.1f} sigma formels, {(x[6]+2.75e-14)/sc:.1f} sigma cluster')
