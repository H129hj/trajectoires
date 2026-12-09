# Test de la chaîne image sur des champs JAMAIS VUS (registry/prereg_test_images_2026-12-09.json).
# La chaîne est celle de l'essai 1 (pipeline/35, champ de développement), gelée : filtre adapté, seuil 4,5, centroïdes
# fenêtrés, calibration contre Gaia DR3 au degré choisi par validation croisée, vérité JPL Horizons au milieu de pose.
# Seul ajout appris sur le développement : l'incertitude annoncée est multipliée par 1,56 (écart type des résidus
# normalisés mesuré sur l'essai 1). Tirage des champs par une règle et une graine fixées dans le préenregistrement.
# Sortie : results/test_images.json
import hashlib, importlib.util, json, math, sys
import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from trajectoires import images as I
from trajectoires.chemins import RACINE, RESULTS, REGISTRY

P = json.load(open(REGISTRY / 'prereg_test_images_2026-12-09.json'))
for k, v in P['empreintes'].items():
    assert hashlib.sha256((RACINE / k).read_bytes()).hexdigest() == v, f'{k} a changé depuis le préenregistrement'
spec = importlib.util.spec_from_file_location('essai35', RACINE / 'pipeline' / '35_essai_images.py')
E = importlib.util.module_from_spec(spec); spec.loader.exec_module(E)


def tirage():
    """Quadrants-nuits candidats : centres sur l'écliptique, poses de 30 s de la fenêtre, au moins 2 poses la même nuit,
    puis, dans l'ordre d'un mélange à graine fixe, on garde ceux dont le quadrant contient au moins N objets connus de
    V < 19,5 selon SkyBoT (métadonnées seules, aucune image lue), un seul par champ ZTF, jusqu'au quota."""
    R = P['regle']; rng = np.random.default_rng(R['graine']); cand = []
    for lon in R['longitudes_ecliptiques']:
        e = math.radians(23.4393); l = math.radians(lon)
        ra = math.degrees(math.atan2(math.sin(l) * math.cos(e), math.cos(l))) % 360
        de = math.degrees(math.asin(math.sin(e) * math.sin(l)))
        nuits = {}
        for p in I.poses(round(ra, 3), round(de, 3), R['jd_min'], R['jd_max']):
            if float(p['exptime']) == 30.0 and float(p['seeing']) < R['seeing_max']:
                nuits.setdefault((p['field'], p['ccdid'], p['qid'], int(float(p['obsjd']) - 0.5)), []).append(p)
        for k, v in sorted(nuits.items()):
            if len(v) >= 2 and (k[0], k[1], k[2]) != ('520', '11', '4'):
                cand.append((lon, k, sorted(v, key=lambda p: p['obsjd'])[:R['poses_max_par_nuit']]))
    ordre = rng.permutation(len(cand)); retenus, vus, examines = [], set(), 0
    for i in ordre:
        lon, k, v = cand[i]
        if len(retenus) >= R['quadrants_nuits'] or k[0] in vus:
            continue
        examines += 1
        n = sum(1 for o in I.skybot(float(v[0]['obsjd']), float(v[0]['ra']), float(v[0]['dec']), 0.6) if o['V'] < R['v_max'])
        if n >= R['objets_min']:
            retenus.append((lon, k, v)); vus.add(k[0])
    print(f'{len(cand)} candidats, {examines} examinés, {len(retenus)} retenus', flush=True)
    return retenus


def centre(p):
    h = fits.getheader(I.fichier(p, 'sciimg.fits'))
    w = WCS(h); ra, de = w.all_pix2world([[1536.5, 1540.5]], 1)[0]
    return float(ra), float(de)


if __name__ == '__main__':
    out = []
    for lon, k, poses in tirage():
        for p in poses:
            E.RA0, E.DE0 = centre(p)
            connus = [o for o in I.skybot(I.instant_milieu(fits.getheader(I.fichier(p, 'sciimg.fits'))), E.RA0, E.DE0, 0.62)
                      if o['V'] < P['regle']['v_max']]
            if len(connus) < P['regle']['objets_min']:
                out.append(dict(pose=p['filefracday'], quadrant=list(k[:3]), exclu=f'{len(connus)} objets connus < {P["regle"]["objets_min"]}'))
                continue
            try:
                m = E.mesure(p)
            except Exception as ex:
                out.append(dict(pose=p['filefracday'], quadrant=list(k[:3]), erreur=str(ex)[:200])); continue
            m.update(quadrant=list(k[:3]), longitude=lon); out.append(m)
            print(p['filefracday'], k, len(m['objets']), flush=True)
    json.dump(out, open(RESULTS / 'test_images.json', 'w'), ensure_ascii=False, indent=1)
