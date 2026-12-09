# Validation croisée contre validation dans le temps (exploratoire). Mêmes modèles que le tournoi des lois (pipeline/41),
# mêmes 1 839 cellules, quatre façons de séparer apprentissage et évaluation :
#   1. croisée NAÏVE, cellule par cellule : un même objet peut être des deux côtés (fuite volontaire, la mauvaise pratique) ;
#   2. croisée PAR OBJET : aucun objet des deux côtés (notre schéma) ;
#   3. MACHINE À REMONTER LE TEMPS : on apprend sur les objets découverts avant une date, on évalue sur ceux découverts
#      après, en avançant la date (validation glissante, « rolling origin ») ;
#   4. EXTRAPOLATION EN DURÉE : on apprend sur les arcs courts (L ≤ 2 j), on évalue sur les arcs longs (L ≥ 4 j), le cas
#      d'usage réel : prédire l'erreur d'un objet qu'on suivra plus longtemps.
# L'écart entre 1, 2 et 3 mesure ce que la fuite et le changement d'époque font croire. Sortie : results/cross_contre_temps.json
import importlib.util, json, math
import numpy as np
from trajectoires import config
from trajectoires import corps_neuf as c
from trajectoires.chemins import RACINE, RESULTS

CFG = config.charge('cross_contre_temps')
spec = importlib.util.spec_from_file_location('t41', RACINE / 'pipeline' / '41_tournoi_lois.py')
T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)


def decouverte(des):
    """Première mesure de l'année de désignation (les mesures antérieures sont des retrouvailles sur archives)."""
    o, _ = c.obs_objet(des); t = np.array(sorted(x[0] for x in o))
    t = t[t >= CFG['jd_debut_annee']]
    return float(t[0]) if len(t) else float('nan')


def evalue(R, plis):
    """plis : liste de (masque apprentissage, masque évaluation). Rend l'écart absolu médian (dex) par modèle."""
    pred = {n: np.full(len(R['y']), np.nan) for n in T.candidats()}
    for a, e in plis:
        A = {k: v[a] for k, v in R.items()}; B = {k: v[e] for k, v in R.items()}
        for n, fab in T.candidats().items():
            f, _ = fab(A); pred[n][e] = f(B)
    ev = np.any([e for _, e in plis], axis=0)
    return {n: dict(ecart=round(float(np.median(np.abs(p[ev] - R['y'][ev]))), 4),
                    facteur_2=round(float(np.mean(np.abs(p[ev] - R['y'][ev]) <= math.log10(2))), 3),
                    biais=round(float(np.median(p[ev] - R['y'][ev])), 4)) for n, p in pred.items()}, int(ev.sum())


if __name__ == '__main__':
    rows = T.lignes(); R = {k: np.array([r[k] for r in rows]) for k in rows[0]}
    objets = sorted(set(R['des'])); dec = {o: decouverte(o) for o in objets}
    R['t'] = np.array([dec[d] for d in R['des']]); rng = np.random.default_rng(CFG['graine']); K = CFG['plis']
    schemas = {}
    # 1. croisée naïve par cellule
    pc = rng.permutation(len(R['y'])) % K
    schemas['croisée naïve (cellules)'] = evalue(R, [(pc != k, pc == k) for k in range(K)])
    # 2. croisée par objet
    po = {o: i % K for i, o in enumerate(rng.permutation(objets))}; p = np.array([po[d] for d in R['des']])
    schemas['croisée par objet'] = evalue(R, [(p != k, p == k) for k in range(K)])
    # 3. machine à remonter le temps : origines glissantes aux quantiles de la date de découverte
    ordre = sorted(objets, key=lambda o: dec[o]); n = len(ordre); plis = []
    for q in CFG['origines_quantiles']:
        i0, i1 = int(q * n), int(min(1.0, q + CFG['pas_quantile']) * n)
        app, ev = set(ordre[:i0]), set(ordre[i0:i1])
        plis.append((np.isin(R['des'], list(app)), np.isin(R['des'], list(ev))))
    schemas['machine à remonter le temps'] = evalue(R, plis)
    # 3 bis. le même, à rebours (ce que faisait la réplication : apprendre sur les récents, juger les anciens)
    plis_r = [(np.isin(R['des'], list(ordre[n - int(q * n):])), np.isin(R['des'], list(ordre[max(0, n - int(min(1.0, q + CFG['pas_quantile']) * n)):n - int(q * n)])))
              for q in CFG['origines_quantiles']]
    schemas['temps à rebours'] = evalue(R, plis_r)
    # 4. extrapolation en durée, par objet (évaluation sur des objets jamais vus ET des durées jamais vues)
    L = 10 ** R['la']; plis4 = []
    for k in range(K):
        plis4.append(((p != k) & (L <= CFG['duree_courte_max_j']), (p == k) & (L >= CFG['duree_longue_min_j'])))
    schemas['extrapolation en durée'] = evalue(R, plis4)
    out = dict(config=CFG, cellules=len(rows), objets=n,
               decouverte_jd=dict(min=round(min(dec.values()), 1), max=round(max(dec.values()), 1)),
               schemas={s: dict(cellules_evaluees=v[1], modeles=v[0]) for s, v in schemas.items()})
    json.dump(out, open(RESULTS / 'cross_contre_temps.json', 'w'), ensure_ascii=False, indent=1)
    noms = list(T.candidats())
    print(f"{'modèle':36s}" + ''.join(f'{s[:18]:>20s}' for s in schemas))
    for m in noms:
        print(f'{m:36s}' + ''.join(f"{schemas[s][0][m]['ecart']:>20.3f}" for s in schemas))
    print('cellules évaluées :', {s: v[1] for s, v in schemas.items()})
