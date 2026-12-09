# Orbite d'un astéroïde calculée de zéro à partir des observations brutes du MPC (format 80 colonnes).
# Chaîne : lecture -> temps (UTC->TT) -> position de l'observatoire -> orbite initiale (Gauss)
#          -> intégration N corps (Soleil, planètes, Lune, relativité du Soleil) -> moindres carrés -> prédiction.
# Seules entrées externes : les observations (MPC), les coordonnées des observatoires (MPC) et les
# positions des planètes (JPL DE440s). Aucune orbite de l'astéroïde n'est lue avant la validation.
import json, math, sys, numpy as np
from jplephem.spk import SPK
from scipy.integrate import solve_ivp
from .chemins import *

AU = 149597870.7                      # km
C = 299792.458 * 86400 / AU           # vitesse de la lumière, UA/jour
RT = 6378.137 / AU                    # rayon terrestre, UA
ARCS = 180 / math.pi * 3600
K = SPK.open(str(EXTERNAL / 'de440s.bsp'))
GMKM = {10: 132712440041.279419, 1: 22031.868551, 2: 324858.592000, 399: 398600.435507,
        301: 4902.800118, 4: 42828.375816, 5: 126712764.100000, 6: 37940584.841800,
        7: 5794556.400000, 8: 6836527.100580, 9: 975.500000}
GM = {k: v * 86400**2 / AU**3 for k, v in GMKM.items()}   # UA^3 / jour^2
CORPS = list(GM)
ATOL = 1e-14
EPS = 0.0      # adoucissement gravitationnel (UA) ; 0 pour les orbites précises

def pos_corps(jd):
    """Positions barycentriques (UA) des corps perturbateurs à la date TDB jd."""
    emb = K[0, 3].compute(jd)
    out = {}
    for b in CORPS:
        if b == 399: p = emb + K[3, 399].compute(jd)
        elif b == 301: p = emb + K[3, 301].compute(jd)
        else: p = K[0, b].compute(jd)
        out[b] = p / AU
    return out

def terre(jd):
    return (K[0, 3].compute(jd) + K[3, 399].compute(jd)) / AU

def soleil_pv(jd):
    p, v = K[0, 10].compute_and_differentiate(jd)
    return p / AU, v / AU

def rhs(t, y, relat=True):
    P = pos_corps(t)
    Y = y.reshape(-1, 6)
    r, v = Y[:, :3], Y[:, 3:]
    a = np.zeros_like(r)
    for b in CORPS:
        d = P[b] - r
        a += GM[b] * d / (np.sum(d * d, 1)[:, None] + EPS**2)**1.5
    if relat:   # terme post-newtonien du Soleil (Schwarzschild, jauge harmonique)
        ps, vs = soleil_pv(t)
        rr, vv = r - ps, v - vs
        n = np.linalg.norm(rr, axis=1)[:, None]
        mu = GM[10]
        a += mu / (C**2 * n**3) * ((4 * mu / n - np.sum(vv * vv, 1)[:, None]) * rr
                                   + 4 * np.sum(rr * vv, 1)[:, None] * vv)
    return np.hstack([v, a]).ravel()

# ---------- observations ----------
SAUTS = [(2453736.5, 33), (2454832.5, 34), (2456109.5, 35), (2457204.5, 36), (2457754.5, 37)]
def tt_moins_utc(jd):
    s = 32
    for j, n in SAUTS:
        if jd >= j: s = n
    return s + 32.184

def jd_cal(y, m, d):
    if m <= 2: y -= 1; m += 12
    A = y // 100; B = 2 - A + A // 4
    return int(365.25 * (y + 4716)) + int(30.6001 * (m + 1)) + d + B - 1524.5

def lire_obscodes(f=str(RAW / 'ObsCodes.html')):
    oc = {}
    for l in open(f, encoding='utf-8', errors='ignore'):
        if len(l) < 30 or l[3] != ' ': continue
        try: oc[l[:3]] = (float(l[4:13]), float(l[13:21]), float(l[21:30]))
        except ValueError: pass
    return oc

def lire_obs80(lignes, oc):
    obs = []
    for l in lignes:
        if len(l) < 80 or l[14] in 'sSrRvVxX' or l[77:80] not in oc: continue
        try:
            y, m, d = int(l[15:19]), int(l[20:22]), float(l[23:32])
            h, mi, s = float(l[32:34]), float(l[35:37]), float(l[38:44])
            sg = -1 if l[44] == '-' else 1
            dd, dm, ds = float(l[45:47]), float(l[48:50]), float(l[51:56])
        except ValueError:
            continue
        utc = jd_cal(y, m, d)
        ra = (h + mi / 60 + s / 3600) * 15 * math.pi / 180
        de = sg * (dd + dm / 60 + ds / 3600) * math.pi / 180
        obs.append((utc, utc + tt_moins_utc(utc) / 86400, ra, de, l[77:80]))
    return obs

def precession_vers_j2000(jd):
    T = (jd - 2451545.0) / 36525
    z_ = (2306.2181 * T + 0.30188 * T**2 + 0.017998 * T**3) / ARCS
    z = (2306.2181 * T + 1.09468 * T**2 + 0.018203 * T**3) / ARCS
    th = (2004.3109 * T - 0.42665 * T**2 - 0.041833 * T**3) / ARCS
    def R3(a): c, s = math.cos(a), math.sin(a); return np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]])
    def R2(a): c, s = math.cos(a), math.sin(a); return np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]])
    return (R3(-z) @ R2(th) @ R3(-z_)).T

def station(utc, code, oc):
    lon, rc, rs = oc[code]
    T = (utc - 2451545.0) / 36525
    gmst = (280.46061837 + 360.98564736629 * (utc - 2451545.0) + 0.000387933 * T**2) % 360
    a = math.radians(gmst + lon)
    v = RT * np.array([rc * math.cos(a), rc * math.sin(a), rs])
    return precession_vers_j2000(utc) @ v

def observateurs(obs, oc):
    return np.array([terre(o[1]) + station(o[0], o[4], oc) for o in obs])

# ---------- géométrie ----------
def radec(vec):
    ra = math.atan2(vec[1], vec[0]) % (2 * math.pi)
    return ra, math.asin(vec[2] / np.linalg.norm(vec))

def residus(sol_pos, obs, R):
    """O-C en secondes d'arc (RA·cosδ, δ). sol_pos(t) -> positions (n,3) des trajectoires."""
    out = []
    for o, ro in zip(obs, R):
        t = o[1]; tau = 0.0
        for _ in range(3):
            P = sol_pos(t - tau)
            tau = np.linalg.norm(P[0] - ro) / C
        P = sol_pos(t - tau)
        row = []
        for p in P:
            ra, de = radec(p - ro)
            dra = (o[2] - ra + math.pi) % (2 * math.pi) - math.pi
            row.append((dra * math.cos(o[3]) * ARCS, (o[3] - de) * ARCS))
        out.append(row)
    return np.array(out)        # (nobs, ntraj, 2)

# ---------- intégration ----------
def integre(t0, Y0, t_min, t_max, relat=True, rtol=1e-11):
    """Intègre en avant et en arrière depuis t0 ; rend une fonction t -> positions (ntraj,3)."""
    y0 = np.asarray(Y0).ravel(); n = len(y0) // 6
    sols = []
    if t_max > t0: sols.append(solve_ivp(rhs, (t0, t_max), y0, method='DOP853', rtol=rtol, atol=ATOL, dense_output=True, args=(relat,)))
    if t_min < t0: sols.append(solve_ivp(rhs, (t0, t_min), y0, method='DOP853', rtol=rtol, atol=ATOL, dense_output=True, args=(relat,)))
    for s in sols:
        if s.status != 0: raise RuntimeError(f'intégration arrêtée à t={s.t[-1]:.4f} : {s.message}')
    def f(t):
        for s in sols:
            lo, hi = sorted((s.t[0], s.t[-1]))
            if lo <= t <= hi: return s.sol(t).reshape(n, 6)[:, :3]
        return y0.reshape(n, 6)[:, :3]
    f.etat = lambda t: next(s.sol(t).reshape(n, 6) for s in sols if min(s.t[0], s.t[-1]) <= t <= max(s.t[0], s.t[-1]))
    return f

# ---------- orbite initiale : méthode de Gauss (héliocentrique) ----------
def gauss(obs3, R3):
    mu = GM[10]
    t = [o[1] for o in obs3]
    S = [soleil_pv(ti)[0] for ti in t]
    Rh = [R3[i] - S[i] for i in range(3)]
    rho = [np.array([math.cos(o[3]) * math.cos(o[2]), math.cos(o[3]) * math.sin(o[2]), math.sin(o[3])]) for o in obs3]
    t1, t3 = t[0] - t[1], t[2] - t[1]; tt = t3 - t1
    p1, p2, p3 = np.cross(rho[1], rho[2]), np.cross(rho[0], rho[2]), np.cross(rho[0], rho[1])
    D0 = rho[0] @ p1
    D = np.array([[Rh[i] @ p for p in (p1, p2, p3)] for i in range(3)])
    A = (-D[0, 1] * t3 / tt + D[1, 1] + D[2, 1] * t1 / tt) / D0
    B = (D[0, 1] * (t3**2 - tt**2) * t3 / tt + D[2, 1] * (tt**2 - t1**2) * t1 / tt) / (6 * D0)
    E = Rh[1] @ rho[1]
    co = [1, 0, -(A**2 + 2 * A * E + Rh[1] @ Rh[1]), 0, 0, -2 * mu * B * (A + E), 0, 0, -mu**2 * B**2]
    rac = [r.real for r in np.roots(co) if abs(r.imag) < 1e-9 and r.real > 0]
    sols = []
    for r2 in rac:
        f1 = 1 - 0.5 * mu * t1**2 / r2**3; f3 = 1 - 0.5 * mu * t3**2 / r2**3
        g1 = t1 - mu * t1**3 / (6 * r2**3); g3 = t3 - mu * t3**3 / (6 * r2**3)
        rho2 = A + mu * B / r2**3
        rho1 = ((6 * (D[2, 0] * t1 / t3 + D[1, 0] * tt / t3) * r2**3 + mu * D[2, 0] * (tt**2 - t1**2) * t1 / t3)
                / (6 * r2**3 + mu * (tt**2 - t3**2)) - D[0, 0]) / D0
        rho3 = ((6 * (D[0, 2] * t3 / t1 - D[1, 2] * tt / t1) * r2**3 + mu * D[0, 2] * (tt**2 - t3**2) * t3 / t1)
                / (6 * r2**3 + mu * (tt**2 - t1**2)) - D[2, 2]) / D0
        if min(rho1, rho2, rho3) <= 0: continue
        r1v, r2v, r3v = Rh[0] + rho1 * rho[0], Rh[1] + rho2 * rho[1], Rh[2] + rho3 * rho[2]
        v2 = (-f3 * r1v + f1 * r3v) / (f1 * g3 - f3 * g1)
        ps, vs = soleil_pv(t[1])
        sols.append((rho2, np.hstack([r2v + ps, v2 + vs])))   # état barycentrique à t2 (instant d'émission ≈ t2)
    return t[1], sols
