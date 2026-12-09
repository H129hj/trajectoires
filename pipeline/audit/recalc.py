import json, numpy as np, sys
def charge(f): return [r for r in json.load(open(f)) if 'cibles' in r]
def boot(par_obj, p, B=4000, seed=0):
    rng=np.random.default_rng(seed)
    tot=lambda objs: sum(sum(v) for v in objs)/sum(len(v) for v in objs)
    po=[[x<=p for x in v] for v in par_obj]
    bs=[tot([po[i] for i in rng.integers(len(po),size=len(po))]) for _ in range(B)]
    return tot(po), np.percentile(bs,2.5), np.percentile(bs,97.5)
def report(f, fenetres=None, byname=True):
    R=charge(f); print('==',f, 'cas:',len(R), 'cibles:',sum(len(r['cibles']) for r in R))
    allr=[x['rang'] for r in R for x in r['cibles']]
    for p in (.5,.95): print(f'  global {p}: {np.mean(np.array(allr)<=p):.3f}  n={len(allr)}')
    # by object (des) bootstrap global
    for grp,sel in [('global',lambda r:True),('24h(fen=1)',lambda r:r['fenetre_j']==1.0),('3h(fen=.125)',lambda r:r['fenetre_j']==0.125),
                    ('24h arc>=12',lambda r:r['fenetre_j']==1.0 and r['arc_h']>=12)]:
        rs=[r for r in R if sel(r)]
        if not rs: continue
        # cluster by object designation
        d={}
        for r in rs: d.setdefault(r['des'],[]).extend(x['rang'] for x in r['cibles'])
        po=list(d.values())
        out=[]
        for p in (.5,.95):
            c,lo,hi=boot(po,p); out.append(f'{p}: {c:.3f} [{lo:.3f};{hi:.3f}]')
        print(f'  {grp:14s} objets={len(po)} cibles={sum(map(len,po))} ', ' | '.join(out))
for f in sys.argv[1:]: report(f)
