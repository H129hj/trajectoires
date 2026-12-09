"""Configuration des expériences : un fichier JSON par expérience dans configs/, lu et vérifié ici.

    from trajectoires import config
    cfg = config.charge("horizon_apophis")      # dict, ou erreur claire si une clé manque ou a le mauvais type
    config.empreinte("horizon_apophis")         # sha256 du fichier, à sceller dans un préenregistrement

Règle : un paramètre d'expérience (liste d'objets, champ, seuil, graine, durée, classe d'horizon, rayon de recherche,
facteur d'inflation...) vit dans une config, jamais en dur dans un script neuf. Les scripts déjà scellés ne changent
pas ; leur config les documente et tests/test_configs.py vérifie qu'elle dit la même chose qu'eux et que leur
préenregistrement.

Schéma : un dict Python par config. Une valeur du schéma est
    un type (str, int, float, bool)  : un int est accepté là où un float est attendu, jamais un bool ;
    un dict                          : mêmes clés exactement (clé manquante ou inconnue = erreur) ;
    {"*": schéma}                    : n'importe quelles clés, toutes de ce schéma ;
    [schéma]                         : liste non vide dont chaque élément suit ce schéma ;
    (schéma, schéma, ...)            : liste de cette longueur, élément par élément.
Toute config porte un champ "source" (str) : d'où viennent ses valeurs.
"""
import hashlib
import json

from .chemins import CONFIGS

_PAIRE = (float, float)                     # une classe d'horizon [bas, haut], en jours
_CLASSES = [_PAIRE]
_CRITERES = {"objets_min_par_cellule": int, "part_cellules_min": float}

SCHEMAS = {
    "cross_contre_temps": {
        "source": str, "graine": int, "plis": int, "jd_debut_annee": float, "origines_quantiles": [float],
        "pas_quantile": float, "duree_courte_max_j": float, "duree_longue_min_j": float, "phase_apprentissage_v2": str, "bootstrap_tirages": int,
    },
    "tournoi_orbites": {
        "source": str, "objet": str, "prereg_objets": str, "objets": dict, "processus": int, "graine": str,
        "sigma_plancher_arcsec": float, "tache_A": dict, "tache_B": dict, "statistiques": dict,
        "regle_gagnant": {"A": str, "B": str}, "ablation": dict,
    },
    "orbite_pixels": {
        "source": str, "objet": str, "nom": str, "jd_debut": float, "jd_fin": float, "duree_ajustement_j": float,
        "decoupe_arcsec": int, "rayon_gaia_deg": float, "g_max_gaia": float, "seuil_detection": float,
        "rayon_appariement_arcsec": float, "seeing_max": float, "marge_profondeur_mag": float, "degres_calibration": [int],
        "plis": int, "graine": int, "base_mpc": bool,
    },
    "tournoi_lois": {
        "source": str, "plis": int, "graine": int, "bootstrap": int, "phases": [str],
        "nuit_ecart_j": float, "gbm": {"max_iter": int, "learning_rate": float, "max_leaf_nodes": int, "min_samples_leaf": int},
    },
    "loi_precision": {
        "source": str,
        "objets_apprentissage": [str], "objets_test": [str],
        "durees_nominales_j": [float], "classes_horizon_j": _CLASSES, "processus": int,
        "criteres": _CRITERES,
        "eps_grille": float, "duree_grille_max_j": float, "decalage_verite_j": float,
        "facteur_tolerance": int, "plafond_erreur_arcsec": float,
    },
    "honnetete": {
        "source": str,
        "objets": [str], "durees_j": [float], "classes_horizon_j": _CLASSES, "processus": int,
        "chi2_95_2ddl": float, "eps_grille": float,
        "hypotheses": {"durees_evaluees_j": [int], "seuil_h1_pct": int, "plage_h2_pct": (int, int)},
    },
    "replication": {
        "source": str,
        "objets": [str], "processus": int, "criteres": _CRITERES,
        "univers": str, "tirage": {"graine": int, "n": int},
        "n_suivis_moins_31j": int, "seuil_strate_jours": int,
    },
    "cibles_aveugle": {
        "source": str,
        "fenetres_j": [float], "horizons_cibles_j": [float],
        "marge_apres_fenetre_j": float, "facteur_horizon_max": float, "marge_horizon_max_j": float,
        "tolerance_jours": float,
    },
    "images_dev": {
        "source": str,
        "champ": {"field": str, "ccdid": str, "qid": str},
        "centre": {"ra": float, "dec": float},
        "requete_poses": {"ra": float, "dec": float, "jd_min": float, "jd_max": float},
        "v_max": float, "k_blocs": int, "graine": int,
        "detection": {"seuil_sigma": float, "fraction_saturation": float, "echelle_pixel_arcsec": float},
        "gaia": {"rayon_deg": float, "g_max": float},
        "appariement": {"calibration_arcsec": float, "asteroide_arcsec": float, "isolement_arcsec": float,
                        "ambigu_arcsec": float},
        "skybot_rayon_deg": float, "degres_candidats": [int], "bord_px": int, "bootstrap": int,
    },
    "images_test": {
        "source": str,
        "regle": {"longitudes_ecliptiques": [int], "jd_min": float, "jd_max": float, "seeing_max": float,
                  "poses_max_par_nuit": int, "quadrants_nuits": int, "objets_min": int, "v_max": float, "graine": int},
        "inflation_incertitude": float,
        "hypotheses": {"erreur_med_max_arcsec": float, "p_wilcoxon_max": float, "rappel_min": float,
                       "z_sd_plage": (float, float)},
        "pose": {"exptime_s": float, "centre_px": (float, float), "rayon_skybot_tirage_deg": float,
                 "rayon_skybot_deg": float},
        "quadrant_developpement_exclu": (str, str, str),
        "verdict": {"bootstrap": int, "graine_bootstrap": int, "paires_min_wilcoxon": int},
    },
    "tournoi_images": {
        "source": str,
        "graine": int,
        "detecteurs": [{"nom": str, "moteur": str, "seuil": float, "noyau": str}],
        "completude": {"magnitudes": [int], "rayon_px": float, "asteroide_px": float, "gaia_g_max": float,
                       "marge_bord_px": int},
        "centroides": {"barycentre_demi_px": int, "gauss_demi_px": int, "rejet_px": float, "degre_calibration": int},
        "calibration": {"plis": int, "degres": [int], "etoiles_brillantes_g_max": float},
    },
    "labo": {
        "source": str,
        "objets": [str],
        "eps_grille": float,
        "nettoyage": {"doublon_s": float, "doublon_arcsec": float},
        "fenetre": {"mesures_min": int, "echantillon_fibre": int, "echantillon_ciel": int, "graine_fibre": int,
                    "graine_ciel": int, "rtol": float},
        "balayage": {"sigma0": float, "grille1": (int, int), "grille2": (int, int), "iters": int, "ess_min": int,
                     "zooms_max": int, "rho_min": float, "rho_max": float, "rdot_max": float, "seuil_logw": float},
        "ajustement": {"L_j": float, "mesures_min": int, "arc_min_j": float, "seuil_chi_sigma": float},
    },
    "labo_images": {
        "source": str,
        "demi_vignette_px": int, "percentiles_vignette": (float, float), "gamma_vignette": float,
        "gaia_g_max_completude": float,
        "magnitudes": {"min": float, "max": float, "pas": float},
        "rayon_completude_px": float, "marge_bord_px": int, "seuils_detection": [float],
        "residus_calibration": {"cases": int, "largeur_px": int, "hauteur_px": int, "n_min": int},
    },
    "horizon_apophis": {
        "source": str,
        "etat": str, "iters_ajuste7": int, "n_tirages": int, "graine": int,
        "dates": {"*": float},
        "amplification": {"avant": str, "apres": str, "seuil": int},
    },
    "integrateur": {
        "source": str,
        "etat": str, "dates": {"*": float}, "rtol_projet": float, "rtol_strict": float,
        "criteres": {"ecart_km_max": float, "ecart_arcsec_max": float},
    },
    "croissance_chaos": {
        "source": str,
        "phases": [str], "methode": str, "plancher_bruit_arcsec": float, "facteur_plancher": int,
        "classes_min": int,
    },
    "figure_loi": {
        "source": str,
        "classes": [{"h_lo": float, "h_repr": float, "nom": str, "couleur": str}],
        "arc_j": {"min": float, "max": float, "n": int}, "x_reperes_j": float,
        "reperes": [{"valeur": float, "texte": str}],
        "figure": {"largeur": float, "hauteur": float, "dpi": int},
    },
}


class ConfigErreur(ValueError):
    """Une config est absente, illisible ou ne suit pas son schéma."""


def _decrit(v):
    return type(v).__name__


def _verifie(valeur, schema, chemin):
    """Lève ConfigErreur au premier écart ; chemin dit où (ex. 'balayage.grille1[0]')."""
    if isinstance(schema, type):
        if schema is float:
            ok = isinstance(valeur, (int, float)) and not isinstance(valeur, bool)
        elif schema is int:
            ok = isinstance(valeur, int) and not isinstance(valeur, bool)
        else:
            ok = isinstance(valeur, schema)
        if not ok:
            raise ConfigErreur(f"{chemin} : {schema.__name__} attendu, {_decrit(valeur)} trouvé ({valeur!r})")
    elif isinstance(schema, dict):
        if not isinstance(valeur, dict):
            raise ConfigErreur(f"{chemin} : objet attendu, {_decrit(valeur)} trouvé")
        if set(schema) == {"*"}:
            for k, v in valeur.items():
                _verifie(v, schema["*"], f"{chemin}.{k}")
            if not valeur:
                raise ConfigErreur(f"{chemin} : objet vide")
            return
        manquantes = [k for k in schema if k not in valeur]
        inconnues = [k for k in valeur if k not in schema]
        if manquantes:
            raise ConfigErreur(f"{chemin or 'config'} : clé manquante {manquantes}")
        if inconnues:
            raise ConfigErreur(f"{chemin or 'config'} : clé inconnue {inconnues} (schéma dans trajectoires/config.py)")
        for k, s in schema.items():
            _verifie(valeur[k], s, f"{chemin}.{k}" if chemin else k)
    elif isinstance(schema, list):
        if not isinstance(valeur, list) or not valeur:
            raise ConfigErreur(f"{chemin} : liste non vide attendue, {_decrit(valeur)} trouvé")
        for i, v in enumerate(valeur):
            _verifie(v, schema[0], f"{chemin}[{i}]")
    elif isinstance(schema, tuple):
        if not isinstance(valeur, list) or len(valeur) != len(schema):
            raise ConfigErreur(f"{chemin} : liste de {len(schema)} éléments attendue, trouvé {valeur!r}")
        for i, (v, s) in enumerate(zip(valeur, schema)):
            _verifie(v, s, f"{chemin}[{i}]")
    else:  # pragma: no cover - un schéma mal écrit est une erreur de programmation
        raise TypeError(f"schéma illisible en {chemin} : {schema!r}")


def chemin(nom):
    """Chemin du fichier configs/<nom>.json."""
    return CONFIGS / f"{nom}.json"


def noms():
    """Noms de toutes les configs qui ont un schéma."""
    return sorted(SCHEMAS)


def charge(nom):
    """Lit configs/<nom>.json, vérifie le schéma, rend le dict. Chaque appel relit le fichier (rien n'est partagé)."""
    if nom not in SCHEMAS:
        raise ConfigErreur(f"config inconnue {nom!r} ; schémas connus : {noms()}")
    f = chemin(nom)
    if not f.exists():
        raise ConfigErreur(f"{f} n'existe pas")
    try:
        cfg = json.loads(f.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        raise ConfigErreur(f"{f.name} : JSON illisible ({e})") from e
    try:
        _verifie(cfg, SCHEMAS[nom], "")
    except ConfigErreur as e:
        raise ConfigErreur(f"{f.name} : {e}") from None
    return cfg


def empreinte(nom):
    """sha256 du fichier configs/<nom>.json, octet pour octet : c'est elle qu'un préenregistrement scelle."""
    return hashlib.sha256(chemin(nom).read_bytes()).hexdigest()


if __name__ == "__main__":  # python -m trajectoires.config : empreintes de toutes les configs, à copier dans un préenregistrement
    for n in noms():
        charge(n)
        print(f"{empreinte(n)}  configs/{n}.json")
