# Figure de la loi de précision : erreur réelle de prédiction selon la durée observée, une courbe par horizon,
# points mesurés (médianes par objet) et loi scellée. Lit results/loi_precision_*.json et le registre.
# Sortie : results/figures/loi_precision.png
import json, math
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from trajectoires import config
from trajectoires.chemins import RESULTS, REGISTRY

CFG = config.charge('figure_loi')             # présentation : configs/figure_loi.json
PLAFOND = config.charge('loi_precision')['plafond_erreur_arcsec']

S = json.load(open(REGISTRY / 'loi_precision_scellee_2026-12-09.json'))
q = [S['coefficients'][k] for k in 'abcd']
COUL = [c['couleur'] for c in CFG['classes']]
H_REPR = {c['h_lo']: c['h_repr'] for c in CFG['classes']}
NOMS = {c['h_lo']: c['nom'] for c in CFG['classes']}

fig, ax = plt.subplots(figsize=(CFG['figure']['largeur'], CFG['figure']['hauteur']), dpi=CFG['figure']['dpi'])
for phase, mk in (('apprentissage', 'o'), ('test', 's')):
    f = RESULTS / f'loi_precision_{phase}.json'
    if not f.exists():
        continue
    for l in json.load(open(f)):
        for c in l.get('cellules', []):
            if l.get('arc_j', 0) > 0:
                k = list(H_REPR).index(c['h_lo'])
                ax.scatter(l['arc_j'], c['err_med_arcsec'], s=12 if phase == 'apprentissage' else 26, marker=mk,
                           color=COUL[k], alpha=0.35 if phase == 'apprentissage' else 0.9,
                           edgecolors='none' if phase == 'apprentissage' else '#171717', linewidths=0.6)
arc = np.logspace(math.log10(CFG['arc_j']['min']), math.log10(CFG['arc_j']['max']), CFG['arc_j']['n'])
f2 = REGISTRY / 'loi_precision_v2_scellee_2026-12-09.json'
C2 = json.load(open(f2))['coefficients'] if f2.exists() else None
for k, (lo, h) in enumerate(H_REPR.items()):
    la, lh = np.log10(arc), math.log10(h)
    v1 = 10 ** (q[0] + q[1] * la + q[2] * lh + q[3] * la * lh)
    if C2:
        lin = C2['a'] + C2['b'] * la + C2['c'] * lh
        v2 = np.minimum(np.sqrt(10 ** (2 * C2['log10_plancher']) + 10 ** (2 * lin)), PLAFOND)
        ax.plot(arc, v1, color=COUL[k], lw=1, ls='--', alpha=0.6)
        ax.plot(arc, v2, color=COUL[k], lw=2.4, label=NOMS[lo])
    else:
        ax.plot(arc, v1, color=COUL[k], lw=2.2, label=NOMS[lo])
for rep in CFG['reperes']:
    y, txt = rep['valeur'], rep['texte']
    ax.axhline(y, color='#8f8f8f', lw=0.7, ls=':'); ax.text(CFG['x_reperes_j'], y * 1.15, txt, color='#5c5c5c', fontsize=9)
ax.set_xscale('log'); ax.set_yscale('log')
ax.set_xlabel('durée réellement observée (jours)'); ax.set_ylabel('erreur de la position prédite (secondes d\'arc)')
ax.set_title('Loi de précision : erreur réelle contre durée observée\nronds : 60 objets d\'apprentissage · carrés : 20 objets jamais vus\ntraits pleins : loi v2 (plancher de bruit 0,42″) · pointillés : loi v1', fontsize=11)
ax.legend(title='horizon de prédiction', fontsize=9, title_fontsize=9, loc='upper right', frameon=False)
ax.grid(True, which='major', color='#e6e6e6', lw=0.6)
for s in ('top', 'right'):
    ax.spines[s].set_visible(False)
fig.tight_layout()
(RESULTS / 'figures').mkdir(exist_ok=True)
fig.savefig(RESULTS / 'figures' / 'loi_precision.png')
print('results/figures/loi_precision.png')
