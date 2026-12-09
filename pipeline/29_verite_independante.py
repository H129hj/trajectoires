# T3 : la « vérité » est-elle indépendante de l'ajustement ? Une cible observée par une station déjà présente dans la
# nuit d'ajustement partage son erreur systématique. On reconstruit la station de chaque cible d'O1 et d'O1-bis (même
# règle de choix que pipeline/18 et 20 ; contrôle : les jours recalculés doivent égaler ceux des résultats), puis on
# compare la couverture à 95 % et l'erreur entre cibles « station partagée » et « station indépendante ».
# Préenregistrement : registry/prereg_verite_independante_2026-12-09.json. Sortie : results/verite_independante.json
import json, hashlib
import numpy as np
from trajectoires import corps_neuf as c
from trajectoires.chemins import RACINE, RESULTS, REGISTRY

P = json.load(open(REGISTRY / 'prereg_verite_independante_2026-12-09.json'))
assert hashlib.sha256((RACINE / 'pipeline/29_verite_independante.py').read_bytes()).hexdigest() == P['empreinte_script']
lignes = []
for fichier in ('aveugle_O1_resultats.json', 'aveugle_O1bis_resultats.json'):
    for r in json.load(open(RESULTS / fichier)):
        if 'cibles' not in r:
            continue
        o, _ = c.obs_objet(r['des']); t = np.array([x[1] for x in o]); fen = r['fenetre_j']
        nuit = {o[i][4] for i in np.where(t <= t[0] + fen)[0]}
        cib = []
        for h in (1, 3, 7, 30):
            j = np.where(t >= t[0] + max(h, fen + 0.5))[0]
            if len(j) and t[j[0]] < t[0] + h * 1.5 + 1 and j[0] not in cib:
                cib.append(j[0])
        assert len(cib) == len(r['cibles'])
        for j, x in zip(cib, r['cibles']):
            assert abs(round(o[j][1] - t[0], 2) - x['jours']) < 0.011
            lignes.append(dict(test=fichier[8:-15], des=r['des'], fenetre=fen, jours=x['jours'], station=o[j][4],
                               partagee=o[j][4] in nuit, rang=x['rang'], err=x['err_centre_arcmin']))
res = {}
for fen in (0.125, 1.0):
    for p in (True, False):
        s = [l for l in lignes if l['fenetre'] == fen and l['partagee'] == p]
        res[f"{'3h' if fen == 0.125 else '24h'} {'partagee' if p else 'independante'}"] = dict(
            n=len(s), objets=len({l['des'] for l in s}), couv95=round(float(np.mean([l['rang'] <= .95 for l in s])), 3) if s else None,
            couv50=round(float(np.mean([l['rang'] <= .5 for l in s])), 3) if s else None,
            err_med_arcmin=round(float(np.median([l['err'] for l in s])), 2) if s else None)
for k in ('3h', '24h'):
    a, b = res[f'{k} partagee'], res[f'{k} independante']
    if a['n'] and b['n']:
        res[f'{k} ecart_couv95_points'] = round(100 * (a['couv95'] - b['couv95']), 1)
json.dump(dict(cibles=lignes, synthese=res), open(RESULTS / 'verite_independante.json', 'w'), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False, indent=1))
