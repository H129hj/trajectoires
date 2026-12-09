# EXPLORATOIRE (relais VPS, 09/12/2026) — sur les 60 objets d'APPRENTISSAGE seulement ; ne lit aucun objet de test.
# Question : les coefficients scellés de la loi v1 donnent b ≈ −c (−1,472 et +1,466). L'erreur ne dépendrait-elle que du
# rapport horizon / durée observée ? Et que reste-t-il dans la dispersion de 0,75 dex : l'objet, ou le point ?
# Comparaison honnête : validation croisée en retirant un objet entier à la fois (les points d'un objet ne sont pas indépendants).
# Sortie : results/exploratoire_loi_echelle.json
import json, math, pathlib
import numpy as np

R = pathlib.Path(__file__).resolve().parents[2]
L = json.load(open(R / 'results/loi_precision_apprentissage.json'))
rows = []
for l in L:
    for c in l.get('cellules', []):
        if l.get('arc_j', 0) > 0 and c['err_med_arcsec'] > 0:
            rows.append(dict(des=l['des'], la=math.log10(l['arc_j']), lh=math.log10(c['h_med']), le=math.log10(c['err_med_arcsec']),
                             ns=l['n_stations'], ln=math.log10(l['n_ajust']), grille=l.get('methode') == 'grille'))
des = np.array([r['des'] for r in rows]); y = np.array([r['le'] for r in rows])
la = np.array([r['la'] for r in rows]); lh = np.array([r['lh'] for r in rows])
ns = np.array([r['ns'] for r in rows]); ln = np.array([r['ln'] for r in rows]); gr = np.array([r['grille'] for r in rows], float)
lr = lh - la
one = np.ones_like(y)
MODELES = {
    'nul (constante par horizon ≈ lh seul)': np.c_[one, lh],
    'v1 libre (a, b, c, d)': np.c_[one, la, lh, la * lh],
    'rapport seul : a + k·log10(H/L)': np.c_[one, lr],
    'rapport + log10(stations)': np.c_[one, lr, np.log10(ns)],
    'rapport + log10(n mesures)': np.c_[one, lr, ln],
    'rapport + stations + n mesures + méthode': np.c_[one, lr, np.log10(ns), ln, gr],
}


def cv(X):
    err = np.empty_like(y)
    for d in np.unique(des):
        m = des == d
        p, *_ = np.linalg.lstsq(X[~m], y[~m], rcond=None)
        err[m] = y[m] - X[m] @ p
    return err


out = dict(n_points=int(len(y)), n_objets=int(len(np.unique(des))), modeles={})
for nom, X in MODELES.items():
    p, *_ = np.linalg.lstsq(X, y, rcond=None)
    e = cv(X)
    out['modeles'][nom] = dict(coefficients=[round(float(v), 3) for v in p],
                               ecart_abs_median_cv_dex=round(float(np.median(np.abs(e))), 3),
                               facteur_median_cv=round(10 ** float(np.median(np.abs(e))), 2),
                               part_a_facteur_2_cv=round(float(np.mean(np.abs(e) <= math.log10(2))), 3))
# Composantes de la dispersion du modèle « rapport seul » : part entre objets vs dans un objet
p, *_ = np.linalg.lstsq(MODELES['rapport seul : a + k·log10(H/L)'], y, rcond=None)
r = y - MODELES['rapport seul : a + k·log10(H/L)'] @ p
moy = {d: r[des == d].mean() for d in np.unique(des)}
entre = np.var([moy[d] for d in des]); dans = np.var([ri - moy[d] for ri, d in zip(r, des)])
out['dispersion_rapport_seul'] = dict(variance_totale=round(float(np.var(r)), 3), part_entre_objets=round(float(entre / np.var(r)), 3),
                                      part_dans_objet=round(float(dans / np.var(r)), 3))
# Bootstrap par objet de k (pente du rapport) et de b + c (v1 sans terme croisé)
rng = np.random.default_rng(20261209); ud = np.unique(des); ks, bc = [], []
for _ in range(1000):
    pick = rng.choice(ud, len(ud)); idx = np.concatenate([np.where(des == d)[0] for d in pick])
    ks.append(np.linalg.lstsq(np.c_[one, lr][idx], y[idx], rcond=None)[0][1])
    q = np.linalg.lstsq(np.c_[one, la, lh][idx], y[idx], rcond=None)[0]; bc.append(q[1] + q[2])
out['pente_k_IC95'] = [round(float(v), 3) for v in np.percentile(ks, [2.5, 50, 97.5])]
out['b_plus_c_IC95'] = [round(float(v), 3) for v in np.percentile(bc, [2.5, 50, 97.5])]
# Résidus par classe de rapport H/L : la loi est-elle une droite en log, ou y a-t-il plancher/plafond ?
bins = [-3, -1, 0, 1, 2, 3, 6]
out['residus_par_rapport'] = {f'[{a};{b}[': dict(n=int(((lr >= a) & (lr < b)).sum()),
                                                  residu_median=round(float(np.median(r[(lr >= a) & (lr < b)])), 3) if ((lr >= a) & (lr < b)).any() else None)
                              for a, b in zip(bins[:-1], bins[1:])}
(R / 'results/exploratoire_loi_echelle.json').write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n')
print(json.dumps(out, ensure_ascii=False, indent=1))
