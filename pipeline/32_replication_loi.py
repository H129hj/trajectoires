# Réplication de la loi de précision v2 (figée, registry/loi_precision_v2_scellee_2026-12-09.json) sur un tirage NEUF :
# 100 géocroiseurs découverts en juin-août 2025 (data/raw/neo_ete2025.json, JPL SBDB), dont des objets suivis moins
# de 31 jours (réponse partielle au biais de survie). Préenregistrement : registry/prereg_replication_loi_2026-12-09.json.
# Réutilise la mesure de pipeline/26 (même chaîne, même découpage). Sorties : results/loi_precision_replication.json
import hashlib, importlib.util, json, math, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from trajectoires.chemins import RACINE, RAW, RESULTS, REGISTRY

P = json.load(open(REGISTRY / 'prereg_replication_loi_2026-12-09.json'))
CORR = REGISTRY / 'prereg_replication_loi_correctif_2026-12-09.json'
if CORR.exists():                       # correctif scellé : nouvelle empreinte de ce seul script
    P['empreintes'].update(json.load(open(CORR))['empreintes'])
REPRISE = REGISTRY / 'additif_replication_reprise_2026-12-09.json'
if REPRISE.exists():                    # reprise scellée après une interruption : nouvelle empreinte et fichiers déjà là
    P['empreintes'].update(json.load(open(REPRISE))['empreintes'])
for k, v in P['empreintes'].items():
    assert hashlib.sha256((RACINE / k).read_bytes()).hexdigest() == v, f'{k} a changé depuis le préenregistrement'
sys.argv = [sys.argv[0], 'replication']
spec = importlib.util.spec_from_file_location('loi26', RACINE / 'pipeline' / '26_loi_precision.py')
M = importlib.util.module_from_spec(spec); sys.modules['loi26'] = M; spec.loader.exec_module(M)
spec = importlib.util.spec_from_file_location('v31', RACINE / 'pipeline' / '31_verdict_loi.py')

if __name__ == '__main__':
    deja = json.load(open(REPRISE))['fichiers_deja_telecharges'] if REPRISE.exists() else {}
    for d in P['objets']:              # un fichier présent doit être l'un de ceux scellés à la reprise, octet pour octet
        f = RAW / f"obs_{d.replace(' ', '_')}.json"
        if f.exists():
            assert deja.get(f.name) == hashlib.sha256(f.read_bytes()).hexdigest(), f'{f.name} présent sans être scellé'
    with ProcessPoolExecutor(max_workers=P['processus']) as ex:
        res = [l for ls in ex.map(M.mesure_objet, P['objets']) for l in ls]
    json.dump(res, open(RESULTS / 'loi_precision_replication.json', 'w'), ensure_ascii=False, indent=1)
    arc_sbdb = {r[0]: int(r[4] or 0) for r in json.load(open(RAW / 'neo_ete2025.json'))['data']}
    S2 = json.load(open(REGISTRY / 'loi_precision_v2_scellee_2026-12-09.json'))['coefficients']
    S1 = json.load(open(REGISTRY / 'loi_precision_scellee_2026-12-09.json'))
    def v2(la, lh):
        lin = S2['a'] + S2['b'] * la + S2['c'] * lh
        return min(0.5 * math.log10(10 ** (2 * S2['log10_plancher']) + 10 ** (2 * lin)), math.log10(648000.0))
    out = {}
    for strate, sel in (('toutes', lambda d: True), ('suivis < 31 j', lambda d: arc_sbdb[d] < 31), ('suivis ≥ 31 j', lambda d: arc_sbdb[d] >= 31)):
        pts = [(l['des'], l['L_nom'], (c['h_lo'], c['h_hi']), math.log10(l['arc_j']), math.log10(c['h_med']), math.log10(c['err_med_arcsec']))
               for l in res for c in l.get('cellules', []) if sel(l['des']) and l.get('arc_j', 0) > 0 and c['err_med_arcsec'] > 0]
        cell = {}
        for des, L, hb, la, lh, le in pts:
            cell.setdefault((L, hb), []).append((le - v2(la, lh), le - S1['modele_nul_median_par_horizon'][str(hb)]))
        elig = {k: v for k, v in cell.items() if len(v) >= P['criteres']['objets_min_par_cellule']}
        ok = [abs(float(np.median([r for r, _ in v]))) <= math.log10(2) for v in elig.values()]
        r = np.array([p[5] - v2(p[3], p[4]) for p in pts])
        e_loi = float(np.median(np.abs(r))) if len(r) else None
        e_nul = float(np.median([abs(n) for v in cell.values() for _, n in v])) if cell else None
        out[strate] = dict(objets=len({p[0] for p in pts}), points=len(pts), cellules_eligibles=len(ok),
                           part_cellules_facteur_2=round(sum(ok) / max(len(ok), 1), 3),
                           part_points_facteur_2=round(float(np.mean(np.abs(r) <= math.log10(2))), 3) if len(r) else None,
                           part_points_facteur_10=round(float(np.mean(np.abs(r) <= 1)), 3) if len(r) else None,
                           biais_log_median=round(float(np.median(r)), 3) if len(r) else None,
                           ecart_log_median_loi=round(e_loi, 3) if e_loi is not None else None,
                           ecart_log_median_nul=round(e_nul, 3) if e_nul is not None else None)
    t = out['toutes']
    out['C1'] = t['part_cellules_facteur_2'] >= P['criteres']['part_cellules_min']
    out['C2'] = t['ecart_log_median_loi'] < t['ecart_log_median_nul']
    out['verdict'] = 'corroboré' if out['C1'] and out['C2'] else 'réfuté'
    out['exclusions'] = {f"{l['des']} L={l['L_nom']}": l.get('exclu') or l.get('erreur') for l in res if 'cellules' not in l}
    print(json.dumps(out, ensure_ascii=False, indent=1))
