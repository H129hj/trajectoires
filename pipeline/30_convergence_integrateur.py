# SP 2.5 : l'intégrateur numérique est-il assez précis ? On propage l'état d'Apophis avec la tolérance du projet
# (rtol = 1e-11) et avec une tolérance 100 fois plus stricte (1e-13), de 2004 à 2029, et on mesure l'écart en km
# et en secondes d'arc vu de la Terre. Critère écrit avant le calcul : l'écart doit rester sous 1 km et sous 0,01″
# (vingt fois sous le bruit des mesures) sur tout l'intervalle. Sortie : results/convergence_integrateur.json
import json
import numpy as np
from trajectoires.orbite import integre, terre, AU
from trajectoires import config
from trajectoires.chemins import PROCESSED, RESULTS

CFG = config.charge('integrateur')            # paramètres : configs/integrateur.json
R_PROJET, R_STRICT = CFG['rtol_projet'], CFG['rtol_strict']
e = json.load(open(PROCESSED / CFG['etat'])); t0, x = e['t0'], np.array(e['x'])
dates = CFG['dates']
f = {r: integre(t0, x[None, :], min(dates.values()) - 1, max(dates.values()) + 1, rtol=r) for r in (R_PROJET, R_STRICT)}
out = {}
for d, jd in dates.items():
    a, b = f[R_PROJET](jd)[0][:3], f[R_STRICT](jd)[0][:3]
    dist = np.linalg.norm(a - terre(jd)) * AU
    out[d] = dict(ecart_km=round(float(np.linalg.norm(a - b) * AU), 6), ecart_arcsec=round(float(np.linalg.norm(a - b) * AU / dist * 206264.8), 6))
KM, ARC = CFG['criteres']['ecart_km_max'], CFG['criteres']['ecart_arcsec_max']
out['critere_tenu'] = all(v['ecart_km'] < KM and v['ecart_arcsec'] < ARC for v in out.values() if isinstance(v, dict))
json.dump(out, open(RESULTS / 'convergence_integrateur.json', 'w'), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False, indent=1))
