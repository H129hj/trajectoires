# Tournoi des modèles de la loi de précision (exploratoire) : quel modèle prédit le mieux l'erreur réelle de prédiction
# d'un objet JAMAIS VU ? Données : toutes les cellules déjà mesurées (apprentissage 60 objets, test 20, réplication 99),
# validation croisée PAR OBJET (aucun objet à la fois en apprentissage et en évaluation), mêmes plis pour tous.
# Candidats : modèle nul (médiane par horizon), loi v2 figée, v2 réajustée, v2 + nombre de nuits, v2 + nuits + stations
# + nombre de mesures, régression linéaire complète, gradient boosting (challenger d'apprentissage automatique).
# Ce tournoi ne remplace pas un test : la loi qu'il désigne (v3) devra être scellée puis jugée sur un tirage neuf.
# Sortie : results/tournoi_lois.json
import json, math
import numpy as np
from scipy.optimize import least_squares
from sklearn.ensemble import HistGradientBoostingRegressor
from trajectoires import corps_neuf as c
from trajectoires.chemins import RESULTS, REGISTRY

CFG = dict(plis=10, graine=2026, bootstrap=2000, phases=['apprentissage', 'test', 'replication'])
S2 = json.load(open(REGISTRY / 'loi_precision_v2_scellee_2026-12-09.json'))['coefficients']
CAP = math.log10(648000.0)


def nuits(des, L):
    """Nombre de nuits distinctes (écart > 0,4 j) parmi les mesures de la durée L, depuis les données brutes."""
    o, _ = c.obs_objet(des); t = np.sort([x[1] for x in o]); t = t[t <= t[0] + L + 1e-9]
    return int(1 + np.sum(np.diff(t) > 0.4)) if len(t) else 0


def lignes():
    rows = []
    for ph in CFG['phases']:
        for l in json.load(open(RESULTS / f'loi_precision_{ph}.json')):
            if not l.get('cellules') or l.get('arc_j', 0) <= 0:
                continue
            nn = nuits(l['des'], l['L_nom'])
            for ce in l['cellules']:
                if ce['err_med_arcsec'] > 0 and ce['h_med'] > 0:
                    rows.append(dict(des=l['des'], phase=ph, la=math.log10(l['arc_j']), lh=math.log10(ce['h_med']),
                                     ln=math.log10(max(nn, 1)), ls=math.log10(max(l['n_stations'], 1)), lm=math.log10(max(l['n_ajust'], 1)),
                                     hb=f"{ce['h_lo']}-{ce['h_hi']}", w=ce['n'], y=math.log10(ce['err_med_arcsec'])))
    return rows


def v2_forme(p, la, lh, extra=None):
    lin = p[0] + p[1] * la + p[2] * lh + (0 if extra is None else extra @ p[4:])
    return np.minimum(0.5 * np.log10(10 ** (2 * p[3]) + 10 ** (2 * lin)), CAP)


def ajuste_v2(R, cols):
    la, lh, y = R['la'], R['lh'], R['y']; X = np.stack([R[k] for k in cols], 1) if cols else None
    p0 = [S2['a'], S2['b'], S2['c'], S2['log10_plancher']] + [0.0] * len(cols)
    f = lambda p: v2_forme(p, la, lh, X) - y
    p = least_squares(f, p0, loss='soft_l1', f_scale=0.3).x
    return lambda Q: v2_forme(p, Q['la'], Q['lh'], np.stack([Q[k] for k in cols], 1) if cols else None), p


def candidats():
    def nul(A):
        m = {}
        for hb in set(A['hb']):
            m[hb] = float(np.median(A['y'][A['hb'] == hb]))
        g = float(np.median(A['y']))
        return lambda Q: np.array([m.get(h, g) for h in Q['hb']]), None
    def v2_fige(A):
        return lambda Q: v2_forme([S2['a'], S2['b'], S2['c'], S2['log10_plancher']], Q['la'], Q['lh']), None
    def lineaire(A):
        X = lambda Q: np.stack([np.ones(len(Q['y'])), Q['la'], Q['lh'], Q['ln'], Q['ls'], Q['lm'], Q['la'] * Q['lh']], 1)
        b, *_ = np.linalg.lstsq(X(A), A['y'], rcond=None)
        return lambda Q: np.minimum(X(Q) @ b, CAP), b
    def gbm(A):
        X = lambda Q: np.stack([Q['la'], Q['lh'], Q['ln'], Q['ls'], Q['lm']], 1)
        m = HistGradientBoostingRegressor(max_iter=300, learning_rate=0.05, max_leaf_nodes=15, min_samples_leaf=20,
                                          loss='absolute_error', random_state=0).fit(X(A), A['y'])
        return lambda Q: m.predict(X(Q)), None
    return {'modèle nul (médiane par horizon)': nul,
            'loi v2 figée (scellée)': v2_fige,
            'v2 réajustée': lambda A: ajuste_v2(A, []),
            'v2 + nombre de nuits': lambda A: ajuste_v2(A, ['ln']),
            'v2 + nuits + stations + mesures': lambda A: ajuste_v2(A, ['ln', 'ls', 'lm']),
            'régression linéaire complète': lineaire,
            'gradient boosting (5 variables)': gbm}


if __name__ == '__main__':
    rows = lignes()
    R = {k: np.array([r[k] for r in rows]) for k in rows[0]}
    objets = sorted(set(R['des'])); rng = np.random.default_rng(CFG['graine'])
    pli_obj = {o: i % CFG['plis'] for i, o in enumerate(rng.permutation(objets))}
    pli = np.array([pli_obj[d] for d in R['des']])
    pred = {n: np.full(len(R['y']), np.nan) for n in candidats()}; params = {}
    for k in range(CFG['plis']):
        A = {key: v[pli != k] for key, v in R.items()}; B = {key: v[pli == k] for key, v in R.items()}
        for n, fab in candidats().items():
            f, p = fab(A); pred[n][pli == k] = f(B)
    for n, fab in candidats().items():                       # coefficients sur toutes les données, pour lecture
        _, p = fab(R); params[n] = None if p is None else [round(float(x), 4) for x in p]
    # métriques par objet (unité indépendante), puis bootstrap sur les objets
    def metriques(idx):
        out = {}
        for n in pred:
            r = pred[n][idx] - R['y'][idx]
            out[n] = dict(ecart_abs_median=float(np.median(np.abs(r))), facteur_2=float(np.mean(np.abs(r) <= math.log10(2))),
                          facteur_10=float(np.mean(np.abs(r) <= 1)), biais=float(np.median(r)))
        return out
    tout = metriques(np.arange(len(R['y'])))
    par_obj = {o: np.nonzero(R['des'] == o)[0] for o in objets}; boot = {n: [] for n in pred}
    for _ in range(CFG['bootstrap']):
        idx = np.concatenate([par_obj[o] for o in rng.choice(objets, len(objets))])
        m = metriques(idx)
        for n in pred:
            boot[n].append(m[n]['ecart_abs_median'])
    ref = 'loi v2 figée (scellée)'; res = {}
    for n in pred:
        diff = np.array(boot[n]) - np.array(boot[ref])
        res[n] = {**{k: round(v, 4) for k, v in tout[n].items()},
                  'ic95_ecart': [round(float(x), 4) for x in np.percentile(boot[n], [2.5, 97.5])],
                  'gain_contre_v2_ic95': [round(float(x), 4) for x in np.percentile(-diff, [2.5, 97.5])],
                  'coefficients': params[n]}
    # par phase (dont la réplication, la plus dure pour la v2 figée)
    phase = {ph: {n: round(float(np.median(np.abs(pred[n][R['phase'] == ph] - R['y'][R['phase'] == ph]))), 4) for n in pred} for ph in CFG['phases']}
    json.dump(dict(config=CFG, cellules=len(rows), objets=len(objets), resultats=res, ecart_median_par_phase=phase),
              open(RESULTS / 'tournoi_lois.json', 'w'), ensure_ascii=False, indent=1)
    print(len(rows), 'cellules,', len(objets), 'objets')
    for n, v in sorted(res.items(), key=lambda kv: kv[1]['ecart_abs_median']):
        print(f"{n:36s} écart {v['ecart_abs_median']:.3f} {v['ic95_ecart']}  ×2 {v['facteur_2']:.2f}  ×10 {v['facteur_10']:.2f}  biais {v['biais']:+.3f}  gain/v2 {v['gain_contre_v2_ic95']}")
    print(json.dumps(phase, ensure_ascii=False))
