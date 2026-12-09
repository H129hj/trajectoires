# Calibration du banc : part des cas où la vérité tombe dans la région à p %, par situation et horizon.
import json, math, numpy as np, sys
from trajectoires.chemins import *
R = json.load(open(sys.argv[1] if len(sys.argv) > 1 else RESULTS / 'banc_resultats.json'))
def ic(k, n):   # intervalle de Wilson à 95 %
    if n == 0: return (0, 0)
    p = k / n; z = 1.96; d = 1 + z*z/n; c = (p + z*z/(2*n)) / d; h = z*math.sqrt(p*(1-p)/n + z*z/(4*n*n)) / d
    return round(c - h, 2), round(c + h, 2)
for fen in sorted({r['fenetre_j'] for r in R if 'cibles' in r}):
    rs = [r for r in R if r.get('fenetre_j') == fen and 'cibles' in r]
    print(f"\nsituation : {fen*24:.0f} h de données ({len(rs)} objets ; obs. médiane {np.median([r['n_nuit'] for r in rs]):.0f} ; arc médian {np.median([r['arc_h'] for r in rs]):.1f} h)")
    for lo, hi, nom in [(0, 2.5, 'J+1/2'), (2.5, 5, 'J+3/4'), (5, 15, 'J+7/14'), (15, 60, 'J+30/60')]:
        c = [x for r in rs for x in r['cibles'] if lo <= x['jours'] < hi]
        if not c: continue
        rg = np.array([x['rang'] for x in c]); n = len(rg)
        cov = {p: (int((rg <= p).sum()), n) for p in (0.5, 0.68, 0.95)}
        print(f"  {nom:8s} n={n:2d} | dans la région 50 % : {cov[0.5][0]/n:.0%} {ic(*cov[0.5])} | 68 % : {cov[0.68][0]/n:.0%} {ic(*cov[0.68])} | 95 % : {cov[0.95][0]/n:.0%} {ic(*cov[0.95])}"
              f" | rayon 95 % médian {np.median([x['rayon95_arcmin'] for x in c]):.1f}' | erreur du meilleur point médiane {np.median([x['err_meilleure_arcmin'] for x in c]):.1f}'")
