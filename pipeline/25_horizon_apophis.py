# Horizon de prévisibilité d'Apophis : jusqu'à quand nos données brutes permettent-elles de prédire sa position,
# et que fait la rencontre du 13/04/2029 à l'incertitude ?
#
# Étape EXPLORATOIRE (pas un test préenregistré). Hypothèse écrite avant le premier lancement :
#   H : la rencontre de 2029 amplifie l'incertitude de position d'au moins un facteur 10 ; après elle,
#       l'incertitude croît plus vite qu'avant (la rencontre agit comme une loupe sur les erreurs).
#   Réfutée si l'écart-type de position après la rencontre (2030) est moins de 10 fois celui d'avant (2028).
#
# Méthode : ajustement à 7 paramètres (Yarkovsky A2 libre) sur toute l'astrométrie optique au sol ; covariance
# robuste (erreurs groupées par station et par nuit, estimateur sandwich, comme pipeline/audit/yark2.py) ;
# 200 états tirés de N(x, V) avec une graine fixe ; propagation N corps jusqu'en 2050 ; dispersion des positions.
# Sortie : results/horizon_apophis.json
import json, math, sys
import numpy as np
sys.argv = [sys.argv[0]]
from trajectoires.orbite import residus, terre, AU
from trajectoires import ajuste as A
from trajectoires.chemins import PROCESSED, RESULTS
from trajectoires import yarkovsky as Y

obs, R = A.obs, A.R
eT = json.load(open(PROCESSED / 'etat_2462000.json')); t0 = eT['t0']
x, garde, rms = Y.ajuste7(t0, np.hstack([eT['x'], 0.0]), list(obs), R, iters=4)

# Covariance robuste (sandwich, blocs station-nuit)
D = Y.D
Ys = np.vstack([x] + [x + np.eye(7)[k] * D[k] for k in range(7)])
t_all = np.array([o[1] for o in obs])
f = Y.integre7(t0, Ys, t_all.min() - 1, t_all.max() + 1)
res = residus(f, list(obs), R); r0 = res[:, 0, :]
J = np.transpose(-(res[:, 1:, :] - res[:, :1, :]) / D[None, :, None], (0, 2, 1))
g = garde; Jg = J[g].reshape(-1, 7); JtJi = np.linalg.inv(Jg.T @ Jg)
blocs = {}
for i in np.where(g)[0]:
    blocs.setdefault((obs[i][4], math.floor(obs[i][0])), []).append(i)
M = np.zeros((7, 7))
for ix in blocs.values():
    s = J[ix].reshape(-1, 7).T @ r0[ix].ravel(); M += np.outer(s, s)
V = JtJi @ M @ JtJi
Vf = JtJi * math.sqrt((r0[g] ** 2).mean()) ** 2

N = 200
rng = np.random.default_rng(20261209)
def tirages(C):
    return x + rng.multivariate_normal(np.zeros(7), C, size=N)

DATES = {'2021-05-20 (dernière mesure au sol)': 2459355.5, '2028-01-01': 2461771.5, '2029-04-12': 2462238.5,
         '2029-04-13 21:46 (rencontre)': 2462240.407, '2029-04-15': 2462241.5, '2030-01-01': 2462502.5,
         '2033-01-01': 2463598.5, '2036-04-13': 2464797.5, '2040-01-01': 2466154.5, '2045-01-01': 2467981.5,
         '2050-01-01': 2469807.5}
out = {'n_tirages': N, 'graine': 20261209, 'rms_arcsec': rms, 'A2': x[6], 'sigma_A2_robuste': math.sqrt(V[6, 6]),
       'sigma_A2_formel': math.sqrt(Vf[6, 6]), 'covariances': {}}
for nom, C in (('robuste', V), ('formelle', Vf)):
    X = tirages(C)
    F = Y.integre7(t0, X, min(DATES.values()) - 1, max(DATES.values()) + 1)
    lignes = []
    for d, jd in DATES.items():
        P = F(jd)[:, :3] * AU                      # positions héliocentriques barycentriques, km
        Pc = P - P.mean(0)
        val = np.sqrt(np.linalg.eigvalsh(np.cov(Pc.T)))[::-1]   # demi-axes 1 σ de l'ellipsoïde, km
        dterre = np.linalg.norm(F(jd)[:, :3] - terre(jd), axis=1) * AU
        lignes.append(dict(date=d, jd=jd, sigma_axes_km=[round(float(v), 3) for v in val],
                           sigma_dist_terre_km=round(float(dterre.std()), 3), dist_terre_med_km=round(float(np.median(dterre)), 1)))
        print(nom, d, [round(float(v), 1) for v in val], round(float(dterre.std()), 1), flush=True)
    out['covariances'][nom] = lignes
avant = out['covariances']['robuste'][1]['sigma_axes_km'][0]
apres = out['covariances']['robuste'][5]['sigma_axes_km'][0]
out['amplification_2028_2030'] = round(apres / avant, 1)
out['hypothese'] = 'amplification ≥ 10 : ' + ('tenue' if apres / avant >= 10 else 'réfutée')
json.dump(out, open(RESULTS / 'horizon_apophis.json', 'w'), ensure_ascii=False, indent=1)
print('amplification 2028 → 2030 :', out['amplification_2028_2030'], out['hypothese'])
