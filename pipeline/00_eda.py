"""EDA des données brutes : Apophis, banc de réglage (objets 2025), population neo_recents.

Lecture seule des entrées. Écrit seulement dans results/eda/ : 16 figures PNG et eda_resume.json.
Règle d'aveugle : les 20 désignations du tirage O1 (registry/prereg_2026-12-09.json) sont retirées
dès le chargement, partout, et ne sont jamais imprimées.
Usage : .venv/bin/python pipeline/00_eda.py      (environ 7 s)
"""
import json, math, re, time
import numpy as np, pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy import stats
from trajectoires.orbite import (lire_obscodes, lire_obs80, observateurs, integre, residus,
                                 terre, soleil_pv, tt_moins_utc, K, AU, jd_cal)
from trajectoires.chemins import RAW, PROCESSED, RESULTS, REGISTRY

T0 = time.time()
OUT = RESULTS / 'eda'
OUT.mkdir(parents=True, exist_ok=True)
RES = {}                                   # résumé chiffré -> eda_resume.json
pd.set_option('display.width', 250)
MOIS = ['janv.', 'févr.', 'mars', 'avr.', 'mai', 'juin', 'juil.', 'août', 'sept.', 'oct.', 'nov.', 'déc.']

# ---------- style sobre ----------
BLEU, ORANGE, VERT, GRIS, TEXTE = '#257de0', '#f47230', '#00b894', '#8c8c8c', '#191919'
plt.rcParams.update({'figure.dpi': 110, 'savefig.dpi': 150, 'font.size': 9, 'axes.titlesize': 10,
                     'axes.titleweight': 'bold', 'axes.spines.top': False, 'axes.spines.right': False,
                     'axes.edgecolor': '#999999', 'axes.labelcolor': TEXTE, 'text.color': TEXTE,
                     'xtick.color': '#555555', 'ytick.color': '#555555', 'axes.grid': True,
                     'grid.color': '#e6e6e6', 'grid.linewidth': 0.6, 'axes.axisbelow': True,
                     'legend.frameon': False, 'figure.facecolor': 'white', 'axes.facecolor': 'white'})
def sauve(fig, nom):
    fig.tight_layout(); fig.savefig(OUT / nom, bbox_inches='tight'); plt.close(fig)

# ---------- règle d'aveugle ----------
AVEUGLE = set(json.load(open(REGISTRY / 'prereg_2026-12-09.json'))['tirage_O1'])
assert len(AVEUGLE) == 20
def emballe(des):
    """'2025 AB12' -> 'K25A12B' (désignation provisoire empaquetée du MPC)."""
    an, reste = des.split()
    num = int(reste[2:] or 0)
    cyc = f'{num:02d}' if num < 100 else chr(ord('A') + num // 10 - 10) + str(num % 10)
    return {'18': 'I', '19': 'J', '20': 'K'}[an[:2]] + an[2:] + reste[0] + cyc + reste[1]
AVEUGLE_EMB = {emballe(d) for d in AVEUGLE}

# ---------- stations ----------
oc = lire_obscodes()
NOMS = {}
for l in open(RAW / 'ObsCodes.html', encoding='utf-8', errors='ignore'):
    if len(l) > 3 and re.match(r'^[0-9A-Z]{3}( |$)', l[:4]): NOMS[l[:3]] = l[30:].strip()
LAT = {k: math.degrees(math.atan2(v[2], v[1])) for k, v in oc.items()}   # latitude géocentrique
LON = {k: (v[0] + 180) % 360 - 180 for k, v in oc.items()}
RES['stations_obscodes'] = dict(codes=len(NOMS), avec_parallaxe=len(oc), sans_parallaxe=len(NOMS) - len(oc))

# ---------- lecture 80 colonnes, champ par champ ----------
def ndec(s):
    s = s.strip(); return len(s.split('.')[1]) if '.' in s else 0
def analyse(lignes):
    """Une ligne par mesure, avec la raison d'exclusion de lire_obs80 (même logique, même ordre)."""
    L = []
    for i, l in enumerate(lignes):
        r = dict(i=i, ligne=l, n1=l[13:14], n2=l[14:15], st=l[77:80], emb=l[5:12].strip() or l[0:5].strip(),
                 decouverte=l[12:13] == '*', cat=l[71:72], bande=l[70:71], mag=pd.to_numeric(l[65:70].strip() or None),
                 col57_65=bool(l[56:65].strip()), nt=ndec(l[23:32]), nra=ndec(l[38:44]), nde=ndec(l[51:56]))
        if len(l) < 80: r['exclu'] = 'longueur < 80'
        elif l[14] in 'sSrRvVxX': r['exclu'] = f'type {l[14]}'
        elif l[77:80] not in oc: r['exclu'] = 'station sans parallaxe'
        else:
            o = lire_obs80([l], oc)
            if not o: r['exclu'] = 'champ illisible'
            else:
                r['exclu'] = ''
                r['utc'], r['tt'], r['ra'], r['de'], _ = o[0]
        L.append(r)
    d = pd.DataFrame(L)
    for c in ('utc', 'tt', 'ra', 'de'):
        if c not in d: d[c] = np.nan
    return d

def unit(ra, de):
    return np.stack([np.cos(de) * np.cos(ra), np.cos(de) * np.sin(ra), np.sin(de)], -1)
def sep_deg(u, v):
    return np.degrees(np.arccos(np.clip(np.sum(u * v, -1), -1, 1)))
def gini(x):
    x = np.sort(np.asarray(x, float)); n = len(x)
    return float((2 * np.arange(1, n + 1) - n - 1) @ x / (n * x.sum()))
def date(jd):
    return pd.Timestamp('2000-01-01 12:00') + pd.to_timedelta(jd - 2451545.0, unit='D')
def quasi_doublons(d):
    """Même station, moins d'une seconde d'écart."""
    q = []
    for s_, g in d.groupby('st'):
        g = g.sort_values('utc'); dt = np.diff(g.utc.values) * 86400; U = unit(g.ra.values, g.de.values)
        for k in np.where(dt < 1.0)[0]:
            q.append(dict(st=s_, dt_s=round(float(dt[k]), 3), sep_arcsec=round(float(sep_deg(U[k], U[k + 1]) * 3600), 3),
                          date=str(date(g.utc.values[k]).date())))
    return q

# =====================================================================
# 1. APOPHIS : schéma et qualité
# =====================================================================
brut = json.load(open(RAW / 'apophis_obs.json'))
RES['apophis_schema'] = {k: (None if v is None else f'{type(v).__name__}, {len(v)} caractères') for k, v in brut[0].items()}
print('Apophis, champs :', RES['apophis_schema'])
lignes = brut[0]['OBS80'].splitlines()
A = analyse(lignes)
lu = A[A.exclu == '']
assert len(lu) == len(lire_obs80(lignes, oc)), 'écart avec lire_obs80'
RES['apophis_lignes'] = dict(total=len(A), lues=len(lu), exclues=A.exclu[A.exclu != ''].value_counts().to_dict(),
                             note2=A.n2.value_counts().to_dict(),
                             stations_satellite=A[A.n2 == 'S'].st.value_counts().to_dict(),
                             note1=lu.n1.value_counts().to_dict(),
                             cols57_65_non_vides=int(A.col57_65.sum()))
print('lignes :', RES['apophis_lignes'])

lu = lu.sort_values('tt').reset_index(drop=True)
cle = lu.st + '|' + lu.utc.round(7).astype(str)
quasi = quasi_doublons(lu)
RES['apophis_doublons'] = dict(lignes_identiques=int(A.ligne.duplicated().sum()), meme_station_meme_instant=int(cle.duplicated().sum()),
                                quasi_doublons_moins_1s=len(quasi), quasi_doublons=quasi[:20])
print('doublons :', RES['apophis_doublons'])

# précision affichée
lu['annee'] = [date(x).year for x in lu.utc]
lu['mois'] = [date(x).month for x in lu.utc]
prec = lu.groupby('annee').agg(n=('nt', 'size'), t6=('nt', lambda s: (s >= 6).mean()), ra3=('nra', lambda s: (s >= 3).mean()),
                               de2=('nde', lambda s: (s >= 2).mean()))
fines = lu[lu.nra >= 3].st.value_counts()
RES['apophis_precision'] = dict(decimales_temps=lu.nt.value_counts().to_dict(), decimales_ra=lu.nra.value_counts().to_dict(),
                                decimales_dec=lu.nde.value_counts().to_dict(), par_annee=prec.round(3).reset_index().to_dict('records'),
                                ra_fine_par_station=fines.head(6).to_dict(), ra_fine_part_top3=round(float(fines.head(3).sum() / fines.sum()), 3))
print(prec.round(3)); print('AD à 3 décimales, par station :', fines.head(6).to_dict())

# catalogues, bandes, magnitudes (libellés : table MPC des codes de catalogue, reprise de mémoire, à vérifier)
CATS = {'a': 'USNO-A1.0', 'b': 'USNO-SA1.0', 'c': 'USNO-A2.0', 'd': 'USNO-SA2.0', 'e': 'UCAC-1', 'g': 'Tycho-2', 'i': 'GSC-1.1',
        'm': 'GSC-ACT', 'o': 'USNO-B1.0', 'q': 'UCAC-4', 'r': 'UCAC-2', 't': 'PPMXL', 'u': 'UCAC-3', 'v': 'NOMAD', 'w': 'CMC-14',
        'L': '2MASS', 'S': 'URAT-1', 'U': 'Gaia DR1', 'V': 'Gaia DR2', 'W': 'Gaia (E)DR3 [W]', 'X': 'Gaia (E)DR3 [X]', 'Y': 'UCAC-5',
        'Z': 'ATLAS-2', ' ': '(vide)'}
GAIA = set('UVWX')
lu['catn'] = lu.cat.map(lambda c: CATS.get(c, f'code {c}'))
RES['apophis_catalogues'] = lu.catn.value_counts().to_dict()
RES['apophis_part_gaia_par_annee'] = lu.groupby('annee').cat.apply(lambda s: round(float(s.isin(GAIA).mean()), 3)).to_dict()
RES['apophis_magnitudes'] = dict(avec_mag=int(lu.mag.notna().sum()), bandes=lu.bande.value_counts().to_dict(),
                                 quantiles=lu.mag.quantile([0, .05, .5, .95, 1]).round(2).to_dict())
print('catalogues :', RES['apophis_catalogues']); print('Gaia par année :', RES['apophis_part_gaia_par_annee']); print('mag :', RES['apophis_magnitudes'])

# =====================================================================
# 2. APOPHIS : couverture
# =====================================================================
par_an = lu.annee.value_counts().sort_index(); par_mois = lu.mois.value_counts().reindex(range(1, 13), fill_value=0)
st = lu.st.value_counts()
cum = st.cumsum() / st.sum()
RES['apophis_couverture'] = dict(par_annee=par_an.to_dict(), par_mois=par_mois.to_dict(), n_stations=int(len(st)),
                                 top15=[dict(code=k, nom=NOMS.get(k, '?'), n=int(v), part=round(v / st.sum(), 4), cumul=round(float(cum[k]), 4))
                                        for k, v in st.head(15).items()],
                                 stations_pour_50pc=int((cum < 0.5).sum() + 1), stations_pour_90pc=int((cum < 0.9).sum() + 1),
                                 gini=round(gini(st.values), 3), hhi=round(float(((st / st.sum())**2).sum()), 4),
                                 premiere=str(date(lu.utc.min())), derniere=str(date(lu.utc.max())))
lu['lat'] = lu.st.map(LAT); lu['lon'] = lu.st.map(LON)
RES['apophis_hemispheres'] = dict(obs_nord=int((lu.lat >= 0).sum()), obs_sud=int((lu.lat < 0).sum()),
                                  stations_nord=int(sum(LAT[s] >= 0 for s in st.index)), stations_sud=int(sum(LAT[s] < 0 for s in st.index)))
print('couverture :', {k: v for k, v in RES['apophis_couverture'].items() if k != 'top15'}, RES['apophis_hemispheres'])
print(pd.DataFrame(RES['apophis_couverture']['top15']).to_string())

# sessions : une station, mesures séparées de moins de 0,3 j
sess = []; ecarts = []
for s_, g in lu.groupby('st'):
    u = np.sort(g.utc.values); coupe = np.where(np.diff(u) > 0.3)[0] + 1
    for b in np.split(u, coupe):
        sess.append(dict(st=s_, debut=b[0], n=len(b), duree_h=(b[-1] - b[0]) * 24))
        ecarts += list(np.diff(b) * 1440)
sess = pd.DataFrame(sess); ecarts = np.array(ecarts)
RES['apophis_sessions'] = dict(n_sessions=len(sess), obs_par_session=sess.n.quantile([.1, .25, .5, .75, .9]).to_dict(),
                               duree_h=sess.duree_h.quantile([.1, .25, .5, .75, .9]).round(3).to_dict(),
                               sessions_1_obs=int((sess.n == 1).sum()),
                               ecart_intra_min=pd.Series(ecarts).quantile([.05, .25, .5, .75, .95]).round(2).to_dict(),
                               ecarts_moins_1min=round(float((ecarts < 1).mean()), 3))
print('sessions :', RES['apophis_sessions'])

# trous > 30 j, élongation solaire, Lune
tt = np.sort(lu.tt.values); gaps = np.diff(tt); kk = np.where(gaps > 30)[0]
RES['apophis_trous_30j'] = [dict(de=str(date(tt[k]).date()), a=str(date(tt[k + 1]).date()), jours=round(float(gaps[k]), 1)) for k in kk]
Rapo = observateurs(list(zip(lu.utc, lu.tt, lu.ra, lu.de, lu.st)), oc)
U = unit(lu.ra.values, lu.de.values)
S = np.array([soleil_pv(t)[0] for t in lu.tt.values])
lu['elong_soleil'] = sep_deg(U, (S - Rapo) / np.linalg.norm(S - Rapo, axis=1)[:, None])
def lune(jd):
    return (K[0, 3].compute(jd) + K[3, 301].compute(jd)) / AU
M = np.array([lune(t) for t in lu.tt.values])
lu['sep_lune'] = sep_deg(U, (M - Rapo) / np.linalg.norm(M - Rapo, axis=1)[:, None])
def illum(jd):
    """Fraction éclairée de la Lune vue du géocentre (approximation 180° - élongation)."""
    e = terre(jd); m = lune(jd) - e; s = soleil_pv(jd)[0] - e
    return (1 - np.dot(m, s) / np.linalg.norm(m) / np.linalg.norm(s)) / 2
sess['illum'] = [illum(t + tt_moins_utc(t) / 86400) for t in sess.debut]
p_sup = lambda x: 1 - math.acos(1 - 2 * x) / math.pi       # P(fraction > x) si la phase est uniforme
bords = [0, 0.25, 0.5, 0.75, 1.0]
obsv = np.histogram(sess.illum, bins=bords)[0]
att = -np.diff([p_sup(b) if 0 < b < 1 else float(b == 0) for b in bords]) * len(sess)
RES['apophis_ciel'] = dict(elong_soleil_quantiles=lu.elong_soleil.quantile([0, .01, .05, .5, .95]).round(1).to_dict(),
                           sep_lune_quantiles=lu.sep_lune.quantile([0, .05, .5]).round(1).to_dict(),
                           sessions_lune_plus_90pc=round(float((sess.illum > 0.9).mean()), 3), attendu_plus_90pc=round(p_sup(0.9), 3),
                           sessions_lune_moins_10pc=round(float((sess.illum < 0.1).mean()), 3), attendu_moins_10pc=round(1 - p_sup(0.1), 3),
                           khi2_lune=dict(quartiles=bords, observe=obsv.tolist(), attendu=np.round(att, 1).tolist(),
                                          p=float(stats.chisquare(obsv, att).pvalue)))
print('trous :', RES['apophis_trous_30j']); print('ciel :', RES['apophis_ciel'])

# =====================================================================
# 3. APOPHIS : incertitudes annoncées (absentes) et résidus du modèle etat_2462000
# =====================================================================
etat = json.load(open(PROCESSED / 'etat_2462000.json'))
f = integre(etat['t0'], np.array(etat['x'])[None, :], lu.tt.min() - 1, lu.tt.max() + 1)
r = residus(f, list(zip(lu.utc, lu.tt, lu.ra, lu.de, lu.st)), Rapo)[:, 0, :]
lu['dra'], lu['dde'] = r[:, 0], r[:, 1]
chi = np.hypot(lu.dra, lu.dde); ech = max(1.0, 1.4826 * float(np.median(chi)))
lu['garde'] = chi < 3 * ech                                 # même règle que ajuste.py
G = lu[lu.garde]
def tab(g):
    n = len(g)
    return pd.Series(dict(n=n, rms_ra=np.sqrt((g.dra**2).mean()), rms_dec=np.sqrt((g.dde**2).mean()),
                          biais_ra=g.dra.mean(), biais_dec=g.dde.mean(),
                          z_ra=g.dra.mean() / (g.dra.std(ddof=1) / math.sqrt(n)) if n > 2 else np.nan,
                          z_dec=g.dde.mean() / (g.dde.std(ddof=1) / math.sqrt(n)) if n > 2 else np.nan))
par_st = G.groupby('st')[['dra', 'dde']].apply(tab); par_st = par_st[par_st.n >= 30].sort_values('n', ascending=False)
par_st['nom'] = par_st.index.map(lambda k: NOMS.get(k, '?'))
par_an_r = G.groupby('annee')[['dra', 'dde']].apply(tab)
par_cat = G.groupby('catn')[['dra', 'dde']].apply(tab); par_cat = par_cat[par_cat.n >= 30].sort_values('n', ascending=False)
par_prec = G.groupby('nra')[['dra', 'dde']].apply(tab)
pire = par_st.assign(z=np.hypot(par_st.z_ra, par_st.z_dec)).z.idxmax()
gaia2_sans_pire = tab(G[(G.cat == 'V') & (G.st != pire)])
G21 = G[(G.annee == 2021) & (G.st != pire)]               # 2021 seul : sépare l'effet catalogue de l'effet époque
gaia21 = {('Gaia' if k else 'autres'): tab(g).round(3).to_dict() for k, g in G21.groupby(G21.cat.isin(GAIA))}
mois21 = G21.groupby('mois')[['dra', 'dde']].apply(tab)
rr = np.sqrt((par_st.rms_ra**2 + par_st.rms_dec**2) / 2)
RES['apophis_residus'] = dict(etat='etat_2462000.json (6 paramètres, sans Yarkovsky)', rms_annonce=etat['rms'], n_annonce=etat['n'],
                              rms_recalcule=round(float(np.sqrt((G[['dra', 'dde']]**2).values.mean())), 4), gardees=int(lu.garde.sum()),
                              rejetees=int((~lu.garde).sum()), rejetees_par_station=lu[~lu.garde].st.value_counts().to_dict(),
                              max_arcsec=round(float(chi.max()), 2), sup_5arcsec=int((chi > 5).sum()),
                              rms_ra=round(float(np.sqrt((G.dra**2).mean())), 4), rms_dec=round(float(np.sqrt((G.dde**2).mean())), 4),
                              incertitudes_annoncees='aucune : ADES_DF, OBS_DF et XML valent null ; le format 80 colonnes ne porte pas rmsRA/rmsDec',
                              stations_n30=len(par_st), rms_station_min=round(float(rr.min()), 3), rms_station_max=round(float(rr.max()), 3),
                              rms_station_mediane=round(float(rr.median()), 3), rapport_rms_station_max_min=round(float(rr.max() / rr.min()), 2),
                              stations_biais_z_sup_5=int((np.hypot(par_st.z_ra, par_st.z_dec) > 5).sum()),
                              station_pire_biais=pire, gaia_dr2_sans_pire=gaia2_sans_pire.round(3).to_dict(),
                              annee_2021_sans_pire=gaia21, annee_2021_par_mois=mois21.round(3).reset_index().to_dict('records'),
                              par_station=par_st.round(3).reset_index().to_dict('records'),
                              par_annee=par_an_r.round(3).reset_index().to_dict('records'),
                              par_catalogue=par_cat.round(3).reset_index().to_dict('records'),
                              par_decimales_ra=par_prec.round(3).reset_index().to_dict('records'))
print(pd.Series({k: v for k, v in RES['apophis_residus'].items() if not k.startswith('par_')}).to_string())
print(par_st.round(3).head(25).to_string()); print(par_an_r.round(3).to_string()); print(par_cat.round(3).to_string()); print(par_prec.round(3).to_string())
print('2021, Gaia ou non :', gaia21); print('2021 par mois :'); print(mois21.round(3).to_string())

# =====================================================================
# 4. CORPS NEUFS : objets du banc de réglage (fichiers obs_2025_*.json)
# =====================================================================
fichiers = sorted(RAW.glob('obs_2025_*.json'))
CN = []; retires_fichiers = 0; lignes_retirees = 0; D_tous = []
for fi in fichiers:
    des = fi.stem.replace('obs_', '').replace('_', ' ')
    if des in AVEUGLE: retires_fichiers += 1; continue
    d0 = json.load(open(fi))[0]
    D = analyse(d0['OBS80'].splitlines())
    m = D.emb.isin(AVEUGLE_EMB); lignes_retirees += int(m.sum()); D = D[~m]
    D_tous.append(D.assign(des=des))
    o = D[D.exclu == ''].sort_values('tt').reset_index(drop=True)
    t = o.tt.values; Uo = unit(o.ra.values, o.de.values)
    tdec = D[D.decouverte & (D.exclu == '')].tt
    suite = t[t > t[0] + 0.5]
    rec = dict(des=des, lignes=len(D), lues=len(o), exclues=D.exclu[D.exclu != ''].value_counts().to_dict(),
               champs_non_nuls=[k for k, v in d0.items() if v is not None],
               arc_total_j=round(float(t[-1] - t[0]), 2), station_decouverte=(D[D.decouverte].st.tolist() or [o.st[0]])[0],
               decouverte_moins_premiere_j=round(float(tdec.iloc[0] - t[0]), 2) if len(tdec) else None,
               jours_avant_suite=round(float(suite[0] - t[0]), 2) if len(suite) else None,
               premiere=str(date(o.utc[0]).date()), mag_med_24h=float(o[t <= t[0] + 1].mag.median()))
    for nom, fen in (('3h', 0.125), ('24h', 1.0)):
        i = np.where(t <= t[0] + fen)[0]; arc = (t[i[-1]] - t[0]) * 24
        mvt = sep_deg(Uo[0], Uo[i[-1]]) / (t[i[-1]] - t[0]) if arc > 0 else np.nan
        cib = []                                            # même règle de cibles que teste_grille
        for h in (1, 3, 7, 30):
            j = np.where(t >= t[0] + max(h, fen + 0.5))[0]
            if len(j) and t[j[0]] < t[0] + h * 1.5 + 1 and j[0] not in cib: cib.append(int(j[0]))
        rec.update({f'n_{nom}': len(i), f'arc_h_{nom}': round(arc, 3), f'stations_{nom}': int(o.st[i].nunique()),
                    f'mvt_deg_j_{nom}': round(float(mvt), 3), f'cibles_{nom}': len(cib),
                    f'cibles_jours_{nom}': [round(float(t[j] - t[0]), 1) for j in cib]})
    rec['strate_3h'] = rec['n_3h'] >= 3 and rec['cibles_3h'] > 0
    rec['strate_24h'] = rec['n_24h'] >= 3 and rec['arc_h_24h'] >= 12 and rec['cibles_24h'] > 0
    CN.append(rec)
CN = pd.DataFrame(CN); DT = pd.concat(D_tous); DTl = DT[DT.exclu == '']
RES['aveugle_retraits'] = dict(fichiers_obs=retires_fichiers, lignes_obs=lignes_retirees)
cols = ['n_3h', 'arc_h_3h', 'stations_3h', 'mvt_deg_j_3h', 'n_24h', 'arc_h_24h', 'stations_24h', 'mvt_deg_j_24h', 'lues', 'arc_total_j']
RES['corps_neufs'] = dict(n_objets=len(CN), lignes_totales=int(CN.lignes.sum()), lues=int(CN.lues.sum()),
                          exclusions=DT.exclu[DT.exclu != ''].value_counts().to_dict(),
                          exclusions_par_objet={d: e for d, e in zip(CN.des, CN.exclues) if e},
                          stations_decouverte={k: dict(n=int(v), nom=NOMS.get(k, '?')) for k, v in CN.station_decouverte.value_counts().items()},
                          resume=CN[cols].describe(percentiles=[.25, .5, .75]).round(3).to_dict(),
                          moins_3_obs_en_3h=CN[CN.n_3h < 3].des.tolist(), sans_cible_3h=CN[CN.cibles_3h == 0].des.tolist(),
                          hors_strate_3h=CN[~CN.strate_3h].des.tolist(), hors_strate_24h=CN[~CN.strate_24h].des.tolist(),
                          moins_12h_dans_24h=CN[CN.arc_h_24h < 12].des.tolist(),
                          premiere_nuit_avant_decouverte=CN[CN.decouverte_moins_premiere_j > 0.5][['des', 'decouverte_moins_premiere_j']].to_dict('records'),
                          spearman_n24_arc24=round(float(stats.spearmanr(CN.n_24h, CN.arc_h_24h).statistic), 3),
                          precision=dict(temps_6dec=round(float((DTl.nt >= 6).mean()), 3), ra_3dec=round(float((DTl.nra >= 3).mean()), 3)),
                          catalogues=DTl.cat.map(lambda c: CATS.get(c, f'code {c}')).value_counts().to_dict(),
                          doublons=dict(lignes_identiques=int(DT.ligne.duplicated().sum()),
                                        quasi_moins_1s=sum(len(quasi_doublons(g)) for _, g in DTl.groupby('des'))),
                          objets=CN.drop(columns=['exclues']).to_dict('records'))
print(CN[['des', 'lignes', 'lues', 'n_3h', 'arc_h_3h', 'stations_3h', 'cibles_3h', 'n_24h', 'arc_h_24h', 'stations_24h', 'mvt_deg_j_24h',
          'cibles_jours_24h', 'strate_3h', 'strate_24h', 'station_decouverte', 'decouverte_moins_premiere_j', 'jours_avant_suite', 'mag_med_24h']].to_string())
print({k: v for k, v in RES['corps_neufs'].items() if k not in ('objets', 'resume')})

# =====================================================================
# 5. POPULATION : neo_recents.json, aveugle retiré
# =====================================================================
nr = json.load(open(RAW / 'neo_recents.json'))
P = pd.DataFrame(nr['data'], columns=nr['fields'])
n_avant = len(P); P = P[~P.pdes.isin(AVEUGLE)].reset_index(drop=True)
RES['aveugle_retraits']['lignes_neo_recents'] = n_avant - len(P)
print(f'neo_recents : {n_avant} lignes, {n_avant - len(P)} retirées (aveugle), {len(P)} gardées')
for c in ('n_obs_used', 'data_arc', 'q', 'e', 'i', 'H'): P[c] = pd.to_numeric(P[c])
P['a'] = P.q / (1 - P.e)
P['classe'] = np.select([P.a < 1, P.q <= 1.017, P.q <= 1.3], ['Aten', 'Apollo', 'Amor'], 'hors NEO')
P['banc'] = P.pdes.isin(set(CN.des))
P['first_obs'] = pd.to_datetime(P.first_obs); P['last_obs'] = pd.to_datetime(P.last_obs)
V = ['q', 'e', 'i', 'H', 'data_arc', 'n_obs_used']
comp = {}
for v in V:
    a_, b_ = P[P.banc][v], P[~P.banc][v]
    comp[v] = dict(med_banc=float(a_.median()), med_autres=float(b_.median()), p_mannwhitney=round(float(stats.mannwhitneyu(a_, b_).pvalue), 3),
                   p_ks=round(float(stats.ks_2samp(a_, b_).pvalue), 3))
sp = P[V].corr(method='spearman')
paires = []
for i_, u_ in enumerate(V):
    for v_ in V[i_ + 1:]:
        rho, p = stats.spearmanr(P[u_], P[v_])
        if p < 0.05: paires.append(dict(paire=f'{u_}-{v_}', rho=round(float(rho), 3), p=round(float(p), 4)))
RES['population'] = dict(n=len(P), n_banc=int(P.banc.sum()), banc_absents_de_neo_recents=sorted(set(CN.des) - set(P.pdes)),
                         first_obs=[str(P.first_obs.min().date()), str(P.first_obs.max().date())],
                         last_obs=[str(P.last_obs.min().date()), str(P.last_obs.max().date())],
                         resume=P[V].describe().round(3).to_dict(), classes=P.classe.value_counts().to_dict(),
                         classes_banc=P[P.banc].classe.value_counts().to_dict(), banc_contre_autres=comp,
                         spearman=sp.round(3).to_dict(), paires_p_inf_005=paires,
                         retrogrades=P[P.i > 90][['pdes', 'i', 'banc']].to_dict('records'),
                         H_inf_20=int((P.H < 20).sum()), H_sup_24=int((P.H > 24).sum()))
print(P[V].describe().round(3)); print(comp); print(sp.round(2)); print(paires)
print({k: RES['population'][k] for k in ('first_obs', 'last_obs', 'classes', 'classes_banc', 'retrogrades', 'H_inf_20', 'H_sup_24')})
B = CN.merge(P[['pdes', 'n_obs_used', 'data_arc', 'H']], left_on='des', right_on='pdes', how='left')
B['ecart_n'] = B.lues - B.n_obs_used
RES['banc_vs_sbdb'] = B[['des', 'lues', 'n_obs_used', 'ecart_n', 'arc_total_j', 'data_arc', 'H', 'mag_med_24h']].to_dict('records')
RES['banc_spearman_H_mag24'] = round(float(stats.spearmanr(B.H, B.mag_med_24h).statistic), 3)
RES['banc_spearman_H_mvt24'] = round(float(stats.spearmanr(B.H, B.mvt_deg_j_24h).statistic), 3)
print(B[['des', 'lues', 'n_obs_used', 'ecart_n', 'arc_total_j', 'data_arc', 'H', 'mag_med_24h']].to_string())
print('banc, Spearman H-mag 24 h :', RES['banc_spearman_H_mag24'], ' H-mouvement :', RES['banc_spearman_H_mvt24'])

# =====================================================================
# 6. ANOMALIES
# =====================================================================
aujourdhui = pd.Timestamp('2026-12-09')
toutes = pd.concat([A, DT]); dd = toutes[toutes.exclu == '']
RES['anomalies'] = dict(dates_futures=int(sum(date(x) > aujourdhui for x in dd.utc)),
                        stations_sans_parallaxe=toutes[toutes.exclu == 'station sans parallaxe'].st.value_counts().to_dict(),
                        stations_inconnues_obscodes=sorted(set(toutes.st) - set(NOMS)),
                        mag_hors_10_26=int(((dd.mag < 10) | (dd.mag > 26)).sum()),
                        apophis_derniere_mesure_sol=str(date(lu.utc.max()).date()),
                        apophis_derniere_ligne=str(date(max(jd_cal(int(l[15:19]), int(l[20:22]), float(l[23:32])) for l in lignes)).date()),
                        fichiers_obs_2025=len(fichiers), table_sauts_derniere='2017-01-01')
print('anomalies :', RES['anomalies'])

# =====================================================================
# FIGURES (titres calculés à partir des mesures)
# =====================================================================
fig, ax = plt.subplots(figsize=(7, 3.2))
ax.bar(par_an.index, par_an.values, color=BLEU, width=0.7)
top2 = par_an.sort_values().index[-2:]
ax.set_title(f'Deux apparitions ({top2.min()}, {top2.max()}) portent {par_an[top2].sum() / par_an.sum():.0%} des mesures sol ; '
             f'aucune après le {date(lu.utc.max()):%d/%m/%Y}')
ax.set_xlabel('année (UTC)'); ax.set_ylabel('mesures optiques retenues'); sauve(fig, 'fig01_apophis_obs_par_annee.png')

fig, ax = plt.subplots(figsize=(7, 3)); ax.bar(par_mois.index, par_mois.values, color=BLEU, width=0.7)
ax.set_xticks(range(1, 13)); ax.set_xticklabels(MOIS); ax.set_xlabel('mois calendaire (UTC)'); ax.set_ylabel('mesures')
t4 = par_mois.sort_values().index[-4:]
ax.set_title(f'{par_mois[t4].sum() / par_mois.sum():.0%} des mesures en {", ".join(MOIS[m - 1] for m in sorted(t4))} : la géométrie, pas une saison')
sauve(fig, 'fig02_apophis_obs_par_mois.png')

fig, (a1, a2) = plt.subplots(1, 2, figsize=(9.5, 3.6))
a1.barh([f'{k} {NOMS.get(k, "")[:22]}' for k in st.head(15).index][::-1], st.head(15).values[::-1], color=BLEU)
a1.set_xlabel('mesures retenues'); a1.set_title('15 premières stations')
x = np.arange(1, len(st) + 1) / len(st); a2.plot(x, cum.values, color=BLEU, lw=2); a2.plot([0, 1], [0, 1], color=GRIS, lw=1, ls='--')
a2.set_xlabel('part des stations (classées par volume)'); a2.set_ylabel('part cumulée des mesures')
n50 = RES['apophis_couverture']['stations_pour_50pc']
a2.set_title(f'{n50} stations sur {len(st)} font 50 % (Gini {RES["apophis_couverture"]["gini"]:.2f})')
fig.suptitle(f'Apophis : la moitié des mesures vient de {n50 / len(st):.0%} des stations', fontweight='bold')
sauve(fig, 'fig03_stations_concentration.png')

fig, ax = plt.subplots(figsize=(7, 3.4))
ax.scatter([LON[k] for k in st.index], [LAT[k] for k in st.index], s=8 + 300 * st.values / st.max(), color=BLEU, alpha=0.6, edgecolor='white', lw=0.5)
ax.axhline(0, color=GRIS, lw=0.8); ax.set_xlim(-180, 180); ax.set_ylim(-90, 90)
h = RES['apophis_hemispheres']
ax.set_title(f'{h["obs_nord"] / (h["obs_nord"] + h["obs_sud"]):.0%} des mesures viennent du nord ({h["stations_nord"]} stations sur {h["stations_nord"] + h["stations_sud"]})')
ax.set_xlabel('longitude est (°)'); ax.set_ylabel('latitude géocentrique (°)'); sauve(fig, 'fig04_stations_carte.png')

fig, (a1, a2) = plt.subplots(1, 2, figsize=(9, 3.2))
a1.hist(np.log10(np.clip(ecarts, 1e-2, None)), bins=60, color=BLEU); a1.set_xlabel('log10 de l\'écart entre deux mesures d\'une session (min)'); a1.set_ylabel('écarts')
a1.set_title(f'écart médian {np.median(ecarts):.1f} min')
a2.hist(sess.duree_h, bins=50, color=BLEU); a2.set_xlabel('durée de session (h)'); a2.set_ylabel('sessions')
a2.set_title(f'session médiane {sess.duree_h.median():.2f} h, {int(sess.n.median())} mesures')
fig.suptitle('Apophis : des rafales de quelques minutes, pas des nuits complètes', fontweight='bold'); sauve(fig, 'fig05_cadence_intranuit.png')

fig, ax = plt.subplots(figsize=(7, 3.2))
ax.plot(prec.index, prec.t6 * 100, 'o-', color=BLEU, label='temps à 6 décimales (0,086 s)')
ax.plot(prec.index, prec.ra3 * 100, 's-', color=ORANGE, label='AD à 0,001 s (0,015″)')
ax.set_ylim(-3, 103); ax.set_xlabel('année'); ax.set_ylabel('part des mesures (%)'); ax.legend(loc='upper right')
ax.set_title(f'La précision fine suit les stations, pas les années : {", ".join(fines.head(3).index)} portent '
             f'{RES["apophis_precision"]["ra_fine_part_top3"]:.0%} des AD à 3 décimales')
sauve(fig, 'fig06_precision_par_annee.png')

fam = lambda c: 'Gaia' if c in GAIA else ('UCAC/URAT' if c in 'qruYS' else ('USNO' if c in 'abcdo' else 'autre / vide'))
ct = pd.crosstab(lu.annee, lu.cat.map(fam))
ct = ct.reindex(columns=[c for c in ['USNO', 'UCAC/URAT', 'Gaia', 'autre / vide'] if c in ct.columns]); fr = ct.div(ct.sum(axis=1), axis=0)
fig, ax = plt.subplots(figsize=(7, 3.4)); bas = np.zeros(len(fr))
for c, col in zip(fr.columns, [ORANGE, VERT, BLEU, GRIS]):
    ax.bar(fr.index.astype(str), fr[c] * 100, bottom=bas * 100, color=col, label=c, edgecolor='white', lw=1); bas += fr[c].values
ax.set_ylabel('part des mesures (%)'); ax.set_xlabel('année'); ax.legend(ncol=4, loc='upper center', bbox_to_anchor=(0.5, -0.22))
ax.set_title(f'Avant 2019, {1 - lu[lu.annee < 2019].cat.isin(GAIA).mean():.0%} des mesures sont réduites sans Gaia ; '
             f'en 2021, {lu[lu.annee == 2021].cat.isin(GAIA).mean():.0%} avec Gaia')
sauve(fig, 'fig07_catalogues_par_annee.png')

ps = par_st.head(20)
fig, ax = plt.subplots(figsize=(8, 4.4)); y = np.arange(len(ps))
ax.barh(y - 0.2, ps.rms_ra, 0.4, color=BLEU, label='AD·cos δ'); ax.barh(y + 0.2, ps.rms_dec, 0.4, color=ORANGE, label='δ')
ax.set_yticks(y); ax.set_yticklabels([f'{k} (n={int(n)})' for k, n in zip(ps.index, ps.n)]); ax.invert_yaxis()
ax.axvline(RES['apophis_residus']['rms_recalcule'], color=GRIS, ls='--', lw=1); ax.set_xlabel('RMS des résidus O-C (″), mesures gardées'); ax.legend()
ax.set_title(f'Le RMS varie d\'un facteur {RES["apophis_residus"]["rapport_rms_station_max_min"]:.0f} entre stations (n ≥ 30) : un poids unique est faux')
sauve(fig, 'fig08_residus_par_station.png')

pa = par_an_r[par_an_r.n >= 30]
fig, ax = plt.subplots(figsize=(7, 3.2))
ax.plot(pa.index, pa.rms_ra, 'o-', color=BLEU, label='RMS AD·cos δ'); ax.plot(pa.index, pa.rms_dec, 's-', color=ORANGE, label='RMS δ')
ax.set_xlabel('année (n ≥ 30 mesures)'); ax.set_ylabel('RMS O-C (″)'); ax.legend()
ax.set_title(f'RMS en AD de {pa.rms_ra.min():.2f}″ ({pa.rms_ra.idxmin()}) à {pa.rms_ra.max():.2f}″ ({pa.rms_ra.idxmax()}) : le mélange de stations décide')
sauve(fig, 'fig09_residus_par_annee.png')

fig, ax = plt.subplots(figsize=(6.4, 4.2))
ax.errorbar(par_cat.biais_ra, par_cat.biais_dec, xerr=par_cat.rms_ra / np.sqrt(par_cat.n), yerr=par_cat.rms_dec / np.sqrt(par_cat.n), fmt='o', color=BLEU, ms=6)
for k, rw in par_cat.iterrows(): ax.annotate(f'{k} ({int(rw.n)})', (rw.biais_ra, rw.biais_dec), fontsize=7, xytext=(4, 3), textcoords='offset points')
ax.axhline(0, color=GRIS, lw=0.8); ax.axvline(0, color=GRIS, lw=0.8)
ax.set_xlabel('biais moyen AD·cos δ (″)'); ax.set_ylabel('biais moyen δ (″)')
ax.set_title(f'Biais O-C par catalogue (±1 erreur type) : Gaia DR2 à {par_cat.loc["Gaia DR2", "biais_ra"]:+.2f}″, {gaia2_sans_pire.biais_ra:+.2f}″ sans {pire}')
sauve(fig, 'fig10_residus_par_catalogue.png')

fig, (a1, a2) = plt.subplots(1, 2, figsize=(9, 3.6))
a1.scatter(CN.arc_h_3h, CN.n_3h, color=BLEU, s=25); a1.axhline(3, color=GRIS, ls='--', lw=1)
a1.set_xlabel('arc dans les 3 premières heures (h)'); a1.set_ylabel('mesures'); a1.set_title(f'3 h : {int(CN.strate_3h.sum())}/{len(CN)} objets utilisables')
a2.scatter(CN.arc_h_24h, CN.n_24h, color=BLEU, s=25); a2.axvline(12, color=ORANGE, ls='--', lw=1)
a2.set_xlabel('arc dans les 24 premières heures (h)'); a2.set_ylabel('mesures'); a2.set_title(f'24 h : {int((CN.arc_h_24h < 12).sum())}/{len(CN)} objets sous 12 h d\'arc')
fig.suptitle('Corps neufs du banc : la fenêtre « 24 h » ne garantit pas 12 h d\'arc', fontweight='bold'); sauve(fig, 'fig11_corps_neufs_premieres_heures.png')

fig, ax = plt.subplots(figsize=(6, 3.2)); ax.hist(CN.mvt_deg_j_24h.dropna(), bins=np.logspace(-1, 1, 13), color=BLEU); ax.set_xscale('log')
ax.set_xlabel('mouvement apparent sur la 1re fenêtre de 24 h (°/jour)'); ax.set_ylabel('objets')
ax.set_title(f'Mouvement apparent médian {CN.mvt_deg_j_24h.median():.1f} °/j, de {CN.mvt_deg_j_24h.min():.2f} à {CN.mvt_deg_j_24h.max():.1f} °/j')
sauve(fig, 'fig12_corps_neufs_mouvement.png')

fig, axs = plt.subplots(2, 3, figsize=(10, 5.4))
for ax, v, u in zip(axs.ravel(), V, ['UA', '', '°', 'mag', 'jours', 'mesures']):
    bins = np.histogram_bin_edges(P[v], 12)
    ax.hist(P[~P.banc][v], bins=bins, color=GRIS, alpha=0.7, label=f'autres (n={int((~P.banc).sum())})')
    ax.hist(P[P.banc][v], bins=bins, color=BLEU, alpha=0.8, label=f'banc (n={int(P.banc.sum())})')
    ax.set_xlabel(f'{v} ({u})' if u else v); ax.set_ylabel('objets'); ax.set_title(f'{v} : p(Mann-Whitney) = {comp[v]["p_mannwhitney"]:.2f}', fontweight='normal')
axs[0, 0].legend()
pmin = min(c['p_mannwhitney'] for c in comp.values())
fig.suptitle('Le banc ressemble à la population sur les 6 variables (aucun p < 0,05)' if pmin >= 0.05 else 'Le banc diffère de la population sur au moins une variable', fontweight='bold')
sauve(fig, 'fig13_population_distributions.png')

fig, ax = plt.subplots(figsize=(5.2, 4.4)); im = ax.imshow(sp.values, cmap='RdBu_r', vmin=-1, vmax=1)
ax.set_xticks(range(len(V))); ax.set_xticklabels(V, rotation=45); ax.set_yticks(range(len(V))); ax.set_yticklabels(V); ax.grid(False)
for i_ in range(len(V)):
    for j_ in range(len(V)): ax.text(j_, i_, f'{sp.values[i_, j_]:.2f}', ha='center', va='center', fontsize=7)
fig.colorbar(im, ax=ax, label='ρ de Spearman')
ax.set_title(f'Corrélations de rang (n={len(P)}) : H et i à ρ = {sp.loc["H", "i"]:.2f}'); sauve(fig, 'fig14_population_correlations.png')

fig, (a1, a2) = plt.subplots(1, 2, figsize=(9, 3.2))
a1.hist(lu.elong_soleil, bins=40, color=BLEU); a1.set_xlabel('élongation solaire à la mesure (°)'); a1.set_ylabel('mesures')
a1.set_title(f'aucune mesure sous {lu.elong_soleil.min():.0f}° du Soleil')
a2.hist(sess.illum, bins=10, range=(0, 1), color=BLEU); a2.set_xlabel('fraction éclairée de la Lune au début de la session'); a2.set_ylabel('sessions')
a2.set_title(f'{RES["apophis_ciel"]["sessions_lune_plus_90pc"]:.0%} des sessions en pleine Lune (> 90 %), {RES["apophis_ciel"]["attendu_plus_90pc"]:.0%} attendu')
fig.suptitle('Apophis : le Soleil et la Lune trient les mesures', fontweight='bold'); sauve(fig, 'fig15_ciel_soleil_lune.png')

fig, ax = plt.subplots(figsize=(8, 2.4))
ax.eventplot([lu.utc.values - 2451545.0], colors=BLEU, lineoffsets=0, linelengths=0.8, linewidths=0.3)
for g_ in RES['apophis_trous_30j']:
    if g_['jours'] > 365:
        ax.annotate(f'{g_["jours"] / 365.25:.1f} ans', ((pd.Timestamp(g_['de']) - pd.Timestamp('2000-01-01 12:00')).days + g_['jours'] / 2, 0.45), ha='center', fontsize=7)
ax.set_yticks([]); ax.set_xlabel('jours depuis J2000 (UTC)')
ax.set_title(f'{len(RES["apophis_trous_30j"])} trous de plus de 30 jours ; le plus long dure {max(g["jours"] for g in RES["apophis_trous_30j"]) / 365.25:.1f} ans')
sauve(fig, 'fig16_apophis_trous.png')

RES['duree_s'] = round(time.time() - T0, 1)
(OUT / 'eda_resume.json').write_text(json.dumps(RES, ensure_ascii=False, indent=1, default=lambda o: o.item() if hasattr(o, 'item') else str(o)))
print(f'EDA terminée en {RES["duree_s"]} s ; 16 figures et eda_resume.json dans {OUT}')
