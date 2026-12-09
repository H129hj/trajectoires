import json, math, numpy as np, sys
sys.argv=[sys.argv[0]]
from trajectoires import orbite
from trajectoires.orbite import residus, terre, AU
from trajectoires import ajuste as A
from trajectoires.chemins import *
from trajectoires import yarkovsky as Y
obs, R = A.obs, A.R
eT = json.load(open(PROCESSED / 'etat_2462000.json')); t0 = eT['t0']
x, garde, rms = Y.ajuste7(t0, np.hstack([eT['x'], 0.0]), list(obs), R, iters=4, journal='r')
D = Y.D; Ys = np.vstack([x] + [x + np.eye(7)[k] * D[k] for k in range(7)])
t_all = np.array([o[1] for o in obs])
f = Y.integre7(t0, Ys, t_all.min() - 1, t_all.max() + 1)
res = residus(f, list(obs), R); r0 = res[:, 0, :]
J = np.transpose(-(res[:, 1:, :] - res[:, :1, :]) / D[None, :, None], (0, 2, 1))
g = garde; Jg = J[g].reshape(-1, 7); JtJi = np.linalg.inv(Jg.T @ Jg); rmsg = math.sqrt((r0[g]**2).mean())
idx = {}
for i in np.where(g)[0]: idx.setdefault((obs[i][4], math.floor(obs[i][0])), []).append(i)
M = np.zeros((7, 7))
for ix in idx.values():
    s = J[ix].reshape(-1, 7).T @ r0[ix].ravel(); M += np.outer(s, s)
V = JtJi @ M @ JtJi; Vf = JtJi * rmsg**2
# b estimate per coordinate
num = 0; den = 0; terms = []
ss = 0; dof = 0
for ix in idx.values():
    if len(ix) >= 2:
        e = r0[ix]; ss += ((e - e.mean(0))**2).sum(0); dof += len(ix) - 1
s2w = ss / dof
bb = []
for ix in idx.values():
    if len(ix) >= 2:
        e = r0[ix]; bb.append(e.mean(0)**2 - s2w / len(ix))
bb = np.array(bb); print('sigma within RA,Dec', np.sqrt(s2w), ' b station-nuit RA,Dec', np.sqrt(np.maximum(bb.mean(0), 0)), ' blocs>=2:', len(bb))
# 2029
f2 = Y.integre7(t0, Ys, t0, 2462242.5)
def dist(t, j=0): return np.linalg.norm(f2(t)[j] - terre(t)) * AU
ts = np.linspace(2462240.30, 2462240.50, 2001); ds = np.array([dist(tt) for tt in ts]); k = ds.argmin(); tca = ts[k]
grad = np.array([(dist(tca, j + 1) - dist(tca)) / D[j] for j in range(7)])
print('dca', dist(tca), 'sigma formel km', math.sqrt(grad @ Vf @ grad), 'sigma cluster km', math.sqrt(grad @ V @ grad))
print('A2', x[6], 'sA2 formel', math.sqrt(Vf[6,6]), 'cluster', math.sqrt(V[6,6]))
