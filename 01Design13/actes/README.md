# 01 Design 13 — projet Quarto

- `_quarto.yml` : configuration du livre (ordre des chapitres = ordre alphabétique des auteurs).
- `chapitres/*.qmd` : un fichier par contribution ; images dans `chapitres/images/`.
- `style/01d.tex` : gabarit PDF inspiré des actes 01D.12 (16 × 24 cm, Futura, petites capitales, folio dans un cercle).
  Sur Mac, mettre `mainfont: "Futura"` dans `_quarto.yml` pour retrouver la police d'origine.
- `style/reference.docx` : modèle Word (16 × 24 cm, Futura, styles Auteurs / Mots-clés / À compléter).
- `style/auteurs.lua` : rendu des auteurs sous le titre et surlignage des emplacements à compléter.
- `references.bib` + `style/apa-fr.csl` : bibliographie (pour l'instant celle du chapitre Szoniecky & Zreik).
- `journal_harmonisation.md` : toutes les interventions de l'étape 2 (mise en forme, orthographe).
- `archives/propositions/` : les résumés longs des propositions retirés des chapitres.
- `outils/build_chapters.py` puis `outils/harmonise.py` : chaîne de conversion .odt → .qmd (relançable).

Rendu : `quarto render` (PDF + DOCX dans `_book/`). Les diagrammes Mermaid demandent Chrome/Chromium.

python3 outils/chapitres.py pour tous les chapitres dans les 3 formats (environ 5 minutes)
python3 outils/chapitres.py 04 12 pour seulement certains chapitres (numéro ou nom de fichier)
python3 outils/chapitres.py --to pdf ou --to docx,html pour choisir les formats