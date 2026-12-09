# De nos pixels à une trajectoire prédite (exploratoire). On suit un astéroïde connu sur toutes les nuits ZTF d'une
# fenêtre, et on mesure NOUS-MÊMES sa position sur chaque pose : découpe de 15′ autour de lui, détection par filtre
# adapté, calibration contre Gaia DR3 propagé, degré choisi par validation croisée. On ajuste ensuite son orbite avec notre
# chaîne (Gauss puis moindres carrés N-corps), sur les seules positions des premiers jours, et on prédit toutes les nuits
# suivantes. La prédiction est jugée contre JPL Horizons, vérité indépendante, et contre nos propres mesures ultérieures.
# Base de comparaison : la même chaîne d'orbite nourrie des positions du MPC (mesurées par les autres observatoires) sur
# la même fenêtre d'ajustement. Paramètres : configs/orbite_pixels.json. Sortie : results/orbite_pixels.json
import json, math, subprocess, urllib.request
import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from trajectoires import config, orbite
from trajectoires import images as I
from trajectoires import yarkovsky as Y
from trajectoires.chemins import RAW, RESULTS
from trajectoires.initial import orbite_initiale
from trajectoires.orbite import lire_obscodes, lire_obs80, observateurs, residus, tt_moins_utc

CFG = config.charge('orbite_pixels')
OC = lire_obscodes(); DEC = I.CACHE / 'decoupes'
rng = np.random.default_rng(CFG['graine'])


def decoupe(p, ra, de):
    ff = p['filefracday']; base = f"ztf_{ff}_{int(p['field']):06d}_{p['filtercode']}_c{int(p['ccdid']):02d}_o_q{p['qid']}"
    f = DEC / f"{base}_{ra:.4f}_{de:.4f}.fits"
    if not f.exists():
        DEC.mkdir(parents=True, exist_ok=True)
        url = (f"{I.IRSA}/data/ztf/products/sci/{ff[:4]}/{ff[4:8]}/{ff[8:]}/{base}_sciimg.fits"
               f"?center={ra:.5f},{de:.5f}&size={CFG['decoupe_arcsec']}arcsec&gzip=false")
        with urllib.request.urlopen(url, timeout=300) as r:
            f.write_bytes(r.read())
    return f


def calibre(src, h, jd, ra0, de0):
    w = WCS(h); ra_w, de_w = w.all_pix2world(src['x'], src['y'], 1)
    g = I.gaia(round(ra0, 3), round(de0, 3), CFG['rayon_gaia_deg'], CFG['g_max_gaia'])
    gr, gd = I.gaia_a_la_date(g, jd)
    j, d, d2, ok = I.apparie(ra_w, de_w, gr, gd, 2.0); ok &= d2 > 6.0
    xi, eta = I.plan_tangent(gr[j[ok]], gd[j[ok]], ra0, de0); x, y = src['x'][ok], src['y'][ok]
    if ok.sum() < 15:
        raise RuntimeError(f'{int(ok.sum())} étoiles de calibration seulement')
    pli = rng.permutation(len(x)) % CFG['plis']; cv = {}
    for deg in CFG['degres_calibration']:
        r = []
        for k in range(CFG['plis']):
            a = pli != k; cal, _ = I.ajuste_calibration(x[a], y[a], xi[a], eta[a], deg)
            px, py = I.applique(cal, x[~a], y[~a]); r.append(np.hypot(px - xi[~a], py - eta[~a]) / I.AS)
        cv[deg] = float(np.median(np.concatenate(r)))
    deg = min(cv, key=cv.get); cal, _ = I.ajuste_calibration(x, y, xi, eta, deg)
    return cal, deg, cv[deg], int(ok.sum())


def mesure(p, V):
    jd0 = float(p['obsjd']); (ra, de), = I.horizons(CFG['objet'], [jd0])
    f = decoupe(p, ra, de); h = fits.getheader(f); img = fits.getdata(f).astype(float)
    jd = I.instant_milieu(h); (rt, dt), = I.horizons(CFG['objet'], [jd])
    src = I.detecter(img, h['SEEING'] / 1.012, CFG['seuil_detection'], 0.8 * h['SATURATE'], bord=5)
    cal, deg, sig_cal, n_et = calibre(src, h, jd, ra, de)
    xi, eta = I.applique(cal, src['x'], src['y']); sra, sde = I.retour_ciel(xi, eta, ra, de)
    j, d, d2, ok = I.apparie(np.array([rt]), np.array([dt]), sra, sde, CFG['rayon_appariement_arcsec'])
    if not ok[0]:
        return dict(pose=p['filefracday'], jd=jd, trouve=False)
    return dict(pose=p['filefracday'], filtre=p['filtercode'], jd=jd, trouve=True, ra=float(sra[j[0]]), dec=float(sde[j[0]]),
                err_horizons=round(float(d[0]), 4), ambigu=bool(d2[0] < 3.0), snr=round(float(src['snr'][j[0]]), 1),
                degre=deg, sigma_calibration=round(sig_cal, 4), etoiles=n_et, verite=[rt, dt])


def en_obs(lst):
    return [(m['jd'], m['jd'] + tt_moins_utc(m['jd']) / 86400, math.radians(m['ra']), math.radians(m['dec']), 'I41') for m in lst]


def ajuste_et_predit(obs_fit, cibles):
    """Ajuste sur obs_fit puis rend l'erreur (″) de la prédiction aux instants et stations de chaque liste de cibles."""
    R = observateurs(obs_fit, OC); t2, x, rms = orbite_initiale(obs_fit, R)
    orbite.EPS = 0.0; out = {}
    for nom, obs in cibles.items():
        if not obs:
            continue
        Rc = observateurs(obs, OC); t = [o[1] for o in obs]
        fpos = Y.integre7(t2, x[None, :], min(min(t), t2) - 1, max(max(t), t2) + 1)
        r = residus(fpos, obs, Rc)[:, 0, :]; out[nom] = np.hypot(r[:, 0], r[:, 1])
    return rms, out


def suivre(objet=None, V=None, sortie=None):
    """Suit un objet sur toutes ses poses ZTF de la fenêtre, ajuste sur nos pixels et sur le MPC, rend le résultat."""
    if objet:
        CFG['objet'] = objet
    jds = np.arange(CFG['jd_debut'], CFG['jd_fin'], 1.0)
    eph = np.vstack([I.horizons(CFG['objet'], list(jds[i:i + 10])) for i in range(0, len(jds), 10)])   # paquets de 10 : Horizons refuse une liste longue
    poses = {}
    for jd, (ra, de) in zip(jds, eph):
        for p in I.poses(round(float(ra), 3), round(float(de), 3), float(jd) - 0.5, float(jd) + 0.5):
            if float(p['exptime']) == 30.0 and float(p['seeing']) < CFG['seeing_max']:
                poses[p['filefracday']] = p
    sk = [o for o in I.skybot(float(jds[0]), float(eph[0][0]), float(eph[0][1]), 0.3) if o['num'] == CFG['objet']]
    V = V if V is not None else (sk[0]['V'] if sk else 17.5)
    retenues = [p for p in sorted(poses.values(), key=lambda p: float(p['obsjd'])) if float(p['maglimit']) > V + CFG['marge_profondeur_mag']]
    print(len(poses), 'poses contenant l\'objet,', len(retenues), 'assez profondes (V =', V, ')', flush=True)
    mes = []
    for p in retenues:
        try:
            m = mesure(p, V)
        except Exception as ex:
            m = dict(pose=p['filefracday'], trouve=False, erreur=str(ex)[:120])
        mes.append(m); print(p['filefracday'], p['filtercode'], m.get('err_horizons'), m.get('erreur', ''), flush=True)
    bons = [m for m in mes if m.get('trouve') and not m['ambigu']]
    t0 = min(m['jd'] for m in bons); fit = [m for m in bons if m['jd'] <= t0 + CFG['duree_ajustement_j']]
    apres = [m for m in bons if m['jd'] > t0 + CFG['duree_ajustement_j']]
    verite_apres = [dict(m, ra=m['verite'][0], dec=m['verite'][1]) for m in apres]
    rms, err = ajuste_et_predit(en_obs(fit), {'contre_horizons': en_obs(verite_apres), 'contre_nos_mesures': en_obs(apres)})
    res = dict(config=CFG, V=V, poses_trouvees=len(poses), poses_retenues=len(retenues), mesures=mes,
               ajustement=dict(source='nos pixels', n=len(fit), arc_j=round(max(m['jd'] for m in fit) - t0, 3), rms_arcsec=round(rms, 4)),
               prediction=[dict(jours=round(m['jd'] - t0, 2), err_horizons=round(float(a), 4), err_nos_mesures=round(float(b), 4))
                           for m, a, b in zip(apres, err['contre_horizons'], err['contre_nos_mesures'])])
    # base : la même chaîne nourrie des positions du MPC sur la même fenêtre d'ajustement
    if CFG['base_mpc']:
        fm = RAW / f"obs_{CFG['objet']}.json"
        if not fm.exists():
            txt = subprocess.run(['curl', '-s', '-X', 'GET', 'https://data.minorplanetcenter.net/api/get-obs', '-H', 'Content-Type: application/json',
                                  '-d', json.dumps({"desigs": [CFG['objet']], "output_format": ["OBS80"]})], capture_output=True, text=True).stdout
            fm.write_text(txt)
        om = [o for o in lire_obs80(json.loads(fm.read_text())[0]['OBS80'].splitlines(), OC) if t0 - 0.01 <= o[0] <= t0 + CFG['duree_ajustement_j']]
        rms_m, err_m = ajuste_et_predit(om, {'contre_horizons': en_obs(verite_apres)})
        res['base_mpc'] = dict(n=len(om), stations=sorted({o[4] for o in om}), rms_arcsec=round(rms_m, 4),
                               err_horizons=[round(float(e), 4) for e in err_m['contre_horizons']])
    json.dump(res, open(sortie or RESULTS / 'orbite_pixels.json', 'w'), ensure_ascii=False, indent=1)
    e = [q['err_horizons'] for q in res['prediction']]
    print('ajustement sur nos pixels :', res['ajustement'])
    print('mesures contre Horizons, médiane ″ :', round(float(np.median([m['err_horizons'] for m in bons])), 4), 'sur', len(bons))
    print('prédiction contre Horizons : médiane', round(float(np.median(e)), 3), '″, max', round(float(np.max(e)), 3), '″, jusqu\'à J+', res['prediction'][-1]['jours'])
    if 'base_mpc' in res:
        em = res['base_mpc']['err_horizons']
        print('base MPC (', res['base_mpc']['n'], 'mesures,', len(res['base_mpc']['stations']), 'stations) : médiane', round(float(np.median(em)), 3), '″, max', round(float(np.max(em)), 3))
    return res


if __name__ == '__main__':
    suivre()
