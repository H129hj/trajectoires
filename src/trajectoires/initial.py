"""Orbite de départ robuste pour un arc quelconque, et téléchargement MPC sûr.

Corrige le défaut des pipelines 26 et 28 (registry/additif_T1_2026-12-09.json) sans toucher aux fichiers gelés :
quand un arc s'allonge sans mesure nouvelle après la première nuit, repartir d'une solution de 3 h fausse de ≈ 100°
fait diverger l'ajustement. Ici, au-delà d'une journée, on repart de la méthode de Gauss sur trois mesures espacées
(première, médiane, dernière), on ajuste chaque racine et on garde le rms le plus bas.
"""
import json
import subprocess
import time

import numpy as np

from . import orbite
from .chemins import RAW


def telecharge_obs(des, essais=3, pause=5):
    """Cache data/raw/obs_<des>.json, écrit seulement si la réponse du MPC contient des observations."""
    f = RAW / f"obs_{des.replace(' ', '_')}.json"
    if f.exists():
        return f
    for _ in range(essais):
        txt = subprocess.run(['curl', '-s', '-m', '60', '-X', 'GET', 'https://data.minorplanetcenter.net/api/get-obs',
                              '-H', 'Content-Type: application/json',
                              '-d', json.dumps({"desigs": [des], "output_format": ["OBS80"]})],
                             capture_output=True, text=True).stdout
        try:
            d = json.loads(txt)
            if d and d[0].get('OBS80'):
                f.write_text(txt)
                return f
        except json.JSONDecodeError:
            pass
        time.sleep(pause)
    raise RuntimeError(f'MPC : pas de réponse valide pour {des}')


def orbite_initiale(obs, R, iters=6):
    """Rend (t0, x7, rms) pour un arc de plus d'une journée : Gauss sur trois mesures espacées puis moindres carrés.

    x7 = état barycentrique (UA, UA/j) suivi de A2 = 0. Lève RuntimeError si aucune racine ne converge.
    """
    from . import yarkovsky as Y
    saved, orbite.EPS = orbite.EPS, 0.0
    try:
        n = len(obs)
        k = [0, n // 2, n - 1]
        t2, sols = orbite.gauss([obs[i] for i in k], R[k])
        meilleur = None
        for _, etat in sols:
            try:
                x, _, rms = Y.ajuste7(t2, np.hstack([etat, 0.0]), list(obs), R, libre_A2=False, iters=iters)
            except Exception:
                continue
            if np.isfinite(rms) and (meilleur is None or rms < meilleur[2]):
                meilleur = (t2, x, rms)
        if meilleur is None:
            raise RuntimeError('aucune racine de Gauss ne converge')
        return meilleur
    finally:
        orbite.EPS = saved
