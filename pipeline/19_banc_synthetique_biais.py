# Itération 5 (D-18) : banc synthétique AVEC erreurs systématiques. Même tirage, mêmes angles, même graine que 06 et 14 ;
# chaque bloc (station, nuit) reçoit en plus un décalage commun tiré de N(0, b²) par coordonnée, b = B_SYS = 0,206″.
# Argument obligatoire : grille4 (test du mécanisme M9) ou grille5 (porte de l'itération 5).
# Banc synthétique (validation par simulation) : la vérité est tirée de NOTRE a priori, conditionné aux
# angles de la vraie première nuit d'un objet réel ; les observations sont simulées avec 0,5″ de bruit.
# Si l'algorithme est juste, le rang de la vérité doit être uniforme. Sinon, c'est un défaut de l'algorithme,
# pas du monde réel.
import json, sys, time, math, numpy as np
from trajectoires import corps_neuf as c
from trajectoires.orbite import *
from trajectoires.chemins import *
from trajectoires import corps_neuf5 as c5
METHODE = sys.argv[1]; assert METHODE in ('grille4', 'grille5')
rb = np.random.default_rng(12)   # graine des décalages systématiques, distincte de celle du bruit
rng = np.random.default_rng(11)
liste = json.load(open(RAW / 'neo_recents.json'))['data']
tirage = np.random.default_rng(7).choice(len(liste), size=20, replace=False)
out = []
for fen in (1.0, 0.125):
    for k in tirage:
        des = liste[k][0]; T = time.time()
        try:
            o, R = c.obs_objet(des); t = np.array([x[1] for x in o])
            i1 = np.where(t <= t[0] + fen)[0]
            if len(i1) < 3: continue
            nuit = [o[i] for i in i1]
            t0, Xp, _, _ = c.nuage(nuit, R[i1], plat=True)   # a priori seul, angles de la vraie nuit (bruit 0,6″) ; corrige le bug sigma=1e6
            vrai = Xp[rng.integers(len(Xp))][None, :]
            cib = []
            for h in (1, 3, 7, 30):
                j = np.where(t >= t[0] + max(h, fen + 0.5))[0]
                if len(j) and t[j[0]] < t[0] + h * 1.5 + 1 and j[0] not in cib: cib.append(j[0])
            if not cib: continue
            fv = integre(t0, vrai, t[i1].min() - 1e-3, t[cib].max() + 0.1, rtol=1e-10)
            synth = []
            dec = {}
            for i in i1:
                ra, de = c.radec_nuage(fv, o[i][1], R[i])
                bk = dec.setdefault((o[i][4], math.floor(o[i][0])), rb.normal(0, c5.B_SYS, 2))
                synth.append((o[i][0], o[i][1], ra[0] + (rng.normal(0, 0.5) + bk[0]) / ARCS / math.cos(de[0]), de[0] + (rng.normal(0, 0.5) + bk[1]) / ARCS, o[i][4]))
            t0b, X, best, info = (c.grille_adaptative if METHODE == 'grille4' else c5.grille_systematique)(synth, R[i1])
            sub = X[rng.choice(len(X), min(1200, len(X)), replace=False)]
            f = integre(t0b, sub, t0b, t[cib].max() + 0.1, rtol=1e-9)
            res = []
            for j in cib:
                ra, de = c.radec_nuage(f, o[j][1], R[j]); U = c.vec(ra, de)
                rv, dv = c.radec_nuage(fv, o[j][1], R[j]); u = c.vec(rv, dv)[0]
                cm = U.mean(0); cm /= np.linalg.norm(cm)
                ray = np.degrees(np.arccos(np.clip(U @ cm, -1, 1))) * 60
                res.append(dict(jours=round(o[j][1] - t[0], 2), rang=round(c.rang_noyau(U, u), 3), rayon95_arcmin=round(float(np.percentile(ray, 95)), 3)))
            r = dict(des=des, fenetre_j=fen, n_nuit=len(nuit), arc_h=round((nuit[-1][1] - nuit[0][1]) * 24, 2), synthetique=True, **info, cibles=res)
        except Exception as e:
            r = dict(des=des, fenetre_j=fen, erreur=str(e)[:160])
        out.append(r); print(json.dumps(r, ensure_ascii=False), f"{time.time()-T:.0f}s", flush=True)
        json.dump(out, open(RESULTS / f'synth_biais_{METHODE}_resultats.json', 'w'), ensure_ascii=False, indent=1)
