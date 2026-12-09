# SP 2.5 : l'intégrateur numérique est-il assez précis ? On propage l'état d'Apophis avec la tolérance du projet
# (rtol = 1e-11) et avec une tolérance 100 fois plus stricte (1e-13), de 2004 à 2029, et on mesure l'écart en km
# et en secondes d'arc vu de la Terre. Critère écrit avant le calcul : l'écart doit rester sous 1 km et sous 0,01″
# (vingt fois sous le bruit des mesures) sur tout l'intervalle. Sortie : results/convergence_integrateur.json
import json
import numpy as np
from trajectoires.orbite import integre, terre, AU
from trajectoires.chemins import PROCESSED, RESULTS

e = json.load(open(PROCESSED / 'etat_2462000.json')); t0, x = e['t0'], np.array(e['x'])
dates = {'2004-03-15': 2453079.5, '2012-01-01': 2455927.5, '2021-05-20': 2459355.5, '2029-04-13': 2462240.4}
f = {r: integre(t0, x[None, :], min(dates.values()) - 1, max(dates.values()) + 1, rtol=r) for r in (1e-11, 1e-13)}
out = {}
for d, jd in dates.items():
    a, b = f[1e-11](jd)[0][:3], f[1e-13](jd)[0][:3]
    dist = np.linalg.norm(a - terre(jd)) * AU
    out[d] = dict(ecart_km=round(float(np.linalg.norm(a - b) * AU), 6), ecart_arcsec=round(float(np.linalg.norm(a - b) * AU / dist * 206264.8), 6))
out['critere_tenu'] = all(v['ecart_km'] < 1 and v['ecart_arcsec'] < 0.01 for v in out.values() if isinstance(v, dict))
json.dump(out, open(RESULTS / 'convergence_integrateur.json', 'w'), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False, indent=1))
