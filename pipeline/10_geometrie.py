# Trois théorèmes de géométrie vérifiés sur nos propres données, plus le plan b d'Apophis 2029.
# (1) Sylvester : la signature de la forme quadratique de Fisher d'une nuit (combien de directions sont fixées).
# (2) Liouville : le flot conserve le volume des phases, det Φ = 1 (matrice de transition, différences finies).
# (3) Gromov (non-écrasement, version linéaire / Williamson) : l'aire projetée du nuage sur un plan conjugué
#     (x, vx) ne peut pas descendre sous π·ν_min, ν_min = plus petite valeur propre symplectique de la covariance.
# (4) Plan b d'Öpik pour Apophis 2029 : paramètre d'impact et rayon de capture avec focalisation gravitationnelle.
import json, math, numpy as np
from trajectoires import corps_neuf as c
from trajectoires.orbite import *
from trajectoires.chemins import *
out = []
def say(s): print(s, flush=True); out.append(s)

# (1) Sylvester sur 2025 SW : tracklet de 3 h puis 24 h
o, R = c.obs_objet('2025 SW'); t = np.array([x[1] for x in o])
for fen in (0.125, 1.0):
    i1 = np.where(t <= t[0] + fen)[0]; nuit = [o[i] for i in i1]
    t0, X, best, _ = c.nuage(nuit, R[i1])
    x, cc, J = c.moindres_carres(best[None, :], nuit, R[i1], t0)
    Js = J[0] / 0.5                                                # σ = 0,5″
    # coordonnées adimensionnées : positions en UA, vitesses en UA/j × 1 j
    s = np.linalg.svd(Js, compute_uv=False)
    say(f"[Sylvester] 2025 SW, {fen*24:.0f} h ({len(nuit)} obs) : valeurs singulières de Fisher^(1/2) = {np.array2string(s, precision=2)} ; rapport max/min = {s[0]/s[-1]:.1e}")

# (2) Liouville sur Apophis : det Φ sur 30 jours et sur 5 ans
eT = json.load(open(PROCESSED / 'etat_2462000.json')); x0 = np.array(eT['x']); t0 = eT['t0']
d = np.array([1e-7] * 3 + [1e-9] * 3)
for T in (30, 1826):
    Y = np.vstack([x0] + [x0 + np.eye(6)[k] * d[k] for k in range(6)])
    f = integre(t0, Y, t0, t0 + T, relat=False, rtol=1e-12)
    S = f.etat(t0 + T); Phi = ((S[1:] - S[0]) / d[:, None]).T
    say(f"[Liouville] Apophis, {T} j, sans relativité : det Φ = {np.linalg.det(Phi):.6f} ; |Φ| max = {np.abs(Phi).max():.3g}")

# (3) Gromov / Williamson sur le nuage MCMC de 2025 SW (24 h)
i1 = np.where(t <= t[0] + 1.0)[0]; nuit = [o[i] for i in i1]
t0s, Xs, bests, _ = c.mcmc3(nuit, R[i1])
sub = Xs[np.random.default_rng(1).choice(len(Xs), 800, replace=False)]
f = integre(t0s, sub, t0s, t0s + 30.1, relat=False, rtol=1e-10)
Om = np.block([[np.zeros((3, 3)), np.eye(3)], [-np.eye(3), np.zeros((3, 3))]])
for T in (0, 7, 30):
    P = f.etat(t0s + T) if T else sub
    S = np.cov(P.T)
    nu = np.sort(np.abs(np.linalg.eigvals(1j * Om @ S)))[::2]
    aires = [math.sqrt(max(np.linalg.det(S[np.ix_([k, k + 3], [k, k + 3])]), 0)) for k in range(3)]
    say(f"[Gromov] 2025 SW (24 h), J+{T} : ν symplectiques = {np.array2string(nu, precision=3)} ; √det(x_k, v_k) = {np.array2string(np.array(aires), precision=3)} ; min aire / ν_min = {min(aires)/nu[0]:.2f} (doit rester ≥ 1)")

# (4) Plan b d'Apophis 2029, depuis notre orbite (toutes les données)
mu = 398600.435507; Re = 6378.137
f = integre(t0, [x0], t0, 2462242.5)
ts = np.linspace(2462239.9, 2462240.9, 40001)
rs = np.array([np.linalg.norm(f(tt)[0] - terre(tt)) * AU for tt in ts]); k = rs.argmin(); rp = rs[k]
vrel = (f.etat(ts[k])[0, 3:] - (terre(ts[k] + 1e-4) - terre(ts[k] - 1e-4)) / 2e-4) * AU / 86400
vp = np.linalg.norm(vrel); vinf = math.sqrt(vp**2 - 2 * mu / rp)
b = rp * math.sqrt(1 + 2 * mu / (rp * vinf**2)); bcap = Re * math.sqrt(1 + 2 * mu / (Re * vinf**2))
say(f"[Plan b] Apophis 2029 : périgée {rp:,.0f} km, v∞ = {vinf:.2f} km/s (JPL : 5,84), b = {b:,.0f} km ; rayon de capture focalisé = {bcap:,.0f} km ; marge b/b_capture = {b/bcap:.2f}")
open(RESULTS / 'geometrie-sortie.txt', 'w').write('\n'.join(out) + '\n')
