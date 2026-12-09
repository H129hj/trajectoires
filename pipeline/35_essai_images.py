# Essai 1 de la chaîne image (exploratoire, champ de DÉVELOPPEMENT, docs/chaine-images.md) : ZTF champ 520, CCD 11, quadrant 4,
# trois poses de décembre 2025 sur l'écliptique. Ce champ sert à mettre la chaîne au point ; le test qui jugera la chaîne
# se fera sur des champs et des nuits jamais vus, tirés par une règle scellée avant calcul.
#   1. extraction des sources (SEP) ; 2. calibration : régression pixels -> ciel contre Gaia DR3 propagé à la date,
#   degré choisi par validation croisée, comparée au WCS livré par ZTF ; 3. vérité terrain : objets connus de V < 19,5
#   (SkyBoT), positions JPL Horizons au milieu de pose ; 4. erreur de NOS positions et de celles du catalogue ZTF contre
#   cette vérité, résidus normalisés, et décalage d'horloge estimé par les données. Sortie : results/images_essai1.json
import json, math
import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from trajectoires import images as I
from trajectoires.chemins import RESULTS

RA0, DE0 = 149.92, 12.29
POSES = [p for p in I.poses(150.0, 12.6, 2461029.0, 2461031.1) if p['field'] == '520' and p['ccdid'] == '11' and p['qid'] == '4']
V_MAX, K = 19.5, 5
rng = np.random.default_rng(2026)


def calibration(src, h, jd):
    w = WCS(h); ra_w, de_w = w.all_pix2world(src['x'], src['y'], 1)
    g = I.gaia(RA0, DE0, 0.75, 19.0); gra, gde = I.gaia_a_la_date(g, jd)
    j, d, d2, ok = I.apparie(ra_w, de_w, gra, gde, 2.0)
    ok &= d2 > 6.0                                      # étoile isolée : pas de second voisin Gaia à moins de 6″
    xi, eta = I.plan_tangent(gra[j[ok]], gde[j[ok]], RA0, DE0)
    x, y = src['x'][ok], src['y'][ok]
    res = dict(n_sources=int(len(src['x'])), n_etoiles=int(ok.sum()), n_faux_estime=int(src.get('n_faux_inverse', -1)))
    # base naïve : le WCS livré par ZTF, jugé sur les mêmes étoiles
    xw, yw = I.plan_tangent(ra_w[ok], de_w[ok], RA0, DE0)
    rw = np.hypot(xw - xi, yw - eta) / I.AS
    res['wcs_ztf'] = dict(rms=round(float(np.sqrt(np.mean(rw ** 2))), 4), mediane=round(float(np.median(rw)), 4))
    # régression, degré choisi par validation croisée à K blocs (erreur sur des étoiles jamais vues)
    pli = rng.permutation(len(x)) % K; cv = {}
    for deg in (1, 2, 3, 4, 5):
        r = []
        for k in range(K):
            a = pli != k
            cal, garde = I.ajuste_calibration(x[a], y[a], xi[a], eta[a], deg)
            px, py = I.applique(cal, x[~a], y[~a]); r.append(np.hypot(px - xi[~a], py - eta[~a]) / I.AS)
        r = np.concatenate(r); cv[deg] = dict(rms=round(float(np.sqrt(np.mean(r ** 2))), 4), mediane=round(float(np.median(r)), 4),
                                               rms_robuste=round(float(1.4826 * np.median(r) / 1.1774), 4))
    deg = min(cv, key=lambda k: cv[k]['mediane'])
    cal, garde = I.ajuste_calibration(x, y, xi, eta, deg)
    res.update(validation_croisee=cv, degre=deg, etoiles_gardees=int(garde.sum()))
    return cal, res, cv[deg]['mediane'] * 1.4826 / 1.1774


def mesure(p):
    fi = I.fichier(p, 'sciimg.fits'); h = fits.getheader(fi); img = fits.getdata(fi)
    jd = I.instant_milieu(h)
    # filtre adapté à la largeur mesurée ; seuil 4,5 choisi sur l'image inversée (≈ 0,5 % de fausses détections)
    src = I.detecter(img.astype(float), h['SEEING'] / 1.012, 4.5, 0.8 * h['SATURATE'])
    cal, res, sig_cal = calibration(src, h, jd)
    xi, eta = I.applique(cal, src['x'], src['y']); ra, de = I.retour_ciel(xi, eta, RA0, DE0)
    z = fits.getdata(I.fichier(p, 'psfcat.fits'), 1)
    connus = [o for o in I.skybot(jd, RA0, DE0, 0.62) if o['V'] < V_MAX]
    obj = []
    for o in connus:
        cible = o['num'] if o['num'] not in ('-', '') else o['nom']
        try:
            (rt, dt), = I.horizons(cible, [jd])
            (rt1, dt1), = I.horizons(cible, [jd + 1 / 24])
        except Exception as e:
            obj.append(dict(nom=o['nom'], V=o['V'], erreur=str(e)[:100])); continue
        px, py = WCS(h).all_world2pix([[rt, dt]], 1)[0]
        dedans = bool(20 < px < img.shape[1] - 20 and 20 < py < img.shape[0] - 20)
        if not dedans:
            obj.append(dict(nom=o['nom'], V=o['V'], hors_cadre=True)); continue
        vit = ((rt1 - rt) * math.cos(math.radians(dt)) * 3600, (dt1 - dt) * 3600)   # ″/h
        ligne = dict(nom=o['nom'], V=o['V'], vitesse_as_h=[round(v, 3) for v in vit])
        for etiq, (cra, cde) in (('nous', (ra, de)), ('ztf', (z['ra'], z['dec']))):
            j, d, d2, ok = I.apparie(np.array([rt]), np.array([dt]), cra, cde, 4.0)
            if not ok[0]:
                ligne[etiq] = None; continue
            dra = (cra[j[0]] - rt) * math.cos(math.radians(dt)) * 3600; dde = (cde[j[0]] - dt) * 3600
            ligne[etiq] = dict(dra=round(float(dra), 4), dde=round(float(dde), 4), err=round(float(d[0]), 4), second=round(float(d2[0]), 2),
                               ambigu=bool(d2[0] < 3.0))     # une autre source à moins de 3″ : appariement douteux
            if etiq == 'nous':
                k = j[0]; sp = 1.012 * src['ex'][k]                      # ″ par axe : largeur / (S/N), pixel ≈ 1,012″
                sig = math.hypot(sp, sig_cal)
                ligne['nous'].update(snr=round(float(src['snr'][k]), 1), sigma_as=round(sig, 4), z=[round(dra / sig, 3), round(dde / sig, 3)])
        obj.append(ligne)
    return dict(pose=p['filefracday'], filtre=p['filtercode'], jd_milieu_utc=round(jd, 7), seeing=float(h['SEEING']),
                calibration=res, sigma_calibration_as=round(sig_cal, 4), objets=obj)


if __name__ == '__main__':
    out = [mesure(p) for p in POSES]
    # décalage d'horloge estimé par les données : composante le long du mouvement contre vitesse (pente = Δt en heures)
    v, r = [], []
    for p in out:
        for o in p['objets']:
            if o.get('nous'):
                vv = np.array(o['vitesse_as_h']); n = np.linalg.norm(vv)
                if n > 1:
                    v.append(n); r.append((o['nous']['dra'] * vv[0] + o['nous']['dde'] * vv[1]) / n)
    dt_s, ic = None, None
    if len(v) >= 4:
        v, r = np.array(v), np.array(r); dt_s = float(np.polyfit(v, r, 1)[0]) * 3600
        b = [np.polyfit(v[i], r[i], 1)[0] * 3600 for i in (rng.integers(0, len(v), len(v)) for _ in range(4000)) if np.ptp(v[i]) > 0]
        ic = [round(float(x), 1) for x in np.percentile(b, [2.5, 97.5])]
    # comparaison appariée : mêmes objets, mêmes poses, trouvés sans ambiguïté par les deux chaînes
    paires = [(o['nous']['err'], o['ztf']['err']) for p in out for o in p['objets']
              if o.get('nous') and o.get('ztf') and not o['nous']['ambigu'] and not o['ztf']['ambigu']]
    eligibles = [o for p in out for o in p['objets'] if not o.get('hors_cadre') and 'erreur' not in o]
    zs = np.array([zz for p in out for o in p['objets'] if o.get('nous') and not o['nous']['ambigu'] for zz in o['nous']['z']])
    from scipy.stats import wilcoxon
    synth = dict(objets_dans_le_cadre=len(eligibles), trouves_nous=sum(1 for o in eligibles if o.get('nous')),
                 trouves_ztf=sum(1 for o in eligibles if o.get('ztf')), paires=len(paires),
                 err_mediane_nous=round(float(np.median([a for a, _ in paires])), 4) if paires else None,
                 err_mediane_ztf=round(float(np.median([b for _, b in paires])), 4) if paires else None,
                 part_nous_meilleur=round(float(np.mean([a < b for a, b in paires])), 3) if paires else None,
                 wilcoxon_p=round(float(wilcoxon([a for a, _ in paires], [b for _, b in paires]).pvalue), 5) if len(paires) >= 6 else None,
                 z_ecart_type=round(float(zs.std()), 3) if len(zs) else None, z_part_sous_2=round(float(np.mean(np.abs(zs) < 2)), 3) if len(zs) else None)
    json.dump(dict(champ='ZTF 520 c11 q4', role='développement (exploratoire)', poses=out,
                   synthese=synth, decalage_horloge_s=None if dt_s is None else round(dt_s, 2), decalage_ic95_s=ic), open(RESULTS / 'images_essai1.json', 'w'), ensure_ascii=False, indent=1)
    for p in out:
        c = p['calibration']
        print(p['pose'], p['filtre'], 'étoiles', c['n_etoiles'], 'WCS ZTF méd', c['wcs_ztf']['mediane'], 'nous deg', c['degre'], 'méd', c['validation_croisee'][c['degre']]['mediane'])
        for o in p['objets']:
            print('   ', o['nom'], o['V'], 'HORS CADRE' if o.get('hors_cadre') else '', 'nous', o.get('nous') and (o['nous']['err'], o['nous']['ambigu'], o['nous'].get('snr')), 'ztf', o.get('ztf') and (o['ztf']['err'], o['ztf']['ambigu']), o.get('erreur', ''))
    print('décalage horloge estimé (s) :', dt_s, ic); print(json.dumps(synth, ensure_ascii=False))
