# Données du laboratoire visuel : chaque étape de la chaîne, rejouée sur quelques objets réels, exportée pour la page.
#   brut et nettoyage -> balayage de la grille (chaque étape de zoom) -> nuage sur la fibre (ρ, ρ̇) -> nuage propagé sur le
#   ciel aux horizons des cibles, autour de la vraie position -> ajustement sur 8 jours (rms par itération, résidus)
#   + points et coefficients de la loi de précision.
# Le balayage rejoue les passes de corps_neuf.grille_adaptative avec ses propres fonctions (mêmes formules), puis la
# fonction officielle fournit les tirages (même graine). Aucun résultat scellé n'est modifié. Sortie : results/labo.json
import re, contextlib, hashlib, io, json, math, sys, time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from trajectoires import config, orbite
from trajectoires import corps_neuf as c
from trajectoires import yarkovsky as Y
from trajectoires.initial import orbite_initiale
from trajectoires.orbite import integre, residus, terre, lire_obscodes
from trajectoires.chemins import RAW, RESULTS, REGISTRY

CFG = config.charge('labo')                   # paramètres : configs/labo.json
CIB = config.charge('cibles_aveugle')         # règle des cibles, la même que pipeline/18 et 20 : configs/cibles_aveugle.json
BAL, NET, FEN, AJU = CFG['balayage'], CFG['nettoyage'], CFG['fenetre'], CFG['ajustement']
OBJETS = CFG['objets']
OC = lire_obscodes()


def graine(des):
    return int(hashlib.sha256(des.encode()).hexdigest()[:8], 16)


def nettoyage(des):
    lignes = json.load(open(RAW / f"obs_{des.replace(' ', '_')}.json"))[0]['OBS80'].splitlines()
    o, _ = c.obs_objet(des); t0 = min(x[1] for x in o)
    motifs = {'s': 'satellite', 'S': 'satellite', 'v': 'mobile', 'V': 'mobile', 'x': 'supprimee', 'X': 'supprimee', 'r': 'radar', 'R': 'radar'}
    rejets, sortie = dict(satellite=0, mobile=0, supprimee=0), []   # un zéro mesuré reste un zéro
    for l in lignes:
        if len(l) < 80:
            continue
        m = motifs.get(l[14]) or ('station inconnue' if l[77:80] not in OC else None)
        if m:
            rejets[m] = rejets.get(m, 0) + 1
            if m in ('satellite', 'mobile', 'supprimee'):
                try:   # position affichée en gris : lecture minimale, sans correction
                    y, mo, d = int(l[15:19]), int(l[20:22]), float(l[23:32])
                    ra = (float(l[32:34]) + float(l[35:37]) / 60 + float(l[38:44]) / 3600) * 15
                    de = (-1 if l[44] == '-' else 1) * (float(l[45:47]) + float(l[48:50]) / 60 + float(l[51:56]) / 3600)
                    sortie.append([round(orbite.jd_cal(y, mo, d) - t0, 5), round(ra, 5), round(de, 5), l[77:80], m])
                except ValueError:
                    pass
    oo = sorted(o, key=lambda x: (x[4], x[1])); qd = set()
    for a, b in zip(oo, oo[1:]):
        if a[4] == b[4] and (b[1] - a[1]) * 86400 < NET['doublon_s']:
            sep = math.degrees(math.acos(min(1, math.sin(a[3]) * math.sin(b[3]) + math.cos(a[3]) * math.cos(b[3]) * math.cos(a[2] - b[2])))) * 3600
            if sep < NET['doublon_arcsec']:
                qd.add((b[4], b[1]))
    st = {}
    for x in o:
        st[x[4]] = st.get(x[4], 0) + 1
        sortie.append([round(x[1] - t0, 5), round(math.degrees(x[2]), 5), round(math.degrees(x[3]), 5), x[4],
                       'quasi_doublon' if (x[4], x[1]) in qd else 'ok'])
    sortie.sort(key=lambda r: r[0])
    return dict(total=len([l for l in lignes if len(l) >= 80]), gardees=len(o), rejets=rejets, quasi_doublons=len(qd),
                stations=dict(sorted(st.items(), key=lambda kv: -kv[1]))), sortie, t0


def balayage(nuit, Rn, sig0=BAL['sigma0'], n1=BAL['grille1'], n2=BAL['grille2'], iters=BAL['iters'], ess_min=BAL['ess_min'],
             zooms_max=BAL['zooms_max']):
    """Mêmes passes que corps_neuf.grille_adaptative, en gardant chaque étape."""
    t0 = nuit[0][1]; O = Rn[0]; Ov = (terre(t0 + 1e-3) - terre(t0 - 1e-3)) / 2e-3
    att0 = c.attr_initial(nuit); m = 2 * len(nuit); ddl = m - 6; d = np.array([1e-7, 1e-7, 1e-6, 1e-6])

    def passe(lr, rd):
        LR, RD = np.meshgrid(lr, rd, indexing='ij'); rho, rdot = np.exp(LR.ravel()), RD.ravel(); N = len(rho)
        att = np.tile(att0, (N, 1))
        for _ in range(iters):
            A5 = np.concatenate([att[:, None]] + [att[:, None] + np.eye(4)[k] * d[k] for k in range(4)], 1).reshape(-1, 4)
            X = c.etat_attr(A5, np.repeat(rho, 5), np.repeat(rdot, 5), t0, O, Ov)
            c2, E = c.chi2_nuage(X, nuit, Rn, t0); E = E.reshape(N, 5, -1)
            J = (E[:, 1:] - E[:, :1]) / d[None, :, None]; r0 = E[:, 0]
            H = np.einsum('nim,njm->nij', J, J); g = np.einsum('nim,nm->ni', J, r0)
            att = att - np.linalg.solve(H + 1e-9 * np.eye(4), g[..., None])[..., 0]
        X = c.etat_attr(att, rho, rdot, t0, O, Ov); c2, _ = c.chi2_nuage(X, nuit, Rn, t0)
        return rho, rdot, c2, H, c.admissible(X, t0) & np.isfinite(c2)

    def evalue(lr, rd):
        rho, rdot, c2, H, ok = passe(lr, rd)
        cmin = float(c2[ok].min() if ok.any() else c2.min())
        sig = sig0 if ddl < 4 else max(sig0, math.sqrt(cmin / ddl))
        ld = -0.5 * np.linalg.slogdet(H / sig ** 2 + 1e-12 * np.eye(4))[1]
        lw = np.where(ok, -c2 / (2 * sig ** 2) + ld, -np.inf); lw = lw - lw.max(); w = np.exp(lw); w /= w.sum()
        return rho, rdot, lw, w, sig, cmin

    etapes = []
    lo_l, hi_l, lo_r, hi_r = math.log(BAL['rho_min']), math.log(BAL['rho_max']), -BAL['rdot_max'], BAL['rdot_max']
    lr = np.linspace(lo_l, hi_l, n1[0]); rd = np.linspace(lo_r, hi_r, n1[1])
    rho, rdot, lw, w, sig, cmin = evalue(lr, rd); z = 0
    while True:
        L = lw.reshape(len(lr), len(rd))
        etapes.append(dict(etape=z, logrho=[round(float(v), 4) for v in lr], rdot=[round(float(v), 6) for v in rd],
                           logw=[[None if not np.isfinite(v) or v < -60 else round(float(v), 2) for v in row] for row in L],
                           sigma=round(sig, 3), ess=round(float(1 / (w ** 2).sum()), 1), chi2_min=round(cmin, 3)))
        if not (z < zooms_max and (z == 0 or 1.0 / (w ** 2).sum() < ess_min)):
            break
        sel = lw > BAL['seuil_logw']; lrs, rds = np.log(rho[sel]), rdot[sel]; pl, pr = lr[1] - lr[0], rd[1] - rd[0]
        lr = np.linspace(max(lrs.min() - pl, lo_l), min(lrs.max() + pl, hi_l), n2[0])
        rd = np.linspace(max(rds.min() - pr, lo_r), min(rds.max() + pr, hi_r), n2[1])
        rho, rdot, lw, w, sig, cmin = evalue(lr, rd); z += 1
    return etapes


def plan_tangent(U, u):
    """Projection azimutale équidistante autour de la vraie direction u : (dx, dy) en minutes d'arc, Est et Nord."""
    ra, de = math.atan2(u[1], u[0]), math.asin(u[2])
    e1 = np.array([-math.sin(ra), math.cos(ra), 0.0]); e2 = np.cross(u, e1)
    x, y = U @ e1, U @ e2; th = np.degrees(np.arccos(np.clip(U @ u, -1, 1))) * 60; n = np.hypot(x, y) + 1e-300
    return np.stack([th * x / n, th * y / n], -1)


def fenetre(o, R, t, fen, des):
    i1 = np.where(t <= t[0] + fen)[0]
    if len(i1) < FEN['mesures_min']:
        return dict(fenetre_j=fen, exclu=f"moins de {FEN['mesures_min']} mesures")
    nuit = [o[i] for i in i1]
    orbite.EPS = CFG['eps_grille']           # adoucissement seulement pendant la grille, comme l'étape 26
    etapes = balayage(nuit, R[i1])
    c.rng = np.random.default_rng(graine(des) + int(fen * 1000))
    t0, X, best, info = c.grille_adaptative(nuit, R[i1])
    orbite.EPS = 0.0
    O, Ov = R[i1][0], (terre(t0 + 1e-3) - terre(t0 - 1e-3)) / 2e-3      # observateur et vitesse de la Terre, comme la grille
    rel = X[:, :3] - O; rho_s = np.linalg.norm(rel, axis=1); rdot_s = (rel * (X[:, 3:6] - Ov)).sum(1) / rho_s
    rb = best[:3] - O; rho_b = float(np.linalg.norm(rb)); rdot_b = float(rb @ (best[3:6] - Ov) / rho_b)
    k = np.random.default_rng(FEN['graine_fibre']).choice(len(X), min(FEN['echantillon_fibre'], len(X)), replace=False)
    cib = []
    for h in CIB['horizons_cibles_j']:
        j = np.where(t >= t[0] + max(h, fen + CIB['marge_apres_fenetre_j']))[0]
        if len(j) and t[j[0]] < t[0] + h * CIB['facteur_horizon_max'] + CIB['marge_horizon_max_j'] and j[0] not in cib:
            cib.append(j[0])
    cibles = []
    if cib:
        f = integre(t0, np.vstack([best, X]), t0, t[cib].max() + 0.1, rtol=FEN['rtol'])
        for j in cib:
            ra, de = c.radec_nuage(f, o[j][1], R[j])
            U = c.vec(ra[1:], de[1:]); u = c.unit(o[j][2], o[j][3]); cm = U.mean(0); cm /= np.linalg.norm(cm)
            ray = np.degrees(np.arccos(np.clip(U @ cm, -1, 1))) * 60
            g = c.grand_cercle(nuit, o[j][1])
            P = plan_tangent(U, u); sel = np.random.default_rng(FEN['graine_ciel']).choice(len(P), min(FEN['echantillon_ciel'], len(P)), replace=False)
            err = lambda w: float(np.degrees(np.arccos(np.clip(w @ u, -1, 1))) * 60)
            cibles.append(dict(jours=round(o[j][1] - t[0], 2), rang=round(c.rang_noyau(U, u), 3), rayon95_arcmin=round(float(np.percentile(ray, 95)), 2),
                               err_centre_arcmin=round(err(cm), 2), err_grand_cercle_arcmin=round(err(g), 2),
                               pts=[[round(float(a), 3), round(float(b), 3)] for a, b in P[sel]],
                               centre=[round(float(v), 3) for v in plan_tangent(cm[None], u)[0]],
                               grand_cercle=[round(float(v), 3) for v in plan_tangent(g[None], u)[0]]))
    return dict(fenetre_j=fen, n_nuit=len(nuit), arc_h=round(float((t[i1[-1]] - t[0]) * 24), 2), n_stations=len({x[4] for x in nuit}),
                sigma=info['sigma'], ess=info['ess'], balayage=etapes,
                meilleur=dict(rho=round(rho_b, 6), rdot=round(rdot_b, 7)),
                nuage_fibre=dict(rho=[round(float(v), 6) for v in rho_s[k]], rdot=[round(float(v), 7) for v in rdot_s[k]]), cibles=cibles)


def ajustement(o, R, t, L=AJU['L_j']):
    idx = np.where(t <= t[0] + L)[0]
    if len(idx) < AJU['mesures_min'] or t[idx[-1]] - t[0] < AJU['arc_min_j']:
        return None
    fit = [o[i] for i in idx]; buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        t2, x, rms = orbite_initiale(fit, R[idx])
    paquets = []                                                         # une racine de Gauss = un appel à ajuste7, journal it0, it1…
    for l in buf.getvalue().splitlines():                                # une racine qui diverge s'arrête avant la 6e itération :
        m = re.search(r' it(\d+): rms=([0-9.eE+-]+)"', l)                # on coupe au retour de it0, pas tous les 6
        if m:
            if m.group(1) == '0' or not paquets:
                paquets.append([])
            paquets[-1].append(float(m.group(2)))
    rms_it = min(paquets, key=lambda q: abs(q[-1] - rms)) if paquets else []
    orbite.EPS = 0.0
    f = Y.integre7(t2, x[None, :], t[idx].min() - 1, t[idx].max() + 1)
    r = residus(f, fit, R[idx])[:, 0, :]
    chi = np.sqrt((r ** 2).sum(1)); garde = chi < AJU['seuil_chi_sigma'] * max(1.0, 1.4826 * np.median(chi))
    return dict(L_j=L, arc_j=round(float(t[idx[-1]] - t[0]), 3), rms_final=round(rms, 3), rms_iterations=[round(v, 3) for v in rms_it],
                residus=[[round(float(t[i] - t[0]), 4), round(float(a), 3), round(float(b), 3), bool(gg)] for i, (a, b), gg in zip(idx, r, garde)])


def objet(des):
    T = time.time()
    net, obs_aff, t0 = nettoyage(des)
    o, R = c.obs_objet(des); t = np.array([x[1] for x in o])
    fen = []
    for fj in CIB['fenetres_j']:
        try:
            fen.append(fenetre(o, R, t, fj, des))
        except Exception as ex:
            fen.append(dict(fenetre_j=fj, erreur=str(ex)[:160]))
    try:
        aj = ajustement(o, R, t)
    except Exception as ex:
        aj = dict(erreur=str(ex)[:160])
    print(des, f'{time.time() - T:.0f}s', flush=True)
    return dict(des=des, t0_jd=round(t0, 6), nettoyage=net, obs=obs_aff, fenetres=fen, ajustement=aj)


if __name__ == '__main__':
    with ProcessPoolExecutor(max_workers=len(OBJETS)) as ex:
        objets = list(ex.map(objet, OBJETS))
    S1 = json.load(open(REGISTRY / 'loi_precision_scellee_2026-12-09.json'))['coefficients']
    S2 = json.load(open(REGISTRY / 'loi_precision_v2_scellee_2026-12-09.json'))['coefficients']
    pts = []
    for ph in ('apprentissage', 'test'):
        for l in json.load(open(RESULTS / f'loi_precision_{ph}.json')):
            for cl in l.get('cellules', []):
                if l.get('arc_j', 0) > 0:
                    pts.append([l['arc_j'], cl['h_med'], cl['err_med_arcsec'], ph])
    out = dict(genere_utc=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), objets=objets, loi=dict(v1=S1, v2=S2, points=pts))
    json.dump(out, open(RESULTS / 'labo.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    print('results/labo.json', round((RESULTS / 'labo.json').stat().st_size / 1e6, 2), 'Mo')
