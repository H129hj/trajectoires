# Ajustement d'Apophis de zéro : Gauss sur trois observations de décembre 2004, puis moindres carrés sur un arc
# qui s'allonge jusqu'à la coupure (argument, JD TT ; défaut 2459215.5 = 1/1/2021). Sortie : data/processed/etat_<coupure>.json
import json, time, numpy as np
from trajectoires.ajuste import *
from trajectoires.chemins import *

T0 = time.time()
# 1) Orbite initiale par Gauss sur trois observations de décembre 2004 (redécouverte)
dec = [i for i in range(len(obs)) if 2453357.5 <= t_all[i] <= 2453375.5]
trio = [dec[0], dec[len(dec) // 2], dec[-1]]
tg, sols = gauss([obs[i] for i in trio], R[trio])
print("Gauss :", [(round(r, 4), round(np.linalg.norm(s[:3] - soleil_pv(tg)[0]), 4)) for r, s in sols], "UA (distance, rayon)")
# 2) Moindres carrés sur l'arc de décembre 2004 pour chaque racine ; on garde la meilleure
best = None
for r, s in sols:
    try:
        x, g, rms, _ = ajuste(tg, s, np.array(dec), iters=6, rejet=1e9, journal=f'arc déc. 2004 (ρ={r:.3f})')
        if best is None or rms < best[2]: best = (x, g, rms)
    except Exception as e:
        print("  racine rejetée :", e)
x = best[0]
# 3) Arc qui s'allonge, jusqu'à la date de coupure
t0 = tg
for fin in (2453500.5, 2454500.5, COUPURE):
    idx = np.where(t_all < fin)[0]
    x, g, rms, cov = ajuste(t0, x, idx, journal=f'arc -> JD {fin}')
sig = np.sqrt(np.diag(cov)) * AU
json.dump({'t0': t0, 'x': list(x), 'cov': cov.tolist(), 'rms': rms, 'n': int(g.sum()), 'coupure': COUPURE},
          open(PROCESSED / f'etat_{int(COUPURE)}.json', 'w'))
print(f"état à JD {t0} (TDB) : {x}\n1σ position (km) : {sig[:3]}\nrms {rms:.3f}\" sur {g.sum()} obs ; {time.time()-T0:.0f} s")
