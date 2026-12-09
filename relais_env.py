import glob, importlib.util, sys, pathlib
R = pathlib.Path(__file__).resolve().parent
for mod in ['numpy', 'scipy', 'jplephem', 'matplotlib']:
    print(mod, bool(importlib.util.find_spec(mod)))
print(glob.glob('/home/ubuntu/**/site-packages/jplephem', recursive=True)[:5])
print(glob.glob('/usr/**/jplephem', recursive=True)[:3])
print([p for p in glob.glob(str(R / 'data/**/*.bsp'), recursive=True)], glob.glob('/home/ubuntu/**/de440*.bsp', recursive=True)[:3])
print((R / 'src/trajectoires/orbite.py').read_text()[:1500])
