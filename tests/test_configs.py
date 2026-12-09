"""Configurations : le schéma tient, et chaque config qui documente un script scellé dit la même chose que lui.

Pourquoi : les scripts scellés (registry/) ne changent pas, donc leurs paramètres restent écrits dedans. Leur config
(configs/*.json) les rend lisibles et scellables par une empreinte, à une condition : qu'elle ne puisse pas dériver.
Ce fichier lit chaque valeur de config et la compare, SANS exécuter le script :
  - au préenregistrement du registre (égalité exacte pour les listes, les critères, les graines ; présence du nombre
    écrit en français dans le texte des hypothèses) ;
  - au script scellé, lu comme un arbre syntaxique (ast) : constante de module, argument d'un appel, valeur
    assignée, comparaison, tuple littéral ou motif de code.
Une config qui change, un préenregistrement qui change ou un script qui change fait échouer le test correspondant
(test_le_controle_mord le prouve sur des copies en mémoire, sans toucher au registre).

Limite assumée : pour un script, on vérifie que la valeur figure à l'endroit syntaxique désigné (par exemple le
4ᵉ argument de I.gaia) ; deux littéraux au même endroit pourraient se masquer. Le gel (test_gel.py) garantit de toute
façon que le script lui-même ne bouge pas.
"""
import ast
import json
import re
from functools import lru_cache

import pytest

from trajectoires import config
from trajectoires.chemins import RACINE, REGISTRY

# ---------------------------------------------------------------------------------------------------------------
# Lecture du préenregistrement et des scripts, injectable pour pouvoir doctorer des copies dans les tests


class Source:
    """Lit le registre (JSON) et les scripts (ast) ; `scripts` et `registre` remplacent des contenus en mémoire."""

    def __init__(self, scripts=None, registre=None):
        self.scripts, self.registre = scripts or {}, registre or {}

    @lru_cache(maxsize=None)
    def _ast_disque(self, chemin):
        return ast.parse((RACINE / chemin).read_text(encoding="utf-8"))

    def ast(self, chemin):
        if chemin in self.scripts:
            return ast.parse(self.scripts[chemin])
        return self._ast_disque(chemin)

    def prereg(self, fichier):
        if fichier in self.registre:
            return self.registre[fichier]
        return json.loads((REGISTRY / fichier).read_text(encoding="utf-8"))


def _norm(v):
    """Tuples et listes se valent (JSON n'a que des listes)."""
    return [_norm(x) for x in v] if isinstance(v, (list, tuple)) else v


def _lit(noeud):
    try:
        return _norm(ast.literal_eval(noeud))
    except (ValueError, SyntaxError, TypeError):
        return None


def _nom(noeud):
    """Nom pointé d'une fonction appelée : 'I.gaia', 'np.random.default_rng', 'range'."""
    if isinstance(noeud, ast.Name):
        return noeud.id
    if isinstance(noeud, ast.Attribute):
        base = _nom(noeud.value)
        return f"{base}.{noeud.attr}" if base else None
    return None


def _ordre(noeuds):
    return sorted(noeuds, key=lambda n: (n.lineno, n.col_offset))


def _contient(ensemble, valeur):
    v = _norm(valeur)
    return any(e == v for e in ensemble)


# ---------------------------------------------------------------------------------------------------------------
# Contrôles : chacun rend (ok, détail) pour une valeur de config


def prereg(fichier, *chemin):
    """Égalité exacte avec la valeur du préenregistrement."""
    def f(src, valeur, cfg):
        v = src.prereg(fichier)
        for c in chemin:
            v = v[c]
        return _norm(v) == _norm(valeur), f"{fichier}:{'.'.join(chemin)} = {v!r}"
    return f


def prereg_texte(fichier, *chemin, motifs):
    """Le texte du préenregistrement à ce chemin contient chaque motif (calculés depuis la valeur de config)."""
    def f(src, valeur, cfg):
        t = src.prereg(fichier)
        for c in chemin:
            t = t[c]
        attendus = motifs(valeur) if callable(motifs) else motifs
        manquants = [m for m in attendus if m not in t]
        return not manquants, f"{fichier}:{'.'.join(chemin)} ne contient pas {manquants}"
    return f


def constante(script, nom):
    """Constante de module `NOM = littéral` ou `A, B = x, y`."""
    def f(src, valeur, cfg):
        trouvees = []
        for n in src.ast(script).body:
            if isinstance(n, ast.Assign) and len(n.targets) == 1:
                t = n.targets[0]
                if isinstance(t, ast.Name) and t.id == nom:
                    trouvees.append(_lit(n.value))
                elif isinstance(t, ast.Tuple) and isinstance(n.value, ast.Tuple) and len(t.elts) == len(n.value.elts):
                    trouvees += [_lit(v) for a, v in zip(t.elts, n.value.elts) if isinstance(a, ast.Name) and a.id == nom]
        return _contient(trouvees, valeur), f"{script} : constante {nom} = {trouvees}"
    return f


def argument(script, fonction, position=None, mot_cle=None, occurrence=None, apres=None):
    """Valeur littérale d'un argument des appels de `fonction` (toutes les occurrences, ou la n-ième dans l'ordre du fichier)."""
    def f(src, valeur, cfg):
        appels = _ordre([n for n in ast.walk(src.ast(script)) if isinstance(n, ast.Call) and _nom(n.func) == fonction])
        if occurrence is not None:
            appels = appels[occurrence:occurrence + 1]
        vus = []
        for a in appels:
            if position is not None and position < len(a.args):
                n = a.args[position]
            elif mot_cle is not None:
                n = next((k.value for k in a.keywords if k.arg == mot_cle), None)
            else:
                n = None
            lu = _lit(n) if n is not None else None
            if lu is not None and apres is not None:
                lu = apres(lu)
            vus.append(lu)
        return _contient(vus, valeur), f"{script} : {fonction}(arg {position if mot_cle is None else mot_cle}) = {vus}"
    return f


def affecte(script, cible):
    """Valeurs littérales affectées à `cible` (ex. 'orbite.EPS')."""
    def f(src, valeur, cfg):
        vus = [_lit(n.value) for n in ast.walk(src.ast(script)) if isinstance(n, ast.Assign)
               and any(_nom(t) == cible for t in n.targets)]
        return _contient(vus, valeur), f"{script} : {cible} reçoit {vus}"
    return f


def compare(script, gauche=None, cle=None):
    """Littéraux comparés à `gauche` (un nom), à `x[cle]`, ou à n'importe quoi (gauche=None, cle=None)."""
    def f(src, valeur, cfg):
        vus = []
        for n in ast.walk(src.ast(script)):
            if not isinstance(n, ast.Compare):
                continue
            if gauche is not None and not (isinstance(n.left, ast.Name) and n.left.id == gauche):
                continue
            if cle is not None and not (isinstance(n.left, ast.Subscript) and _lit(n.left.slice) == cle):
                continue
            vus += [_lit(c) for c in [n.left] + n.comparators if _lit(c) is not None]
        return _contient(vus, valeur), f"{script} : comparaisons {vus}"
    return f


def tuple_litteral(script):
    """La valeur (liste) est un tuple littéral du script : `for h in (1, 3, 7, 30)`."""
    def f(src, valeur, cfg):
        vus = [_lit(n) for n in ast.walk(src.ast(script)) if isinstance(n, ast.Tuple)]
        return _contient([v for v in vus if v is not None], valeur), f"{script} : tuples littéraux {vus[:6]}..."
    return f


def litteral(script):
    """Faible : le nombre ou le texte figure quelque part dans le script (à réserver aux valeurs distinctives)."""
    def f(src, valeur, cfg):
        vus = [n.value for n in ast.walk(src.ast(script)) if isinstance(n, ast.Constant) and not isinstance(n.value, bool)]
        return _contient(vus, valeur), f"{script} : {valeur!r} n'apparaît pas"
    return f


def motif(script, fabrique):
    """Le code du script (réécrit par ast.unparse, donc sans effet de mise en page) contient ces fragments."""
    def f(src, valeur, cfg):
        code = ast.unparse(src.ast(script))
        manquants = [m for m in fabrique(cfg) if m not in code]
        return not manquants, f"{script} : fragments absents {manquants}"
    return f


def fr(x):
    """Nombre écrit comme dans les préenregistrements : 0,08 ; 90 ; 1,25."""
    return f"{x:g}".replace(".", ",")


def g(x):
    return f"{x:g}"


S26, S28, S32 = "pipeline/26_loi_precision.py", "pipeline/28_honnetete_incertitude.py", "pipeline/32_replication_loi.py"
S35, S36 = "pipeline/35_essai_images.py", "pipeline/36_test_images.py"
S18, S20, S29 = "pipeline/18_aveugle_O1.py", "pipeline/20_aveugle_O1bis.py", "pipeline/29_verite_independante.py"
PR_LOI = "prereg_loi_precision_2026-12-09.json"
PR_HON = "prereg_honnetete_2026-12-09.json"
PR_REP = "prereg_replication_loi_2026-12-09.json"
PR_IMG = "prereg_test_images_2026-12-09.json"


def _liste_fr(xs):
    return ", ".join(g(x) for x in xs[:-1]) + f" et {g(xs[-1])}"


# configs qui documentent des scripts scellés : clé -> contrôles (tous doivent passer)
CONTROLES = {
    "loi_precision": {
        "objets_apprentissage": [prereg(PR_LOI, "objets_apprentissage")],
        "objets_test": [prereg(PR_LOI, "objets_test")],
        "durees_nominales_j": [prereg(PR_LOI, "durees_nominales_j")],
        "classes_horizon_j": [prereg(PR_LOI, "classes_horizon_j")],
        "processus": [prereg(PR_LOI, "processus")],
        "criteres.objets_min_par_cellule": [prereg(PR_LOI, "criteres", "objets_min_par_cellule")],
        "criteres.part_cellules_min": [prereg(PR_LOI, "criteres", "part_cellules_min")],
        "eps_grille": [affecte(S26, "orbite.EPS"), affecte(S28, "orbite.EPS")],
        "duree_grille_max_j": [compare(S26, gauche="L")],
        "decalage_verite_j": [litteral(S26), prereg_texte(PR_LOI, "verite", motifs=lambda v: [f"{fr(v)} j"])],
        "facteur_tolerance": [argument(S26, "math.log10", 0), argument(S32, "math.log10", 0)],
        "plafond_erreur_arcsec": [argument(S32, "math.log10", 0)],
    },
    "honnetete": {
        "objets": [prereg(PR_HON, "objets")],
        "durees_j": [prereg(PR_HON, "durees_j")],
        "classes_horizon_j": [prereg(PR_HON, "classes_horizon_j")],
        "processus": [prereg(PR_HON, "processus")],
        "chi2_95_2ddl": [constante(S28, "CHI2_95"), prereg_texte(PR_HON, "mesure", motifs=lambda v: [fr(v)])],
        "eps_grille": [affecte(S28, "orbite.EPS")],
        "hypotheses.durees_evaluees_j": [prereg_texte(PR_HON, "hypotheses", "H1", motifs=lambda v: [f"{_liste_fr(v)} jours"]),
                                         prereg_texte(PR_HON, "hypotheses", "H2", motifs=lambda v: [f"{_liste_fr(v)} jours"])],
        "hypotheses.seuil_h1_pct": [prereg_texte(PR_HON, "hypotheses", "H1", motifs=lambda v: [f"< {v} %", f"{v} %"])],
        "hypotheses.plage_h2_pct": [prereg_texte(PR_HON, "hypotheses", "H2", motifs=lambda v: [f"[{v[0]} ; {v[1]}] %"])],
    },
    "replication": {
        "objets": [prereg(PR_REP, "objets")],
        "processus": [prereg(PR_REP, "processus")],
        "criteres.objets_min_par_cellule": [prereg(PR_REP, "criteres", "objets_min_par_cellule")],
        "criteres.part_cellules_min": [prereg(PR_REP, "criteres", "part_cellules_min")],
        "univers": [litteral(S32), prereg_texte(PR_REP, "regle_tirage", motifs=lambda v: [f"data/raw/{v}"])],
        "tirage.graine": [prereg_texte(PR_REP, "regle_tirage", motifs=lambda v: [f"graine {v}"])],
        "tirage.n": [prereg_texte(PR_REP, "regle_tirage", motifs=lambda v: [f"{v} tirés"])],
        "n_suivis_moins_31j": [prereg(PR_REP, "n_suivis_moins_31j")],
        "seuil_strate_jours": [compare(S32), prereg_texte(PR_REP, "objet", motifs=lambda v: [f"moins de {v} jours"])],
    },
    "cibles_aveugle": {
        "fenetres_j": [tuple_litteral(s) for s in (S18, S20, S29)],
        "horizons_cibles_j": [tuple_litteral(s) for s in (S18, S20, S29)],
        "marge_apres_fenetre_j": [motif(s, lambda c: [f"max(h, fen + {g(c['marge_apres_fenetre_j'])})"]) for s in (S18, S20, S29)],
        "facteur_horizon_max": [motif(s, lambda c: [f"t[0] + h * {g(c['facteur_horizon_max'])} + {g(c['marge_horizon_max_j'])}"])
                                for s in (S18, S20, S29)],
        "marge_horizon_max_j": [motif(s, lambda c: [f"t[0] + h * {g(c['facteur_horizon_max'])} + {g(c['marge_horizon_max_j'])}"])
                                for s in (S18, S20, S29)],
        "tolerance_jours": [compare(S29)],
    },
    "images_dev": {
        "champ.field": [compare(S35, cle="field")],
        "champ.ccdid": [compare(S35, cle="ccdid")],
        "champ.qid": [compare(S35, cle="qid")],
        "centre.ra": [constante(S35, "RA0")],
        "centre.dec": [constante(S35, "DE0")],
        "requete_poses.ra": [argument(S35, "I.poses", 0)],
        "requete_poses.dec": [argument(S35, "I.poses", 1)],
        "requete_poses.jd_min": [argument(S35, "I.poses", 2)],
        "requete_poses.jd_max": [argument(S35, "I.poses", 3)],
        "v_max": [constante(S35, "V_MAX")],
        "k_blocs": [constante(S35, "K")],
        "graine": [argument(S35, "np.random.default_rng", 0)],
        "detection.seuil_sigma": [argument(S35, "I.detecter", 2)],
        "detection.fraction_saturation": [litteral(S35)],
        "detection.echelle_pixel_arcsec": [litteral(S35)],
        "gaia.rayon_deg": [argument(S35, "I.gaia", 2)],
        "gaia.g_max": [argument(S35, "I.gaia", 3)],
        "appariement.calibration_arcsec": [argument(S35, "I.apparie", 4, occurrence=0)],
        "appariement.asteroide_arcsec": [argument(S35, "I.apparie", 4, occurrence=1)],
        "appariement.isolement_arcsec": [compare(S35)],
        "appariement.ambigu_arcsec": [compare(S35)],
        "skybot_rayon_deg": [argument(S35, "I.skybot", 3)],
        "degres_candidats": [tuple_litteral(S35)],
        "bord_px": [compare(S35)],
        "bootstrap": [argument(S35, "range", 0)],
    },
    "images_test": {
        **{f"regle.{k}": [prereg(PR_IMG, "regle", k)] for k in (
            "longitudes_ecliptiques", "jd_min", "jd_max", "seeing_max", "poses_max_par_nuit", "quadrants_nuits",
            "objets_min", "v_max", "graine")},
        "inflation_incertitude": [prereg(PR_IMG, "inflation_incertitude")],
        "hypotheses.erreur_med_max_arcsec": [prereg_texte(PR_IMG, "hypotheses", "H1", motifs=lambda v: [f"≤ {fr(v)}″"])],
        "hypotheses.p_wilcoxon_max": [prereg_texte(PR_IMG, "hypotheses", "H2", motifs=lambda v: [f"p < {fr(v)}"])],
        "hypotheses.rappel_min": [prereg_texte(PR_IMG, "hypotheses", "H3", motifs=lambda v: [f"au moins {fr(100 * v)} %"])],
        "hypotheses.z_sd_plage": [prereg_texte(PR_IMG, "hypotheses", "H4", motifs=lambda v: [f"[{fr(v[0])} ; {fr(v[1])}]"])],
        "pose.exptime_s": [compare(S36)],
        "pose.centre_px": [argument(S36, "w.all_pix2world", 0, apres=lambda v: v[0])],
        "pose.rayon_skybot_tirage_deg": [argument(S36, "I.skybot", 3)],
        "pose.rayon_skybot_deg": [argument(S36, "I.skybot", 3)],
        "quadrant_developpement_exclu": [tuple_litteral(S36)],
    },
}

# clés lues seulement par un script non scellé (37) : rien à comparer à un script scellé ni à un préenregistrement
LIBRES = {"images_test": ("verdict.",)}
# configs sans aucun script scellé derrière : elles pilotent un script non scellé, le schéma est leur seul garde
SANS_SCELLE = {"tournoi_images", "cross_contre_temps", "tournoi_orbites", "tournoi_lois", "orbite_pixels", "labo", "labo_images", "horizon_apophis", "integrateur", "croissance_chaos", "figure_loi"}
# scripts non scellés qui lisent leurs paramètres dans une config (et ne doivent plus les écrire en dur)
MIGRES = ("25_horizon_apophis", "27_figure_loi", "30_convergence_integrateur", "31_verdict_loi", "33_croissance_chaos",
          "34_labo_donnees", "37_verdict_images", "38_labo_images", "39_tournoi_images", "41_tournoi_lois", "42_orbite_depuis_pixels", "44_cross_contre_temps")


def feuilles(d, prefixe=""):
    """Chemins pointés de toutes les valeurs terminales (les listes sont des feuilles), sans 'source'."""
    for k, v in d.items():
        if k == "source" and not prefixe:
            continue
        if isinstance(v, dict):
            yield from feuilles(v, f"{prefixe}{k}.")
        else:
            yield f"{prefixe}{k}"


def valeur(cfg, chemin):
    for c in chemin.split("."):
        cfg = cfg[c]
    return cfg


def echecs(nom, src, cfg=None):
    """Liste des contrôles de la config `nom` qui ne passent pas."""
    cfg = cfg if cfg is not None else config.charge(nom)
    mauvais = []
    for cle, controles in CONTROLES[nom].items():
        for ctrl in controles:
            ok, detail = ctrl(src, valeur(cfg, cle), cfg)
            if not ok:
                mauvais.append(f"{nom}.{cle} = {valeur(cfg, cle)!r} ≠ {detail}")
    return mauvais


# ---------------------------------------------------------------------------------------------------------------
# Tests


@pytest.mark.parametrize("nom", sorted(CONTROLES))
def test_config_dit_la_meme_chose_que_le_script_et_le_prereg(nom):
    assert echecs(nom, Source()) == []


@pytest.mark.parametrize("nom", sorted(CONTROLES))
def test_aucune_cle_sans_controle(nom):
    """Chaque valeur d'une config scellée est soit contrôlée, soit déclarée libre : rien ne dérive en silence."""
    cfg = config.charge(nom)
    libres = LIBRES.get(nom, ())
    sans = [k for k in feuilles(cfg) if k not in CONTROLES[nom] and not k.startswith(libres)]
    assert sans == [], f"{nom} : clés ni contrôlées ni déclarées libres : {sans}"
    inconnues = [k for k in CONTROLES[nom] if k not in set(feuilles(cfg))]
    assert inconnues == [], f"{nom} : contrôles sur des clés absentes de la config : {inconnues}"


def test_le_controle_mord():
    """Un écart d'un seul côté suffit à faire échouer : config, préenregistrement et script, sur des copies en mémoire."""
    src = Source()
    # 1. la config dérive
    cfg = config.charge("images_dev")
    cfg["gaia"]["g_max"] = 20.0
    assert echecs("images_dev", src, cfg), "une config modifiée doit être vue"
    cfg = config.charge("loi_precision")
    cfg["classes_horizon_j"][1][1] = 8
    assert echecs("loi_precision", src, cfg), "une classe d'horizon modifiée doit être vue"
    cfg = config.charge("cibles_aveugle")
    cfg["facteur_horizon_max"] = 2.0
    assert echecs("cibles_aveugle", src, cfg), "une règle de cibles modifiée doit être vue"
    # 2. le préenregistrement dérive (copie en mémoire, le registre n'est jamais écrit)
    pr = json.loads((REGISTRY / PR_IMG).read_text(encoding="utf-8"))
    pr["inflation_incertitude"] = 1.6
    assert echecs("images_test", Source(registre={PR_IMG: pr})), "un préenregistrement modifié doit être vu"
    pr = json.loads((REGISTRY / PR_HON).read_text(encoding="utf-8"))
    pr["hypotheses"]["H1"] = pr["hypotheses"]["H1"].replace("85 %", "80 %")
    assert echecs("honnetete", Source(registre={PR_HON: pr})), "un texte d'hypothèse modifié doit être vu"
    # 3. le script dérive (copie en mémoire)
    texte = (RACINE / S35).read_text(encoding="utf-8")
    assert "I.detecter(img.astype(float), h['SEEING'] / 1.012, 4.5," in texte
    modifie = texte.replace("h['SEEING'] / 1.012, 4.5,", "h['SEEING'] / 1.012, 5.0,")
    assert echecs("images_dev", Source(scripts={S35: modifie})), "un script modifié doit être vu"
    texte = (RACINE / S29).read_text(encoding="utf-8")
    modifie = texte.replace("for h in (1, 3, 7, 30):", "for h in (1, 3, 7, 28):")
    assert modifie != texte and echecs("cibles_aveugle", Source(scripts={S29: modifie}))
    texte = (RACINE / S28).read_text(encoding="utf-8")
    modifie = texte.replace("CHI2_95 = 5.991", "CHI2_95 = 5.99")
    assert modifie != texte and echecs("honnetete", Source(scripts={S28: modifie}))


# --- cohérence entre configs et avec le registre

def test_les_deux_chaines_images_parlent_du_meme_champ():
    dev, test = config.charge("images_dev"), config.charge("images_test")
    assert test["quadrant_developpement_exclu"] == [dev["champ"][k] for k in ("field", "ccdid", "qid")]
    assert test["pose"]["rayon_skybot_deg"] == dev["skybot_rayon_deg"]
    assert test["regle"]["v_max"] == dev["v_max"]


def test_le_candidat_retenu_du_tournoi_est_la_chaine_de_developpement():
    tournoi, dev = config.charge("tournoi_images"), config.charge("images_dev")
    retenus = [d for d in tournoi["detecteurs"] if "(retenu)" in d["nom"]]
    assert len(retenus) == 1 and retenus[0]["moteur"] == "filtre"
    assert retenus[0]["seuil"] == dev["detection"]["seuil_sigma"]
    assert tournoi["calibration"]["degres"] == dev["degres_candidats"]
    assert tournoi["calibration"]["plis"] == dev["k_blocs"]


def test_objets_coherents():
    loi, hon, rep = config.charge("loi_precision"), config.charge("honnetete"), config.charge("replication")
    app, tst = loi["objets_apprentissage"], loi["objets_test"]
    assert len(app) == 60 and len(tst) == 20 and not set(app) & set(tst)
    assert hon["objets"] == app + tst, "l'honnêteté porte sur les 80 de l'univers de la loi"
    assert len(rep["objets"]) == rep["tirage"]["n"] and not set(rep["objets"]) & set(app + tst)
    assert hon["classes_horizon_j"] == loi["classes_horizon_j"]


def test_la_figure_suit_les_classes_de_la_loi():
    fig, loi = config.charge("figure_loi"), config.charge("loi_precision")
    assert [c["h_lo"] for c in fig["classes"]] == [b[0] for b in loi["classes_horizon_j"]]
    assert fig["reperes"][0]["valeur"] == loi["plafond_erreur_arcsec"]


def test_plancher_de_bruit_arrondi_du_registre():
    v2 = json.loads((REGISTRY / "loi_precision_v2_scellee_2026-12-09.json").read_text(encoding="utf-8"))
    assert config.charge("croissance_chaos")["plancher_bruit_arcsec"] == round(10 ** v2["coefficients"]["log10_plancher"], 2)


def test_labo_et_cibles_aveugle_ne_se_dupliquent_pas():
    # la règle des cibles n'existe qu'une fois : le labo la lit dans cibles_aveugle, il n'en porte pas de copie
    assert not {"fenetres_j", "horizons_cibles_j"} & set(config.charge("labo"))


# --- schéma et chargeur

def test_chaque_schema_a_son_fichier_et_inversement():
    fichiers = {f.stem for f in config.CONFIGS.glob("*.json")}
    assert fichiers == set(config.SCHEMAS), f"configs sans schéma ou schémas sans fichier : {fichiers ^ set(config.SCHEMAS)}"


@pytest.mark.parametrize("nom", config.noms())
def test_config_valide_et_sourcee(nom):
    cfg = config.charge(nom)
    assert cfg["source"].strip()
    for script in re.findall(r"pipeline/\d\d_\w+\.py", cfg["source"]):
        assert (RACINE / script).exists(), f"{nom} cite {script}, qui n'existe pas"
    assert re.fullmatch(r"[0-9a-f]{64}", config.empreinte(nom))


def test_configs_avec_script_scelle_ou_declarees_sans():
    assert set(CONTROLES) | SANS_SCELLE == set(config.SCHEMAS)
    assert not set(CONTROLES) & SANS_SCELLE


@pytest.mark.parametrize("script", MIGRES)
def test_scripts_migres_lisent_leur_config(script):
    texte = (RACINE / "pipeline" / f"{script}.py").read_text(encoding="utf-8")
    appels = re.findall(r"config\.charge\('(\w+)'\)", texte)
    assert appels, f"{script} ne lit aucune config"
    assert set(appels) <= set(config.SCHEMAS)


def test_empreinte_suit_le_contenu(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "CONFIGS", tmp_path)
    (tmp_path / "croissance_chaos.json").write_text((RACINE / "configs" / "croissance_chaos.json").read_text(encoding="utf-8"))
    a = config.empreinte("croissance_chaos")
    (tmp_path / "croissance_chaos.json").write_text((RACINE / "configs" / "croissance_chaos.json").read_text(encoding="utf-8") + " ")
    assert config.empreinte("croissance_chaos") != a


def _ecrit(tmp_path, monkeypatch, nom, cfg):
    monkeypatch.setattr(config, "CONFIGS", tmp_path)
    (tmp_path / f"{nom}.json").write_text(json.dumps(cfg), encoding="utf-8")


def _valide(nom="croissance_chaos"):
    return json.loads((RACINE / "configs" / f"{nom}.json").read_text(encoding="utf-8"))


def test_erreur_clef_manquante(tmp_path, monkeypatch):
    cfg = _valide(); del cfg["plancher_bruit_arcsec"]
    _ecrit(tmp_path, monkeypatch, "croissance_chaos", cfg)
    with pytest.raises(config.ConfigErreur, match=r"croissance_chaos\.json.*clé manquante.*plancher_bruit_arcsec"):
        config.charge("croissance_chaos")


def test_erreur_mauvais_type(tmp_path, monkeypatch):
    cfg = _valide(); cfg["classes_min"] = "trois"
    _ecrit(tmp_path, monkeypatch, "croissance_chaos", cfg)
    with pytest.raises(config.ConfigErreur, match=r"classes_min : int attendu, str trouvé"):
        config.charge("croissance_chaos")


def test_erreur_bool_n_est_pas_un_nombre(tmp_path, monkeypatch):
    cfg = _valide(); cfg["classes_min"] = True
    _ecrit(tmp_path, monkeypatch, "croissance_chaos", cfg)
    with pytest.raises(config.ConfigErreur, match="int attendu, bool trouvé"):
        config.charge("croissance_chaos")


def test_erreur_cle_inconnue_et_imbriquee(tmp_path, monkeypatch):
    cfg = _valide("labo"); cfg["balayage"]["grille1"] = [36]
    _ecrit(tmp_path, monkeypatch, "labo", cfg)
    with pytest.raises(config.ConfigErreur, match=r"balayage\.grille1 : liste de 2 éléments"):
        config.charge("labo")
    cfg = _valide("labo"); cfg["inconnue"] = 1
    _ecrit(tmp_path, monkeypatch, "labo", cfg)
    with pytest.raises(config.ConfigErreur, match=r"clé inconnue \['inconnue'\]"):
        config.charge("labo")


def test_int_accepte_pour_float(tmp_path, monkeypatch):
    cfg = _valide(); cfg["plancher_bruit_arcsec"] = 1
    _ecrit(tmp_path, monkeypatch, "croissance_chaos", cfg)
    assert config.charge("croissance_chaos")["plancher_bruit_arcsec"] == 1


def test_erreur_nom_inconnu_fichier_absent_json_casse(tmp_path, monkeypatch):
    with pytest.raises(config.ConfigErreur, match="config inconnue"):
        config.charge("nexiste_pas")
    monkeypatch.setattr(config, "CONFIGS", tmp_path)
    with pytest.raises(config.ConfigErreur, match="n'existe pas"):
        config.charge("labo")
    (tmp_path / "labo.json").write_text("{ pas du json", encoding="utf-8")
    with pytest.raises(config.ConfigErreur, match="JSON illisible"):
        config.charge("labo")
