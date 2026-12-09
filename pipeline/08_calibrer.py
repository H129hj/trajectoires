# Calibration de l'itération 3 : couverture avec intervalle par bootstrap sur les OBJETS (les horizons d'un
# même objet sont corrélés), séparation régions informatives / non informatives, référence grand cercle.
import json, sys, numpy as np
from trajectoires.chemins import *
rng = np.random.default_rng(0)
def charge(f): return [r for r in json.load(open(f)) if 'cibles' in r]
def couverture(rs, p, filtre=lambda x: True):
    par_obj = [[x['rang'] <= p for x in r['cibles'] if filtre(x)] for r in rs]
    par_obj = [v for v in par_obj if v]
    if not par_obj: return None
    tot = lambda objs: sum(sum(v) for v in objs) / sum(len(v) for v in objs)
    bs = [tot([par_obj[i] for i in rng.integers(len(par_obj), size=len(par_obj))]) for _ in range(2000)]
    return tot(par_obj), np.percentile(bs, 2.5), np.percentile(bs, 97.5), sum(len(v) for v in par_obj), len(par_obj)
for f in sys.argv[1:]:
    R = charge(f); print(f"\n=== {f} ===")
    for fen in sorted({r['fenetre_j'] for r in R}):
        rs = [r for r in R if r['fenetre_j'] == fen]
        print(f"situation {fen*24:.0f} h : {len(rs)} objets ; R-hat médian {np.median([r.get('rhat_log_rho', np.nan) for r in rs]):.2f}")
        for nom, flt in [("toutes cibles", lambda x: True), ("régions informatives (<10°)", lambda x: x['rayon95_arcmin'] < 600)]:
            for p in (0.5, 0.68, 0.95):
                c = couverture(rs, p, flt)
                if c: print(f"  {nom:28s} niveau {int(p*100):2d} % : {c[0]:.0%} [{c[1]:.0%} ; {c[2]:.0%}]  ({c[3]} cibles, {c[4]} objets)")
        for lo, hi, nom in [(0, 2.5, 'J+1/2'), (2.5, 5, 'J+3/4'), (5, 15, 'J+7/14'), (15, 60, 'J+30/60')]:
            cs = [x for r in rs for x in r['cibles'] if lo <= x['jours'] < hi]
            if not cs: continue
            l = f"  {nom:8s} n={len(cs):2d} 95 %: {np.mean([x['rang'] <= .95 for x in cs]):.0%}  rayon95 méd {np.median([x['rayon95_arcmin'] for x in cs]):.1f}'"
            if 'err_centre_arcmin' in cs[0]:
                ec = np.array([x['err_centre_arcmin'] for x in cs]); eg = np.array([x['err_grand_cercle_arcmin'] for x in cs])
                l += f"  erreur centre méd {np.median(ec):.1f}'  grand cercle méd {np.median(eg):.1f}'  centre meilleur {np.mean(ec < eg):.0%}"
            print(l)
