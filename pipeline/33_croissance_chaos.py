# Exploratoire : l'erreur croît-elle comme une puissance de l'horizon (régime prévisible, limité par les données)
# ou de façon exponentielle (signature du chaos) ? Sur les séries objet × durée de la loi de précision (moindres carrés,
# au moins 3 classes d'horizon au-dessus de deux fois le plancher de bruit, plancher retiré en quadrature).
# Sortie : results/croissance_chaos.json
import json
import numpy as np
from trajectoires import config
from trajectoires.chemins import RESULTS
CFG = config.charge('croissance_chaos')       # paramètres : configs/croissance_chaos.json
PLANCHER = CFG['plancher_bruit_arcsec']
series = []
for ph in CFG['phases']:
    for l in json.load(open(RESULTS / f'loi_precision_{ph}.json')):
        cs = [c for c in l.get('cellules', []) if c['err_med_arcsec'] > CFG['facteur_plancher'] * PLANCHER]
        if l.get('methode') != CFG['methode'] or len(cs) < CFG['classes_min']:
            continue
        H = np.array([c['h_med'] for c in cs]); E = np.array([c['err_med_arcsec'] for c in cs])
        Ec = np.log10(np.sqrt(E ** 2 - PLANCHER ** 2))
        rp = np.polyfit(np.log10(H), Ec, 1, full=True); re = np.polyfit(H, Ec, 1, full=True)
        series.append(dict(des=l['des'], L=l['L_nom'], exposant=float(rp[0][0]), pente_exp=float(re[0][0]),
                           sse_puissance=float(rp[1][0]) if len(rp[1]) else 0.0, sse_exp=float(re[1][0]) if len(re[1]) else 0.0,
                           h_min=float(H.min()), h_max=float(H.max())))
ex = np.array([s['exposant'] for s in series])
out = dict(n_series=len(series), exposant_median=round(float(np.median(ex)), 2), exposant_iqr=np.round(np.percentile(ex, [25, 75]), 2).tolist(),
           part_puissance_meilleure=round(float(np.mean([s['sse_puissance'] < s['sse_exp'] for s in series])), 3),
           horizon_median_min_j=round(float(np.median([s['h_min'] for s in series])), 1),
           horizon_median_max_j=round(float(np.median([s['h_max'] for s in series])), 1), series=series)
json.dump(out, open(RESULTS / 'croissance_chaos.json', 'w'), ensure_ascii=False, indent=1)
print({k: v for k, v in out.items() if k != 'series'})
