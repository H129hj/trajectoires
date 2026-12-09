# Reprise des pannes réseau de la réplication des pixels à l'orbite (registry/additif_orbite_pixels_reprise_2026-12-09.json).
# Seuls les 5 objets exclus par une panne réseau sont retentés, avec le même code scellé (pipeline/43, fonction un_objet).
# Une tentative n'est refaite que si l'échec est encore une panne réseau, au plus 4 fois. Les 5 autres objets gardent le
# résultat déjà publié. La lecture (H1, H2) est celle de pipeline/43, recopiée sans changement.
# Sortie : results/orbite_pixels_reprise.json. Le verdict scellé (verdict_orbite_pixels) ne change pas.
import hashlib, importlib.util, json, math, re, time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.stats import wilcoxon
from trajectoires.chemins import RACINE, RESULTS, REGISTRY

A = json.load(open(REGISTRY / 'additif_orbite_pixels_reprise_2026-12-09.json'))
for k, v in A['empreintes'].items():
    assert hashlib.sha256((RACINE / k).read_bytes()).hexdigest() == v, f'{k} a changé depuis l\'additif'
spec = importlib.util.spec_from_file_location('rep43', RACINE / 'pipeline' / '43_replication_orbite_pixels.py')
R43 = importlib.util.module_from_spec(spec); spec.loader.exec_module(R43)
RESEAU = re.compile(A['regle']['motif_panne_reseau'])


def tenter(cand):
    essais = []
    for k, attente in enumerate([0] + A['regle']['attentes_s']):
        time.sleep(attente)
        r = R43.un_objet(cand); essais.append(r.get('exclu', 'suivi complet'))
        if 'exclu' not in r or not RESEAU.search(r['exclu']):
            break
    r['essais'] = essais
    return r


if __name__ == '__main__':
    anc = json.load(open(RESULTS / 'orbite_pixels_replication.json'))
    a_reprendre = set(A['objets_repris'])
    garde = [r for r in anc['objets'] if r['nom'] not in a_reprendre]
    cands = [c for c in anc['tires'] if c[1] in a_reprendre]
    assert len(cands) == len(a_reprendre)
    with ProcessPoolExecutor(max_workers=A['regle']['processus']) as ex:
        repris = list(ex.map(tenter, cands))
    res = garde + repris; R = R43.P['regle']
    ok = [r for r in res if 'exclu' not in r]
    a = np.array([r['err_pred_nous'] for r in ok]); b = np.array([r['err_pred_mpc'] for r in ok])
    p_w = float(wilcoxon(a, b, alternative='less').pvalue) if len(ok) >= R['objets_min_verdict'] else math.nan
    rng = np.random.default_rng(0); lr = np.log10(a / b)
    ic = [float(x) for x in np.percentile([np.median(rng.choice(lr, len(lr))) for _ in range(4000)], [2.5, 97.5])] if len(lr) else None
    mes_med = float(np.median([r['err_mesure_nous'] for r in ok])) if ok else math.nan
    H = dict(H1=('tenue' if p_w < 0.05 else 'réfutée') if len(ok) >= R['objets_min_verdict'] else 'non concluante (trop peu d\'objets)',
             H2='tenue' if mes_med <= 0.08 else 'réfutée')
    out = dict(additif='registry/additif_orbite_pixels_reprise_2026-12-09.json', objets=res, objets_retenus=len(ok), wilcoxon_p_unilateral=p_w,
               rapport_median_nous_sur_mpc=float(10 ** np.median(lr)) if len(lr) else None, ic95_log10_rapport=ic,
               part_objets_nous_meilleurs=float(np.mean(a < b)) if len(ok) else None, err_mesure_mediane_nous=mes_med, hypotheses=H)
    json.dump(out, open(RESULTS / 'orbite_pixels_reprise.json', 'w'), ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in out.items() if k != 'objets'}, ensure_ascii=False, indent=1))
    for r in res:
        print({k: r[k] for k in r if k in ('nom', 'exclu', 'err_pred_nous', 'err_pred_mpc', 'err_mesure_nous', 'essais')})
