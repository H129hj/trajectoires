# Architecture

Quatre vues, du plus large au plus fin, selon le modèle C4 de Simon Brown, puis l'arborescence, le protocole et la configuration. Les schémas sont en Mermaid : GitHub les dessine directement. Propriétaire : Hugo (architecte).

1. Contexte : le système, ses utilisateurs, ses sources externes.
2. Conteneurs : les grandes briques du dépôt et ce qui circule entre elles.
3. Composants : les modules du paquet `trajectoires` et leurs dépendances réelles.
4. Arborescence : où vit chaque chose, et dans quel sens les données coulent.
5. Protocole : comment un résultat est scellé avant d'être calculé.
6. Configuration : où vivent les paramètres des expériences et comment une configuration est scellée.

## 1. Contexte

```mermaid
flowchart LR
    equipe["👥 Équipe projet<br/><i>Hugo, Nohan, Mahmoud, Dimitri</i><br/>lance le pipeline, lit les résultats"]
    jury["🎓 Jury et lecteurs<br/>lisent le rapport, rejouent les calculs"]

    subgraph sys ["Système Trajectoires"]
        core["🛰️ Trajectoires<br/>prédit la position d'un corps vu une seule nuit,<br/>avec une incertitude calibrée"]
    end

    mpc[("Minor Planet Center<br/>astrométrie brute<br/><i>API get-obs, HTTPS/JSON</i>")]
    jpl[("JPL / NASA<br/>éphémérides DE440s, SBDB, Horizons<br/><i>HTTPS</i>")]
    gh["GitHub<br/>dépôt, tags horodatés, CI"]

    equipe -->|"make, git"| core
    jury -->|"lit, rejoue"| core
    core -->|"télécharge les observations"| mpc
    core -->|"positions des planètes ;<br/>comparaison seulement"| jpl
    core -->|"push, tags"| gh

    classDef personne fill:#1f4e79,stroke:#0b2a45,color:#ffffff
    classDef systeme fill:#2a78d6,stroke:#164a8a,color:#ffffff
    classDef externe fill:#6b6b6b,stroke:#3d3d3d,color:#ffffff
    class equipe,jury personne
    class core systeme
    class mpc,jpl,gh externe
```

Le JPL ne sert jamais d'entrée au calcul d'orbite (D-01) : seulement les positions des planètes, puis la comparaison finale.

## 2. Conteneurs

```mermaid
flowchart LR
    subgraph entrees ["① Données d'entrée"]
        direction TB
        raw[("data/raw<br/>MPC, JPL bruts<br/><i>jamais retouchés</i>")]
        ext[("data/external<br/>DE440s, 31 Mo<br/><i>hors dépôt</i>")]
    end

    subgraph calcul ["② Calcul"]
        direction TB
        pkg["src/trajectoires<br/><b>paquet Python</b><br/>moteur d'orbite, méthodes"]
        pipe["pipeline/<br/><b>étapes 00 à 24</b><br/>lancées par make"]
        pkg -->|"importé par"| pipe
    end

    subgraph sorties ["③ Sorties"]
        direction TB
        interim[("data/interim<br/>nuages .npy")]
        proc[("data/processed<br/>états d'Apophis")]
        res[("results/<br/>JSON, logs, figures")]
        reg[("registry/<br/><b>sceaux SHA-256</b><br/><i>écrits une fois</i>")]
    end

    subgraph lecture ["④ Lecture et contrôle"]
        direction TB
        docs["docs/<br/>rapport, décisions, audit"]
        tests["tests/<br/>25 tests"]
        ci["CI GitHub Actions"]
        ci -->|"lance"| tests
    end

    raw --> pipe
    ext --> pkg
    pipe --> interim
    pipe --> proc
    pipe --> res
    pipe -->|"une seule fois"| reg
    res --> docs
    reg --> docs
    tests -.->|"vérifie les empreintes"| reg

    classDef donnees fill:#e8eef7,stroke:#2a78d6,color:#10233d
    classDef code fill:#2a78d6,stroke:#164a8a,color:#ffffff
    classDef scelle fill:#fa7319,stroke:#a84807,color:#ffffff
    classDef ctrl fill:#1fc16b,stroke:#0f7040,color:#08301b
    class raw,ext,interim,proc,res donnees
    class pkg,pipe code
    class reg scelle
    class tests,ci,docs ctrl
```

## 3. Composants du paquet `trajectoires`

Dépendances lues dans les `import` du code.

```mermaid
flowchart TB
    chemins["<b>chemins</b><br/>racine, data, results, registry"]
    orbite["<b>orbite</b><br/>temps UTC→TT, stations, lumière,<br/>12 corps + relativité, intégration DOP853"]
    ajuste["<b>ajuste</b><br/>moindres carrés robustes<br/>(Apophis)"]
    yark["<b>yarkovsky</b><br/>7e paramètre A2/r²,<br/>ajustement et prédiction"]
    cn["<b>corps_neuf</b> 🔒<br/>attribuable, région admissible,<br/>grille, rang de la vérité"]
    cn2["<b>corps_neuf_it2</b><br/>itération 2 (MCMC), archivée"]
    cn5["<b>corps_neuf5</b><br/>itération 5 : biais par<br/>station et par nuit"]
    ini["<b>initial</b><br/>orbite de départ par Gauss,<br/>téléchargement MPC sûr"]
    cfg["<b>config</b><br/>charge et vérifie configs/*.json,<br/>empreinte à sceller"]

    orbite --> chemins
    ajuste --> orbite
    ajuste --> chemins
    yark --> orbite
    cn --> orbite
    cn --> chemins
    cn2 --> orbite
    cn5 --> cn
    cn5 --> orbite
    ini --> orbite
    ini --> yark
    cfg --> chemins

    deps[["numpy · scipy · jplephem · sympy"]]
    orbite -.-> deps
    yark -.-> deps

    classDef base fill:#e8eef7,stroke:#2a78d6,color:#10233d
    classDef moteur fill:#2a78d6,stroke:#164a8a,color:#ffffff
    classDef methode fill:#1f4e79,stroke:#0b2a45,color:#ffffff
    classDef gele fill:#fa7319,stroke:#a84807,color:#ffffff
    classDef lib fill:#6b6b6b,stroke:#3d3d3d,color:#ffffff
    class chemins,cfg base
    class orbite moteur
    class ajuste,yark,cn2,cn5,ini methode
    class cn gele
    class deps lib
```

🔒 `corps_neuf` est gelé par l'empreinte du préenregistrement de l'itération 4 : tout changement ira dans un module neuf.

Qui utilise quoi dans `pipeline/` :

| Module | Étapes qui l'importent |
| --- | --- |
| `orbite` | presque toutes |
| `ajuste` | 01, 02, 12, 15 à 17, 21, 23, audit |
| `yarkovsky` | 12, 15 à 17, 21, 23 |
| `corps_neuf` | 03 à 11, 14, 18, 19, 20 |
| `corps_neuf5` | 19, 20 |

## 4. Arborescence

```mermaid
mindmap
  root((trajectoires/))
    data/
      raw/ : mesures brutes MPC et JPL
      external/ : DE440s, hors dépôt
      interim/ : nuages .npy
      processed/ : états d'Apophis
    configs/
      un JSON par expérience
    src/trajectoires/
      chemins · config · orbite
      ajuste · yarkovsky
      corps_neuf 🔒 · corps_neuf5
    pipeline/
      00-02 EDA et Apophis
      03-08, 14, 19 bancs
      09-11, 22 maths
      12, 15-17, 21, 23 Yarkovsky
      18, 20, 24 aveugle et verdicts
      audit/ · exploratoire/
    results/
      eda/ : 16 figures
      résultats JSON et logs
    registry/
      prereg_*
      verdict_*
      additif_*
      sceau 2029
    docs/
      rapport · pipeline · architecture
      décisions · découvertes · audit
      gestion de projet · preuve E6
    tests/ et .github/
```

```
trajectoires/
├── data/
│   ├── raw/            mesures brutes MPC et JPL, jamais retouchées (fiche : data/README.md)
│   ├── external/       éphémérides DE440s, hors dépôt (make data)
│   ├── interim/        nuages de points .npy, hors dépôt, régénérables
│   └── processed/      états ajustés d'Apophis
├── configs/            paramètres de chaque expérience, un JSON par expérience (README.md)
├── src/trajectoires/   paquet installable (pip install -e .)
├── pipeline/           étapes 00 à 24, audit/, exploratoire/
├── results/            toutes les sorties (JSON, logs, figures de l'EDA)
├── registry/           préenregistrements, verdicts, additifs, sceau 2029 (SHA-256, écrits une fois)
├── tests/              unitaires, empreintes du registre, régressions
├── docs/               rapport, pipeline, architecture, décisions, découvertes, audit, gestion de projet
├── .github/            CI, modèles de PR et d'issue
├── Makefile            une cible par étape (make help)
├── pyproject.toml      paquet et dépendances
└── CONTRIBUTING.md     workflow git d'équipe
```

## 5. Protocole : sceller avant de calculer

```mermaid
sequenceDiagram
    autonumber
    participant E as Équipe
    participant R as registry/
    participant G as Git et GitHub
    participant P as pipeline/
    participant V as 24_verdicts.py

    E->>R: écrit critères, tirage et empreintes du code (prereg_*)
    R->>G: commit et tag (prereg-*), poussé : date externe
    E->>P: lance le test (18 ou 20)
    P->>P: vérifie les empreintes du code gelé, sinon refuse
    P-->>E: résultats bruts (results/)
    Note over V: règle de lecture commitée AVANT les résultats
    E->>V: calcule le verdict
    V->>R: verdict_* scellé, jamais réécrit
    R->>G: commit et tag (verdict-*)
    Note over R: une correction ultérieure = additif daté,<br/>le sceau d'origine reste
```

## 6. Configuration

Un paramètre d'expérience (liste d'objets, champ ZTF, seuil, graine, durée L, classe d'horizon, rayon de recherche,
facteur d'inflation) n'est jamais écrit en dur dans un script neuf : il vit dans `configs/<expérience>.json`, avec un
champ `"source"` qui dit d'où viennent les valeurs. `trajectoires.config` fait le travail :

| Appel | Rôle |
| --- | --- |
| `config.charge(nom)` | lit `configs/<nom>.json`, vérifie les clés et les types contre le schéma (`config.SCHEMAS`), rend un dict ; erreur claire (`ConfigErreur`) si une clé manque, est inconnue ou a le mauvais type |
| `config.empreinte(nom)` | sha256 du fichier, à écrire dans un préenregistrement pour sceller la configuration au même titre que les scripts |

Deux régimes, selon que le script est scellé ou non :

- **Script non scellé** (25, 27, 30, 31, 33, 34, 37, 38, 39) : il lit ses paramètres avec `config.charge(...)`. Changer
  une valeur se fait dans le JSON, sans toucher au code.
- **Script scellé** (14, 18 à 21, 23, 24, 26, 28, 32, 35, 36, `audit/`, et 29, qui contrôle sa propre empreinte) : il ne
  change pas d'un octet (`tests/test_gel.py`), donc ses paramètres restent écrits dedans. Sa config le documente, et
  `tests/test_configs.py` compare chaque valeur, sans exécuter le script, au préenregistrement de `registry/` et au code
  du script lu comme arbre syntaxique. Il échoue si la config, le préenregistrement ou le script dérive.

Une même valeur n'a qu'une demeure : la chaîne image est décrite une fois (`images_dev`), lue par le labo (38) et le
tournoi (39) ; la règle des cibles à l'aveugle une fois (`cibles_aveugle`), lue par le labo (34). Liste des configs :
`configs/README.md`.
