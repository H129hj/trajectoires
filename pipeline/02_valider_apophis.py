# Validation : (A) prédire des observations jamais vues, (B) idem depuis un ajustement 2004-2007,
# (C) modèles appauvris pour mesurer ce que chaque ingrédient physique apporte,
# (D) approche terrestre du 13/04/2029 comparée au JPL, (E) position comparée à JPL Horizons.
import json, math, subprocess, numpy as np
from trajectoires import orbite
from trajectoires.orbite import *
from trajectoires import ajuste as A
from trajectoires.chemins import *

obs, R, t_all = A.obs, A.R, A.t_all
out = []
def say(s): print(s, flush=True); out.append(s)

def predit(etat, idx, relat=True):
    f = integre(etat['t0'], [etat['x']], t_all[idx].min() - 1, t_all[idx].max() + 1, relat)
    r = residus(f, [obs[i] for i in idx], R[idx])[:, 0, :]
    return np.sqrt((r**2).sum(1))          # écart total en secondes d'arc, par observation

def resume(nom, e):
    say(f"{nom}: n={len(e)}  médiane={np.median(e):.3f}\"  rms={math.sqrt((e**2).mean()):.3f}\"  95 %={np.percentile(e,95):.3f}\"  max={e.max():.2f}\"")

e21 = json.load(open(PROCESSED / 'etat_2459215.json')); e08 = json.load(open(PROCESSED / 'etat_2454466.json')); eT = json.load(open(PROCESSED / 'etat_2462000.json'))
cache = np.where(t_all >= 2459215.5)[0]
say(f"[A] ajustement 2004-2020 ({e21['n']} obs, rms {e21['rms']:.3f}\") -> observations 2021 (janv.-mai) jamais vues")
ea = predit(e21, cache); resume("    prédiction 2021 (janv.-mai)", ea)
for an, j0, j1 in [(2021, 2459215.5, 2459580.5), (2022, 2459580.5, 2459945.5), (2023, 2459945.5, 2460310.5), (2024, 2460310.5, 2460676.5), (2025, 2460676.5, 2461041.5), (2026, 2461041.5, 2461406.5)]:
    m = (t_all[cache] >= j0) & (t_all[cache] < j1)
    if m.sum(): say(f"      {an}: n={m.sum()} médiane={np.median(ea[m]):.3f}\"")
c8 = np.where(t_all >= 2454466.5)[0]
say(f"[B] ajustement 2004-2007 seulement ({e08['n']} obs) -> 2008-2021 jamais vues")
resume("    prédiction 2008-2021", predit(e08, c8))
resume("    dont janv.-mai 2021 (14 ans après la fin de l'ajustement)", predit(e08, cache))

say("[C] ce que chaque ingrédient apporte (même ajustement 2004-2020, même prédiction 2021 (janv.-mai))")
idx = np.where(t_all < 2459215.5)[0]
for nom, corps, relat in [("    Soleil seul (Kepler)", [10], False), ("    Soleil + planètes + Lune, sans relativité", list(GM), False)]:
    orbite.CORPS = corps
    x, g, rms, _ = A.ajuste(e21['t0'], e21['x'], idx, journal=nom.strip())
    e = predit({'t0': e21['t0'], 'x': x}, cache, relat)
    say(f"{nom}: ajustement rms={rms:.2f}\" ; prédiction médiane={np.median(e):.2f}\" max={e.max():.1f}\"")
orbite.CORPS = list(GM)

say("[D] approche terrestre d'avril 2029 (ajustement sur toutes les données, 8 118 obs)")
cov = np.array(eT['cov']); x = np.array(eT['x']); d = np.array([1e-7] * 3 + [1e-9] * 3)
Y = np.vstack([x] + [x + np.eye(6)[k] * d[k] for k in range(6)])
f = integre(eT['t0'], Y, eT['t0'], 2462242.5)
def dist(t, j=0): return np.linalg.norm(f(t)[j] - terre(t))
ts = np.linspace(2462239.5, 2462241.5, 20001); ds = np.array([dist(t) for t in ts]); k = ds.argmin()
lo, hi = ts[k - 2], ts[k + 2]
for _ in range(60):
    m1, m2 = lo + (hi - lo) / 3, hi - (hi - lo) / 3
    if dist(m1) < dist(m2): hi = m2
    else: lo = m1
tca = (lo + hi) / 2; dca = dist(tca) * AU
grad = np.array([(dist(tca, j + 1) - dist(tca)) * AU / d[j] for j in range(6)])
sd = math.sqrt(grad @ cov @ grad)
jpl = json.load(open(RAW / 'jpl_cad_2029.json'))['data'][0]
djpl = float(jpl[4]) * AU; tjpl = float(jpl[2])
say(f"    nous : JD {tca:.5f} TDB, distance au centre de la Terre {dca:,.1f} km ± {sd:.1f} km (1σ, sans Yarkovsky)")
say(f"    JPL  : JD {tjpl:.5f} TDB ({jpl[3]}), {djpl:,.1f} km (3σ {float(jpl[5])*AU:,.1f} - {float(jpl[6])*AU:,.1f})")
say(f"    écart : {dca - djpl:+.1f} km ; {(tca - tjpl) * 86400:+.0f} s")

say("[E] position comparée à JPL Horizons, 2026-01-01 0 h TDB, barycentrique ICRF")
url = ("https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND='99942'&OBJ_DATA='NO'&MAKE_EPHEM='YES'"
       "&EPHEM_TYPE='VECTORS'&CENTER='500@0'&START_TIME='2026-01-01'&STOP_TIME='2026-01-02'&STEP_SIZE='1d'"
       "&REF_PLANE='FRAME'&OUT_UNITS='KM-S'&VEC_TABLE='1'&TIME_TYPE='TDB'&CSV_FORMAT='YES'")
txt = json.loads(subprocess.run(['curl', '-s', '-g', url], capture_output=True, text=True).stdout)['result']
open(RAW / 'horizons_2026.txt', 'w').write(txt)
ligne = txt.split('$$SOE')[1].strip().splitlines()[0].split(',')
ph = np.array([float(v) for v in ligne[2:5]])
f2 = integre(eT['t0'], [x], eT['t0'], 2461041.6)
pn = f2(2461041.5)[0] * AU
say(f"    écart de position : {np.linalg.norm(pn - ph):.1f} km (à {np.linalg.norm(pn - terre(2461041.5)*AU)/AU:.3f} UA de la Terre)")
open(RESULTS / 'valide-sortie.txt', 'w').write('\n'.join(out) + '\n')
