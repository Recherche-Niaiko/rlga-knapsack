# Maquette textuelle de la page « Présentation » (étape A-1, version 1.0.4)

**Statut : maquette soumise à l'auteur. Aucun code d'application n'est écrit** avant sa validation (tâche AP-01 de `04_MANUSCRIT/corrections_v1.0.4/CHECKLIST_ASSISTANT.md`).
Plan d'ensemble : `PLAN_APPLICATION_V1.0.4.md` (§ 2.1). Décisions : D-13 (A-D1 à A-D5).
Méthode : recommandations de l'outil `ui-ux-pro-max` (navigation par ancres, défilement doux, barre fixe sans masquer le contenu, section active signalée, accessibilité des graphiques) appliquées à l'identité visuelle **déjà en place** de l'application (Montserrat 19/23, thème clair et sombre, couleurs fixes par méthode) ; aucun nouveau système graphique n'est introduit.

## 1. Principes

| Principe                                             | Application                                                                                                                  |
| ---------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------- |
| Une seule page, lue de haut en bas                   | six sections, un message par section, 3 à 5 lignes de texte avant chaque figure                                              |
| Aucun calcul                                         | page statique : affichage en moins d'une seconde, y compris sur l'hébergement gratuit                                        |
| Chiffres identiques au mémoire                       | cartes et figures lues dans `contenus.py` et `results/analyse/` (test automatique, AP-04)                                    |
| Progressive disclosure                               | l'animation pas à pas, les figures secondaires et les détails statistiques sont dans des blocs dépliables, fermés par défaut |
| Résultats négatifs visibles                          | E3 et E5 sont présentés avec la même place que E1 et E2                                                                      |
| Pas de « Taipy » dans l'interface ; tout en français | acquis                                                                                                                       |


## 2. Structure générale

```
┌──────────────────────────────────────────────────────────────┐
│ [Logo]  Présentation │ Essai libre │ Expériences reproductibles │  ← barre fixe, 3 onglets
├──────────────────────────────────────────────────────────────┤
│ Problème · Algorithmes · Contribution · Résultats · Limites · Reproduire │ ← sommaire d'ancres, fixe, section active soulignée
├──────────────────────────────────────────────────────────────┤
│ 0. Bandeau d'accueil                                          │
│ 1. Problème                                                   │
│ 2. Algorithmes             (bloc dépliable : animation)       │
│ 3. Contribution                                               │
│ 4. Résultats               (4 cartes + 3 figures)             │
│ 5. Limites et perspectives                                    │
│ 6. Reproduire et citer                                        │
├──────────────────────────────────────────────────────────────┤
│ Pied : À propos et citation · Dépôt public · Version         │
└──────────────────────────────────────────────────────────────┘
```

Règles de navigation : `scroll-behavior: smooth` ; décalage de défilement égal à la hauteur des deux barres (`scroll-margin-top`) pour que le titre de section ne soit pas masqué ; section active soulignée dans le sommaire ; sur téléphone, le sommaire devient une ligne défilante horizontale (cibles d'au moins 44 px), sans défilement horizontal de la page.

## 3. Contenu section par section

### 0. Bandeau d'accueil

- Titre : « Un algorithme génétique qui apprend à choisir ses opérateurs ».
- Sous-titre (une phrase) : « Résolution du problème de sac à dos par un algorithme génétique dont les opérateurs sont choisis, à chaque génération, par un agent d'apprentissage par renforcement. »
- Deux boutons : **Essayer vous-même** (page 2) et **Reproduire nos expériences** (page 3).
- Une ligne de contexte : « Mémoire de Master Recherche, ENI Fianarantsoa, laboratoire LIMAD, équipe GLoRIA » (sans nom de dossier ni de fichier).

### 1. Problème

- Texte (≈ 5 phrases) : choisir parmi n objets ceux qui maximisent le profit sans dépasser la capacité ; l'exemple à cinq objets ; 2ⁿ combinaisons ; extension au sac à dos multidimensionnel.
- Visuel : schéma du sac à dos et tableau des cinq objets (valeur, poids), puis une courbe 2ⁿ en une ligne.
- Étiquette de lecture : « Pourquoi c'est difficile » (une phrase sur la classe NP-difficile).

### 2. Algorithmes

- **Algorithme génétique** (3 phrases) : individu = suite de 0 et 1, sélection, croisement, mutation, réparation ; schéma en boucle.
- **Q-learning** (3 phrases) : état = diversité × stagnation × progression (27 états), action = couple (croisement, mutation) parmi 9, récompense = amélioration du meilleur individu, table Q.
- **Bloc dépliable « Voir l'algorithme pas à pas »** (fermé par défaut) : page d'animation existante (`assets/animation/algorithme_pas_a_pas.html`) dans un cadre. Chargement différé : le cadre n'est chargé qu'à l'ouverture (la page reste rapide).
- Alternative texte du bloc : la liste des étapes de l'exemple, pour les lecteurs d'écran et la version imprimée.

### 3. Contribution

- Schéma central : « à chaque génération, l'agent observe l'état de la population et choisit le couple d'opérateurs ».
- Trois idées, en trois cartes courtes : (1) pilotage par un agent ; (2) pré-entraînement hors ligne sur des instances faciles ; (3) transfert vers des instances plus difficiles ou d'un autre type, évalué honnêtement (y compris l'échec du transfert vers le sac à dos multidimensionnel).
- Une phrase de portée : le gain mesuré est faible en valeur absolue (0,0037 point de pourcentage sur E1) ; voir « Limites ».

### 4. Résultats

**Quatre cartes chiffrées** (grille 4 colonnes sur ordinateur, 2 sur tablette, 1 sur téléphone). Chaque carte : titre de la campagne, une valeur principale, une comparaison, une phrase de verdict, un lien « Voir le détail ».

| Carte | Valeur principale | Comparaison | Verdict (ton neutre) |
|---|---|---|---|
| E1 · 54 instances générées | 0,0382 % → **0,0074 %** | AG standard → QL pré-entraîné ; opérateurs aléatoires 0,0111 % | le pré-entraînement est la meilleure méthode apprise ; le QL en ligne ne fait pas mieux que le hasard |
| E2 · 31 instances de référence | **0,0174 %** | AG standard 0,0407 % ; opérateurs aléatoires 0,0245 % | meilleure moyenne ; meilleur que la PLNE à 60 s sur 4 instances de Jooken |
| E3 · sac à dos multidimensionnel (58 instances) | 0,359 % → 0,260 % | sans gain propre du pré-entraînement (aléatoire : 0,252 %) | **le transfert échoue** ; la PLNE reste meilleure |
| E5 · passage à l'échelle (jusqu'à 10 000 objets) | 3 à 8 fois meilleur que l'AG standard | glouton meilleur que tous les AG à n ≥ 5 000 | limite de budget fixe |

Les valeurs ci-dessus sont celles de `contenus.py` au 25/11/2026 et seront relues par le test AP-04. Aucune valeur n'est recopiée à la main dans la page.

**Trois figures au plus**, chacune avec légende, phrase d'interprétation (celle du mémoire) et alternative texte :

1. écart par classe sur E1 (`fig01_e1_ecart_par_classe`) ;
2. politique apprise : fréquence des 9 couples par phase (`fig04_politique_actions`) ;
3. E3 : écart sur le sac à dos multidimensionnel (`fig03_e3_ecart_par_classe`).

Blocs dépliables (fermés) : « Autres figures » (rangs de Friedman, succès et échecs, convergence, E5) ; « Détail statistique » (tests de Wilcoxon, Holm, A₁₂).
Les couleurs de méthode ne sont jamais le seul codage : légende directe et motifs/marqueurs différents (recommandation d'accessibilité des graphiques), tableau de données équivalent dans le bloc dépliable.

### 5. Limites et perspectives

- Tableau court des limites (reprise du § 8.5) : portée du gain, origine du gain, comparaison à temps égal, transfert, tailles.
- **Résultats de F-01, F-02 et F-03** : trois lignes « Table figée », « Fréquences de la politique », « Temps égal », remplies **après lecture** des campagnes, avec le verdict selon les critères fixés à l'avance, qu'il soit favorable ou non. Tant que les résultats ne sont pas lus, cette zone n'est pas affichée.
- Renvoi vers le mémoire (chapitres 7 et 8) en texte, sans nom de fichier.

### 6. Reproduire et citer

- Deux boutons repris du bandeau.
- Dépôt public (lien), licence, citation du mémoire (bloc copiable), numéro de version de l'application.

## 4. Thèmes, adaptation et accessibilité

| Point | Spécification |
|---|---|
| Thème clair / sombre | variables de couleur existantes ; figures `*_sombre` (déjà produites) servies selon le thème ; contraste texte ≥ 4,5:1 ; ne pas redéfinir de couleurs de méthode |
| Typographie | Montserrat 19/23 (préférence de l'auteur), interligne ≥ 1,5 pour les paragraphes, longueur de ligne ≤ 75 caractères |
| Mobile (390 px) | une colonne ; cartes empilées ; sommaire en ligne défilante ; figures à pleine largeur avec zoom au toucher ; aucun défilement horizontal |
| Clavier | tous les blocs dépliables et boutons atteignables ; focus visible ; ordre logique |
| Mouvement | animations discrètes (150 à 250 ms), désactivées si `prefers-reduced-motion` |
| Lecteurs d'écran | titres hiérarchisés (un seul niveau 1), alternatives textuelles des figures, `aria-expanded` sur les blocs dépliables |
| Performance | images dimensionnées (pas de saut de mise en page), cadre d'animation chargé à l'ouverture, aucune requête de calcul |

## 5. Points à valider par l'auteur

| Réf. | Question                                                                                   | Proposition        |
| ---- | ------------------------------------------------------------------------------------------ | ------------------ |
| M-a  | Les six sections et leur ordre                                                             | tels que ci-dessus |
| M-b  | Les quatre cartes, avec E3 et E5 présentées comme limites au même niveau que les réussites | oui                |
| M-c  | Les trois figures retenues dans le corps de la page, les autres en bloc dépliable          | oui                |
| M-d  | Bandeau d'accueil avec deux boutons d'action au lieu d'un long texte                       | oui                |
| M-e  | Zone « Résultats de F-01, F-02, F-03 » affichée seulement après lecture des campagnes      | oui                |
| M-f  | Mention du laboratoire et de l'équipe dans le bandeau                                      | oui (à confirmer)  |

Après validation : étape AP-02 (page, sommaire d'ancres, cartes, animation dépliable), puis contrôle Playwright en thème clair et sombre, à 1 440 px et 390 px.

==Oui, je confirme tous ces points on peut procéder.==
