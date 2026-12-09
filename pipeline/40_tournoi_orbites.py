# Tournoi des algorithmes d'orbite : 8 candidats sur une nuit (tâche A), 5 estimateurs d'incertitude sur plusieurs
# nuits (tâche B), sur EXACTEMENT les mêmes cas, objets d'APPRENTISSAGE seulement (jamais les objets de test ni de réplication).
# Tous les paramètres sont dans configs/tournoi_orbites.json ; la règle de désignation du gagnant y est écrite avant le calcul.
#
#   python pipeline/40_tournoi_orbites.py selection        -> imprime les objets retenus (sans calcul)
#   python pipeline/40_tournoi_orbites.py calcul           -> mesure A et B (6 processus), écrit results/tournoi_orbites_brut.json
#   python pipeline/40_tournoi_orbites.py stats            -> relit le brut : tableaux, intervalles, tests, gagnants, ablation
#   python pipeline/40_tournoi_orbites.py tout             -> calcul puis stats
#   python pipeline/40_tournoi_orbites.py pilote "<des>"   -> un objet, console (mise au point, hors des objets retenus)
#
# Une graine par objet (graine(des), comme pipeline/26) : chaque méthode repart de cette graine, donc le résultat ne dépend
# ni de l'ordre des méthodes ni du parallélisme. Sorties : results/tournoi_orbites.json et results/tournoi_orbites_resume.md.
import hashlib, json, math, sys, time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy import stats as sps
from trajectoires import orbite
from trajectoires import corps_neuf as c
from trajectoires import corps_neuf5 as c5
from trajectoires import candidats as K
from trajectoires import yarkovsky as Y
from trajectoires.chemins import RACINE, RAW, RESULTS, REGISTRY

CFG = json.load(open(RACINE / 'configs' / 'tournoi_orbites.json'))
A_CFG, B_CFG, S_CFG = CFG['tache_A'], CFG['tache_B'], CFG['statistiques']
SIGMA0 = CFG['sigma_plancher_arcsec']
BRUT = RESULTS / 'tournoi_orbites_brut.json'
SORTIE = RESULTS / 'tournoi_orbites.json'
RESUME = RESULTS / 'tournoi_orbites_resume.md'

# Candidats de la tâche A dans l'ordre du cahier des charges ; les variantes d'ablation viennent après.
CANDIDATS_A = ['lineaire', 'grand_cercle', 'dc_nominal', 'dc_ellipse', 'mc_va', 'lov', 'grille', 'mcmc']
ABLATIONS_A = ['mc_va_admissible', 'lov_admissible', 'grille_1zoom', 'grille_sig025', 'grille_sig100', 'grille_systematique',
               'grille_n300']
AVEC_REGION = {'dc_ellipse', 'mc_va', 'lov', 'grille', 'mcmc'}
LIBELLES = {'lineaire': '1 linéaire (α, δ)', 'grand_cercle': '2 grand cercle', 'dc_nominal': '3 Gauss+DC nominal',
            'dc_ellipse': '4 Gauss+DC ellipse', 'mc_va': '5 Monte-Carlo de VA', 'lov': '6 Line of Variations',
            'grille': '7 grille admissible', 'mcmc': '8 MCMC',
            'mc_va_admissible': 'ab. MC + admissibilité', 'lov_admissible': 'ab. LOV + admissibilité',
            'grille_1zoom': 'ab. grille sans zoom adaptatif', 'grille_sig025': 'ab. grille sig0 = 0,25″',
            'grille_sig100': 'ab. grille sig0 = 1,0″', 'grille_systematique': 'ab. grille + erreurs station×nuit',
            'grille_n300': 'ab. grille 300 points', 'grille_sans_bruit': 'ab. grille, vérité sans bruit',
            'grille_nominal': 'ab. grille, centre = nominal'}


def graine(des):
    return int(hashlib.sha256(des.encode()).hexdigest()[:8], 16)


# ---------------------------------------------------------------------------------------------------------------
# Sélection des objets : disponibilité des mesures seulement, puis tirage à graine fixe
# ---------------------------------------------------------------------------------------------------------------
def eligible(des):
    E = CFG['objets']['eligibilite']
    o, R = c.obs_objet(des)
    t = np.array([x[1] for x in o]); d = t - t[0]
    if (d <= 0.125).sum() < E['mesures_3h_min'] or (d <= 1.0).sum() < E['mesures_24h_min']:
        return False
    if E['plus_de_mesures_a_8j_qu_a_24h'] and (d <= 8).sum() <= (d <= 1.0).sum():
        return False
    return len(cibles_A(t, 0.125)) >= E['horizons_3h_min']


def selection():
    P = json.load(open(RACINE / CFG['prereg_objets']))
    pool = sorted(P[CFG['objets']['cle_registre']])
    el = [d for d in pool if eligible(d)]
    rng = np.random.default_rng(CFG['objets']['graine_tirage'])
    k = sorted(rng.choice(len(el), size=min(CFG['objets']['n'], len(el)), replace=False))
    return [el[i] for i in k], len(pool), len(el)


def cibles_A(t, fenetre):
    """[(nom d'horizon, indice de mesure)] : règle de corps_neuf.teste3, un doublon n'est compté qu'une fois."""
    out, vus = [], set()
    tol = A_CFG['tolerance_horizon']
    for h in A_CFG['horizons_j']:
        j = np.where(t >= t[0] + max(h, fenetre + A_CFG['marge_apres_fenetre_j']))[0]
        if len(j) and t[j[0]] < t[0] + tol['facteur'] * h + tol['ajout_j'] and int(j[0]) not in vus:
            out.append((h, int(j[0]))); vus.add(int(j[0]))
    return out


# ---------------------------------------------------------------------------------------------------------------
# Tâche A : une nuit
# ---------------------------------------------------------------------------------------------------------------
def cas_A(des, fenetre):
    seed = graine(des)
    o, R = c.obs_objet(des)
    t = np.array([x[1] for x in o])
    i1 = np.where(t <= t[0] + fenetre)[0]
    base = dict(des=des, fenetre_j=fenetre, n_nuit=int(len(i1)))
    cib = cibles_A(t, fenetre)
    if len(i1) < 3 or not cib:
        return dict(base, exclu='moins de 3 mesures ou aucune cible')
    nuit = [o[i] for i in i1]; Rn = R[i1]
    cibles = [(o[j], R[j]) for _, j in cib]
    base.update(arc_h=round(float((nuit[-1][1] - nuit[0][1]) * 24), 3),
                cibles=[dict(h_nom=h, jours=round(float(t[j] - t[0]), 3), h_apres_fenetre_j=round(float(t[j] - nuit[-1][1]), 3))
                        for h, j in cib])
    eps, rtol = A_CFG['propagation']['eps_ua'], A_CFG['propagation']['rtol']
    sorties = {}

    def lance(noms, fn, avant=0.0, diag=None):
        T = time.time()
        try:
            with K.limite_temps(A_CFG['temps_max_methode_s']):
                out = fn()
            dt = time.time() - T + avant
            for nom, lst in out.items():
                if lst is not None:
                    sorties[nom] = dict(ok=True, temps_s=round(dt, 2), cibles=lst)
                    if diag:
                        sorties[nom]['diag'] = diag
            for nom in noms:
                if nom not in sorties:
                    sorties[nom] = dict(ok=False, temps_s=round(dt, 2), erreur='moins de 50 VA admissibles')
        except Exception as ex:
            for nom in noms:
                sorties[nom] = dict(ok=False, temps_s=round(time.time() - T + avant, 2), erreur=f'{type(ex).__name__}: {str(ex)[:140]}')
        finally:
            orbite.EPS = 0.0

    rng = lambda: np.random.default_rng(seed)
    lance(['lineaire'], lambda: dict(lineaire=K.predit_lineaire(nuit, cibles)))
    lance(['grand_cercle'], lambda: dict(grand_cercle=K.predit_grand_cercle(nuit, cibles)))

    # Gauss + corrections différentielles, partagé par les candidats 3 à 6 (son temps est compté dans chacun)
    T = time.time(); dc = None
    try:
        with K.limite_temps(A_CFG['temps_max_methode_s']):
            dc = K.ajuste_dc(nuit, Rn, A_CFG['dc']['iters'], SIGMA0)
    except Exception as ex:
        erreur = f'{type(ex).__name__}: {str(ex)[:140]}'
    t_dc = time.time() - T
    dep = ['dc_nominal', 'dc_ellipse', 'mc_va', 'mc_va_admissible', 'lov', 'lov_admissible']
    if dc is None:
        for nom in dep:
            sorties[nom] = dict(ok=False, temps_s=round(t_dc, 2), erreur=erreur)
    else:
        info_dc = dict(rms=round(dc['rms'], 3), sigma=round(dc['sigma'], 3), cond=float(f"{dc['cond']:.3g}"), n_gardees=dc['n_gardees'])
        def f3():
            nominal, ellipse = K.predit_dc(dc, cibles)
            return dict(dc_nominal=nominal, dc_ellipse=ellipse)
        lance(['dc_nominal', 'dc_ellipse'], f3, avant=t_dc, diag=info_dc)
        mc = A_CFG['mc']
        def f5():
            tous, sous, diag = K.predit_mc(dc, cibles, mc['n_va'], mc['plage_helio_ua'], eps, rtol, rng())
            f5.diag = diag
            return dict(mc_va=tous, mc_va_admissible=sous)
        lance(['mc_va', 'mc_va_admissible'], f5, avant=t_dc)
        for nom in ('mc_va', 'mc_va_admissible'):
            if sorties[nom].get('ok'): sorties[nom]['diag'] = f5.diag
        lv = A_CFG['lov']
        def f6():
            tous, sous, diag = K.predit_lov(dc, cibles, lv['n_va'], A_CFG['mc']['plage_helio_ua'], eps, rtol, rng(),
                                            lv['sigma_max'], lv['n_par_cote'], lv['portee_max_ua'], lv['n_corr'])
            f6.diag = diag
            return dict(lov=tous, lov_admissible=sous)
        lance(['lov', 'lov_admissible'], f6, avant=t_dc)
        for nom in ('lov', 'lov_admissible'):
            if sorties[nom].get('ok'): sorties[nom]['diag'] = f6.diag

    def grille(fonction, nom, extra=None):
        def f():
            c.rng = rng()
            orbite.EPS = eps
            t0, X, best, info = fonction()
            tous, sous = K.predit_nuage_depuis(t0, X, best, info['sigma'], cibles, eps, rtol, rng(), A_CFG['grille']['sous_echantillon'])
            f.diag = {k: info[k] for k in ('sigma', 'ddl', 'zooms', 'ess', 'n_ech', 'part_admissible') if k in info}
            return {nom: tous, **({extra: sous} if extra else {})}
        lance([nom] + ([extra] if extra else []), f)
        for n in [nom] + ([extra] if extra else []):
            if n in sorties and sorties[n]['ok']: sorties[n]['diag'] = getattr(f, 'diag', None)

    grille(lambda: c.grille_adaptative(nuit, Rn), 'grille', 'grille_n300')
    for nom, kw in A_CFG['variantes_ablation'].items():
        grille(lambda kw=kw: c.grille_adaptative(nuit, Rn, **kw), nom)
    grille(lambda: c5.grille_systematique(nuit, Rn), 'grille_systematique')

    def fmcmc():
        c.rng = rng(); orbite.EPS = eps
        t0, X, best, info = c.mcmc3(nuit, Rn)
        r = rng()
        sub = X[r.choice(len(X), min(1200, len(X)), replace=False)]
        tous, _ = K.predit_nuage_depuis(t0, sub, best, info['sigma'], cibles, eps, rtol, r)
        fmcmc.diag = {k: info[k] for k in ('sigma', 'ddl', 'acceptation', 'rhat_log_rho', 'n_ech') if k in info}
        return dict(mcmc=tous)
    lance(['mcmc'], fmcmc)
    if sorties['mcmc']['ok']: sorties['mcmc']['diag'] = fmcmc.diag
    return dict(base, methodes=sorties)


# ---------------------------------------------------------------------------------------------------------------
# Tâche B : plusieurs nuits
# ---------------------------------------------------------------------------------------------------------------
def depart_grille(o, R, t):
    i1 = np.where(t <= t[0] + 1.0)[0]
    if len(i1) < 3:
        raise RuntimeError('moins de 3 mesures le premier jour')
    c.rng = np.random.default_rng(graine(o[0][4] + str(t[0])))
    orbite.EPS = A_CFG['propagation']['eps_ua']
    try:
        t0g, _, best, _ = c.grille_adaptative([o[i] for i in i1], R[i1])
    finally:
        orbite.EPS = 0.0
    return t0g, np.hstack([best, 0.0])


def cas_B(des):
    seed = graine(des)
    o, R = c.obs_objet(des)
    t = np.array([x[1] for x in o])
    lignes, dernier = [], -1
    for L in B_CFG['durees_j']:
        idx = np.where(t <= t[0] + L)[0]
        ligne = dict(des=des, L_nom=L)
        T = time.time()
        try:
            with K.limite_temps(B_CFG['temps_max_cas_s']):
                if len(idx) < 4 or idx[-1] == dernier:
                    ligne['exclu'] = 'moins de 4 mesures' if len(idx) < 4 else 'aucune mesure nouvelle'
                    continue
                dernier = idx[-1]
                fit = [o[i] for i in idx]; Rf = R[idx]
                try:
                    t0g, x, rms = K.ajuste_gauss(fit, Rf, B_CFG['iters_ajustement'])
                    ligne['depart'] = 'gauss'
                except Exception:
                    t0g, x = depart_grille(o, R, t)
                    with K.silence():
                        x, _, rms = Y.ajuste7(t0g, x, fit, Rf, libre_A2=False, iters=B_CFG['iters_ajustement'])
                    ligne['depart'] = 'grille'
                orbite.EPS = 0.0
                apres = np.where(t > t[idx[-1]] + B_CFG['marge_apres_arc_j'])[0]
                if not len(apres):
                    ligne['exclu'] = 'aucune observation ultérieure'; continue
                tous = fit + [o[i] for i in apres]; Rt = np.vstack([Rf, R[apres]])
                r0, J = K.jacobienne(t0g, x, tous, Rt)
                nf = len(fit)
                garde = K.mesures_gardees(r0[:nf]); sigma = K.sigma_ajustement(r0[:nf], garde, SIGMA0)
                kept = np.where(garde)[0]
                A, cond = K.inverse_normale(J[:nf][garde].reshape(-1, 6))
                blocs = K.blocs_station_nuit(fit, kept)
                Jf, rf = J[:nf], r0[:nf]
                rng = np.random.default_rng(seed)
                V = {'formelle': A * sigma ** 2, 'cr0': K.covariance_cr0(Jf, rf, blocs, A), 'cr3': K.covariance_cr3(Jf, rf, blocs, A)}
                V['bootstrap'], part_boot = K.covariance_bootstrap_blocs(Jf, rf, blocs, B_CFG['bootstrap_blocs'], rng)
                H = np.array([q[1] for q in tous[nf:]]) - t[idx[-1]]
                err = np.sqrt((r0[nf:] ** 2).sum(1))
                ligne.update(arc_j=round(float(t[idx[-1]] - t[0]), 3), n_ajust=int(nf), n_gardees=int(garde.sum()), n_blocs=len(blocs),
                             sigma=round(sigma, 3), rms=round(float(rms), 3), cond=float(f'{cond:.3g}'), part_bootstrap=round(part_boot, 3),
                             n_futur=int(len(H)), horizon_j=[round(float(h), 3) for h in H], err_arcsec=[round(float(e), 3) for e in err],
                             facteur_cr0=round(float(math.sqrt(np.trace(V['cr0']) / np.trace(V['formelle']))), 3), methodes={})
                for nom, Vm in V.items():
                    if not np.all(np.isfinite(Vm)):
                        ligne['methodes'][nom] = dict(ok=False, erreur='covariance non finie (moins de 2 blocs ?)'); continue
                    d2, ld = K.ellipse_stats(J[nf:], r0[nf:], Vm, sigma)
                    ligne['methodes'][nom] = dict(ok=True, d2=[float(f'{v:.5g}') for v in d2], logdet=[round(float(v), 4) for v in ld])
        except Exception as ex:
            ligne['erreur'] = f'{type(ex).__name__}: {str(ex)[:140]}'
        finally:
            orbite.EPS = 0.0
            ligne['temps_s'] = round(time.time() - T, 1)
            lignes.append(ligne)
    return lignes


def tache(arg):
    genre, des, param = arg
    T = time.time()
    r = cas_A(des, param) if genre == 'A' else cas_B(des)
    print(f'{genre} {des} {param if genre == "A" else ""} {time.time() - T:.0f} s', flush=True)
    return genre, des, param, r


def calcul(objets):
    taches = [('A', d, f) for d in objets for f in A_CFG['fenetres_j']] + [('B', d, None) for d in objets]
    T = time.time()
    with ProcessPoolExecutor(max_workers=CFG['processus']) as ex:
        res = list(ex.map(tache, taches))
    brut = dict(objets=objets, duree_calcul_s=round(time.time() - T, 1),
                A=[r for g, _, _, r in res if g == 'A'], B=[l for g, _, _, r in res if g == 'B' for l in r])
    json.dump(brut, open(BRUT, 'w'), ensure_ascii=False)
    return brut


# ---------------------------------------------------------------------------------------------------------------
# Statistiques
# ---------------------------------------------------------------------------------------------------------------
def med(v): return float(np.median(v))
def moy(v): return float(np.mean(v))


def aplatit_A(brut):
    """Une ligne par objet × fenêtre × cible × méthode (y compris les pseudo-méthodes d'ablation lues sur le même nuage)."""
    lignes = []
    for cas in brut['A']:
        if 'methodes' not in cas:
            continue
        for k, cb in enumerate(cas['cibles']):
            for nom, m in cas['methodes'].items():
                L = dict(des=cas['des'], fenetre=cas['fenetre_j'], h=cb['h_nom'], cible=k, methode=nom, ok=m['ok'], temps=m['temps_s'])
                if m['ok']:
                    x = m['cibles'][k]
                    L.update(err=x['err_centre'], taille=x.get('taille95'), rang=x.get('rang'),
                             c50=x.get('couvert50'), c95=x.get('couvert95'))
                    if x.get('rang') is not None:
                        L['c50'] = x['rang'] <= 0.5; L['c95'] = x['rang'] <= 0.95
                lignes.append(L)
                if nom == 'grille' and m['ok']:
                    x = m['cibles'][k]
                    lignes.append(dict(L, methode='grille_sans_bruit', c50=x['rang_sans_bruit'] <= 0.5, c95=x['rang_sans_bruit'] <= 0.95))
                    lignes.append(dict(L, methode='grille_nominal', err=x['err_nominal'], taille=None, c50=None, c95=None))
    return lignes


def stat_cellule(L, rng, B):
    """Métriques d'un jeu de lignes (une méthode, une cellule) avec IC bootstrap sur les objets."""
    obj = np.array([x['des'] for x in L])
    ok = np.array([x['ok'] for x in L], bool)
    out = dict(n=len(L), taux_echec=float(1 - ok.mean()))
    if len(L) == 0:
        return out
    ech = lambda v, f: K.ic_bootstrap_objets(np.where(ok, v, np.nan), obj, f, B, rng)
    get = lambda cle: np.array([x.get(cle) if (x['ok'] and x.get(cle) is not None) else np.nan for x in L], float)
    pack = lambda e: dict(v=e[0], bas=e[1], haut=e[2], n_obj=e[3], n=e[4])
    # taux d'échec : moyenne sur toutes les lignes
    e = K.ic_bootstrap_objets((~ok).astype(float), obj, np.mean, B, rng); out['taux_echec_ic'] = pack(e)
    out['err_med'] = pack(ech(get('err'), np.median))
    if np.isfinite(get('c95')).any():
        out['couv50'] = pack(ech(get('c50'), np.mean)); out['couv95'] = pack(ech(get('c95'), np.mean))
    if np.isfinite(get('taille')).any():
        out['taille_med'] = pack(ech(get('taille'), np.median))
    out['temps_med_s'] = pack(ech(get('temps'), np.median))
    return out


def wilcoxon(a, b):
    d = np.asarray(a) - np.asarray(b)
    d = d[np.isfinite(d)]
    if len(d) < 3 or np.all(d == 0):
        return float('nan'), 1.0, len(d)
    try:
        return float(np.median(d)), float(sps.wilcoxon(d).pvalue), len(d)
    except ValueError:
        return float(np.median(d)), 1.0, len(d)


def paires(valeurs, noms, objets):
    """valeurs[nom] : dict objet -> valeur (log10). Wilcoxon apparié sur les objets communs, Holm sur la famille."""
    sortie = []
    for i in range(len(noms)):
        for j in range(i + 1, len(noms)):
            a, b = valeurs[noms[i]], valeurs[noms[j]]
            com = [o for o in objets if o in a and o in b and np.isfinite(a[o]) and np.isfinite(b[o])]
            m, p, n = wilcoxon([a[o] for o in com], [b[o] for o in com])
            sortie.append(dict(a=noms[i], b=noms[j], n_objets=n, mediane_a_moins_b=m, p=p))
    aj = K.holm([s['p'] for s in sortie])
    for s, q in zip(sortie, aj):
        s['p_holm'] = float(q)
    return sortie


def stats_A(brut, rng):
    B = S_CFG['bootstrap_objets']
    lignes = aplatit_A(brut)
    noms = CANDIDATS_A + ABLATIONS_A + ['grille_sans_bruit', 'grille_nominal']
    res = dict(cellules=[], commun=[], tests_objet=[], ablation=[])
    fen = A_CFG['fenetres_j']; hor = A_CFG['horizons_j']
    # tableau par fenêtre × horizon (+ « tous »)
    for f in fen:
        for h in hor + ['tous']:
            for nom in noms:
                L = [x for x in lignes if x['fenetre'] == f and x['methode'] == nom and (h == 'tous' or x['h'] == h)]
                if L:
                    res['cellules'].append(dict(fenetre=f, h=h, methode=nom, **stat_cellule(L, rng, B)))
    # jeu commun : cibles où les 8 candidats ont tous répondu
    for f in fen:
        cles = None
        for nom in CANDIDATS_A:
            ok = {(x['des'], x['h']) for x in lignes if x['fenetre'] == f and x['methode'] == nom and x['ok']}
            cles = ok if cles is None else cles & ok
        for nom in noms:
            L = [x for x in lignes if x['fenetre'] == f and x['methode'] == nom and (x['des'], x['h']) in cles]
            if L:
                res['commun'].append(dict(fenetre=f, n_cas=len(cles), methode=nom, **stat_cellule(L, rng, B)))
    # tests appariés : par objet, moyenne du log10 de l'erreur sur les horizons de la fenêtre
    for f in fen:
        val = {}
        for nom in CANDIDATS_A:
            par = {}
            for x in lignes:
                if x['fenetre'] == f and x['methode'] == nom and x['ok'] and x['err'] > 0:
                    par.setdefault(x['des'], []).append(math.log10(x['err']))
            val[nom] = {o: float(np.mean(v)) for o, v in par.items()}
        res['tests_objet'].append(dict(fenetre=f, metrique='log10 erreur du centre (moyenne par objet sur les horizons)',
                                       paires=paires(val, CANDIDATS_A, brut['objets'])))
        val = {}
        for nom in sorted(AVEC_REGION):
            par = {}
            for x in lignes:
                if x['fenetre'] == f and x['methode'] == nom and x['ok'] and x.get('taille'):
                    par.setdefault(x['des'], []).append(math.log10(x['taille']))
            val[nom] = {o: float(np.mean(v)) for o, v in par.items()}
        res['tests_objet'].append(dict(fenetre=f, metrique='log10 taille de la région à 95 % (moyenne par objet)',
                                       paires=paires(val, sorted(AVEC_REGION), brut['objets'])))
    # ablation : différence appariée de la couverture, de l'erreur et de la taille (IC bootstrap sur les objets, mêmes cas)
    pairs = [('dc_ellipse', 'mc_va', 'propagation non linéaire de la même covariance'),
             ('mc_va', 'mc_va_admissible', 'a priori physique (lié au Soleil) sur le Monte-Carlo'),
             ('lov', 'lov_admissible', 'a priori physique sur la LOV'),
             ('mc_va', 'lov', 'tirage 1D (LOV) au lieu de 6D'),
             ('mc_va_admissible', 'grille', 'a posteriori sur la fibre (ρ, ρ̇) au lieu d\'un tirage gaussien'),
             ('grille_1zoom', 'grille', 'zoom adaptatif'),
             ('grille_sig025', 'grille', 'bruit a priori sig0 : 0,25″ → 0,5″'),
             ('grille', 'grille_sig100', 'bruit a priori sig0 : 0,5″ → 1,0″'),
             ('grille', 'grille_systematique', 'erreurs systématiques station × nuit'),
             ('grille_n300', 'grille', 'taille du nuage : 300 → 1200 points'),
             ('grille_sans_bruit', 'grille', 'bruit de la mesure de vérité ajouté au nuage'),
             ('grille_nominal', 'grille', 'centre = centre du nuage au lieu de l\'orbite nominale'),
             ('mcmc', 'grille', 'grille au lieu du MCMC')]
    for f in fen:
        for a, b, lab in pairs:
            La = {(x['des'], x['cible']): x for x in lignes if x['fenetre'] == f and x['methode'] == a and x['ok']}
            Lb = {(x['des'], x['cible']): x for x in lignes if x['fenetre'] == f and x['methode'] == b and x['ok']}
            com = sorted(set(La) & set(Lb))
            if len(com) < 5:
                continue
            obj = np.array([k[0] for k in com])
            ligne = dict(fenetre=f, de=a, vers=b, facteur=lab, n_cas=len(com))
            for cle, stat, nom in (('c95', np.mean, 'couv95'), ('err', np.median, 'err_med'), ('taille', np.median, 'taille_med')):
                va = np.array([La[k].get(cle) if La[k].get(cle) is not None else np.nan for k in com], float)
                vb = np.array([Lb[k].get(cle) if Lb[k].get(cle) is not None else np.nan for k in com], float)
                if not (np.isfinite(va).any() and np.isfinite(vb).any()):
                    continue
                if cle != 'c95':
                    va, vb = np.log10(va), np.log10(vb)            # différence relative (log10 du rapport)
                ligne[nom] = ic_diff(va, vb, obj, stat, B, rng)
            res['ablation'].append(ligne)
    return res


def ic_diff(va, vb, obj, stat, B, rng):
    """Différence appariée stat(vb) − stat(va) avec IC bootstrap sur les objets (les mêmes objets tirés pour les deux)."""
    bon = np.isfinite(va) & np.isfinite(vb)
    va, vb, obj = va[bon], vb[bon], obj[bon]
    noms = np.unique(obj)
    g = [np.where(obj == n)[0] for n in noms]
    est = float(stat(vb) - stat(va))
    s = []
    for _ in range(B):
        k = rng.integers(0, len(noms), len(noms)); i = np.concatenate([g[j] for j in k])
        s.append(stat(vb[i]) - stat(va[i]))
    bas, haut = np.quantile(s, [0.025, 0.975])
    return dict(diff=est, bas=float(bas), haut=float(haut), n=int(len(va)))


def gagnant_A(res):
    R = CFG['regle_gagnant']['A']
    cell = {(c_['fenetre'], c_['h'], c_['methode']): c_ for c_ in res['cellules']}
    fen = A_CFG['fenetres_j']
    eligibles = {}
    for nom in sorted(AVEC_REGION):
        try:
            echec = max(cell[(f, 'tous', nom)]['taux_echec'] for f in fen)
            couv = [cell[(f, 'tous', nom)]['couv95']['v'] for f in fen]
            taille = [cell[(f, 'tous', nom)]['taille_med']['v'] for f in fen]
            err = [cell[(f, 'tous', nom)]['err_med']['v'] for f in fen]
        except KeyError:
            continue
        eligibles[nom] = dict(echec_max=echec, couv95=couv, taille_moy=float(np.mean(taille)), err_moy=float(np.mean(err)),
                              eligible=bool(echec <= 0.10 and min(couv) >= 0.90))
    ok = {n: v for n, v in eligibles.items() if v['eligible']}
    gagnant = None
    if ok:
        pm = min(v['taille_moy'] for v in ok.values())
        proches = {n: v for n, v in ok.items() if v['taille_moy'] <= 1.10 * pm}
        gagnant = min(proches, key=lambda n: proches[n]['err_moy']) if len(proches) > 1 else min(ok, key=lambda n: ok[n]['taille_moy'])
    centre = {}
    for nom in CANDIDATS_A:
        try:
            centre[nom] = float(np.mean([cell[(f, 'tous', nom)]['err_med']['v'] for f in fen]))
        except KeyError:
            pass
    return dict(regle=R, methodes=eligibles, gagnant=gagnant, meilleur_centre=min(centre, key=centre.get) if centre else None,
                erreur_mediane_moyenne_des_fenetres=centre)


def aplatit_B(brut):
    """Rows : objet × L avec les d², log det S de chaque estimateur, plus la formelle gonflée (facteur appris hors objet)."""
    cas = [l for l in brut['B'] if 'methodes' in l]
    out = []
    for L in B_CFG['durees_j']:
        sub = [l for l in cas if l['L_nom'] == L and l['methodes'].get('formelle', {}).get('ok')]
        for l in sub:
            autres = [m for m in sub if m['des'] != l['des']]
            d2 = np.concatenate([m['methodes']['formelle']['d2'] for m in autres]) if autres else np.array([])
            w = np.concatenate([np.full(len(m['methodes']['formelle']['d2']), 1.0 / len(m['methodes']['formelle']['d2'])) for m in autres]) if autres else np.array([])
            k = K.quantile_pondere(d2, w, 0.95); k = math.sqrt(k / K.CHI2_95) if len(d2) else float('nan')
            l['facteur_appris'] = k
            F = l['methodes']['formelle']
            l['methodes']['gonflee'] = dict(ok=bool(np.isfinite(k)), d2=list(np.array(F['d2']) / k ** 2), logdet=list(np.array(F['logdet']) + 4 * math.log(k))) if np.isfinite(k) else dict(ok=False)
        out += sub
    return out


METH_B = ['formelle', 'cr0', 'cr3', 'gonflee', 'bootstrap']


def stats_B(brut, rng):
    B = S_CFG['bootstrap_objets']
    cas = aplatit_B(brut)
    classes = [tuple(x) for x in B_CFG['classes_horizon_j']]
    res = dict(cellules=[], tests=[], facteurs_appris={}, echecs={})
    for L in B_CFG['durees_j']:
        sub = [l for l in cas if l['L_nom'] == L]
        res['facteurs_appris'][str(L)] = dict(par_objet={l['des']: round(l['facteur_appris'], 3) for l in sub},
                                              mediane=med([l['facteur_appris'] for l in sub]) if sub else None)
        res['echecs'][str(L)] = dict(cas_tentes=len([l for l in brut['B'] if l['L_nom'] == L]), cas_mesures=len(sub),
                                     facteur_cr0_median=med([l['facteur_cr0'] for l in sub]) if sub else None,
                                     n_blocs_median=med([l['n_blocs'] for l in sub]) if sub else None)
        for cl in ['tous'] + classes:
            for nom in METH_B:
                obj, c95, c50, nll, taille = [], [], [], [], []
                for l in sub:
                    m = l['methodes'].get(nom, {})
                    if not m.get('ok'):
                        continue
                    H = np.array(l['horizon_j'])
                    sel = np.ones(len(H), bool) if cl == 'tous' else (H >= cl[0]) & (H < cl[1])
                    if not sel.any():
                        continue
                    d2 = np.array(m['d2'])[sel]; ld = np.array(m['logdet'])[sel]
                    obj.append(l['des']); c95.append(np.mean(d2 <= K.CHI2_95)); c50.append(np.mean(d2 <= K.CHI2_50))
                    nll.append(med(0.5 * (d2 + ld))); taille.append(med(K.rayon_ellipse(ld)))
                if not obj:
                    continue
                o = np.array(obj)
                pk = lambda e: dict(v=e[0], bas=e[1], haut=e[2], n_obj=e[3])
                res['cellules'].append(dict(L=L, classe=cl if cl == 'tous' else list(cl), methode=nom,
                                            couv95=pk(K.ic_bootstrap_objets(c95, o, np.mean, B, rng)),
                                            couv50=pk(K.ic_bootstrap_objets(c50, o, np.mean, B, rng)),
                                            nll_med=pk(K.ic_bootstrap_objets(nll, o, np.median, B, rng)),
                                            taille_med_arcsec=pk(K.ic_bootstrap_objets(taille, o, np.median, B, rng))))
        # tests appariés par objet sur le NLL médian et sur l'écart de couverture à 95 %, tous horizons
        vn, vc = {}, {}
        for nom in METH_B:
            vn[nom], vc[nom] = {}, {}
            for l in sub:
                m = l['methodes'].get(nom, {})
                if m.get('ok'):
                    d2 = np.array(m['d2']); ld = np.array(m['logdet'])
                    vn[nom][l['des']] = med(0.5 * (d2 + ld)); vc[nom][l['des']] = abs(float(np.mean(d2 <= K.CHI2_95)) - 0.95)
        res['tests'].append(dict(L=L, metrique='NLL médian par objet', paires=paires(vn, METH_B, brut['objets'])))
        res['tests'].append(dict(L=L, metrique='|couverture à 95 % − 0,95| par objet', paires=paires(vc, METH_B, brut['objets'])))
    return res


def gagnant_B(res):
    cell = {(c_['L'], c_['classe'] if isinstance(c_['classe'], str) else tuple(c_['classe']), c_['methode']): c_ for c_ in res['cellules']}
    Ls = B_CFG['durees_j']
    out = {}
    for nom in METH_B:
        try:
            couv = [cell[(L, 'tous', nom)]['couv95']['v'] for L in Ls]
            nll = [cell[(L, 'tous', nom)]['nll_med']['v'] for L in Ls]
        except KeyError:
            continue
        out[nom] = dict(couv95=couv, nll_moyen=float(np.mean(nll)), eligible=bool(min(couv) >= 0.90))
    ok = {n: v for n, v in out.items() if v['eligible']}
    g = min(ok, key=lambda n: ok[n]['nll_moyen']) if ok else (max(out, key=lambda n: min(out[n]['couv95'])) if out else None)
    return dict(regle=CFG['regle_gagnant']['B'], methodes=out, gagnant=g)


# ---------------------------------------------------------------------------------------------------------------
# Résumé lisible
# ---------------------------------------------------------------------------------------------------------------
def fmt(p, d=2, pct=False):
    if p is None or not np.isfinite(p['v']):
        return '—'
    k = 100 if pct else 1
    return f"{p['v'] * k:.{0 if pct else d}f} [{p['bas'] * k:.{0 if pct else d}f}; {p['haut'] * k:.{0 if pct else d}f}]"


def resume(sortie):
    A, Bs = sortie['A'], sortie['B']
    L = [f"# Tournoi des algorithmes d'orbite : résumé\n", f"{len(sortie['objets'])} objets d'apprentissage : {', '.join(sortie['objets'])}.\n"]
    cell = {(c_['fenetre'], c_['h'], c_['methode']): c_ for c_ in A['cellules']}
    for f in A_CFG['fenetres_j']:
        L.append(f"\n## Tâche A, fenêtre {f * 24:g} h\n")
        for h in A_CFG['horizons_j'] + ['tous']:
            L.append(f"\n### Horizon {'J+' + str(h) if h != 'tous' else 'tous horizons'}\n")
            L.append('| Méthode | n | échec | erreur médiane (″) | couv. 50 % (%) | couv. 95 % (%) | taille région 95 % (″) | temps (s) |')
            L.append('|---|---|---|---|---|---|---|---|')
            for nom in CANDIDATS_A + ABLATIONS_A + ['grille_sans_bruit', 'grille_nominal']:
                c_ = cell.get((f, h, nom))
                if not c_:
                    continue
                L.append(f"| {LIBELLES[nom]} | {c_['n']} | {c_['taux_echec'] * 100:.0f} % | {fmt(c_.get('err_med'), 1)} | {fmt(c_.get('couv50'), pct=True)} | "
                         f"{fmt(c_.get('couv95'), pct=True)} | {fmt(c_.get('taille_med'), 1)} | {fmt(c_.get('temps_med_s'), 0)} |")
    g = A['gagnant']
    L.append(f"\n## Gagnant tâche A : {LIBELLES.get(g['gagnant'], g['gagnant'])} (meilleur centre seul : {LIBELLES.get(g['meilleur_centre'])})\n")
    L.append('| Méthode | échec max | couv. 95 % (fenêtres) | taille moyenne (″) | éligible |'); L.append('|---|---|---|---|---|')
    for n, v in g['methodes'].items():
        L.append(f"| {LIBELLES[n]} | {v['echec_max'] * 100:.0f} % | {', '.join(f'{x * 100:.0f}' for x in v['couv95'])} | {v['taille_moy']:.1f} | {'oui' if v['eligible'] else 'non'} |")
    L.append('\n## Ablation (différence appariée, IC 95 % bootstrap sur les objets)\n')
    L.append('| Fenêtre | Facteur | n | Δ couv. 95 % (points) | Δ log10 erreur | Δ log10 taille |'); L.append('|---|---|---|---|---|---|')
    for a in A['ablation']:
        d = lambda k, s=1, n=2: (f"{a[k]['diff'] * s:+.{n}f} [{a[k]['bas'] * s:+.{n}f}; {a[k]['haut'] * s:+.{n}f}]" if k in a else '—')
        L.append(f"| {a['fenetre'] * 24:g} h | {a['facteur']} ({a['de']} → {a['vers']}) | {a['n_cas']} | {d('couv95', 100, 0)} | {d('err_med')} | {d('taille_med')} |")
    L.append('\n## Tâche B : couverture réelle de l\'ellipse à 95 %\n')
    cb = {(c_['L'], c_['classe'] if isinstance(c_['classe'], str) else tuple(c_['classe']), c_['methode']): c_ for c_ in Bs['cellules']}
    for Ld in B_CFG['durees_j']:
        e = Bs['echecs'][str(Ld)]
        L.append(f"\n### L = {Ld} j ({e['cas_mesures']} objets mesurés sur {e['cas_tentes']}, blocs médians {e['n_blocs_median']}, facteur CR0/formelle médian {e['facteur_cr0_median']})\n")
        L.append('| Classe d\'horizon (j) | Méthode | couv. 95 % (%) | couv. 50 % (%) | NLL médian | taille région 95 % (″) | objets |'); L.append('|---|---|---|---|---|---|---|')
        for cl in ['tous'] + [tuple(x) for x in B_CFG['classes_horizon_j']]:
            for nom in METH_B:
                c_ = cb.get((Ld, cl, nom))
                if c_:
                    L.append(f"| {cl if cl == 'tous' else f'{cl[0]:g}–{cl[1]:g}'} | {nom} | {fmt(c_['couv95'], pct=True)} | {fmt(c_['couv50'], pct=True)} | {fmt(c_['nll_med'], 1)} | {fmt(c_['taille_med_arcsec'], 1)} | {c_['couv95']['n_obj']} |")
    gb = Bs['gagnant']
    L.append(f"\n## Gagnant tâche B : {gb['gagnant']}\n")
    L.append('| Méthode | couv. 95 % par L | NLL moyen | éligible |'); L.append('|---|---|---|---|')
    for n, v in gb['methodes'].items():
        L.append(f"| {n} | {', '.join(f'{x * 100:.0f}' for x in v['couv95'])} | {v['nll_moyen']:.1f} | {'oui' if v['eligible'] else 'non'} |")
    L.append('\n## Tests appariés (Wilcoxon, Holm par famille) : paires avec p ajustée < 0,05\n')
    for t in A['tests_objet'] + Bs['tests']:
        cle = f"fenêtre {t['fenetre'] * 24:g} h" if 'fenetre' in t else f"L = {t['L']} j"
        sig = [p for p in t['paires'] if p['p_holm'] < 0.05]
        L.append(f"- {cle}, {t['metrique']} : {len(sig)} paire(s) sur {len(t['paires'])} : " +
                 ('; '.join(f"{p['a']} − {p['b']} = {p['mediane_a_moins_b']:+.2f} (p_Holm {p['p_holm']:.3f}, n={p['n_objets']})" for p in sig) or 'aucune'))
    return '\n'.join(L) + '\n'


def stats(brut):
    rng = np.random.default_rng(S_CFG['graine_bootstrap'])
    A = stats_A(brut, rng); A['gagnant'] = gagnant_A(A)
    Bs = stats_B(brut, rng); Bs['gagnant'] = gagnant_B(Bs)
    sortie = dict(config=CFG, objets=brut['objets'], duree_calcul_s=brut.get('duree_calcul_s'), A=A, B=Bs,
                  empreintes={p: hashlib.sha256((RACINE / p).read_bytes()).hexdigest() for p in
                              ('src/trajectoires/candidats.py', 'pipeline/40_tournoi_orbites.py', 'configs/tournoi_orbites.json')})
    json.dump(sortie, open(SORTIE, 'w'), ensure_ascii=False, indent=1)
    RESUME.write_text(resume(sortie))
    print(RESUME.read_text())
    return sortie


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'tout'
    if mode == 'selection':
        obj, n_pool, n_el = selection()
        print(f'{n_pool} objets d\'apprentissage, {n_el} éligibles, {len(obj)} retenus :')
        print(json.dumps(obj, ensure_ascii=False))
    elif mode == 'pilote':
        des = sys.argv[2]
        assert des not in selection()[0], 'le pilote ne doit pas utiliser un objet retenu'
        fen = float(sys.argv[3]) if len(sys.argv) > 3 else 0.125
        T = time.time(); r = cas_A(des, fen)
        for n, m in r.get('methodes', {}).items():
            print(n, 'ok' if m['ok'] else m['erreur'], m['temps_s'], [(round(x['err_centre'], 1), x.get('taille95') and round(x['taille95'], 1), x.get('rang')) for x in m.get('cibles', [])])
        print('total A', round(time.time() - T), 's'); T = time.time()
        rb = cas_B(des)
        for l in rb:
            print(l['des'], l['L_nom'], l.get('exclu') or l.get('erreur') or {k: l[k] for k in ('depart', 'n_ajust', 'n_blocs', 'sigma', 'cond', 'n_futur', 'facteur_cr0', 'temps_s')})
        print('total B', round(time.time() - T), 's')
    else:
        objets, _, _ = selection()
        if mode in ('calcul', 'tout'):
            brut = calcul(objets)
        else:
            brut = json.load(open(BRUT))
        if mode in ('stats', 'tout'):
            stats(brut)
