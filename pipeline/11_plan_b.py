# Plan b d'Öpik pour Apophis 2029, SANS adoucissement gravitationnel (correction de geometrie.py, qui importait corps_neuf).
import json, math, numpy as np
from trajectoires import orbite
from trajectoires.orbite import *
from trajectoires.chemins import *
assert orbite.EPS == 0.0
mu = 398600.435507; Re = 6378.137
eT = json.load(open(PROCESSED / 'etat_2462000.json')); x0 = np.array(eT['x']); t0 = eT['t0']
f = integre(t0, [x0], t0, 2462242.5)
ts = np.linspace(2462240.3, 2462240.5, 40001)
rs = np.array([np.linalg.norm(f(tt)[0] - terre(tt)) * AU for tt in ts]); k = rs.argmin(); rp = rs[k]
vrel = (f.etat(ts[k])[0, 3:] - (terre(ts[k] + 1e-4) - terre(ts[k] - 1e-4)) / 2e-4) * AU / 86400
vp = np.linalg.norm(vrel); vinf = math.sqrt(vp**2 - 2 * mu / rp)
b = rp * math.sqrt(1 + 2 * mu / (rp * vinf**2)); bcap = Re * math.sqrt(1 + 2 * mu / (Re * vinf**2))
s = f"[Plan b] Apophis 2029 (sans adoucissement) : périgée {rp:,.1f} km à JD {ts[k]:.5f}, v au périgée {vp:.2f} km/s, v∞ = {vinf:.3f} km/s (JPL : 5,841), b = {b:,.0f} km ; rayon de capture focalisé = {bcap:,.0f} km ; b/b_capture = {b/bcap:.2f}"
print(s); open(RESULTS / 'planb-sortie.txt', 'w').write(s + '\n')
