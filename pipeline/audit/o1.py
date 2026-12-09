import json, numpy as np, sys
f=sys.argv[1]
R=json.load(open(f))
print('entrées',len(R),'avec cibles',sum('cibles' in r for r in R),'erreurs',[ (r['des'],r['fenetre_j'],r['erreur'][:60]) for r in R if 'erreur' in r])
rng=np.random.default_rng(0)
def cov(rs,p,lo=None,hi=None,B=4000):
    po=[[x['rang']<=p for x in r['cibles'] if lo is None or lo<=x['jours']<hi] for r in rs]
    po=[v for v in po if v]
    if not po: return None
    tot=lambda o: sum(map(sum,o))/sum(map(len,o))
    bs=[tot([po[i] for i in rng.integers(len(po),size=len(po))]) for _ in range(B)]
    return round(tot(po),3), round(np.percentile(bs,2.5),3), round(np.percentile(bs,97.5),3), sum(map(len,po)), len(po)
for nom,sel in [('3h',lambda r:r['fenetre_j']==0.125),('24h',lambda r:r['fenetre_j']==1.0)]:
    rs=[r for r in R if 'cibles' in r and sel(r)]
    print('==',nom,'objets',len(rs), 'arc_h max', max(r['arc_h'] for r in rs), 'min', min(r['arc_h'] for r in rs))
    for w,(lo,hi) in [('toutes',(None,None)),('J+1/2',(0,2.5)),('J+3/4',(2.5,5)),('J+7/14',(5,15)),('J+30/60',(15,60)),('>=60',(60,1e9))]:
        print(f'  {w:8s} c50',cov(rs,.5,lo,hi),' c95',cov(rs,.95,lo,hi))
    jours=sorted(x['jours'] for r in rs for x in r['cibles']); print('  jours cibles:',jours)
    ec=np.array([x['err_centre_arcmin'] for r in rs for x in r['cibles']]); eg=np.array([x['err_grand_cercle_arcmin'] for r in rs for x in r['cibles']])
    print('  err centre med',np.median(ec),'gc med',np.median(eg),'centre<gc',np.mean(ec<eg), 'n',len(ec))
    print('  sigma', [r['sigma'] for r in rs]); print('  chi2', [r['chi2_min'] for r in rs]); print('  ddl',[r['ddl'] for r in rs]); print('  pre',[(r['des'],r['pre_decouverte']) for r in rs if r['pre_decouverte']])
    print('  rayon95 J+1/2', [x['rayon95_arcmin'] for r in rs for x in r['cibles'] if x['jours']<2.5])
    for r in rs: print('   ',r['des'],r['arc_h'],r['n_nuit'],r['n_stations'],r['sigma'],r['chi2_min'],[(x['jours'],x['rang'],x['rayon95_arcmin'],x['err_centre_arcmin']) for x in r['cibles']])
