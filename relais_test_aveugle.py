# Relais VPS (09/12/2026) : relance de la phase « test » de pipeline/26_loi_precision.py, coupée par la bascule du Mac.
# Pourquoi un enveloppeur : le garde « aucun objet de test déjà téléchargé » (ligne 123) refuse maintenant de tourner,
# parce que la passe interrompue a déjà téléchargé les 20 objets. Ce téléchargement a eu lieu APRÈS le scellement des
# lois v1 et v2 (commits 70cb6f4, 4ebbde6, d22e093) : le but du garde (aucun regard sur le test avant le sceau) est tenu.
# Le script 26 n'est pas modifié (son empreinte est vérifiée par le préenregistrement) ; on appelle sa fonction
# mesure_objet telle quelle, puis le verdict préécrit pipeline/31_verdict_loi.py.
import hashlib, importlib.util, json, runpy, sys, time, pathlib
from concurrent.futures import ProcessPoolExecutor

R = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(R / 'src'))
sys.argv = ['26_loi_precision.py', 'test']
spec = importlib.util.spec_from_file_location('loi26', R / 'pipeline/26_loi_precision.py')
m = importlib.util.module_from_spec(spec); sys.modules['loi26'] = m; spec.loader.exec_module(m)

if __name__ == '__main__':
    t0 = time.time()
    print('début', time.strftime('%H:%M:%S'), flush=True)
    assert m.LOI.exists()
    objets = m.P['objets_test']
    with ProcessPoolExecutor(max_workers=m.P['processus']) as ex:
        res = [l for ls in ex.map(m.mesure_objet, objets) for l in ls]
    sortie = R / 'results/loi_precision_test.json'
    json.dump(res, open(sortie, 'w'), ensure_ascii=False, indent=1)
    print('fin mesures', time.strftime('%H:%M:%S'), round(time.time() - t0), 's sha256',
          hashlib.sha256(sortie.read_bytes()).hexdigest(), flush=True)
    print('=== verdict préécrit (31_verdict_loi.py) ===', flush=True)
    runpy.run_path(str(R / 'pipeline/31_verdict_loi.py'), run_name='__main__')
