"""Chaîne image : des pixels ZTF à nos propres positions d'astéroïdes, posée en problème de données.

Étapes : poses (IRSA) -> extraction des sources (SEP) -> calibration astrométrique (régression contre Gaia DR3, étiquettes)
-> vérité terrain des objets connus (SkyBoT pour la liste, JPL Horizons pour la position, indépendants de nos calculs)
-> mesure de nos positions et de celles du catalogue ZTF (base à battre) contre cette vérité.

Toutes les requêtes passent par des services publics sans compte ; chaque réponse est mise en cache sous
data/external/ztf/ pour que les calculs se rejouent sans réseau.
"""
import csv
import io
import json
import math
import urllib.parse
import urllib.request
from datetime import datetime, timezone

import numpy as np

from .chemins import RACINE

CACHE = RACINE / "data" / "external" / "ztf"
IRSA = "https://irsa.ipac.caltech.edu/ibe"
AS = math.pi / 180 / 3600


def _get(url, nom, timeout=300):
    CACHE.mkdir(parents=True, exist_ok=True)
    f = CACHE / nom
    if not f.exists():
        with urllib.request.urlopen(url, timeout=timeout) as r:
            f.write_bytes(r.read())
    return f


# ---------- 1. poses ----------
def poses(ra, dec, jd_min, jd_max):
    q = urllib.parse.urlencode({"POS": f"{ra},{dec}", "ct": "csv", "WHERE": f"obsjd>{jd_min} AND obsjd<{jd_max}",
                                "COLUMNS": "field,ccdid,qid,filtercode,filefracday,obsjd,exptime,maglimit,seeing,ra,dec"})
    f = _get(f"{IRSA}/search/ztf/products/sci?{q}", f"poses2_{ra}_{dec}_{jd_min}_{jd_max}.csv")
    return list(csv.DictReader(io.StringIO(f.read_text())))


def fichier(p, suffixe):
    ff = p["filefracday"]
    base = f"ztf_{ff}_{int(p['field']):06d}_{p['filtercode']}_c{int(p['ccdid']):02d}_o_q{p['qid']}"
    url = f"{IRSA}/data/ztf/products/sci/{ff[:4]}/{ff[4:8]}/{ff[8:]}/{base}_{suffixe}"
    return _get(url, f"{base}_{suffixe}")


def instant_milieu(h):
    """Milieu de pose en JD UTC, lu sur l'ouverture et la fermeture de l'obturateur (OBSJD est l'ouverture)."""
    jd = lambda s: datetime.fromisoformat(s).replace(tzinfo=timezone.utc).timestamp() / 86400 + 2440587.5
    return 0.5 * (jd(h["SHUTOPEN"]) + jd(h["SHUTCLSD"]))


# ---------- 2. extraction ----------
def noyau_gaussien(fwhm_px):
    s = fwhm_px / 2.3548; r = int(math.ceil(2 * s))
    u = np.arange(-r, r + 1); k = np.exp(-(u[:, None] ** 2 + u[None, :] ** 2) / (2 * s * s))
    return k / k.sum()


def extraire(img, seuil=5.0, masque_sature=None, fwhm_px=None, fenetre=True):
    """Détection par filtre adapté (gaussienne de la largeur mesurée, détecteur linéaire optimal pour une source
    ponctuelle sur bruit blanc) puis centroïde fenêtré (sep.winpos), plus juste que le barycentre isophotal."""
    import sep
    d = np.ascontiguousarray(img, dtype=np.float64)
    fond = sep.Background(d); dd = d - fond
    k = noyau_gaussien(fwhm_px) if fwhm_px else None
    s = sep.extract(dd, seuil, err=fond.globalrms, minarea=5, filter_kernel=k)
    ok = (s["flag"] & ~np.int64(1)) == 0           # on garde les sources mêlées (drapeau 1), on écarte les tronquées et saturées
    ok &= s["peak"] < (masque_sature or np.inf)
    s = s[ok]
    x, y = s["x"].copy(), s["y"].copy()
    if fenetre and fwhm_px:
        xw, yw, fl = sep.winpos(dd, x, y, np.full(len(x), fwhm_px / 2.3548))
        bon = (fl == 0) & (np.hypot(xw - x, yw - y) < 1.5)
        x[bon], y[bon] = xw[bon], yw[bon]
    ex = np.sqrt(np.maximum(s["errx2"], 1e-8)); ey = np.sqrt(np.maximum(s["erry2"], 1e-8))
    snr = s["flux"] / np.sqrt(np.abs(s["flux"]) / 6.1 + s["npix"] * fond.globalrms ** 2)
    # sep compte les pixels à partir de 0, FITS à partir de 1
    return dict(x=x + 1, y=y + 1, flux=s["flux"], ex=ex, ey=ey, snr=snr, a=s["a"], b=s["b"], melee=(s["flag"] & 1) > 0,
                rms_fond=fond.globalrms)


# ---------- 3. étiquettes Gaia ----------
def gaia(ra, dec, rayon_deg, g_max=19.0):
    adql = (f"SELECT source_id, ra, dec, pmra, pmdec, ref_epoch, phot_g_mean_mag FROM gaiadr3.gaia_source "
            f"WHERE 1=CONTAINS(POINT('ICRS',ra,dec), CIRCLE('ICRS',{ra},{dec},{rayon_deg})) AND phot_g_mean_mag < {g_max}")
    q = urllib.parse.urlencode({"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql})
    f = _get(f"https://gea.esac.esa.int/tap-server/tap/sync?{q}", f"gaia_{ra:.4f}_{dec:.4f}_{rayon_deg}_{g_max}.csv", 600)
    r = list(csv.DictReader(io.StringIO(f.read_text())))
    a = {k: np.array([float(x[k]) if x[k] else np.nan for x in r]) for k in ("ra", "dec", "pmra", "pmdec", "phot_g_mean_mag")}
    return a


def gaia_a_la_date(g, jd):
    """Propage les mouvements propres de l'époque 2016,0 de Gaia DR3 à la date de la pose (sans parallaxe)."""
    dt = (jd - 2457389.0) / 365.25
    pmra = np.nan_to_num(g["pmra"]); pmde = np.nan_to_num(g["pmdec"])
    de = g["dec"] + pmde * dt / 3.6e6
    ra = g["ra"] + pmra * dt / 3.6e6 / np.cos(np.radians(g["dec"]))
    return ra, de


# ---------- 4. calibration : régression pixels -> plan tangent ----------
def plan_tangent(ra, de, ra0, de0):
    ra, de, ra0, de0 = map(np.radians, (ra, de, ra0, de0))
    c = np.sin(de) * np.sin(de0) + np.cos(de) * np.cos(de0) * np.cos(ra - ra0)
    xi = np.cos(de) * np.sin(ra - ra0) / c
    eta = (np.sin(de) * np.cos(de0) - np.cos(de) * np.sin(de0) * np.cos(ra - ra0)) / c
    return xi, eta


def retour_ciel(xi, eta, ra0, de0):
    ra0, de0 = np.radians(ra0), np.radians(de0)
    rho = np.hypot(xi, eta); c = np.arctan(rho)
    de = np.arcsin(np.cos(c) * np.sin(de0) + np.where(rho > 0, eta * np.sin(c) * np.cos(de0) / np.where(rho > 0, rho, 1), 0))
    ra = ra0 + np.arctan2(xi * np.sin(c), rho * np.cos(de0) * np.cos(c) - eta * np.sin(de0) * np.sin(c))
    return np.degrees(ra) % 360, np.degrees(de)


def _base(x, y, deg):
    u, v = (x - 1540) / 1540, (y - 1540) / 1540
    return np.stack([u ** i * v ** j for i in range(deg + 1) for j in range(deg + 1 - i)], -1)


def ajuste_calibration(x, y, xi, eta, deg=3, coupe=3.0, iters=5):
    """Moindres carrés avec rejet itératif à 3 σ ; rend les coefficients et le masque des étoiles gardées."""
    A = _base(x, y, deg); garde = np.ones(len(x), bool)
    for _ in range(iters):
        cx, *_ = np.linalg.lstsq(A[garde], xi[garde], rcond=None)
        cy, *_ = np.linalg.lstsq(A[garde], eta[garde], rcond=None)
        r = np.hypot(A @ cx - xi, A @ cy - eta) / AS
        s = 1.4826 * np.median(r[garde])
        garde = r < coupe * max(s, 0.02)
    return (cx, cy, deg), garde


def applique(cal, x, y):
    cx, cy, deg = cal
    A = _base(np.asarray(x, float), np.asarray(y, float), deg)
    return A @ cx, A @ cy


def apparie(ra1, de1, ra2, de2, rayon_as):
    """Plus proche voisin de chaque point 1 parmi les points 2 ; rend indices, distance (″) et distance au second."""
    from scipy.spatial import cKDTree
    v = lambda r, d: np.stack([np.cos(np.radians(d)) * np.cos(np.radians(r)), np.cos(np.radians(d)) * np.sin(np.radians(r)),
                               np.sin(np.radians(d))], -1)
    t = cKDTree(v(ra2, de2))
    dist, j = t.query(v(ra1, de1), k=2)
    dist = 2 * np.arcsin(np.clip(dist / 2, 0, 1)) / AS
    return j[:, 0], dist[:, 0], dist[:, 1], dist[:, 0] < rayon_as


# ---------- 5. vérité terrain ----------
def skybot(jd, ra, dec, rayon_deg, code="I41"):
    q = urllib.parse.urlencode({"-ep": jd, "-ra": ra, "-dec": dec, "-rd": rayon_deg, "-mime": "text", "-output": "basic", "-loc": code})
    f = _get(f"https://ssp.imcce.fr/webservices/skybot/api/conesearch.php?{q}", f"skybot_{jd:.5f}_{ra:.3f}_{dec:.3f}_{rayon_deg}.txt")
    out = []
    for l in f.read_text().splitlines():
        if l.startswith("#") or "|" not in l:
            continue
        c = [x.strip() for x in l.split("|")]
        out.append(dict(num=c[0], nom=c[1], V=float(c[5]), classe=c[4], err_as=float(c[6])))
    return out


def horizons(cible, jds_utc, code="I41"):
    """Position astrométrique (ICRF) vue de la station, aux instants UTC donnés : la vérité, indépendante de nous."""
    cmd = f"'{cible};'" if not cible.replace(" ", "").isdigit() else f"'{cible};'"
    q = urllib.parse.urlencode({"format": "json", "COMMAND": cmd, "EPHEM_TYPE": "OBSERVER", "CENTER": f"'{code}@399'",
                                "TLIST": "'" + "' '".join(f"{j:.8f}" for j in jds_utc) + "'", "TLIST_TYPE": "JD",
                                "TIME_TYPE": "UT", "QUANTITIES": "'1'", "EXTRA_PREC": "YES", "ANG_FORMAT": "DEG", "CSV_FORMAT": "YES"})
    nom = f"horizons_{cible.replace(' ', '_')}_{code}_" + "_".join(f"{j:.6f}" for j in jds_utc) + ".json"
    f = _get(f"https://ssd.jpl.nasa.gov/api/horizons.api?{q}", nom)
    txt = json.loads(f.read_text())["result"]
    if "$$SOE" not in txt:
        raise RuntimeError(f"Horizons sans éphéméride pour {cible}")
    lignes = txt.split("$$SOE")[1].split("$$EOE")[0].strip().splitlines()
    out = []
    for l in lignes:
        c = [x.strip() for x in l.split(",")]
        nums = [x for x in c[1:] if x.replace(".", "", 1).replace("-", "", 1).replace("+", "", 1).isdigit()]
        out.append((float(nums[0]), float(nums[1])))
    return np.array(out)


def carte_snr(img, fwhm_px):
    """Filtre adapté : image sans fond convoluée par la PSF gaussienne, divisée par l'écart type du bruit filtré."""
    import sep
    from scipy import ndimage
    d = np.ascontiguousarray(img, dtype=np.float64)
    fond = sep.Background(d); dd = d - fond; rms = fond.rms()
    k = noyau_gaussien(fwhm_px)
    return dd, ndimage.convolve(dd, k) / np.sqrt(ndimage.convolve(rms ** 2, k ** 2)), rms


def detecter(img, fwhm_px, seuil=4.5, sature=None, bord=10):
    """Maxima locaux de la carte S/N au-dessus du seuil, centroïdes fenêtrés. Rend aussi le nombre de détections sur
    l'image inversée (le bruit est symétrique, une source ne l'est pas) : estimation directe des fausses détections."""
    import sep
    from scipy import ndimage
    dd, snr, rms = carte_snr(img, fwhm_px)
    def pics(c):
        m = (c == ndimage.maximum_filter(c, size=5)) & (c > seuil)
        m[:bord] = m[-bord:] = False; m[:, :bord] = m[:, -bord:] = False
        return np.nonzero(m)
    yy, xx = pics(snr); n_faux = len(pics(-snr)[0])
    if sature is not None:
        ok = img[yy, xx] < sature; yy, xx = yy[ok], xx[ok]
    x, y = xx.astype(float), yy.astype(float); s = fwhm_px / 2.3548
    xw, yw, fl = sep.winpos(np.ascontiguousarray(dd), x, y, np.full(len(x), s))
    bon = (fl == 0) & (np.hypot(xw - x, yw - y) < 1.5)
    x[bon], y[bon] = xw[bon], yw[bon]
    v = snr[yy, xx]
    # incertitude de position d'une source ponctuelle gaussienne : σ ≈ largeur / (S/N), par axe
    err = s / np.maximum(v, 1e-3)
    return dict(x=x + 1, y=y + 1, snr=v, ex=err, ey=err, n_faux_inverse=n_faux)
