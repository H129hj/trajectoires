# Ajustement robuste (Gauss-Newton) sur les observations d'Apophis chargées à l'import ; le script est pipeline/01.
# Les observations postérieures à la date de coupure ne sont jamais vues par l'ajustement.
import json, math, sys, time, numpy as np
from .orbite import *
from .chemins import *

COUPURE = float(sys.argv[1]) if len(sys.argv) > 1 else 2459215.5      # 2021-01-01 TT
oc = lire_obscodes()
brut = json.load(open(RAW / 'apophis_obs.json'))[0]['OBS80'].splitlines()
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
