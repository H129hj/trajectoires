import json, os, sys, time, pathlib
R = pathlib.Path(__file__).parent
print('heure', time.strftime('%H:%M:%S'), 'cpu', os.cpu_count())
P = json.load(open(R / 'registry/prereg_loi_precision_2026-12-09.json'))
print('processus', P['processus'], 'criteres', P['criteres'])
tests = P['objets_test']
print('n test', len(tests), 'presents', sum((R / f"data/raw/obs_{d.replace(' ', '_')}.json").exists() for d in tests))
log = (R / 'results/loi_precision_test.log').read_text().splitlines()
print('log head', log[:3])
done = {}
for l in log:
    p = l.split()
    if len(p) > 3 and p[0] == '2025':
        done.setdefault(p[0] + ' ' + p[1], set()).add(p[2])
for d in tests:
    print(d, sorted(done.get(d, [])))
for f in ['loi_precision_apprentissage.log']:
    t = (R / 'results' / f).read_text().splitlines()
    print(f, len(t), t[:2], t[-2:])
print(os.path.getmtime(R / 'results/loi_precision_apprentissage.json'))
sys.path.insert(0, str(R / 'src'))
try:
    import trajectoires; print('import ok', trajectoires.__file__)
except Exception as e:
    print('import KO', e)
print('STOP', (R / 'STOP').exists())
