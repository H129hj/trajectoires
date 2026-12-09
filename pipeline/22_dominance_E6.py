# E6, version physique : l'application (instants, directions, positions héliocentriques de l'observateur) -> (A, B, E, R²)
# de la méthode de Gauss est-elle dominante ? Un rang 4 de la jacobienne en un point suffit : l'image contient alors un
# ouvert réel de dimension 4, donc elle est Zariski-dense, et le groupe générique S₈ établi sur Q[A, B, E, R², μ]
# (docs/preuves/E6.md) vaut pour les observations elles-mêmes. Jacobienne par différences finies centrées, en 18 variables :
# 3 instants, 3 × (α, δ), 3 vecteurs héliocentriques de l'observateur. Sortie : results/dominance_E6.json
import json, math, numpy as np
from trajectoires.orbite import *
from trajectoires.chemins import *

oc = lire_obscodes()

def aber(z):
    t = z[0:3]; ang = z[3:9].reshape(3, 2); Rh = z[9:18].reshape(3, 3)
    rho = [np.array([math.cos(d) * math.cos(a), math.cos(d) * math.sin(a), math.sin(d)]) for a, d in ang]
    t1, t3 = t[0] - t[1], t[2] - t[1]; tt = t3 - t1
    p1, p2, p3 = np.cross(rho[1], rho[2]), np.cross(rho[0], rho[2]), np.cross(rho[0], rho[1])
    D0 = rho[0] @ p1; D = np.array([[Rh[i] @ p for p in (p1, p2, p3)] for i in range(3)])
    A = (-D[0, 1] * t3 / tt + D[1, 1] + D[2, 1] * t1 / tt) / D0
    B = (D[0, 1] * (t3**2 - tt**2) * t3 / tt + D[2, 1] * (tt**2 - t1**2) * t1 / tt) / (6 * D0)
    E = Rh[1] @ rho[1]
    return np.array([A, B, E, Rh[1] @ Rh[1]])

def rang(z):
    h = np.maximum(np.abs(z), 1.0) * 1e-6
    J = np.array([(aber(z + np.eye(18)[k] * h[k]) - aber(z - np.eye(18)[k] * h[k])) / (2 * h[k]) for k in range(18)]).T
    J = J / np.linalg.norm(J, axis=1, keepdims=True)          # lignes normalisées : chaque sortie a son échelle
    s = np.linalg.svd(J, compute_uv=False)
    return s, int((s > 1e-6 * s[0]).sum())

brut = json.load(open(RAW / 'apophis_obs.json'))[0]['OBS80'].splitlines()
ob = sorted(lire_obs80(brut, oc), key=lambda o: o[1]); t = np.array([o[1] for o in ob])
dec = [i for i in range(len(ob)) if 2453357.5 <= t[i] <= 2453375.5]; trio = [ob[i] for i in (dec[0], dec[len(dec) // 2], dec[-1])]
R3 = observateurs(trio, oc); S = [soleil_pv(o[1])[0] for o in trio]
z0 = np.concatenate([[o[1] for o in trio], np.ravel([[o[2], o[3]] for o in trio]), np.ravel([R3[i] - S[i] for i in range(3)])])
out = {}
s, k = rang(z0); out['apophis_dec_2004'] = dict(rang=k, valeurs_singulieres=[float('%.4g' % x) for x in s])
rng = np.random.default_rng(22)
for n in range(5):                                             # points voisins tirés au hasard (géométries plausibles)
    z = z0 + np.concatenate([rng.normal(0, 0.5, 3), rng.normal(0, 0.05, 6), rng.normal(0, 0.05, 9)])
    s, k = rang(z); out[f'hasard_{n}'] = dict(rang=k, valeurs_singulieres=[float('%.4g' % x) for x in s])
print(json.dumps(out, ensure_ascii=False, indent=1)); json.dump(out, open(RESULTS / 'dominance_E6.json', 'w'), ensure_ascii=False, indent=1)
