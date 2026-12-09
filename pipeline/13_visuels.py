# Exporte les données des visuels de la page « Carte des trajectoires » depuis les vrais calculs.
# Rien n'est dessiné à la main : chaque série sort d'un script du dossier ou d'un fichier de résultats.
# Sortie : results/visuels_donnees.json, ou le chemin donné en argument (la page lit donnees.json).
import json, math, os, sys, numpy as np
from trajectoires import corps_neuf as c                      # pose EPS = 2e-5 : sans effet ici (pas d'intégration du Soleil proche)
from trajectoires.orbite import *
from trajectoires.chemins import *
OUT = sys.argv[1] if len(sys.argv) > 1 else RESULTS / 'visuels_donnees.json'
oc = lire_obscodes(); D = {}

# 1) Octique de Lagrange d'Apophis (déc. 2004), mêmes trois observations et même formule que 09_galois.py
def coeffs_lagrange(obs3, R3):
    mu = GM[10]; t = [o[1] for o in obs3]
    S = [soleil_pv(ti)[0] for ti in t]; Rh = [R3[i] - S[i] for i in range(3)]
    rho = [np.array([math.cos(o[3]) * math.cos(o[2]), math.cos(o[3]) * math.sin(o[2]), math.sin(o[3])]) for o in obs3]
    t1, t3 = t[0] - t[1], t[2] - t[1]; tt = t3 - t1
    p1, p2, p3 = np.cross(rho[1], rho[2]), np.cross(rho[0], rho[2]), np.cross(rho[0], rho[1])
    D0 = rho[0] @ p1; Dm = np.array([[Rh[i] @ p for p in (p1, p2, p3)] for i in range(3)])
    A = (-Dm[0, 1] * t3 / tt + Dm[1, 1] + Dm[2, 1] * t1 / tt) / D0
    B = (Dm[0, 1] * (t3**2 - tt**2) * t3 / tt + Dm[2, 1] * (tt**2 - t1**2) * t1 / tt) / (6 * D0)
    E = Rh[1] @ rho[1]
    return -(A**2 + 2 * A * E + Rh[1] @ Rh[1]), -2 * mu * B * (A + E), -mu**2 * B**2
brut = json.load(open(RAW / 'apophis_obs.json'))[0]['OBS80'].splitlines()
ob = sorted(lire_obs80(brut, oc), key=lambda o: o[1]); t = np.array([o[1] for o in ob])
dec = [i for i in range(len(ob)) if 2453357.5 <= t[i] <= 2453375.5]; trio = [dec[0], dec[len(dec) // 2], dec[-1]]
a, b, cc = coeffs_lagrange([ob[i] for i in trio], observateurs([ob[i] for i in trio], oc))
r = np.linspace(0.6, 3.9, 400); f = r**8 + a * r**6 + b * r**3 + cc
racines = sorted(float(x.real) for x in np.roots([1, 0, a, 0, 0, b, 0, 0, cc]) if abs(x.imag) < 1e-9 and x.real > 0)
D['octique'] = dict(a=a, b=b, c=cc, r=r.round(4).tolist(), f=(np.sign(f) * np.log10(1 + np.abs(f))).round(4).tolist(), racines=racines)
print('octique', a, b, cc, racines)

# 2) Région admissible et postérieure en (log ρ, ρ̇) : 2025 SW, première nuit de 3 h et de 24 h
o, R = c.obs_objet('2025 SW'); tt = np.array([x[1] for x in o])
D['plan'] = {}
for fen in (0.125, 1.0):
    i1 = np.where(tt <= tt[0] + fen)[0]; nuit = [o[i] for i in i1]; Rn = R[i1]
    t0 = nuit[0][1]; O = Rn[0]; Ov = (terre(t0 + 1e-3) - terre(t0 - 1e-3)) / 2e-3
    att0 = c.attr_initial(nuit)
    lr = np.linspace(np.log(1e-3), np.log(5.0), 140); rd = np.linspace(-0.03, 0.03, 100)
    LR, RD = np.meshgrid(lr, rd, indexing='ij')
    X = c.etat_attr(np.tile(att0, (LR.size, 1)), np.exp(LR.ravel()), RD.ravel(), t0, O, Ov)
    adm = c.admissible(X, t0).reshape(LR.shape)
    # classes : 0 admissible, 1 non lié au Soleil, 2 satellite de la Terre
    ps, vs = soleil_pv(t0)
    Eh = (0.5 * ((X[:, 3:] - vs)**2).sum(1) - GM[10] / np.linalg.norm(X[:, :3] - ps, axis=1)).reshape(LR.shape)
    cls = np.where(adm, 0, np.where(Eh >= 0, 1, 2))
    t0b, Xs, best, info = c.grille(nuit, Rn)
    g = c.grille.dernier
    w = g['w'].reshape(len(g['lr']), len(g['rd']))
    D['plan'][str(fen)] = dict(arc_h=round((nuit[-1][1] - nuit[0][1]) * 24, 2), n=len(nuit), lr=lr.round(4).tolist(), rd=rd.round(5).tolist(),
        classe=cls.astype(int).tolist(), zlr=np.asarray(g['lr']).round(4).tolist(), zrd=np.asarray(g['rd']).round(5).tolist(),
        w=(w / w.max()).round(4).tolist(), info=info)
    print('plan', fen, info)

# 3) Nuages sur le ciel contre la vérité (projection gnomonique autour de la vérité, en minutes d'arc)
def plan_tangent(M):
    u = M[0]; e1 = np.cross([0, 0, 1], u); e1 /= np.linalg.norm(e1); e2 = np.cross(u, e1)
    P = M / (M @ u)[:, None]; return np.degrees(np.c_[P @ e1, P @ e2]) * 60
D['ciel'] = []
for fn in sorted(os.listdir(INTERIM / 'grille_nuages')):
    M = np.load(INTERIM / 'grille_nuages' / fn); xy = plan_tangent(M)
    _, _, fen, j = fn[:-4].split('_'); j = int(j)
    rg = np.random.default_rng(1); k = rg.choice(len(xy) - 2, size=min(500, len(xy) - 2), replace=False) + 2
    D['ciel'].append(dict(fenetre=float(fen), jours=round(float(tt[j] - tt[0]), 2), meilleur=xy[1].round(3).tolist(), pts=xy[k].round(3).tolist(),
                          rang=round(c.rang_noyau(M[2:], M[0]), 3)))
D['ciel'].sort(key=lambda x: (x['fenetre'], x['jours']))

# 4) Calibration : rangs de la vérité, par banc
def rangs(fn, fen=None):
    fn = RESULTS / fn
    if not os.path.exists(fn): return []
    return sorted(x['rang'] for r_ in json.load(open(fn)) if 'cibles' in r_ and (fen is None or r_['fenetre_j'] == fen) for x in r_['cibles'])
D['calib'] = {k: dict(zip(['3h', '24h'], [rangs(f, 0.125), rangs(f, 1.0)])) for k, f in
              [('it2', 'banc_resultats_it2.json'), ('it3', 'banc3_resultats.json'), ('synth_mcmc', 'synth2_resultats.json'), ('synth_grille', 'synth_grille_resultats.json')]}
json.dump(D, open(OUT, 'w'), ensure_ascii=False, separators=(',', ':'))
print('écrit', OUT, os.path.getsize(OUT), 'octets')
