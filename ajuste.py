# Ajustement d'Apophis de zéro : Gauss sur 3 observations, puis moindres carrés sur un arc qui s'allonge.
# Les observations postérieures à la date de coupure ne sont jamais vues par l'ajustement.
import json, math, sys, time, numpy as np
from orbite import *

COUPURE = float(sys.argv[1]) if len(sys.argv) > 1 else 2459215.5      # 2021-01-01 TT
oc = lire_obscodes()
brut = json.load(open('donnees/apophis_obs.json'))[0]['OBS80'].splitlines()
obs = sorted(lire_obs80(brut, oc), key=lambda o: o[1])
R = observateurs(obs, oc)
t_all = np.array([o[1] for o in obs])
print(f"observations optiques au sol lisibles : {len(obs)} ({obs[0][1]:.1f} -> {obs[-1][1]:.1f})")

def ajuste(t0, x0, idx, sigma=1.0, iters=8, rejet=3.0, relat=True, journal=''):
    x = np.array(x0, float)
    garde = np.ones(len(idx), bool)
    d = np.array([1e-7] * 3 + [1e-9] * 3)
    for it in range(iters):
        Y = np.vstack([x] + [x + np.eye(6)[k] * d[k] for k in range(6)])
        f = integre(t0, Y, t_all[idx].min() - 1, t_all[idx].max() + 1, relat)
        res = residus(f, [obs[i] for i in idx], R[idx])          # (n,7,2)
        r0 = res[:, 0, :]
        J = -(res[:, 1:, :] - res[:, :1, :]) / d[None, :, None]   # d(O-C)/dx = -d(C)/dx
        J = np.transpose(J, (0, 2, 1)).reshape(-1, 6)              # lignes (RA,Dec) par obs
        chi = np.sqrt((r0**2).sum(1)) / sigma
        if it >= 2:   # rejet robuste : seuil relatif à l'écart typique robuste du modèle courant
            echelle = max(1.0, 1.4826 * np.median(chi))
            garde = chi < rejet * echelle
        m = np.repeat(garde, 2)
        A, b = J[m] / sigma, r0.ravel()[m] / sigma
        dx, *_ = np.linalg.lstsq(A, b, rcond=None)
        x = x + dx
        rms = math.sqrt((r0[garde]**2).mean())
        print(f"  {journal} it{it}: rms={rms:.3f}\"  gardées {garde.sum()}/{len(idx)}  |dx|={np.linalg.norm(dx[:3])*AU:.1f} km", flush=True)
        if np.linalg.norm(dx[:3]) * AU < 0.01 and it >= 3: break
    cov = np.linalg.inv(A.T @ A)
    return x, garde, rms, cov

if __name__ == '__main__':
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
              open(f'etat_{int(COUPURE)}.json', 'w'))
    print(f"état à JD {t0} (TDB) : {x}\n1σ position (km) : {sig[:3]}\nrms {rms:.3f}\" sur {g.sum()} obs ; {time.time()-T0:.0f} s")
