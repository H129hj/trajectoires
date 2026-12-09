# Loi de précision AGNOSTIQUE : erreur réelle de prédiction en fonction de la durée observée et de l'horizon,
# mesurée contre les VRAIES observations ultérieures, pour n'importe quel géocroiseur.
#
# Préenregistrement : registry/prereg_loi_precision_2026-12-09.json (empreinte de ce script vérifiée au démarrage).
#   python pipeline/26_loi_precision.py apprentissage   -> 60 objets déjà en cache ; ajuste et scelle la loi
#   python pipeline/26_loi_precision.py test            -> 20 objets jamais vus, téléchargés seulement maintenant ;
#                                                         refuse de tourner si la loi n'est pas scellée
#
# Pour chaque objet, chaque durée nominale L (0,125 à 32 jours depuis la première mesure) :
#   - L ≤ 1 j : grille sur la fibre (ρ, ρ̇) (corps_neuf.grille_adaptative), meilleure orbite ;
#   - L > 1 j : moindres carrés robustes à 6 paramètres (yarkovsky.ajuste7, A2 = 0), départ de la durée précédente ;
#   - vérité : toutes les observations réelles postérieures d'au moins 0,5 j à la dernière mesure ajustée ;
#   - erreur angulaire (″) de chaque prédiction ; médiane par classe d'horizon.
# L'adoucissement EPS de corps_neuf n'est actif que pendant la grille ; ajustement et prédiction se font à EPS = 0.
# Une graine par objet (dérivée de sa désignation) : résultat indépendant de l'ordre et du parallélisme.
import hashlib, json, math, subprocess, sys, time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from trajectoires import orbite
from trajectoires import corps_neuf as c
from trajectoires import yarkovsky as Y
from trajectoires.chemins import RACINE, RAW, RESULTS, REGISTRY

PHASE = sys.argv[1]
P = json.load(open(REGISTRY / 'prereg_loi_precision_2026-12-09.json'))
for k, v in P['empreintes'].items():
    assert hashlib.sha256((RACINE / k).read_bytes()).hexdigest() == v, f'{k} a changé depuis le préenregistrement'
L_NOM = P['durees_nominales_j']
H_BINS = P['classes_horizon_j']
LOI = REGISTRY / 'loi_precision_scellee_2026-12-09.json'


def telecharge(des):
    """Téléchargement sûr : n'écrit le cache que si la réponse contient des observations."""
    f = RAW / f"obs_{des.replace(' ', '_')}.json"
    if f.exists():
        return
    for essai in range(3):
        txt = subprocess.run(['curl', '-s', '-m', '60', '-X', 'GET', 'https://data.minorplanetcenter.net/api/get-obs',
                              '-H', 'Content-Type: application/json',
                              '-d', json.dumps({"desigs": [des], "output_format": ["OBS80"]})],
                             capture_output=True, text=True).stdout
        try:
            d = json.loads(txt)
            if d and d[0].get('OBS80'):
                f.write_text(txt); return
        except json.JSONDecodeError:
            pass
        time.sleep(5)
    raise RuntimeError(f'MPC : pas de réponse valide pour {des}')


def graine(des):
    return int(hashlib.sha256(des.encode()).hexdigest()[:8], 16)


def mesure_objet(des):
    telecharge(des)
    c.rng = np.random.default_rng(graine(des))
    o, R = c.obs_objet(des)
    t = np.array([x[1] for x in o])
    t_debut = t[0]
    lignes, x, t0g, dernier = [], None, None, -1
    for L in L_NOM:
        idx = np.where(t <= t_debut + L)[0]
        ligne = dict(des=des, L_nom=L)
        try:
            if len(idx) < 3:
                ligne['exclu'] = 'moins de 3 mesures'; continue
            if idx[-1] == dernier:
                ligne['exclu'] = 'aucune mesure nouvelle'; continue
            dernier = idx[-1]
            sous = [o[i] for i in idx]
            if L <= 1 or x is None:
                orbite.EPS = 2e-5
                t0g, _, best, info = c.grille_adaptative(sous, R[idx])
                orbite.EPS = 0.0
                x = np.hstack([best, 0.0]); ligne['methode'] = 'grille'
            else:
                orbite.EPS = 0.0
                x, garde, rms = Y.ajuste7(t0g, x, sous, R[idx], libre_A2=False, iters=6, journal=f'{des} L={L}')
                ligne['methode'] = 'moindres carres'; ligne['rms_ajustement'] = round(rms, 3)
            apres = np.where(t > t[idx[-1]] + 0.5)[0]
            if not len(apres):
                ligne['exclu'] = 'aucune observation ultérieure'; continue
            orbite.EPS = 0.0
            e = Y.predit(t0g, x, [o[i] for i in apres], R[apres])
            H = t[apres] - t[idx[-1]]
            ligne.update(arc_j=round(float(t[idx[-1]] - t_debut), 4), n_ajust=int(len(idx)),
                         n_stations=len({o[i][4] for i in idx}), cellules=[])
            for lo, hi in H_BINS:
                m = (H >= lo) & (H < hi)
                if m.any():
                    ligne['cellules'].append(dict(h_lo=lo, h_hi=hi, n=int(m.sum()), h_med=round(float(np.median(H[m])), 3),
                                                  err_med_arcsec=round(float(np.median(e[m])), 4)))
        except Exception as ex:
            ligne['erreur'] = str(ex)[:160]
            orbite.EPS = 0.0
        finally:
            lignes.append(ligne)
    return lignes


def points(lignes):
    """Une valeur par objet × durée × classe d'horizon : (log10 arc, log10 horizon, log10 erreur)."""
    pts = []
    for l in lignes:
        for cl in l.get('cellules', []):
            if l['arc_j'] > 0 and cl['err_med_arcsec'] > 0:
                pts.append((l['des'], l['L_nom'], (cl['h_lo'], cl['h_hi']), math.log10(l['arc_j']),
                            math.log10(cl['h_med']), math.log10(cl['err_med_arcsec'])))
    return pts


def loi(p, la, lh):
    return p[0] + p[1] * la + p[2] * lh + p[3] * la * lh


if __name__ == '__main__':
    objets = P['objets_apprentissage'] if PHASE == 'apprentissage' else P['objets_test']
    if PHASE == 'test':
        assert LOI.exists(), 'la loi doit être scellée avant le test'
        assert all(not (RAW / f"obs_{d.replace(' ', '_')}.json").exists() for d in objets), 'un objet de test a déjà été téléchargé'
    with ProcessPoolExecutor(max_workers=P['processus']) as ex:
        res = [l for ls in ex.map(mesure_objet, objets) for l in ls]
    sortie = RESULTS / f'loi_precision_{PHASE}.json'
    json.dump(res, open(sortie, 'w'), ensure_ascii=False, indent=1)
    pts = points(res)
    A = np.array([[1, a, h, a * h] for *_, a, h, _ in pts]); b = np.array([e for *_, e in pts])
    if PHASE == 'apprentissage':
        p, *_ = np.linalg.lstsq(A, b, rcond=None)
        r = b - A @ p
        nul = {}
        for (_, _, hb, _, _, e) in pts:
            nul.setdefault(str(hb), []).append(e)
        nul = {k: float(np.median(v)) for k, v in nul.items()}
        scelle = dict(objet='Loi de précision ajustée sur les 60 objets d\'apprentissage, scellée avant le téléchargement des 20 objets de test',
                      forme='log10(erreur″) = a + b·log10(arc, j) + c·log10(horizon, j) + d·log10(arc)·log10(horizon)',
                      coefficients=dict(a=p[0], b=p[1], c=p[2], d=p[3]), n_points=len(pts),
                      r2=float(1 - (r ** 2).sum() / ((b - b.mean()) ** 2).sum()), dispersion_log10=float(np.std(r)),
                      modele_nul_median_par_horizon=nul,
                      sha256_resultats=hashlib.sha256(open(sortie, 'rb').read()).hexdigest(),
                      date_utc=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()))
        assert not LOI.exists(), 'loi déjà scellée : on ne la réécrit pas'
        LOI.write_text(json.dumps(scelle, ensure_ascii=False, indent=1, sort_keys=True) + '\n')
        print(json.dumps(scelle, ensure_ascii=False, indent=1))
    else:
        S = json.load(open(LOI)); q = [S['coefficients'][k] for k in 'abcd']
        cell = {}
        for (des, L, hb, la, lh, e) in pts:
            cell.setdefault((L, hb), []).append((e - loi(q, la, lh), e - S['modele_nul_median_par_horizon'].get(str(hb), np.nan)))
        elig = {k: v for k, v in cell.items() if len(v) >= P['criteres']['objets_min_par_cellule']}
        ok = {str(k): abs(float(np.median([r for r, _ in v]))) <= math.log10(2) for k, v in elig.items()}
        part = sum(ok.values()) / max(len(ok), 1)
        err_loi = float(np.median([abs(r) for v in cell.values() for r, _ in v]))
        err_nul = float(np.nanmedian([abs(n) for v in cell.values() for _, n in v]))
        c1 = part >= P['criteres']['part_cellules_min']; c2 = err_loi < err_nul
        print(json.dumps(dict(cellules_eligibles=len(ok), part_a_facteur_2=round(part, 3), cellules=ok,
                              erreur_log_mediane_loi=round(err_loi, 3), erreur_log_mediane_modele_nul=round(err_nul, 3),
                              C1=c1, C2=c2, verdict='corroboré' if (c1 and c2) else 'réfuté'), ensure_ascii=False, indent=1))
