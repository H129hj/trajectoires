import numpy as np, sys
sys.argv=[sys.argv[0]]
import importlib.util
# copy of corps_neuf.rang_noyau (avoid importing corps_neuf side effects)
def rang_noyau(U, u):
    c = U.mean(0); c /= np.linalg.norm(c)
    d = np.linalg.norm(U - c, axis=1); h = max(1.06 * np.std(d) * len(U) ** -0.2, 1e-9)
    D2 = ((U[:, None, :] - U[None, :, :])**2).sum(-1)
    K = np.exp(-D2 / (2 * h * h)); np.fill_diagonal(K, 0)
    dens = K.sum(1) / (len(U) - 1)
    du = np.exp(-((U - u)**2).sum(1) / (2 * h * h)).mean()
    return float(np.mean(dens > du))
def tosphere(xy):
    x,y=xy[...,0],xy[...,1]; v=np.stack([np.ones_like(x),x,y],-1); return v/np.linalg.norm(v,axis=-1,keepdims=True)
rng=np.random.default_rng(1)
sM=1e-3
for ratio in (1,10,100,1000):
    sm=sM/ratio
    for infl in (1,3,10):
        r=[]
        for _ in range(300):
            U=tosphere(np.c_[rng.normal(0,sM,1200), rng.normal(0,sm,1200)])
            u=tosphere(np.array([rng.normal(0,sM), rng.normal(0,sm*infl)]))
            r.append(rang_noyau(U,u))
        r=np.array(r); print(f'axes {ratio:5d}:1  vérité {infl:2d}x plus large en petit axe : couv50 {np.mean(r<=.5):.2f}  couv95 {np.mean(r<=.95):.2f}  (exact attendu si infl>1 : {"<" if infl>1 else "="})')
