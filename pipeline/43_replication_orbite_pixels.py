# Réplication préenregistrée de M25 (registry/prereg_orbite_pixels_2026-12-09.json) : sur 10 astéroïdes connus tirés au
# sort, l'orbite ajustée sur NOS positions mesurées sur les pixels ZTF prédit-elle mieux les poses suivantes que la même
# chaîne nourrie des positions du MPC sur la même fenêtre ? Vérité : JPL Horizons. Chaque objet est suivi par
# pipeline/42 (fonction suivre), sans aucun réglage nouveau. Sortie : results/orbite_pixels_replication.json
import hashlib, importlib.util, json, math, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.stats import wilcoxon
from trajectoires.chemins import RACINE, RESULTS, REGISTRY

P = json.load(open(REGISTRY / 'prereg_orbite_pixels_2026-12-09.json'))
for k, v in P['empreintes'].items():
    assert hashlib.sha256((RACINE / k).read_bytes()).hexdigest() == v, f'{k} a changé depuis le préenregistrement'
DOSSIER = RESULTS / 'orbite_pixels'


def un_objet(cand):
    num, nom, V = cand
    spec = importlib.util.spec_from_file_location('suivi42', RACINE / 'pipeline' / '42_orbite_depuis_pixels.py')
    M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)
    try:
        r = M.suivre(num, V, DOSSIER / f'{num}.json')
    except Exception as ex:
        return dict(num=num, nom=nom, exclu=f'échec du suivi : {str(ex)[:150]}')
    n, nm = r['ajustement']['n'], r.get('base_mpc', {}).get('n', 0)
    if n < P['regle']['positions_min'] or nm < P['regle']['positions_min'] or not r['prediction']:
        return dict(num=num, nom=nom, exclu=f'{n} positions à nous, {nm} au MPC, {len(r["prediction"])} poses à prédire')
    e_nous = [q['err_horizons'] for q in r['prediction']]; e_mpc = r['base_mpc']['err_horizons']
    mes = [m['err_horizons'] for m in r['mesures'] if m.get('trouve')]
    return dict(num=num, nom=nom, V=V, n_nous=n, n_mpc=nm, stations_mpc=len(r['base_mpc']['stations']), poses_predites=len(e_nous),
                horizon_max_j=r['prediction'][-1]['jours'], err_pred_nous=float(np.median(e_nous)), err_pred_mpc=float(np.median(e_mpc)),
                err_mesure_nous=float(np.median(mes)), mesures=len(mes))


if __name__ == '__main__':
    DOSSIER.mkdir(exist_ok=True)
    R = P['regle']; cands = sorted(P['candidats'], key=lambda c: int(c[0]))
    tires = [cands[i] for i in np.random.default_rng(R['graine']).permutation(len(cands))[:R['objets']]]
    print('tirés :', [c[1] for c in tires], flush=True)
    with ProcessPoolExecutor(max_workers=R['processus']) as ex:
        res = list(ex.map(un_objet, tires))
    ok = [r for r in res if 'exclu' not in r]
    a = np.array([r['err_pred_nous'] for r in ok]); b = np.array([r['err_pred_mpc'] for r in ok])
    p_w = float(wilcoxon(a, b, alternative='less').pvalue) if len(ok) >= R['objets_min_verdict'] else math.nan
    rng = np.random.default_rng(0); lr = np.log10(a / b)
    ic = [float(x) for x in np.percentile([np.median(rng.choice(lr, len(lr))) for _ in range(4000)], [2.5, 97.5])] if len(lr) else None
    mes_med = float(np.median([r['err_mesure_nous'] for r in ok])) if ok else math.nan
    H = dict(H1=('tenue' if p_w < 0.05 else 'réfutée') if len(ok) >= R['objets_min_verdict'] else 'non concluante (trop peu d\'objets)',
             H2='tenue' if mes_med <= 0.08 else 'réfutée')
    out = dict(tires=tires, objets=res, objets_retenus=len(ok), wilcoxon_p_unilateral=p_w,
               rapport_median_nous_sur_mpc=float(10 ** np.median(lr)) if len(lr) else None, ic95_log10_rapport=ic,
               part_objets_nous_meilleurs=float(np.mean(a < b)) if len(ok) else None, err_mesure_mediane_nous=mes_med, hypotheses=H)
    json.dump(out, open(RESULTS / 'orbite_pixels_replication.json', 'w'), ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in out.items() if k != 'objets'}, ensure_ascii=False, indent=1))
    for r in res:
        print(r)
