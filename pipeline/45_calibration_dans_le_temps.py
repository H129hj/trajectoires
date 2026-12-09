# Calibration astrométrique : validation croisée DANS la pose contre transfert DANS LE TEMPS (exploratoire).
# Sur le champ de développement (3 poses du même quadrant, deux nuits), on compare l'erreur sur des étoiles tenues à
# l'écart quand la calibration est apprise (a) sur la même pose (validation croisée spatiale, ce que fait la chaîne) et
# (b) sur une AUTRE pose, d'une autre nuit ou d'un autre filtre, puis appliquée telle quelle (transfert temporel).
# Transférée brute, (b) mêle deux choses : le pointage (translation, rotation, échelle, qui changent à chaque pose)
# et la distorsion (termes d'ordre 2 et plus, propres au télescope). D'où (c) : distorsion apprise sur l'autre pose,
# seule la partie affine réajustée sur la pose cible, en validation croisée ; et (d) le témoin affine seul.
# Si (c) rejoint (a), la distorsion est stable dans le temps ; sinon il faut tout recalibrer à chaque pose, ce que
# fait la chaîne. Sortie : results/calibration_dans_le_temps.json
import importlib.util, json
import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from trajectoires import images as I
from trajectoires.chemins import RACINE, RESULTS

spec = importlib.util.spec_from_file_location('essai35', RACINE / 'pipeline' / '35_essai_images.py')
E = importlib.util.module_from_spec(spec); spec.loader.exec_module(E)


def etoiles(p):
    """Positions pixel des étoiles Gaia isolées détectées, et leurs coordonnées tangentes à la date de la pose."""
    fi = I.fichier(p, 'sciimg.fits'); h = fits.getheader(fi); img = fits.getdata(fi).astype(float); w = WCS(h)
    jd = I.instant_milieu(h); src = I.detecter(img, h['SEEING'] / 1.012, 4.5, 0.8 * h['SATURATE'])
    g = I.gaia(E.RA0, E.DE0, 0.75, 19.0); gr, gd = I.gaia_a_la_date(g, jd)
    ra, de = w.all_pix2world(src['x'], src['y'], 1); j, d, d2, ok = I.apparie(ra, de, gr, gd, 2.0); ok &= d2 > 6.0
    xi, eta = I.plan_tangent(gr[j[ok]], gd[j[ok]], E.RA0, E.DE0)
    return dict(pose=p['filefracday'], filtre=p['filtercode'], x=src['x'][ok], y=src['y'][ok], xi=xi, eta=eta)


def cv(b, ajuste, rng, k=5):
    """Erreurs sur étoiles tenues à l'écart : ajuste(masque) rend une fonction (x, y) -> (xi, eta)."""
    pli = rng.permutation(len(b['x'])) % k; r = []
    for i in range(k):
        m = pli != i; f = ajuste(m); px, py = f(b['x'][~m], b['y'][~m])
        r.append(np.hypot(px - b['xi'][~m], py - b['eta'][~m]) / I.AS)
    return float(np.median(np.concatenate(r)))


def affine_sur(cal, b):
    """Distorsion de cal gardée ; affine (6 paramètres) réajustée sur les étoiles d'apprentissage de b."""
    def ajuste(m):
        pxi, peta = I.applique(cal, b['x'], b['y']); A = np.column_stack([np.ones(len(pxi)), pxi, peta])
        ax, *_ = np.linalg.lstsq(A[m], b['xi'][m], rcond=None); ay, *_ = np.linalg.lstsq(A[m], b['eta'][m], rcond=None)
        def f(x, y):
            u, v = I.applique(cal, x, y); B = np.column_stack([np.ones(len(u)), u, v]); return B @ ax, B @ ay
        return f
    return ajuste


if __name__ == '__main__':
    S = [etoiles(p) for p in E.POSES]; rng = np.random.default_rng(7); out = []
    for deg in (2, 3):
        for a in S:
            pli = rng.permutation(len(a['x'])) % 5; r = []
            for k in range(5):
                m = pli != k; cal, _ = I.ajuste_calibration(a['x'][m], a['y'][m], a['xi'][m], a['eta'][m], deg)
                px, py = I.applique(cal, a['x'][~m], a['y'][~m]); r.append(np.hypot(px - a['xi'][~m], py - a['eta'][~m]) / I.AS)
            out.append(dict(degre=deg, apprise_sur=a['pose'], appliquee_a=a['pose'], schema='même pose (croisée)', mediane=round(float(np.median(np.concatenate(r))), 4)))
            cal, _ = I.ajuste_calibration(a['x'], a['y'], a['xi'], a['eta'], deg)
            for b in S:
                if b is a:
                    continue
                px, py = I.applique(cal, b['x'], b['y']); e = np.hypot(px - b['xi'], py - b['eta']) / I.AS
                lab = dict(degre=deg, apprise_sur=f"{a['pose']} {a['filtre']}", appliquee_a=f"{b['pose']} {b['filtre']}")
                out.append(dict(lab, schema='autre pose (temps)', mediane=round(float(np.median(e)), 4)))
                out.append(dict(lab, schema='autre pose, distorsion gardée, affine réajustée', mediane=round(cv(b, affine_sur(cal, b), rng), 4)))
        for b in S:
            def aff(m, b=b):
                c1, _ = I.ajuste_calibration(b['x'][m], b['y'][m], b['xi'][m], b['eta'][m], 1)
                return lambda x, y: I.applique(c1, x, y)
            out.append(dict(degre=deg, apprise_sur=b['pose'], appliquee_a=b['pose'], schema='témoin affine seul (croisée)', mediane=round(cv(b, aff, rng), 4)))
    json.dump(out, open(RESULTS / 'calibration_dans_le_temps.json', 'w'), ensure_ascii=False, indent=1)
    for deg in (2, 3):
        for s in ('même pose (croisée)', 'autre pose (temps)', 'autre pose, distorsion gardée, affine réajustée', 'témoin affine seul (croisée)'):
            v = [o['mediane'] for o in out if o['degre'] == deg and o['schema'] == s]
            print(deg, s, 'médiane des poses :', round(float(np.median(v)), 4), 'min', min(v), 'max', max(v))
