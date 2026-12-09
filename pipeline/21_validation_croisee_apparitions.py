# Validation croisée par apparition d'Apophis (préenregistrée : registry/prereg_validation_croisee_2026-12-09.json).
# Trois apparitions : A = 2004-2008, B = 2011-2015, C = 2019-2021. Pour chacune : ajustement sur les deux autres,
# avec 7 paramètres (A2 libre) puis 6 (A2 = 0), et prédiction de l'apparition cachée (erreur angulaire médiane, ″).
# Prédiction si l'effet Yarkovsky est réel : le modèle à 7 paramètres prédit mieux l'apparition cachée, au moins pour
# celle qui est la plus loin dans le temps des deux autres. Sortie : results/validation_croisee_apparitions.json
import json, numpy as np
from trajectoires import orbite
from trajectoires.orbite import *
from trajectoires import ajuste as A
from trajectoires.yarkovsky import ajuste7, predit
from trajectoires.chemins import *
assert orbite.EPS == 0.0

obs, R = list(A.obs), A.R
annee = np.array([2000 + (o[0] - 2451545.0) / 365.25 for o in obs])   # année décimale (J2000 + jours / 365,25)
APP = {'A': (2004, 2009), 'B': (2011, 2016), 'C': (2019, 2022)}
eT = json.load(open(PROCESSED / 'etat_2462000.json')); t0 = eT['t0']
res = {}
for nom, (a0, a1) in APP.items():
    cache = (annee >= a0) & (annee < a1); vu = ~cache
    ov, Rv = [o for o, k in zip(obs, vu) if k], R[vu]
    oc_, Rc = [o for o, k in zip(obs, cache) if k], R[cache]
    r = dict(cachee=f'{a0}-{a1 - 1}', n_ajustement=len(ov), n_cache=len(oc_))
    for lib, cle in ((True, '7p'), (False, '6p')):
        x, g, rms = ajuste7(t0, np.hstack([eT['x'], 0.0]), ov, Rv, libre_A2=lib, journal=f'{nom} {cle}')
        e = predit(t0, x, oc_, Rc)
        r[cle] = dict(A2=float('%.4g' % x[6]), rms_ajustement=round(rms, 4), erreur_mediane=round(float(np.median(e)), 3),
                      erreur_p95=round(float(np.percentile(e, 95)), 3))
    r['gain_7p'] = round(r['6p']['erreur_mediane'] / r['7p']['erreur_mediane'], 2)
    res[nom] = r; print(json.dumps({nom: r}, ensure_ascii=False), flush=True)
json.dump(res, open(RESULTS / 'validation_croisee_apparitions.json', 'w'), ensure_ascii=False, indent=1)
