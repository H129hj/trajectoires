# Banc à l'aveugle : 20 géocroiseurs découverts sept.-nov. 2025, tirés au sort (graine 7 ; le commentaire disait 2026 à tort), deux situations.
import json, sys, time, numpy as np
from trajectoires import corps_neuf as c
from trajectoires.chemins import *
liste = json.load(open(RAW / 'neo_recents.json'))['data']
tirage = np.random.default_rng(7).choice(len(liste), size=20, replace=False)
out = []
for fen in (0.125, 1.0):
    for k in tirage:
        des = liste[k][0]; T = time.time()
        try: r = c.teste2(des, fenetre=fen)
        except Exception as e: r = dict(des=des, fenetre_j=fen, erreur=str(e)[:160])
        if r: out.append(r); print(json.dumps(r, ensure_ascii=False), f"{time.time()-T:.0f}s", flush=True)
        json.dump(out, open(RESULTS / 'banc_resultats.json', 'w'), ensure_ascii=False, indent=1)
