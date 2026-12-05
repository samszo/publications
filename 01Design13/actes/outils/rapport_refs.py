import json, re, sys, os
OUT = sys.argv[1]; d = json.load(open('/tmp/claude-0/refs.json'))
NOMS = {"01-ben-amor":"BEN AMOR et DURAMPART","02-blanes":"BLANES et LEMAIRE","03-bonu":"BONU","04-choquet":"CHOQUET","05-duque-buitrago":"DUQUE-BUITRAGO et OVIEDO","06-ellouze":"ELLOUZE","07-lacombe":"LACOMBE","08-mace":"MACÉ","09-noy":"NOY, COLLET et TRICOT","10-pequignot":"PEQUIGNOT","11-perea":"PEREA","12-sauvage":"SAUVAGE","13-szoniecky":"SZONIECKY et ZREIK"}
SPECIAL = {
 "01-ben-amor": ["**Version anonymisée** : « Auteur 1 », « Auteur 2 » dans le texte (acculturation numérique, 2023) et dans 4 références de la bibliographie. À rétablir par les auteurs."],
 "02-blanes": ["**Version anonymisée** : 8 références « Auteur (année). [Référence masquée pour évaluation] » (1991, 2001, 2005, 2023, 2024, 2025a, 2025b, 2025c). À rétablir par les auteurs."],
 "08-mace": ["**Pas de bibliographie** alors que le texte cite des travaux (Conein 2004, Suchman 2007, Dellermann et al. 2021, Turkle 2011…). La bibliographie figurait-elle dans la proposition ? À demander à l'autrice."],
 "12-sauvage": ["**Pas d'article** : seule la proposition est disponible (sa bibliographie indicative est conservée provisoirement)."],
 "13-szoniecky": ["Citations Pandoc (`[@clé]`) résolues automatiquement depuis `references.bib` : aucune citation orpheline signalée au rendu."],
}
L = ["# Vérification des références (étape 3)", "",
 "Méthode : pour chaque chapitre, les citations auteur-date du texte sont rapprochées des entrées de la bibliographie (nom du premier auteur + année). "
 "Le rapprochement est automatique : chaque ligne est **à vérifier**, pas une erreur certaine (variantes d'orthographe, citations de seconde main, ouvrages collectifs…).", "",
 "**Liens non testés** : la politique réseau de l'environnement bloque doi.org, crossref.org et les sites cités. Les DOI et URL sont seulement contrôlés sur la forme ci-dessous.", ""]
tot = {"manq":0,"non":0,"doi":0,"url":0}
for k in sorted(NOMS):
    v = d.get(k)
    L.append(f"## {NOMS[k]}"); L.append("")
    for s in SPECIAL.get(k, []): L.append("- " + s)
    if v:
        tot["manq"] += len(v['manquantes']); tot["non"] += len(v['non_citees']); tot["doi"] += len(v['dois']); tot["url"] += len(v['urls'])
        L.append(f"- {v['n']} références en bibliographie, {v['cites']} citations repérées dans le texte, {len(v['dois'])} DOI, {len(v['urls'])} URL.")
        if v['manquantes']:
            L.append(f"- **Citées dans le texte mais introuvables en bibliographie** ({len(v['manquantes'])}) : " + " ; ".join(f"{a} {y}" for a, y in v['manquantes']))
        if v['non_citees']:
            L.append(f"- **En bibliographie mais non citées dans le texte** ({len(v['non_citees'])}) :")
            L += ["    - " + re.sub(r'[*\\]', '', x)[:140] for x in v['non_citees']]
        forme = []
        for u in v['urls']:
            if 'ezpupv' in u or 'scdi-' in u or 'proxy' in u: forme.append(f"lien via le proxy d'une bibliothèque universitaire (inaccessible au lecteur) : {u}")
            if 'numerev.com' in u and 'preview' in u: forme.append(f"lien de prévisualisation numerev : {u}")
        for x in v['dois']:
            if not re.fullmatch(r'10\.\d{4,9}/[-._;()/:A-Za-z0-9]+', x): forme.append(f"DOI de forme douteuse : {x}")
        if forme:
            L.append("- **Problèmes de forme** :"); L += ["    - " + f for f in forme]
    L.append("")
L.insert(5, f"**Synthèse** : {tot['manq']} citations sans entrée en bibliographie, {tot['non']} entrées non citées, {tot['doi']} DOI et {tot['url']} URL à tester. "
            "Trois textes sont encore anonymisés ou incomplets (BEN AMOR, BLANES, CHOQUET), un n'a pas de bibliographie (MACÉ) et un n'a pas d'article (SAUVAGE).\n")
open(f"{OUT}/rapport_references.md", "w").write("\n".join(L))
print("\n".join(L)[:3000])
