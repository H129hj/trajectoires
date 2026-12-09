# Pipeline du projet. `make help` liste les cibles. Chaque étape lit data/ et écrit results/ (ou data/processed/).
PY ?= .venv/bin/python
P := pipeline
BSP := data/external/de440s.bsp

.PHONY: help install data test test-rapide eda apophis bancs synthetique calibration maths sceau visuels tout

help:
	@grep -E '^[a-z-]+:.*## ' Makefile | awk -F':.*## ' '{printf "  %-13s %s\n", $$1, $$2}'

install: ## venv + paquet installable + pytest
	python3 -m venv --system-site-packages .venv
	$(PY) -m pip install -q setuptools -r requirements.txt pytest
	$(PY) -m pip install -q --no-build-isolation -e .

data: $(BSP) ## télécharge les éphémérides JPL DE440s (31 Mo)
$(BSP):
	curl -fL -o $@ https://ssd.jpl.nasa.gov/ftp/eph/planets/bsp/de440s.bsp

test: $(BSP) ## tous les tests (19 s)
	$(PY) -m pytest

test-rapide: $(BSP) ## tests sans les régressions lentes
	$(PY) -m pytest -m "not lent"

eda: $(BSP) ## analyse exploratoire -> results/eda/
	$(PY) $(P)/00_eda.py

apophis: $(BSP) ## ajustements (coupures 2008, 2021, tout) puis validation A à E
	$(PY) $(P)/01_ajuster_apophis.py 2454466.5 > results/ajuste-2008.log
	$(PY) $(P)/01_ajuster_apophis.py 2459215.5 > results/ajuste-2021.log
	$(PY) $(P)/01_ajuster_apophis.py 2462000.5 > results/ajuste-tout.log
	$(PY) $(P)/02_valider_apophis.py > results/valide.log

bancs: $(BSP) ## bancs réels des itérations 2 et 3 (longs : environ 1 h)
	$(PY) -u $(P)/03_banc_reel_it2.py > results/banc.log
	$(PY) -u $(P)/04_banc_reel_it3.py > results/banc3.log

synthetique: $(BSP) ## bancs synthétiques MCMC puis grille (porte O3)
	$(PY) -u $(P)/05_banc_synthetique_mcmc.py > results/synth2.log
	$(PY) -u $(P)/06_banc_synthetique_grille.py > results/synth_grille.log

calibration: ## couverture et intervalles bootstrap de chaque banc
	$(PY) $(P)/08_calibrer.py results/banc3_resultats.json results/synth2_resultats.json results/synth_grille_resultats.json

maths: $(BSP) ## Galois, géométrie, plan b
	$(PY) $(P)/09_galois.py > /dev/null
	$(PY) $(P)/10_geometrie.py
	$(PY) $(P)/11_plan_b.py

sceau: $(BSP) ## ajustement Yarkovsky ; ne réécrit jamais un sceau existant (rejeu dans results/)
	$(PY) $(P)/12_yarkovsky_sceau.py > results/yarko.log

visuels: ## données de la page visuelle
	$(PY) $(P)/13_visuels.py

tout: test apophis maths sceau calibration visuels ## tout sauf les bancs longs
