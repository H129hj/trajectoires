# Tournoi des algorithmes de la chaîne image, sur le champ de DÉVELOPPEMENT seulement (les quadrants de test restent
# intouchés : y comparer des variantes après avoir vu leurs résultats ferait du test un second développement).
# Trois étapes, plusieurs candidats chacune, mêmes cas pour tous, et une ablation par facteur :
#   A. détection (5 candidats) : complétude sur les étoiles Gaia par magnitude, fausses détections (image inversée),
#      astéroïdes connus retrouvés ;
#   B. centroïde (5 candidats) : erreur sur des étoiles Gaia tenues à l'écart (même calibration pour tous) et sur les
#      astéroïdes contre JPL Horizons ;
#   C. calibration (8 candidats) : WCS livré par ZTF, polynômes de degré 1 à 5, et deux ablations (sans mouvements
#      propres Gaia, avec seulement les étoiles brillantes).
# Sortie : results/tournoi_images.json
import importlib.util, json, math, time
import numpy as np
import sep
from astropy.io import fits
from astropy.wcs import WCS
from scipy import ndimage, optimize
from scipy.spatial import cKDTree
from trajectoires import config
from trajectoires import images as I
from trajectoires.chemins import RACINE, RESULTS

CFG = config.charge('tournoi_images')         # candidats et réglages du tournoi : configs/tournoi_images.json
CHAINE = config.charge('images_dev')          # la chaîne retenue et le champ de développement : configs/images_dev.json
COMP, CEN, CAL = CFG['completude'], CFG['centroides'], CFG['calibration']
DET, GAIA, APP = CHAINE['detection'], CHAINE['gaia'], CHAINE['appariement']
DEG = CEN['degre_calibration']


def virg(x):
    return f'{x:g}'.replace('.', ',')       # 16.5 -> '16,5' : les étiquettes des résultats sont en français


spec = importlib.util.spec_from_file_location('essai35', RACINE / 'pipeline' / '35_essai_images.py')
E = importlib.util.module_from_spec(spec); spec.loader.exec_module(E)
DEV = json.load(open(RESULTS / 'images_essai1.json'))
rng = np.random.default_rng(CFG['graine'])


# ---------- A. détecteurs ----------
def det_sep(img, fw, seuil, noyau):
    d = img - sep.Background(img); bk = sep.Background(img)
    kw = {} if noyau == 'defaut' else dict(filter_kernel=I.noyau_gaussien(fw))
    s = sep.extract(d, seuil, err=bk.globalrms, minarea=5, **kw)
    s2 = sep.extract(-d, seuil, err=bk.globalrms, minarea=5, **kw)
    return s['x'] + 1, s['y'] + 1, len(s2)


def det_filtre(img, fw, seuil):
    r = I.detecter(img, fw, seuil); return r['x'], r['y'], r['n_faux_inverse']


def candidat(d):
    if d['moteur'] == 'sep':
        return lambda img, fw: det_sep(img, fw, d['seuil'], d['noyau'])
    return lambda img, fw: det_filtre(img, fw, d['seuil'])


DETECTEURS = {d['nom']: candidat(d) for d in CFG['detecteurs']}


# ---------- B. centroïdes, à partir des mêmes positions de départ ----------
def c_pic(dd, x, y, fw):
    return x, y


def c_barycentre(dd, x, y, fw, r=CEN['barycentre_demi_px']):
    X, Y = [], []
    for a, b in zip(x, y):
        i, j = int(round(b)) - 1, int(round(a)) - 1; v = np.clip(dd[i - r:i + r + 1, j - r:j + r + 1], 0, None)
        u = np.arange(-r, r + 1); s = v.sum() or 1
        X.append(j + 1 + (v.sum(0) * u).sum() / s); Y.append(i + 1 + (v.sum(1) * u).sum() / s)
    return np.array(X), np.array(Y)


def c_fenetre(dd, x, y, fw):
    xw, yw, fl = sep.winpos(np.ascontiguousarray(dd), x - 1, y - 1, np.full(len(x), fw / 2.3548))
    bon = (fl == 0) & (np.hypot(xw + 1 - x, yw + 1 - y) < CEN['rejet_px'])
    return np.where(bon, xw + 1, x), np.where(bon, yw + 1, y)


def c_gauss(dd, x, y, fw, r=CEN['gauss_demi_px']):
    s0 = fw / 2.3548; X, Y = [], []
    u = np.arange(-r, r + 1); UU, VV = np.meshgrid(u, u)
    for a, b in zip(x, y):
        i, j = int(round(b)) - 1, int(round(a)) - 1; v = dd[i - r:i + r + 1, j - r:j + r + 1]
        if v.shape != (2 * r + 1, 2 * r + 1):
            X.append(a); Y.append(b); continue
        f = lambda p: (p[0] * np.exp(-((UU - p[1]) ** 2 + (VV - p[2]) ** 2) / (2 * p[3] ** 2)) + p[4] - v).ravel()
        try:
            p = optimize.least_squares(f, [max(v.max(), 1), a - 1 - j, b - 1 - i, s0, 0], method='lm').x
            ok = abs(p[1]) < 2 and abs(p[2]) < 2
        except Exception:
            ok = False
        X.append(j + 1 + p[1] if ok else a); Y.append(i + 1 + p[2] if ok else b)
    return np.array(X), np.array(Y)


CENTROIDES = {'pixel le plus brillant (naïf)': c_pic, 'barycentre 5×5': c_barycentre,
              'fenêtré gaussien (retenu)': c_fenetre, 'ajustement gaussien 2D': c_gauss}


def pose(p):
    fi = I.fichier(p, 'sciimg.fits'); h = fits.getheader(fi); img = fits.getdata(fi).astype(float); w = WCS(h)
    jd = I.instant_milieu(h); fw = h['SEEING'] / DET['echelle_pixel_arcsec']; dd = img - sep.Background(img)
    g = I.gaia(E.RA0, E.DE0, GAIA['rayon_deg'], COMP['gaia_g_max']); gr, gd = I.gaia_a_la_date(g, jd); gx, gy = w.all_world2pix(gr, gd, 1)
    M = COMP['marge_bord_px']
    ins = (gx > M) & (gx < img.shape[1] - M) & (gy > M) & (gy < img.shape[0] - M); G = g['phot_g_mean_mag']
    dev = [r for r in DEV['poses'] if r['pose'] == p['filefracday']][0]
    verites = []
    for o in dev['objets']:
        if o.get('hors_cadre') or 'erreur' in o:
            continue
        c = [c for c in I.skybot(jd, E.RA0, E.DE0, CHAINE['skybot_rayon_deg']) if c['nom'] == o['nom']][0]
        (rt, dt), = I.horizons(c['num'] if c['num'] not in ('-', '') else c['nom'], [jd])
        verites.append((o['nom'], rt, dt))
    vx, vy = w.all_world2pix([[r, d] for _, r, d in verites], 1).T
    # A. détection
    A = {}
    for nom, f in DETECTEURS.items():
        t = time.time(); x, y, faux = f(img, fw); dt_ = time.time() - t
        dn, _ = cKDTree(np.c_[x, y]).query(np.c_[gx, gy]); da, _ = cKDTree(np.c_[x, y]).query(np.c_[vx, vy])
        A[nom] = dict(detections=int(len(x)), faux_image_inversee=int(faux), secondes=round(dt_, 2),
                      completude={f'G {b}-{b + 1}': round(float((dn[ins & (G >= b) & (G < b + 1)] < COMP['rayon_px']).mean()), 3) for b in COMP['magnitudes']},
                      asteroides_trouves=f"{int((da < COMP['asteroide_px']).sum())}/{len(da)}")
    z = fits.getdata(I.fichier(p, 'psfcat.fits'), 1); dz, _ = cKDTree(np.c_[z['xpos'], z['ypos']]).query(np.c_[gx, gy])
    daz, _ = cKDTree(np.c_[z['xpos'], z['ypos']]).query(np.c_[vx, vy])
    A['catalogue ZTF (ajustement de PSF, base)'] = dict(detections=int(len(z)), faux_image_inversee=None,
        completude={f'G {b}-{b + 1}': round(float((dz[ins & (G >= b) & (G < b + 1)] < COMP['rayon_px']).mean()), 3) for b in COMP['magnitudes']},
        asteroides_trouves=f"{int((daz < COMP['asteroide_px']).sum())}/{len(daz)}")
    # positions de départ communes : le détecteur retenu
    r0 = I.detecter(img, fw, DET['seuil_sigma'], DET['fraction_saturation'] * h['SATURATE']); x0, y0 = np.round(r0['x']), np.round(r0['y'])   # pixel du pic, avant tout affinage
    # étoiles d'étiquette : Gaia G < 19 isolées, appariées une fois pour toutes
    g19 = I.gaia(E.RA0, E.DE0, GAIA['rayon_deg'], GAIA['g_max']); r19, d19 = I.gaia_a_la_date(g19, jd)
    ra_w, de_w = w.all_pix2world(x0, y0, 1); j, d, d2, ok = I.apparie(ra_w, de_w, r19, d19, APP['calibration_arcsec']); ok &= d2 > APP['isolement_arcsec']
    ie = np.nonzero(ok)[0]; xi, eta = I.plan_tangent(r19[j[ie]], d19[j[ie]], E.RA0, E.DE0)
    pli = rng.permutation(len(ie)) % CAL['plis']
    ia = [int(np.argmin(np.hypot(x0 - a, y0 - b))) for a, b in zip(vx, vy)]
    def evalue(xs, ys, deg=None, xi_=xi, eta_=eta, masque=None):
        """Erreur sur étoiles tenues à l'écart (validation croisée) puis sur astéroïdes (calibration sur toutes les étoiles)."""
        m = np.ones(len(ie), bool) if masque is None else masque; r = []
        for k in range(CAL['plis']):
            a_ = (pli != k) & m
            cal, _ = I.ajuste_calibration(xs[ie][a_], ys[ie][a_], xi_[a_], eta_[a_], deg)
            px, py = I.applique(cal, xs[ie][pli == k], ys[ie][pli == k]); r.append(np.hypot(px - xi[pli == k], py - eta[pli == k]) / I.AS)
        cal, _ = I.ajuste_calibration(xs[ie][m], ys[ie][m], xi_[m], eta_[m], deg)
        px, py = I.applique(cal, xs[ia], ys[ia]); ra, de = I.retour_ciel(px, py, E.RA0, E.DE0)
        ea = [math.hypot((a - rt) * math.cos(math.radians(dt)), b - dt) * 3600 for a, b, (_, rt, dt) in zip(ra, de, verites)]
        return round(float(np.median(np.concatenate(r))), 4), [round(e, 4) for e in ea]
    # B. centroïdes, calibration fixée (degré 3)
    B = {}
    for nom, f in CENTROIDES.items():
        xs, ys = f(dd, x0.copy(), y0.copy(), fw); e_et, e_as = evalue(xs, ys, DEG)
        B[nom] = dict(etoiles_mediane=e_et, asteroides=e_as, asteroides_mediane=round(float(np.median(e_as)), 4))
    xs, ys = c_fenetre(dd, x0.copy(), y0.copy(), fw)
    # C. calibrations, centroïde retenu
    C = {}
    ra_f, de_f = w.all_pix2world(xs[ie], ys[ie], 1)        # la base est jugée sur les MÊMES centroïdes fenêtrés que nous
    xw_, yw_ = I.plan_tangent(ra_f, de_f, E.RA0, E.DE0); rw = np.hypot(xw_ - xi, yw_ - eta) / I.AS
    ra_v, de_v = w.all_pix2world(xs[ia], ys[ia], 1)
    C['WCS livré par ZTF (base)'] = dict(etoiles_mediane=round(float(np.median(rw)), 4),
        asteroides=[round(math.hypot((a - rt) * math.cos(math.radians(dt)), b - dt) * 3600, 4) for a, b, (_, rt, dt) in zip(ra_v, de_v, verites)])
    for deg in CAL['degres']:
        e_et, e_as = evalue(xs, ys, deg); C[f'polynôme degré {deg}'] = dict(etoiles_mediane=e_et, asteroides=e_as)
    # ablation : Gaia à l'époque 2016 sans propagation des mouvements propres
    xi0, eta0 = I.plan_tangent(g19['ra'][j[ie]], g19['dec'][j[ie]], E.RA0, E.DE0)
    e_et, e_as = evalue(xs, ys, DEG, xi0, eta0); C[f'degré {DEG} sans mouvements propres (ablation)'] = dict(etoiles_mediane=e_et, asteroides=e_as)
    brill = g19['phot_g_mean_mag'][j[ie]] < CAL['etoiles_brillantes_g_max']
    e_et, e_as = evalue(xs, ys, DEG, masque=brill); C[f"degré {DEG}, étoiles G < {virg(CAL['etoiles_brillantes_g_max'])} seulement (ablation)"] = dict(etoiles_mediane=e_et, asteroides=e_as, n_etoiles=int(brill.sum()))
    for v in C.values():
        v['asteroides_mediane'] = round(float(np.median(v['asteroides'])), 4)
    return dict(pose=p['filefracday'], filtre=p['filtercode'], asteroides=[n for n, _, _ in verites], detection=A, centroide=B, calibration=C)


if __name__ == '__main__':
    out = [pose(p) for p in E.POSES]
    json.dump(dict(champ='ZTF 520 c11 q4 (développement)', poses=out), open(RESULTS / 'tournoi_images.json', 'w'), ensure_ascii=False, indent=1)
    for etape in ('detection', 'centroide', 'calibration'):
        print('\n==', etape)
        for nom in out[0][etape]:
            vals = [p[etape][nom] for p in out]
            if etape == 'detection':
                print(f"  {nom:48s}", 'G19-20', [v['completude']['G 19-20'] for v in vals], 'faux', [v['faux_image_inversee'] for v in vals], 'astéroïdes', [v['asteroides_trouves'] for v in vals])
            else:
                tous = [e for v in vals for e in v['asteroides']]
                print(f"  {nom:48s}", 'étoiles', [v['etoiles_mediane'] for v in vals], 'astéroïdes méd', round(float(np.median(tous)), 4))
