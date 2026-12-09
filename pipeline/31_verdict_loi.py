# Verdict des lois de précision v1 et v2 sur les 20 objets jamais vus, avec les critères de
# registry/prereg_loi_precision_2026-12-09.json (identiques pour les deux lois). Écrit et commité avant tout résultat du test.
# Sortie : console (puis registry/verdict_loi_precision_2026-12-09.json par l'équipe).
import json, math
import numpy as np
from trajectoires import config
from trajectoires.chemins import RESULTS, REGISTRY

LOI = config.charge('loi_precision')          # facteur de tolérance et plafond : configs/loi_precision.json
P = json.load(open(REGISTRY / 'prereg_loi_precision_2026-12-09.json'))
S1 = json.load(open(REGISTRY / 'loi_precision_scellee_2026-12-09.json'))
S2 = json.load(open(REGISTRY / 'loi_precision_v2_scellee_2026-12-09.json'))
PLAF = math.log10(LOI['plafond_erreur_arcsec'])
TOL = math.log10(LOI['facteur_tolerance'])      # « à un facteur 2 près »


def v1(la, lh):
    a, b, c, d = (S1['coefficients'][k] for k in 'abcd')
    return a + b * la + c * lh + d * la * lh


def v2(la, lh):
    C = S2['coefficients']
    lin = C['a'] + C['b'] * la + C['c'] * lh
    return min(0.5 * math.log10(10 ** (2 * C['log10_plancher']) + 10 ** (2 * lin)), PLAF)


def juge(points, loi):
    cell = {}
    for des, L, hb, la, lh, le in points:
        cell.setdefault((L, hb), []).append((le - loi(la, lh), le - S1['modele_nul_median_par_horizon'][str(hb)]))
    elig = {k: v for k, v in cell.items() if len({1 for _ in v}) and len(v) >= P['criteres']['objets_min_par_cellule']}
    ok = {f'L={k[0]} H={k[1]}': abs(float(np.median([r for r, _ in v]))) <= TOL for k, v in elig.items()}
    part = sum(ok.values()) / max(len(ok), 1)
    e_loi = float(np.median([abs(r) for v in cell.values() for r, _ in v]))
    e_nul = float(np.median([abs(n) for v in cell.values() for _, n in v]))
    biais = float(np.median([r for v in cell.values() for r, _ in v]))
    c1, c2 = part >= P['criteres']['part_cellules_min'], e_loi < e_nul
    return dict(cellules_eligibles=len(ok), part_a_facteur_2=round(part, 3), cellules=ok, ecart_log_median_loi=round(e_loi, 3),
                facteur_median_loi=round(10 ** e_loi, 2), ecart_log_median_nul=round(e_nul, 3), biais_log_median=round(biais, 3),
                C1=c1, C2=c2, verdict='corroboré' if c1 and c2 else 'réfuté')


R = json.load(open(RESULTS / 'loi_precision_test.json'))
pts = [(l['des'], l['L_nom'], (c['h_lo'], c['h_hi']), math.log10(l['arc_j']), math.log10(c['h_med']), math.log10(c['err_med_arcsec']))
       for l in R for c in l.get('cellules', []) if l.get('arc_j', 0) > 0 and c['err_med_arcsec'] > 0]
print(json.dumps(dict(n_objets_evalues=len({p[0] for p in pts}), n_points=len(pts),
                      exclusions={f"{l['des']} L={l['L_nom']}": l.get('exclu') or l.get('erreur') for l in R if 'cellules' not in l},
                      v1=juge(pts, v1), v2=juge(pts, v2)), ensure_ascii=False, indent=1))
