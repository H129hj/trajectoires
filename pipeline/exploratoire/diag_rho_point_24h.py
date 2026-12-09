# Diagnostic exploratoire (hors registre) : vraie (ρ, ρ̇) de 2025 UV et 2025 VH1 à t0, par ajustement de l'arc complet,
# comparée à la postérieure de la grille 24 h de l'itération 4.
import json, numpy as np
from trajectoires import corps_neuf as c
from trajectoires.orbite import *
for des in ('2025 UV', '2025 VH1', '2025 UQ4'):
    o, R = c.obs_objet(des); t = np.array([x[1] for x in o])
    i1 = np.where(t <= t[0] + 1.0)[0]; nuit = [o[i] for i in i1]
    t0, X, best, info = c.grille_adaptative(nuit, R[i1])
    g = c.grille_adaptative.dernier
    iw = np.where(t <= t[0] + 45)[0]                       # arc de 45 jours pour la « vérité »
    x, chi, _ = c.moindres_carres(best[None, :], [o[i] for i in iw], R[iw], t0, iters=15)
    O = R[i1][0]; v = x[0, :3] - O; rho = np.linalg.norm(v)
    Ov = (terre(t0 + 1e-3) - terre(t0 - 1e-3)) / 2e-3; rdot = (x[0, 3:] - Ov) @ (v / rho)
    w = g['w']; lr = np.log(g['rho']); rd = g['rdot']
    m_lr, m_rd = (w * lr).sum(), (w * rd).sum(); s_lr = np.sqrt((w * (lr - m_lr)**2).sum()); s_rd = np.sqrt((w * (rd - m_rd)**2).sum())
    rms = np.sqrt(chi[0] / len(iw) / 2)
    print(f"{des}: vrai ρ={rho:.5f} ρ̇={rdot:.6f} (rms arc 45 j {rms:.3f}″, {len(iw)} obs) | postérieure log ρ {m_lr:.4f}±{s_lr:.4f} -> écart {(np.log(rho)-m_lr)/s_lr:+.1f}σ ; ρ̇ {m_rd:.6f}±{s_rd:.6f} -> écart {(rdot-m_rd)/s_rd:+.1f}σ ; boîte ρ [{np.exp(lr.min()):.4f}, {np.exp(lr.max()):.4f}]")
