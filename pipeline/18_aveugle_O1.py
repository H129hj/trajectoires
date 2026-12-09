# O1 : test à l'aveugle sur les 20 géocroiseurs tirés le 09/12/2026 (registry/prereg_2026-12-09.json), méthode
# grille_adaptative gelée par registry/prereg_iter4_2026-12-09.json (empreintes vérifiées au démarrage).
# Même logique que corps_neuf.teste_grille : nuit initiale de 3 h ou 24 h, cibles au premier passage après J+1, 3, 7, 30
# (acceptées avant 1,5·h + 1 j), rang de la vérité par noyau, erreurs du centre et du grand cercle.
# Strates par durée RÉELLE d'arc : 3 h (arc ≤ 3 h) ; 24 h (arc ≥ 12 h, sinon exclu de la strate).
# Variable de stratification ajoutée (EDA, M5) : la première nuit précède-t-elle la ligne de découverte « * » ?
# Sortie : results/aveugle_O1_resultats.json (réécrit après chaque objet).
import json, hashlib, sys, time, numpy as np
from trajectoires import corps_neuf as c
from trajectoires.orbite import *
from trajectoires.chemins import *

gel = json.load(open(REGISTRY / 'prereg_iter4_2026-12-09.json'))['empreintes']
for k, v in gel.items():
    if k.startswith('src/'):
        assert hashlib.sha256((RACINE / k).read_bytes()).hexdigest() == v, f'{k} a changé depuis le gel : O1 refusé'
tirage = json.load(open(REGISTRY / 'prereg_2026-12-09.json'))['tirage_O1']
assert len(tirage) == 20
out = []
for des in tirage:
    o, R = c.obs_objet(des)                        # télécharge et met en cache data/raw/obs_<des>.json
    lignes = json.load(open(RAW / f"obs_{des.replace(' ', '_')}.json"))[0]['OBS80'].splitlines()
    t = np.array([x[1] for x in o])
    decs = [x for l in lignes if l[12:13] == '*' for x in lire_obs80([l], c.oc)]
    pre_decouverte = bool(decs) and bool(decs[0][1] - t[0] > 0.5)
    for fen in (0.125, 1.0):
        T = time.time()
        try:
            i1 = np.where(t <= t[0] + fen)[0]
            arc_h = (t[i1[-1]] - t[0]) * 24
            if len(i1) < 3: r = dict(des=des, fenetre_j=fen, exclu='moins de 3 mesures'); raise StopIteration
            if fen == 1.0 and arc_h < 12: r = dict(des=des, fenetre_j=fen, arc_h=round(arc_h, 2), exclu='arc < 12 h (hors strate 24 h)'); raise StopIteration
            nuit = [o[i] for i in i1]
            t0, X, best, info = c.grille_adaptative(nuit, R[i1])
            cib = []
            for h in (1, 3, 7, 30):
                j = np.where(t >= t[0] + max(h, fen + 0.5))[0]
                if len(j) and t[j[0]] < t[0] + h * 1.5 + 1 and j[0] not in cib: cib.append(j[0])
            if not cib: r = dict(des=des, fenetre_j=fen, exclu='aucune cible'); raise StopIteration
            f = integre(t0, np.vstack([best, X]), t0, t[cib].max() + 0.1, rtol=1e-9)
            res = []
            for j in cib:
                ra, de = c.radec_nuage(f, o[j][1], R[j])
                U = c.vec(ra[1:], de[1:]); u = c.unit(o[j][2], o[j][3])
                cm = U.mean(0); cm /= np.linalg.norm(cm)
                ray = np.degrees(np.arccos(np.clip(U @ cm, -1, 1))) * 60
                err = lambda v: float(np.degrees(np.arccos(np.clip(v @ u, -1, 1))) * 60)
                res.append(dict(jours=round(o[j][1] - t[0], 2), rang=round(c.rang_noyau(U, u), 3), rayon95_arcmin=round(float(np.percentile(ray, 95)), 3),
                                err_centre_arcmin=round(err(cm), 3), err_grand_cercle_arcmin=round(err(c.grand_cercle(nuit, o[j][1])), 3)))
            r = dict(des=des, fenetre_j=fen, n_nuit=len(nuit), arc_h=round(arc_h, 2), n_stations=len({x[4] for x in nuit}),
                     pre_decouverte=pre_decouverte, **info, cibles=res)
        except StopIteration:
            pass
        except Exception as e:
            r = dict(des=des, fenetre_j=fen, erreur=str(e)[:160])
        out.append(r); print(json.dumps(r, ensure_ascii=False), f'{time.time() - T:.0f}s', flush=True)
        json.dump(out, open(RESULTS / 'aveugle_O1_resultats.json', 'w'), ensure_ascii=False, indent=1)
