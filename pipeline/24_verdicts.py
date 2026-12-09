# Verdict d'un test à l'aveugle (O1, O1-bis), calcul versionné (audit du 09/12/2026, constat 11).
# Règle de lecture fixée par registry/additif_audit_2026-12-09.json, AVANT l'agrégat d'O1-bis :
#   - par strate (3 h, 24 h) et PAR FENÊTRE d'horizon (J+1/2 = [0 ; 2,5) j, J+30/60 = [15 ; 60) j) ;
#   - région à 95 % : couverture ≥ 85 % à chaque fenêtre ;
#   - région à 50 % : couverture dans [35 ; 65] % à chaque fenêtre (lecture stricte) ;
#     la lecture « toutes cibles confondues » est publiée comme information, elle ne décide pas ;
#   - une fenêtre dont le rayon médian de la région à 95 % dépasse 600′ est « non informative » :
#     elle ne peut pas faire passer le critère à 95 % ;
#   - verdict : « réfuté » si un critère est manqué ; « non corroboré » si rien n'est manqué mais
#     qu'une fenêtre est non informative ; sinon « corroboré ».
# Intervalles : bootstrap sur les objets (4 000 tirages, graine 0). Rappel : le rang isotrope peut
# surestimer la couverture des nuages allongés (M12) ; toute couverture est donc une borne haute.
# Usage : python pipeline/24_verdicts.py results/aveugle_O1bis_resultats.json [sortie.json]
import hashlib, json, sys
import numpy as np

FENETRES = {'J+1/2': (0, 2.5), 'J+30/60': (15, 60)}
STRATES = {'3h': 0.125, '24h': 1.0}
NON_INFORMATIF_ARCMIN = 600


def couverture(objets, p, lo, hi, rng, B=4000):
    po = [[x['rang'] <= p for x in r['cibles'] if lo <= x['jours'] < hi] for r in objets]
    po = [v for v in po if v]
    if not po:
        return None
    tot = lambda o: sum(map(sum, o)) / sum(map(len, o))
    bs = [tot([po[i] for i in rng.integers(len(po), size=len(po))]) for _ in range(B)]
    return dict(c=round(tot(po), 3), ic=[round(float(np.percentile(bs, 2.5)), 3), round(float(np.percentile(bs, 97.5)), 3)],
                n_cibles=sum(map(len, po)), n_objets=len(po))


def verdict(chemin):
    R = json.load(open(chemin))
    rng = np.random.default_rng(0)
    out = dict(fichier_source=chemin, sha256_source=hashlib.sha256(open(chemin, 'rb').read()).hexdigest(),
               regle='registry/additif_audit_2026-12-09.json, regle_de_lecture_O1bis',
               exclusions={f"{r['des']} {'3h' if r['fenetre_j'] == 0.125 else '24h'}": r.get('exclu', r.get('erreur'))
                           for r in R if 'cibles' not in r},
               strates={})
    for nom, fen in STRATES.items():
        objs = [r for r in R if 'cibles' in r and r['fenetre_j'] == fen]
        S = dict(n_objets=len(objs))
        manque, non_info = [], []
        for w, (lo, hi) in FENETRES.items():
            c50, c95 = couverture(objs, .5, lo, hi, rng), couverture(objs, .95, lo, hi, rng)
            ray = [x['rayon95_arcmin'] for r in objs for x in r['cibles'] if lo <= x['jours'] < hi]
            med = round(float(np.median(ray)), 1) if ray else None
            S[w] = dict(c50=c50, c95=c95, rayon95_median_arcmin=med)
            if c95 is None or c50 is None:
                manque.append(f'{w} : aucune cible'); continue
            if c95['c'] < .85: manque.append(f"{w} : 95 % à {c95['c']:.1%}")
            if not .35 <= c50['c'] <= .65: manque.append(f"{w} : 50 % à {c50['c']:.1%}")
            if med is not None and med > NON_INFORMATIF_ARCMIN: non_info.append(f'{w} : rayon médian {med}′')
        S['toutes_cibles_information'] = dict(c50=couverture(objs, .5, 0, 1e9, rng), c95=couverture(objs, .95, 0, 1e9, rng))
        ec = [x['err_centre_arcmin'] for r in objs for x in r['cibles']]
        eg = [x['err_grand_cercle_arcmin'] for r in objs for x in r['cibles']]
        if ec:
            S['err_centre_med_arcmin'] = round(float(np.median(ec)), 2)
            S['err_grand_cercle_med_arcmin'] = round(float(np.median(eg)), 2)
            S['centre_meilleur_que_grand_cercle'] = round(float(np.mean(np.array(ec) < np.array(eg))), 3)
        S['criteres_manques'] = manque
        S['fenetres_non_informatives'] = non_info
        S['verdict'] = 'réfuté' if manque else ('non corroboré' if non_info else 'corroboré')
        out['strates'][nom] = S
    return out


if __name__ == '__main__':
    v = verdict(sys.argv[1])
    txt = json.dumps(v, ensure_ascii=False, indent=1, sort_keys=True)
    if len(sys.argv) > 2:
        open(sys.argv[2], 'w').write(txt + '\n')
    print(txt)
