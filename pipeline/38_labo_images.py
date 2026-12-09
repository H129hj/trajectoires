# Données du labo visuel de la chaîne image : ce que montrent vraiment les pixels, étape par étape, sur le champ de
# développement (520 c11 q4). Lit seulement les fichiers en cache (data/external/ztf/) et results/images_essai1.json.
#   vignettes 41 × 41 px autour de chaque astéroïde connu (vérité Horizons, notre position, celle de ZTF) ;
#   complétude contre la magnitude G (étiquettes Gaia), notre détecteur contre le catalogue ZTF ;
#   seuil contre fausses détections (image inversée) ; champ des résidus de calibration (flèches moyennées par case) ;
#   validation croisée du degré de la régression. Sortie : results/labo_images.json
import importlib.util, json, math
import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from scipy.spatial import cKDTree
from trajectoires import config
from trajectoires import images as I
from trajectoires.chemins import RACINE, RESULTS

CFG = config.charge('labo_images')            # ce que montre la page : configs/labo_images.json
DEV = config.charge('images_dev')             # la chaîne et le champ de développement : configs/images_dev.json
DET, GAIA, APP = DEV['detection'], DEV['gaia'], DEV['appariement']
CASES = CFG['residus_calibration']

spec = importlib.util.spec_from_file_location('essai35', RACINE / 'pipeline' / '35_essai_images.py')
E = importlib.util.module_from_spec(spec); spec.loader.exec_module(E)
R = json.load(open(RESULTS / 'images_essai1.json'))
DEMI = CFG['demi_vignette_px']


def vignette(img, x, y):
    i, j = int(round(y)) - 1, int(round(x)) - 1
    v = img[i - DEMI:i + DEMI + 1, j - DEMI:j + DEMI + 1].astype(float)
    lo, hi = np.percentile(v, CFG['percentiles_vignette']); v = np.clip((v - lo) / max(hi - lo, 1e-9), 0, 1) ** CFG['gamma_vignette']
    return [[int(round(255 * a)) for a in row] for row in v], (j + 1 - DEMI, i + 1 - DEMI)


def pose(p, res):
    fi = I.fichier(p, 'sciimg.fits'); h = fits.getheader(fi); img = fits.getdata(fi).astype(float); w = WCS(h)
    jd = res['jd_milieu_utc']; fw = h['SEEING'] / DET['echelle_pixel_arcsec']
    src = I.detecter(img, fw, DET['seuil_sigma'], DET['fraction_saturation'] * h['SATURATE'])
    z = fits.getdata(I.fichier(p, 'psfcat.fits'), 1)
    g = I.gaia(E.RA0, E.DE0, GAIA['rayon_deg'], CFG['gaia_g_max_completude']); gr, gd = I.gaia_a_la_date(g, jd); gx, gy = w.all_world2pix(gr, gd, 1)
    M = CFG['marge_bord_px']
    ins = (gx > M) & (gx < img.shape[1] - M) & (gy > M) & (gy < img.shape[0] - M); G = g['phot_g_mean_mag']
    dn, _ = cKDTree(np.c_[src['x'], src['y']]).query(np.c_[gx, gy]); dz, _ = cKDTree(np.c_[z['xpos'], z['ypos']]).query(np.c_[gx, gy])
    MG = CFG['magnitudes']; pas = MG['pas']; rc = CFG['rayon_completude_px']
    bins = np.arange(MG['min'], MG['max'], pas)
    comp = [dict(g=float(b + pas / 2), n=int((ins & (G >= b) & (G < b + pas)).sum()),
                 nous=round(float((dn[ins & (G >= b) & (G < b + pas)] < rc).mean()), 3),
                 ztf=round(float((dz[ins & (G >= b) & (G < b + pas)] < rc).mean()), 3)) for b in bins[:-1]]
    seuils = []
    for s in CFG['seuils_detection']:
        r = I.detecter(img, fw, s, DET['fraction_saturation'] * h['SATURATE'])
        seuils.append(dict(seuil=s, detections=int(len(r['x'])), faux=int(r['n_faux_inverse'])))
    # champ des résidus : WCS livré par ZTF contre notre régression, sur les étoiles Gaia isolées
    cal, info, _ = E.calibration(src, h, jd)
    ra_w, de_w = w.all_pix2world(src['x'], src['y'], 1)
    g19 = I.gaia(E.RA0, E.DE0, GAIA['rayon_deg'], GAIA['g_max']); r19, d19 = I.gaia_a_la_date(g19, jd)
    j, d, d2, ok = I.apparie(ra_w, de_w, r19, d19, APP['calibration_arcsec']); ok &= d2 > APP['isolement_arcsec']
    xi, eta = I.plan_tangent(r19[j[ok]], d19[j[ok]], E.RA0, E.DE0)
    xw, yw = I.plan_tangent(ra_w[ok], de_w[ok], E.RA0, E.DE0); xn, yn = I.applique(cal, src['x'][ok], src['y'][ok])
    X, Y = src['x'][ok], src['y'][ok]; cases = []
    LX, LY = CASES['largeur_px'], CASES['hauteur_px']
    for a in range(CASES['cases']):
        for b in range(CASES['cases']):
            m = (X >= a * LX) & (X < (a + 1) * LX) & (Y >= b * LY) & (Y < (b + 1) * LY)
            if m.sum() >= CASES['n_min']:
                cases.append(dict(x=round((a + 0.5) * LX, 1), y=round((b + 0.5) * LY, 1), n=int(m.sum()),
                                  ztf=[round(float(np.median((xw - xi)[m]) / I.AS), 4), round(float(np.median((yw - eta)[m]) / I.AS), 4)],
                                  nous=[round(float(np.median((xn - xi)[m]) / I.AS), 4), round(float(np.median((yn - eta)[m]) / I.AS), 4)]))
    objets = []
    for o in res['objets']:
        if o.get('hors_cadre') or 'erreur' in o:
            continue
        cible = [c for c in I.skybot(jd, E.RA0, E.DE0, DEV['skybot_rayon_deg']) if c['nom'] == o['nom']][0]
        (rt, dt), = I.horizons(cible['num'] if cible['num'] not in ('-', '') else cible['nom'], [jd])
        tx, ty = w.all_world2pix([[rt, dt]], 1)[0]
        v, (x0, y0) = vignette(img, tx, ty)
        def pix(e):
            if not o.get(e):
                return None
            ra = rt + o[e]['dra'] / 3600 / math.cos(math.radians(dt)); de = dt + o[e]['dde'] / 3600
            px, py = w.all_world2pix([[ra, de]], 1)[0]; return [round(float(px - x0), 3), round(float(py - y0), 3)]
        objets.append(dict(nom=o['nom'], V=o['V'], vitesse_as_h=o['vitesse_as_h'], pixels=v,
                           verite=[round(float(tx - x0), 3), round(float(ty - y0), 3)], nous=pix('nous'), ztf=pix('ztf'),
                           err_nous=o['nous']['err'] if o.get('nous') else None, err_ztf=o['ztf']['err'] if o.get('ztf') else None,
                           snr=o['nous'].get('snr') if o.get('nous') else None))
    return dict(pose=p['filefracday'], filtre=p['filtercode'], seeing=float(h['SEEING']), completude=comp, seuils=seuils,
                residus_calibration=cases, validation_croisee=info['validation_croisee'], degre=info['degre'],
                wcs_ztf=info['wcs_ztf'], objets=objets)


if __name__ == '__main__':
    par = {r['pose']: r for r in R['poses']}
    out = [pose(p, par[p['filefracday']]) for p in E.POSES]
    json.dump(dict(champ=R['champ'], synthese=R['synthese'], decalage_horloge_s=R['decalage_horloge_s'],
                   decalage_ic95_s=R['decalage_ic95_s'], poses=out), open(RESULTS / 'labo_images.json', 'w'),
              ensure_ascii=False, separators=(',', ':'))
    print('results/labo_images.json', round((RESULTS / 'labo_images.json').stat().st_size / 1e6, 2), 'Mo')
