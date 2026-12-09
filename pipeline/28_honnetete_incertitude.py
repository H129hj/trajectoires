# L'incertitude annoncée par un ajustement est-elle honnête ? Test AGNOSTIQUE contre les vraies observations futures.
#
# Préenregistrement : registry/prereg_honnetete_2026-12-09.json (empreinte de ce script vérifiée au démarrage).
# Pour chaque géocroiseur (les 80 de l'univers) et chaque durée observée L ≥ 2 jours :
#   - ajustement robuste à 6 paramètres (départ : grille sur la première journée, puis durées croissantes) ;
#   - covariance FORMELLE (erreurs supposées indépendantes) et ROBUSTE (sandwich, blocs station × nuit) ;
#   - pour chaque observation réelle postérieure : écart prédit, ellipse prédite S = J V Jᵀ + σ²I (σ = rms de
#     l'ajustement, bruit de la mesure de vérité) et distance de Mahalanobis d² = rᵀ S⁻¹ r ;
#   - si l'incertitude est honnête, d² suit un χ² à 2 degrés : 95 % des vérités ont d² ≤ 5,991.
# Sortie : results/honnetete_incertitude.json, une ligne par objet × durée × classe d'horizon.
import hashlib, json, math, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from trajectoires import orbite
from trajectoires import corps_neuf as c
from trajectoires import yarkovsky as Y
from trajectoires.orbite import residus
from trajectoires.chemins import RACINE, RESULTS, REGISTRY

P = json.load(open(REGISTRY / 'prereg_honnetete_2026-12-09.json'))
for k, v in P['empreintes'].items():
    assert hashlib.sha256((RACINE / k).read_bytes()).hexdigest() == v, f'{k} a changé depuis le préenregistrement'
CHI2_95 = 5.991
D = Y.D[:6]


def graine(des):
    return int(hashlib.sha256(des.encode()).hexdigest()[:8], 16)


def mesure(des):
    c.rng = np.random.default_rng(graine(des))
    o, R = c.obs_objet(des)
    t = np.array([x[1] for x in o]); lignes = []
    i1 = np.where(t <= t[0] + 1)[0]
    if len(i1) < 3:
        return [dict(des=des, exclu='moins de 3 mesures le premier jour')]
    orbite.EPS = 2e-5
    t0g, _, best, _ = c.grille_adaptative([o[i] for i in i1], R[i1])
    orbite.EPS = 0.0
    x = np.hstack([best, 0.0]); dernier = i1[-1]
    for L in P['durees_j']:
        idx = np.where(t <= t[0] + L)[0]
        ligne = dict(des=des, L_nom=L)
        try:
            if idx[-1] == dernier and L != P['durees_j'][0]:
                ligne['exclu'] = 'aucune mesure nouvelle'; continue
            dernier = idx[-1]
            fit = [o[i] for i in idx]
            x, garde, rms = Y.ajuste7(t0g, x, fit, R[idx], libre_A2=False, iters=6, journal=f'{des} L={L}')
            apres = np.where(t > t[idx[-1]] + 0.5)[0]
            if not len(apres):
                ligne['exclu'] = 'aucune observation ultérieure'; continue
            tous = fit + [o[i] for i in apres]; Rt = np.vstack([R[idx], R[apres]])
            Ys = np.vstack([x] + [x + np.eye(7)[k] * Y.D[k] for k in range(6)])
            tt = np.array([q[1] for q in tous])
            f = Y.integre7(t0g, Ys, tt.min() - 1, tt.max() + 1)
            res = residus(f, tous, Rt); r0 = res[:, 0, :]
            J = np.transpose(-(res[:, 1:, :] - res[:, :1, :]) / D[None, :, None], (0, 2, 1))   # (n, 2, 6)
            nf = len(fit); g = garde
            Jf = J[:nf][g].reshape(-1, 6); A = np.linalg.inv(Jf.T @ Jf)
            V_form = A * rms ** 2
            M = np.zeros((6, 6)); blocs = {}
            for i in np.where(g)[0]:
                blocs.setdefault((fit[i][4], math.floor(fit[i][0])), []).append(i)
            for ix in blocs.values():
                s = J[:nf][ix].reshape(-1, 6).T @ r0[:nf][ix].ravel(); M += np.outer(s, s)
            V_rob = A @ M @ A
            H = tt[nf:] - t[idx[-1]]
            d2 = {}
            for nom, V in (('formelle', V_form), ('robuste', V_rob)):
                out = []
                for j in range(nf, len(tous)):
                    S = J[j] @ V @ J[j].T + np.eye(2) * rms ** 2
                    out.append(float(r0[j] @ np.linalg.solve(S, r0[j])))
                d2[nom] = np.array(out)
            ligne.update(arc_j=round(float(t[idx[-1]] - t[0]), 3), n_ajust=int(nf), n_blocs=len(blocs), rms=round(rms, 3),
                         facteur_robuste=round(float(math.sqrt(np.trace(V_rob) / np.trace(V_form))), 2), cellules=[])
            for lo, hi in P['classes_horizon_j']:
                m = (H >= lo) & (H < hi)
                if m.any():
                    ligne['cellules'].append(dict(h_lo=lo, n=int(m.sum()),
                                                  couv95_formelle=round(float(np.mean(d2['formelle'][m] <= CHI2_95)), 3),
                                                  couv95_robuste=round(float(np.mean(d2['robuste'][m] <= CHI2_95)), 3),
                                                  err_med_arcsec=round(float(np.median(np.sqrt((r0[nf:][m] ** 2).sum(1)))), 3)))
        except Exception as ex:
            ligne['erreur'] = str(ex)[:160]
        finally:
            lignes.append(ligne)
    return lignes


if __name__ == '__main__':
    with ProcessPoolExecutor(max_workers=P['processus']) as ex:
        res = [l for ls in ex.map(mesure, P['objets']) for l in ls]
    json.dump(res, open(RESULTS / 'honnetete_incertitude.json', 'w'), ensure_ascii=False, indent=1)
    # Couverture par objet (une valeur par objet et par durée, moyenne des cellules), puis médiane sur les objets
    for nom in ('formelle', 'robuste'):
        par_L = {}
        for l in res:
            if l.get('cellules'):
                n = sum(c_['n'] for c_ in l['cellules'])
                par_L.setdefault(l['L_nom'], []).append(sum(c_['n'] * c_[f'couv95_{nom}'] for c_ in l['cellules']) / n)
        print(nom, {L: (round(float(np.mean(v)), 3), len(v)) for L, v in sorted(par_L.items())})
