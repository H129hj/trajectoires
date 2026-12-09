"""Le script de verdict versionné retrouve le verdict scellé d'O1 (registry/verdict_O1_2026-12-09.json)."""
import importlib.util
import json

from trajectoires.chemins import RACINE, REGISTRY, RESULTS

spec = importlib.util.spec_from_file_location("verdicts", RACINE / "pipeline" / "24_verdicts.py")
V = importlib.util.module_from_spec(spec)
spec.loader.exec_module(V)


def test_reproduit_O1():
    v = V.verdict(str(RESULTS / "aveugle_O1_resultats.json"))
    scelle = json.load(open(REGISTRY / "verdict_O1_2026-12-09.json"))
    assert v["sha256_source"] == scelle["sha256_source"]
    for s in ("3h", "24h"):
        for w in ("J+1/2", "J+30/60"):
            for k in ("c50", "c95"):
                assert v["strates"][s][w][k]["c"] == scelle["strates"][s][w][k]
    assert v["strates"]["24h"]["verdict"] == "réfuté"
    assert v["strates"]["3h"]["verdict"] == "réfuté"  # lecture stricte ; statut publié : non corroboré (additif d'audit)
