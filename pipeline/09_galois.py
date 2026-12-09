# Groupe de Galois de l'équation de Lagrange (méthode de Gauss) : r⁸ + a r⁶ + b r³ + c = 0.
# Coefficients calculés sur de VRAIES nuits d'observations, arrondis à 12 chiffres significatifs (polynôme rationnel).
# Méthode : irréductibilité sur Q, puis types de factorisation modulo p (Frobenius, théorème de Dedekind).
# Critère suffisant pour S8 : irréductible + 7-cycle (type 7+1, donne la primitivité) + 5-cycle par puissance (Jordan : A8)
# + discriminant non carré. Les coefficients arrondis ne sont pas des points physiques : voir docs/preuves/E6.md.
import json, math, sys, numpy as np, sympy as sp
from collections import Counter
from trajectoires import orbite
from trajectoires.orbite import *
from trajectoires.chemins import *
oc = lire_obscodes()

def coeffs_lagrange(obs3, R3):
    mu = GM[10]; t = [o[1] for o in obs3]
    S = [soleil_pv(ti)[0] for ti in t]; Rh = [R3[i] - S[i] for i in range(3)]
    rho = [np.array([math.cos(o[3]) * math.cos(o[2]), math.cos(o[3]) * math.sin(o[2]), math.sin(o[3])]) for o in obs3]
    t1, t3 = t[0] - t[1], t[2] - t[1]; tt = t3 - t1
    p1, p2, p3 = np.cross(rho[1], rho[2]), np.cross(rho[0], rho[2]), np.cross(rho[0], rho[1])
    D0 = rho[0] @ p1; D = np.array([[Rh[i] @ p for p in (p1, p2, p3)] for i in range(3)])
    A = (-D[0, 1] * t3 / tt + D[1, 1] + D[2, 1] * t1 / tt) / D0
    B = (D[0, 1] * (t3**2 - tt**2) * t3 / tt + D[2, 1] * (tt**2 - t1**2) * t1 / tt) / (6 * D0)
    E = Rh[1] @ rho[1]
    return -(A**2 + 2 * A * E + Rh[1] @ Rh[1]), -2 * mu * B * (A + E), -mu**2 * B**2

r = sp.symbols('r')
def analyse(nom, a, b, c, pmax=4000):
    q = lambda x: sp.nsimplify(float('%.12g' % x), rational=True)
    f = sp.Poly(r**8 + q(a) * r**6 + q(b) * r**3 + q(c), r)
    f = sp.Poly(sp.lcm([term.q for term in f.all_coeffs()]) * f.as_expr(), r)   # coefficients entiers
    irr = f.is_irreducible
    disc = sp.discriminant(f.as_expr(), r)
    carre = sp.sqrt(disc).is_rational if disc > 0 else False
    types = Counter(); lead = f.LC()
    for p in sp.primerange(3, pmax):
        if lead % p == 0 or disc % p == 0: continue
        fl = sp.Poly(f.as_expr(), r, modulus=p).factor_list()[1]
        types[tuple(sorted([g.degree() for g, m in fl for _ in range(m)], reverse=True))] += 1
    # Jordan (1873) : primitif + cycle de longueur première p <= n-3 => contient A_n. Primitivité : un 7-cycle dans un
    # groupe transitif de degré 8 le rend 2-transitif. Cycle de 5 : puissance d'un type à une seule part 5, autres premières à 5.
    cinq = any(t.count(5) == 1 and all(x % 5 for x in t if x != 5) for t in types)
    S8 = bool(irr and (7, 1) in types and cinq and not carre)
    racines = [x for x in np.roots([1, 0, a, 0, 0, b, 0, 0, c]) if abs(x.imag) < 1e-9 and x.real > 0]
    print(f"{nom}: a={a:.6g} b={b:.6g} c={c:.6g} | racines réelles >0 : {[round(x.real,5) for x in racines]}")
    print(f"   irréductible sur Q : {irr} ; discriminant carré : {carre} ; types de Frobenius vus : {len(types)}/22 ; 8-cycle {('8',) and (8,) in types} 7-cycle {(7,1) in types} 5-cycle (par puissance) {cinq}")
    print(f"   => groupe de Galois = S8 (non résoluble par radicaux) : {S8}")
    return dict(nom=nom, irreductible=bool(irr), S8=bool(S8), n_types=len(types), racines=[float(x.real) for x in racines])

out = []
# 1) Apophis, trois observations de décembre 2004 (la même nuit que l'orbite initiale de ajuste.py)
brut = json.load(open(RAW / 'apophis_obs.json'))[0]['OBS80'].splitlines()
ob = sorted(lire_obs80(brut, oc), key=lambda o: o[1]); t = np.array([o[1] for o in ob])
dec = [i for i in range(len(ob)) if 2453357.5 <= t[i] <= 2453375.5]; trio = [dec[0], dec[len(dec) // 2], dec[-1]]
out.append(analyse('Apophis déc. 2004', *coeffs_lagrange([ob[i] for i in trio], observateurs([ob[i] for i in trio], oc))))
# 2) premières 24 h de géocroiseurs de 2025 (trois observations : première, milieu, dernière)
for des in ['2025 SW', '2025 UF4', '2025 TO8', '2025 SV', '2025 RK1']:
    f = RAW / f"obs_{des.replace(' ', '_')}.json"
    o = sorted(lire_obs80(json.load(open(f))[0]['OBS80'].splitlines(), oc), key=lambda x: x[1])
    tt = np.array([x[1] for x in o]); i1 = list(np.where(tt <= tt[0] + 1.0)[0])
    tr = [i1[0], i1[len(i1) // 2], i1[-1]]
    out.append(analyse(des + ' (1re nuit)', *coeffs_lagrange([o[i] for i in tr], observateurs([o[i] for i in tr], oc))))
# 3) coefficients rationnels tirés au hasard (même forme r⁸ + a r⁶ + b r³ + c)
g = np.random.default_rng(5)
for k in range(6):
    a, b, c = [float(sp.Rational(int(g.integers(-60, 60)), int(g.integers(1, 9)))) for _ in range(3)]
    if c == 0: c = 1.0
    out.append(analyse(f'hasard {k}', a, b, c, pmax=2500))
json.dump(out, open(RESULTS / 'galois_resultats.json', 'w'), ensure_ascii=False, indent=1)
