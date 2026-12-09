import json, math, numpy as np, sys
sys.argv=[sys.argv[0]]
from trajectoires import orbite
from trajectoires.orbite import residus
from trajectoires import ajuste as A
from trajectoires.chemins import *
from trajectoires import yarkovsky as Y
assert orbite.EPS == 0.0
obs, R = A.obs, A.R
eT = json.load(open(PROCESSED / 'etat_2462000.json')); t0 = eT['t0']
x0 = np.hstack([eT['x'], 0.0])
x, garde, rms = Y.ajuste7(t0, x0, list(obs), R, libre_A2=True, iters=7, journal='rejeu')
D = Y.D
Ys = np.vstack([x] + [x + np.eye(7)[k] * D[k] for k in range(7)])
t_all = np.array([o[1] for o in obs])
f = Y.integre7(t0, Ys, t_all.min() - 1, t_all.max() + 1)
res = residus(f, list(obs), R); r0 = res[:, 0, :]
J = np.transpose(-(res[:, 1:, :] - res[:, :1, :]) / D[None, :, None], (0, 2, 1))  # (n,2,7)
g = garde
Jg = J[g].reshape(-1, 7); rg = r0[g].ravel()
JtJi = np.linalg.inv(Jg.T @ Jg)
rmsg = math.sqrt((r0[g]**2).mean())
s_formel = math.sqrt(JtJi[6, 6]) * rmsg
print('A2', x[6], 'rms', rmsg, 'sigma formel', s_formel, 'n', g.sum())
# clusters
def cluster_sigma(keyf, name):
    keys = [keyf(o) for o in obs]
    idx = {}
    for i in np.where(g)[0]: idx.setdefault(keys[i], []).append(i)
    M = np.zeros((7, 7))
    for k, ix in idx.items():
        Jb = J[ix].reshape(-1, 7); rb = r0[ix].ravel()
        s = Jb.T @ rb; M += np.outer(s, s)
    V = JtJi @ M @ JtJi
    sizes = np.array([len(v) for v in idx.values()])
    print(f'{name}: blocs={len(idx)} taille moy={sizes.mean():.1f} med={np.median(sizes):.0f} max={sizes.max()}  sigma_A2 cluster={math.sqrt(V[6,6]):.3e}  ratio={math.sqrt(V[6,6])/s_formel:.2f}  A2/sigma={abs(x[6])/math.sqrt(V[6,6]):.1f}')
# iid sandwich (HC0)
M0 = (Jg * (rg**2)[:, None]).T @ Jg; V0 = JtJi @ M0 @ JtJi; print('HC0 sigma', math.sqrt(V0[6,6]))
cluster_sigma(lambda o: (o[4], math.floor(o[0])), 'station-nuit')
cluster_sigma(lambda o: (o[4], math.floor(o[0]/30)), 'station-mois')
cluster_sigma(lambda o: (o[4],), 'station')
cluster_sigma(lambda o: (math.floor(o[0]),), 'nuit')
# intra-block correlation of residuals station-night
keys = [(o[4], math.floor(o[0])) for o in obs]
idx = {}
for i in np.where(g)[0]: idx.setdefault(keys[i], []).append(i)
mb = []; nb = []
for ix in idx.values():
    if len(ix) >= 2: mb.append(r0[ix].mean(0)); nb.append(len(ix))
mb = np.array(mb); nb = np.array(nb)
within = np.concatenate([ (r0[ix]-r0[ix].mean(0)).ravel() for ix in idx.values() if len(ix)>=2])
s2w = (within**2).sum() / (sum(nb)*2 - 2*len(nb))
b2 = ((mb**2).mean(0) - s2w / np.mean(nb))
print('sigma within', math.sqrt(s2w), 'b par coordonnée (RA,Dec) station-nuit', np.sqrt(np.maximum(b2, 0)))
json.dump(dict(A2=x[6]), open('/private/tmp/claude-501/s/239419387922/scratchpad/yark_out.json','w'))
