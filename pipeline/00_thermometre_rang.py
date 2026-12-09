# Test du thermomètre : la vérité est tirée de la MÊME loi que le nuage. Le rang doit être uniforme sur [0, 1].
import numpy as np
from trajectoires import corps_neuf as c
from trajectoires.chemins import *
rng = np.random.default_rng(3)
def sphere(n, centre, sig, banane=0.0):
    # nuage gaussien (éventuellement courbé) autour d'une direction, échelle sig en radians
    x = rng.normal(0, sig, n); y = rng.normal(0, sig * 0.2, n) + banane * (x / sig)**2 * sig * 0.2
    v = np.stack([np.ones(n), x, y], -1); return v / np.linalg.norm(v, axis=1)[:, None]
for nom, sig, ban in [("gaussien 1'", 3e-4, 0), ("banane 1°", 0.017, 3.0), ("large 30°", 0.5, 0)]:
    rangs = []
    for k in range(300):
        U = sphere(1201, None, sig, ban); u, U = U[0], U[1:]
        rangs.append(c.rang_noyau(U, u))
    r = np.array(rangs)
    print(f"{nom:12s} : part ≤ 0,5 = {np.mean(r <= .5):.2f} (0,50 attendu) ; ≤ 0,95 = {np.mean(r <= .95):.2f} (0,95 attendu) ; moyenne {r.mean():.2f}")
