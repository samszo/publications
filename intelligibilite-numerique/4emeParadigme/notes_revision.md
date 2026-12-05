# Notes de révision : modèle à quatre pouvoirs

Copie révisée : `article_complet_revision.qmd` (l'original `article_complet.qmd` n'a pas été modifié).
Différences ligne à ligne : `revision/article_complet.diff`.

## Ce qui a changé

1. **Annonce du plan (introduction)** : les quatre pouvoirs sont nommés par des verbes (discerner, raisonner, résonner, agir), le protocole est annoncé « en six étapes », et l'on distingue ce qui a été expérimenté (étapes 1 à 5) de ce qui relève de la perspective (étape 6), comme le demande l'évaluation 1.
2. **Glossaire en encadré** (`callout-note`) en tête de la section « Modéliser les pouvoirs… » : ontoéthique, raison trajective, pulsation existentielle, crible, pouvoir existentiel (ce dernier ajouté aux quatre termes demandés, car il fait le lien avec la grille).
3. **Unification des pouvoirs (section 2 ↔ protocole)** : la section 2 parlait de « trois processus correspondant à trois pouvoirs » avec un pouvoir « raisonnement/résonnance » ; elle parle désormais de trois phases mobilisant quatre pouvoirs. Ajout du tableau `@tbl-quatre-pouvoirs` (phase, pouvoir, séquence, dimensions, nature du rapport), qui répond à la question de l'évaluation 2 : « les pouvoirs de la section 2 sont-ils les mêmes que ceux de la section 3 ? ».
4. **Étape 3** : titre corrigé (« pouvoirs existentiels et coter leur intensité »), distinction explicite entre *type* de pouvoir (4 types) et *pouvoir existentiel* (occurrence saisie dans Omeka S), libellés harmonisés (« Pouvoir de raisonner », « Pouvoir de résonner »), dimension « crible » au singulier, exemple du pouvoir d'agir complété par une dimension physique.
5. **Annonce des étapes du protocole** : « quatre étapes » → « six étapes », avec le rôle de chacune.
6. **Grille de cotation −100 / +100** (fin de l'étape 3) : trois règles (référence, signe, niveau), grille à cinq niveaux `@tbl-grille-cotation`, indices par type de pouvoir `@tbl-indices-pouvoirs`, procédure de confrontation des cotes, exemple `@tbl-exemple-cotation`. Le paragraphe d'origine sur la valeur 0 est conservé.
7. **Corrections mineures** : renvoi cassé `\@#design-new-tool` → `@sec-design-new-tool` (l'identifiant de section est renommé en conséquence, Quarto exige le préfixe `sec-`) ; l'étape 6 renvoie à la grille.

Rien n'a été modifié dans l'introduction (hors annonce du plan), la section sur le nouvel outil ni la conclusion « Du texte au diagramme ».

## Décisions intégrées (d'après « Décisions de l'auteur » dans reponse_evaluateurs.qmd)

- **H3 validé** : le crible est la dimension instrumentale ; le glossaire précise qu'un outil peut aussi être concept ou actant selon le pouvoir (exemple Gemini).
- **H4 validé** : quatre pouvoirs harmonisés partout. Reste à faire hors texte : refaire la figure `pulsationsExistentielles.png`.
- **H6 remplacé** : échelle libre, sans paliers. La grille devient un tableau de repères qualitatifs (`@tbl-grille-cotation`) ; le seuil de 50 points est supprimé, on discute en priorité les plus grands écarts. Sous-section renommée « Attribuer et confronter les intensités ».
- **H8 remplacé** : l'exemple utilise désormais les vraies données Omeka S (Agir 50 / 64 / 100, Raisonner 64, Discerner 90 pour la pulsation précédente), suivi d'une courte lecture comparative des trois variantes.

Version avant intégration : `revision/article_complet_revision_avant_decisions.qmd`.

## Hypothèses encore à valider (marquées **[Hn]** dans le texte)

- **H1 – Ontoéthique** : ma définition (ontologie à 4 dimensions + éthique spinoziste, `@deleuze2003a`). Le document de réponse propose une autre formulation de travail, non validée non plus : « démarche qui fonde le choix d'exercer ou non un pouvoir sur la description de ce qui existe et de ses rapports ». Choisir l'une ou fusionner.
- **H2 – Raison trajective** rattachée à la « trajection » de Berque (`@berque2009`).
- **H5 – État de référence** : l'intensité mesure le changement par rapport à l'état de l'actant avant la pulsation (cohérent avec les valeurs positives de l'exemple, mais non confirmé).
- **H7 – Justification** stockée dans la description de l'item Pouvoir existentiel.
- **H9 – Dimension physique du pouvoir d'agir** (étape 3) : « document texte », aligné sur les données Omeka S des pouvoirs similaires.

À signaler : dans Omeka S, le sujet du pouvoir « Gemini propose un texte » est « IA générative », alors que l'exemple du pouvoir de raisonner à l'étape 3 indique « Gemini ». Je n'ai pas modifié le texte.

Hors périmètre de cette révision, mais prévu dans reponse_evaluateurs.qmd : recentrage de l'introduction, tableau Réalisé / Perspectives, annexe Omeka S, raccourcissement de la séquence Copilot/Cardon/Corteel/Alombert, conclusion. Une copie parallèle mise aux normes de la revue existe aussi (`article_numerev.qmd`) ; les deux copies devront être fusionnées.

Avant publication, retirer les marqueurs **[Hn]** une fois chaque point tranché.
