# Verdict du test image (registry/prereg_test_images_2026-12-09.json), règle de lecture écrite et poussée avant les résultats.
# Entrée : results/test_images.json. Sortie : console (le verdict scellé est écrit à part, dans registry/).
import json, math, sys
import numpy as np
from scipy.stats import wilcoxon
from trajectoires import config
from trajectoires.chemins import RESULTS

CFG = config.charge('images_test')            # seuils et inflation : configs/images_test.json (scellés par le préenregistrement)
HYP, VERD = CFG['hypotheses'], CFG['verdict']
D = json.load(open(sys.argv[1] if len(sys.argv) > 1 else RESULTS / 'test_images.json'))
INF = CFG['inflation_incertitude']
poses = [p for p in D if 'objets' in p]
elig = [(p['quadrant'], p['pose'], o) for p in poses for o in p['objets'] if not o.get('hors_cadre') and 'erreur' not in o]


def stats(sel):
    tr = [o for _, _, o in sel if o.get('nous') and not o['nous']['ambigu']]
    pa = [(o['nous']['err'], o['ztf']['err']) for _, _, o in sel
          if o.get('nous') and o.get('ztf') and not o['nous']['ambigu'] and not o['ztf']['ambigu']]
    z = np.array([v / INF for o in tr for v in o['nous']['z']])
    return dict(eligibles=len(sel), trouves=sum(1 for _, _, o in sel if o.get('nous')),
                err_med=float(np.median([o['nous']['err'] for o in tr])) if tr else math.nan,
                paires=pa, z_sd=float(z.std()) if len(z) else math.nan)


S = stats(elig)
a, b = np.array([x for x, _ in S['paires']]), np.array([y for _, y in S['paires']])
p_w = float(wilcoxon(a, b, alternative='less').pvalue) if len(a) >= VERD['paires_min_wilcoxon'] else math.nan
rappel = S['trouves'] / S['eligibles'] if S['eligibles'] else math.nan
H = dict(H1=S['err_med'] <= HYP['erreur_med_max_arcsec'], H2=p_w < HYP['p_wilcoxon_max'], H3=rappel >= HYP['rappel_min'],
         H4=HYP['z_sd_plage'][0] <= S['z_sd'] <= HYP['z_sd_plage'][1])

# compléments : bootstrap par quadrant-nuit (les poses d'une même nuit partagent seeing, calibration et objets)
groupes = sorted({tuple(q) for q, _, _ in elig}); rng = np.random.default_rng(VERD['graine_bootstrap']); bm, bg = [], []
for _ in range(VERD['bootstrap']):
    tire = [groupes[i] for i in rng.integers(0, len(groupes), len(groupes))]
    sel = [e for g in tire for e in elig if tuple(e[0]) == g]
    s = stats(sel)
    if s['paires']:
        bm.append(s['err_med']); bg.append(np.mean([x < y for x, y in s['paires']]))
print(json.dumps(dict(
    quadrants_nuits=len(groupes), poses=len(poses), exclus=[p for p in D if 'objets' not in p],
    eligibles=S['eligibles'], trouves=S['trouves'], rappel=round(rappel, 3),
    erreur_mediane_nous=round(S['err_med'], 4), erreur_mediane_ztf=round(float(np.median(b)), 4) if len(b) else None,
    paires=len(a), part_paires_gagnees=round(float(np.mean(a < b)), 3) if len(a) else None, wilcoxon_p_unilateral=round(p_w, 6),
    ecart_type_z_gonfle=round(S['z_sd'], 3),
    ic95_bootstrap_quadrants=dict(erreur_mediane=[round(float(x), 4) for x in np.percentile(bm, [2.5, 97.5])],
                                  part_gagnees=[round(float(x), 3) for x in np.percentile(bg, [2.5, 97.5])]),
    hypotheses={k: ('tenue' if v else 'réfutée') for k, v in H.items()}), ensure_ascii=False, indent=1))
