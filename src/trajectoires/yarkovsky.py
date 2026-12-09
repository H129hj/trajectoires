"""Ajustement d'Apophis avec l'effet Yarkovsky transverse A2/r² (mêmes équations que pipeline/12, en bibliothèque).

ajuste7(x, obs, R, libre_A2=True) : moindres carrés robustes à 7 paramètres (ou 6 si libre_A2=False, A2 tenu fixe).
predit(x, obs, R) : résidus O−C (″) de l'orbite x sur des observations quelconques.
"""
import math
import numpy as np
from scipy.integrate import solve_ivp
from .orbite import rhs, soleil_pv, residus

D = np.array([1e-7] * 3 + [1e-9] * 3 + [1e-15])


def rhs7(t, y):
    Y = y.reshape(-1, 7); a2 = Y[:, 6]
    base = rhs(t, Y[:, :6].ravel()).reshape(-1, 6)
    ps, vs = soleil_pv(t); r = Y[:, :3] - ps; v = Y[:, 3:6] - vs
    tt = np.cross(np.cross(r, v), r); tt /= np.linalg.norm(tt, axis=1)[:, None]
    base[:, 3:] += (a2 / np.linalg.norm(r, axis=1)**2)[:, None] * tt
    return np.hstack([base, np.zeros((len(Y), 1))]).ravel()


def integre7(t0, Y0, tmin, tmax):
    y0 = np.asarray(Y0).ravel(); n = len(y0) // 7; sols = []
    for b in ((t0, tmax), (t0, tmin)):
        if b[1] != t0: sols.append(solve_ivp(rhs7, b, y0, method='DOP853', rtol=1e-11, atol=1e-14, dense_output=True))
    def f(t):
        for s in sols:
            lo, hi = sorted((s.t[0], s.t[-1]))
            if lo <= t <= hi: return s.sol(t).reshape(n, 7)[:, :3]
    return f


def ajuste7(t0, x, obs, R, libre_A2=True, iters=7, journal=''):
    x = np.array(x, float); t_all = np.array([o[1] for o in obs]); garde = np.ones(len(obs), bool)
    p = 7 if libre_A2 else 6
    for it in range(iters):
        Y = np.vstack([x] + [x + np.eye(7)[k] * D[k] for k in range(p)])
        f = integre7(t0, Y, t_all.min() - 1, t_all.max() + 1)
        res = residus(f, obs, R); r0 = res[:, 0, :]
        J = np.transpose(-(res[:, 1:, :] - res[:, :1, :]) / D[None, :p, None], (0, 2, 1)).reshape(-1, p)
        chi = np.sqrt((r0**2).sum(1))
        if it >= 2: garde = chi < 3 * max(1.0, 1.4826 * np.median(chi))
        m = np.repeat(garde, 2)
        dx, *_ = np.linalg.lstsq(J[m], r0.ravel()[m], rcond=None); x[:p] = x[:p] + dx
        rms = math.sqrt((r0[garde]**2).mean())
        print(f"  {journal} it{it}: rms={rms:.4f}\" gardées {garde.sum()}/{len(obs)} A2={x[6]:.3e}", flush=True)
    return x, garde, rms


def predit(t0, x, obs, R):
    t = np.array([o[1] for o in obs])
    f = integre7(t0, np.asarray(x)[None, :], t.min() - 1, t.max() + 1)
    return np.sqrt((residus(f, obs, R)[:, 0, :]**2).sum(1))
