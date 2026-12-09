# Test de Yarkovsky adapté à son identifiabilité (registry/prereg_yarkovsky_fin_arc_2026-12-09.json).
# La validation croisée par apparition a montré qu'avec deux apparitions A2 n'est pas identifiable. Ici les trois
# apparitions restent dans l'ajustement : on cache seulement la fin de l'arc, à partir du 01/04/2021 (JD 2459305,5 UTC),
# et on la prédit avec 7 paramètres (A2 libre) puis 6 (A2 = 0). Sortie : results/yarkovsky_fin_arc.json
import json, numpy as np
from trajectoires import orbite
from trajectoires.orbite import *
from trajectoires import ajuste as A
from trajectoires.yarkovsky import ajuste7, predit
from trajectoires.chemins import *
assert orbite.EPS == 0.0
obs, R = list(A.obs), A.R
cache = np.array([o[0] >= 2459305.5 for o in obs]); vu = ~cache
ov, Rv = [o for o, k in zip(obs, vu) if k], R[vu]
oc_, Rc = [o for o, k in zip(obs, cache) if k], R[cache]
eT = json.load(open(PROCESSED / 'etat_2462000.json')); t0 = eT['t0']
res = dict(n_ajustement=len(ov), n_cache=len(oc_))
for lib, cle in ((True, '7p'), (False, '6p')):
    x, g, rms = ajuste7(t0, np.hstack([eT['x'], 0.0]), ov, Rv, libre_A2=lib, iters=9, journal=cle)
    e = predit(t0, x, oc_, Rc)
    res[cle] = dict(A2=float('%.4g' % x[6]), rms_ajustement=round(rms, 4), erreur_mediane=round(float(np.median(e)), 3), erreur_p95=round(float(np.percentile(e, 95)), 3))
print(json.dumps(res, ensure_ascii=False, indent=1)); json.dump(res, open(RESULTS / 'yarkovsky_fin_arc.json', 'w'), ensure_ascii=False, indent=1)
