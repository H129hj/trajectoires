# Dossier du jury : rend lisibles sur GitHub les fiches de preuve du Laboratoire (une par graphique, tableau, chiffre et
# notion), le glossaire par thèmes et le registre des écarts relevés par la contre-vérification.
# Entrées : docs/dossier-jury/donnees/{fiches,glossaire,corrections}.json (écrites par des agents de vérification en
# lecture seule, relues et fusionnées par l'orchestratrice). Sorties : docs/dossier-jury/*.md. Commande : make jury
import json
from collections import defaultdict
from trajectoires.chemins import RACINE

D = RACINE / 'docs' / 'dossier-jury'
F = json.load(open(D / 'donnees' / 'fiches.json')); G = json.load(open(D / 'donnees' / 'glossaire.json'))
C = json.load(open(D / 'donnees' / 'corrections.json'))
CHAP = {1: 'Accueil : la question et la réponse en bref', 2: 'Les données et leur nettoyage', 3: 'Une seule nuit : la direction, pas la distance',
        4: 'Plusieurs nuits : l’orbite se précise', 5: 'La loi de précision : de combien on se trompe', 6: 'Nos mesures sur les images',
        7: 'Des pixels à l’orbite', 8: 'Bien tester : validation croisée contre validation dans le temps'}
cell = lambda s: str(s if s is not None else '').replace('|', '\\|').replace('\n', ' ')
liste = lambda xs: '\n'.join(f'- {x}' for x in xs) if xs else '- (rien)'


def fiche(f):
    a, p, fo = f.get('algorithme') or {}, f.get('preuve') or {}, f.get('formule') or {}
    out = [f"### {f['element']}", '', f"*{cell(f.get('ou_dans_la_page'))}* · identifiant `{f['id']}`", '',
           f"**En une phrase.** {f.get('en_une_phrase', '')}", '', f"**Ce qui est calculé.** {f.get('ce_qui_est_calcule', '')}", '']
    if fo.get('ecrite'):
        out += ['**Formule.**', '', f"`{fo['ecrite']}`", '']
        if fo.get('symboles'):
            out += ['| Symbole | Sens |', '|---|---|'] + [f"| {cell(s.get('symbole'))} | {cell(s.get('sens'))} |" for s in fo['symboles']] + ['']
    if f.get('pas_a_pas'):
        out += ['**Pas à pas, avec nos valeurs.**', ''] + [f'{i}. {x}' for i, x in enumerate(f['pas_a_pas'], 1)] + ['']
    if a.get('nom'):
        out += [f"**Algorithme : {a['nom']}.** {a.get('ce_qu_il_fait', '')}", '', f"*Pourquoi lui :* {a.get('pourquoi_lui', '')}", '']
        if a.get('alternatives'):
            out += ['| Alternative | Résultat | Pourquoi écartée |', '|---|---|---|'] + \
                   [f"| {cell(x.get('nom'))} | {cell(x.get('resultat'))} | {cell(x.get('pourquoi_ecarte'))} |" for x in a['alternatives']] + ['']
        if a.get('reference'):
            out += [f"*Référence :* {a['reference']}", '']
    d = f.get('donnees') or {}
    if any(d.values()):
        out += ['**Données.** ' + ' ; '.join(f'{k} : {v}' for k, v in d.items() if v), '']
    out += ['**Preuve.**', '', liste([f'code : `{x}`' for x in p.get('code', [])] + [f'test : `{x}`' for x in p.get('tests', [])]
                                     + [f"sceau : {p['scelle']}"] * bool(p.get('scelle')) + [f"rejouer : `{p['rejouer']}`"] * bool(p.get('rejouer'))
                                     + [f"résultat : `{p['resultat']}`"] * bool(p.get('resultat'))), '']
    if f.get('hypotheses'):
        out += ['**Hypothèses.**', '', liste(f['hypotheses']), '']
    if f.get('limites'):
        out += ['**Limites.**', '', liste(f['limites']), '']
    if f.get('jury'):
        out += ['**Questions du jury.**', ''] + [f"- **{q['question']}** {q['reponse']}" for q in f['jury']] + ['']
    return out


if __name__ == '__main__':
    par = defaultdict(list)
    for f in F['fiches']:
        par[f['chapitre']].append(f)
    for n, t in CHAP.items():
        L = [f'# Chapitre {n} : {t}', '', f"{len(par[n])} fiches. Écrites et vérifiées contre le code par un agent en lecture seule, "
             'fusionnées par l’orchestratrice. Les corrections faites après coup sont dans [ecarts.md](ecarts.md), qui fait foi.', '']
        for f in par[n]:
            L += fiche(f)
        (D / f'chapitre-{n}.md').write_text('\n'.join(L), encoding='utf-8')
    th = {t['id']: t for t in G['themes']}; pt = defaultdict(list)
    for t in G['termes']:
        pt[t['theme']].append(t)
    L = ['# Glossaire par thèmes', '', f"{len(G['termes'])} termes, {len(G['themes'])} thèmes, dans l’ordre où un débutant les rencontre.", '']
    for tid, t in th.items():
        L += [f"## {t['nom']}", '', t.get('intro', ''), '']
        for x in sorted(pt[tid], key=lambda x: x['terme'].lower()):
            L += [f"### {x['terme']}" + (f" ({x['symbole']})" if x.get('symbole') else ''), '', f"**En bref :** {x.get('court', '')}", '',
                  x.get('debutant', ''), '', f"*Image :* {x.get('analogie', '')}", '', f"*Précisément :* {x.get('precis', '')}", '',
                  f"*Dans le projet :* {x.get('dans_le_projet', '')}", '']
    (D / 'glossaire.md').write_text('\n'.join(L), encoding='utf-8')
    L = ['# Écarts relevés et corrections', '', 'La contre-vérification des fiches a confronté la page, la doc et le code. Ce fichier fait foi sur les fiches.', '',
         '## Corrigé le 09/12', '', '| Où | Avant | Après | Comment |', '|---|---|---|---|']
    L += [f"| {cell(c['ou'])} | {cell(c['avant'])} | {cell(c['apres'])} | {cell(c['comment'])} |" for c in C['corriges_le_09_12']]
    L += ['', f"## Écarts encore ouverts ({len(F['divergences'])})", '']
    for src in sorted({d['source'] for d in F['divergences']}):
        L += [f'### {src}', ''] + [f"- {d['texte']}" for d in F['divergences'] if d['source'] == src] + ['']
    L += ['## Ce qui n’est pas prouvé', '', liste(F.get('non_prouve', []))]
    (D / 'ecarts.md').write_text('\n'.join(L), encoding='utf-8')
    L = ['# Dossier du jury', '', 'Pour chaque graphique, tableau et chiffre du Laboratoire : ce qui est calculé, la formule, un calcul pas à pas '
         'avec nos valeurs, l’algorithme et pourquoi lui, les alternatives mesurées, le code et le test qui le prouvent, le sceau, '
         'les limites et les questions qu’un jury poserait.', '', '| Chapitre | Fiches |', '|---|---|']
    L += [f'| [{n}. {t}](chapitre-{n}.md) | {len(par[n])} |' for n, t in CHAP.items()]
    L += ['', f"- [Glossaire par thèmes](glossaire.md) : {len(G['termes'])} termes",
          f"- [Écarts et corrections](ecarts.md) : {len(C['corriges_le_09_12'])} corrigés, {len(F['divergences'])} ouverts",
          '- [Audit noté du Laboratoire](audit-du-laboratoire.md)', '',
          'Régénérer : `make jury`. Vérifier un sceau : `shasum -a 256 registry/<fichier>.json`, à comparer à `tests/test_registre.py`.']
    (D / 'README.md').write_text('\n'.join(L), encoding='utf-8')
    print(len(F['fiches']), 'fiches,', len(G['termes']), 'termes,', len(F['divergences']), 'écarts')
