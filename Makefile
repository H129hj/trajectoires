# Pipeline du projet. `make help` liste les cibles. Chaque étape lit data/ et écrit results/ (ou data/processed/).
PY ?= .venv/bin/python
P := pipeline
BSP := data/external/de440s.bsp

.PHONY: help install data test test-rapide eda apophis bancs synthetique calibration maths sceau visuels porte4 yarkovsky aveugle biais aveugle-bis verdicts audit horizon loi honnetete verite integrateur replication chaos labo images agnostique tout configs

help:
	@grep -E '^[a-z0-9-]+:.*## ' Makefile | awk -F':.*## ' '{printf "  %-13s %s\n", $$1, $$2}'

install: ## venv + paquet installable + pytest
	python3 -m venv --system-site-packages .venv
	$(PY) -m pip install -q setuptools -r requirements.txt pytest
	$(PY) -m pip install -q --no-build-isolation -e .

data: $(BSP) ## télécharge les éphémérides JPL DE440s (31 Mo)
$(BSP):
	curl -fL -o $@ https://ssd.jpl.nasa.gov/ftp/eph/planets/bsp/de440s.bsp

test: $(BSP) ## tous les tests (environ 40 s)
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

maths: $(BSP) ## Galois, géométrie, plan b, dominance E6
	$(PY) $(P)/09_galois.py > /dev/null
	$(PY) $(P)/10_geometrie.py
	$(PY) $(P)/11_plan_b.py
	$(PY) $(P)/22_dominance_E6.py

sceau: $(BSP) ## ajustement Yarkovsky ; ne réécrit jamais un sceau existant (rejeu dans results/)
	$(PY) $(P)/12_yarkovsky_sceau.py > results/yarko.log

visuels: ## données de la page visuelle
	$(PY) $(P)/13_visuels.py

porte4: $(BSP) ## porte O3 de l'itération 4 (grille adaptative, long)
	$(PY) -u $(P)/14_banc_synthetique_grille4.py > results/synth_grille4.log

yarkovsky: $(BSP) ## comparaison JPL, pondération, catalogues, validation croisée, fin d'arc
	$(PY) -u $(P)/15_yarkovsky_comparaison.py > results/yarkovsky_comparaison.log
	$(PY) -u $(P)/16_yarkovsky_pondere.py > results/yarkovsky_pondere.log
	$(PY) -u $(P)/17_yarkovsky_debiaise.py > results/yarkovsky_debiaise.log
	$(PY) -u $(P)/21_validation_croisee_apparitions.py > results/validation_croisee_apparitions.log
	$(PY) -u $(P)/23_yarkovsky_fin_arc.py > results/yarkovsky_fin_arc.log

aveugle: $(BSP) ## rejoue O1 (itération 4) ; le verdict scellé ne bouge pas
	$(PY) -u $(P)/18_aveugle_O1.py > results/aveugle_O1.log

biais: $(BSP) ## banc synthétique biaisé, itérations 4 puis 5 (T5a, T5b)
	$(PY) -u $(P)/19_banc_synthetique_biais.py grille4 > results/synth_biais_grille4.log
	$(PY) -u $(P)/19_banc_synthetique_biais.py grille5 > results/synth_biais_grille5.log

aveugle-bis: $(BSP) ## rejoue O1-bis (itération 5) et l'analyse rétro sur O1
	$(PY) -u $(P)/20_aveugle_O1bis.py > results/aveugle_O1bis.log
	$(PY) -u $(P)/20_aveugle_O1bis.py retro > results/aveugle_O1_retro_iter5.log

verdicts: ## verdicts O1 et O1-bis par la règle de lecture gelée (console)
	$(PY) $(P)/24_verdicts.py results/aveugle_O1_resultats.json > /dev/null
	$(PY) $(P)/24_verdicts.py results/aveugle_O1bis_resultats.json

audit: $(BSP) ## recalculs de l'audit adversarial (σ groupés, O1 par fenêtre, angle mort du rang)
	$(PY) $(P)/audit/yark_cluster.py > results/audit_yark_cluster.log
	$(PY) $(P)/audit/yark2.py > results/audit_yark2029.log
	$(PY) $(P)/audit/o1.py results/aveugle_O1_resultats.json > results/audit_o1.log
	$(PY) $(P)/audit/rang.py > results/audit_rang.log

horizon: $(BSP) ## horizon de prévisibilité d'Apophis (200 tirages robustes jusqu'en 2050)
	$(PY) -u $(P)/25_horizon_apophis.py > results/horizon_apophis.log

loi: $(BSP) ## loi de précision agnostique : apprentissage, test à l'aveugle, figure, verdict (long)
	$(PY) -u $(P)/26_loi_precision.py apprentissage > results/loi_precision_apprentissage.log
	$(PY) -u $(P)/26_loi_precision.py test > results/loi_precision_test.log
	$(PY) $(P)/27_figure_loi.py
	$(PY) $(P)/31_verdict_loi.py

honnetete: $(BSP) ## T2 : l'ellipse annoncée couvre-t-elle les vraies observations futures ? (long)
	$(PY) -u $(P)/28_honnetete_incertitude.py > results/honnetete_incertitude.log

verite: $(BSP) ## T3 : la vérité est-elle indépendante de l'ajustement ?
	$(PY) $(P)/29_verite_independante.py

integrateur: $(BSP) ## convergence de l'intégrateur (rtol 1e-11 contre 1e-13)
	$(PY) $(P)/30_convergence_integrateur.py

replication: $(BSP) ## réplication de la loi v2 sur 100 objets neufs (long ; refuse un fichier non scellé)
	$(PY) -u $(P)/32_replication_loi.py > results/loi_precision_replication.log

chaos: $(BSP) ## croissance de l'erreur : puissance ou exponentielle (exploratoire)
	$(PY) $(P)/33_croissance_chaos.py

validation: $(BSP) ## validation croisée contre validation dans le temps : lois (44) et calibration (45), exploratoire
	$(PY) -u $(P)/44_cross_contre_temps.py
	$(PY) -u $(P)/45_calibration_dans_le_temps.py

jury: ## dossier du jury : fiches de preuve, glossaire et écarts -> docs/dossier-jury/
	$(PY) $(P)/47_dossier_jury.py

labo: $(BSP) ## données du laboratoire visuel -> results/labo.json
	$(PY) -u $(P)/34_labo_donnees.py > results/labo.log

images: ## chaîne image ZTF : essai de développement, test préenregistré, verdict (≈ 700 Mo d'images)
	$(PY) -u $(P)/35_essai_images.py
	$(PY) -u $(P)/36_test_images.py > results/test_images.log
	$(PY) $(P)/37_verdict_images.py

configs: ## empreintes sha256 des configs/*.json, à sceller dans un préenregistrement
	$(PY) -m trajectoires.config

agnostique: loi honnetete verite replication ## toute la partie agnostique (plusieurs heures)

tout: test apophis maths sceau calibration visuels yarkovsky verdicts ## tout sauf les bancs et les tests à l'aveugle (longs)
