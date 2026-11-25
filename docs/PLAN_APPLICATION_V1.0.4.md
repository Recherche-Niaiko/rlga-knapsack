# Plan de simplification de l'application web (version 1.0.4 du projet)

**Statut : plan seulement. Rien n'est implémenté** tant que l'auteur ne l'a pas demandé explicitement.
Demande de l'auteur (25/11/2026) : présenter quelque chose de simple pour tous les visiteurs, sans surcharger la démonstration ni la visite :
1. une page qui présente **en une seule page** les algorithmes, les contributions et les résultats ;
2. une page d'**essai libre** ;
3. des **scénarios Taipy déjà préparés et figés**, qui montrent les étapes clés des expériences et que le visiteur peut **reproduire**, sans pouvoir créer ses propres scénarios (« c'est notre travail de recherche, pas le leur »).

Documents liés : `PLAN_AMELIORATIONS_UI.md` (suggestions UI-01 à UI-35 du 30/10/2026), `PLAN_PAGE_TAIPY_NATIVE.md` (option (b) de D-11), `PLAN_CAMPAGNES_FUTURES.md` (F-01 à F-03, dont les résultats alimenteront la page de présentation).

---

## 1. Constat sur la version actuelle (1.0.1, branche `ux-ui` comprise)

L'application compte **11 pages** : Accueil, Comprendre l'algorithme (branche `ux-ui` seulement), Instance, Comparaison, Politique apprise, Résultats, Cas d'usage, Hypothèses, Scénarios, À propos. Problèmes pour un visiteur :

- **Trop d'entrées de même niveau** : le visiteur ne sait pas par où commencer ; les résultats de recherche (Résultats, Politique, Hypothèses) et les outils de calcul (Instance, Comparaison, Scénarios) sont mélangés.
- **Parcours en deux pages pour un essai** : l'instance se règle sur une page, les méthodes et le lancement sur une autre.
- **Page Scénarios ouverte en écriture** : n'importe quel visiteur peut créer, exécuter et supprimer des scénarios ; les scénarios sont stockés côté serveur (`user_data/`, partagés entre tous les visiteurs) : risque de désordre, de suppression des scénarios d'un autre visiteur, et de charge sur l'hébergement gratuit (512 Mo, 0,1 CPU).
- **Page Hypothèses** : simulateur de tests de Wilcoxon sur 8 graines, de puissance insuffisante (p minimal 0,0625, constat K-16) ; source de confusion pour un public non spécialiste.

## 2. Architecture cible : trois pages

| Nouvelle page | Rôle | Pages actuelles absorbées |
|---|---|---|
| **1. Présentation** (page d'accueil) | comprendre le problème, les algorithmes, la contribution et les résultats, **sans aucun calcul** | Accueil, Comprendre l'algorithme, Politique apprise (figures), Résultats, Cas d'usage (résultats), À propos |
| **2. Essai libre** | lancer soi-même une comparaison bornée sur une petite instance | Instance + Comparaison (+ politique observée de l'essai) |
| **3. Expériences reproductibles** | parcourir les scénarios figés des expériences et les reproduire en version réduite | Scénarios (refondu, lecture seule), Hypothèses (résultats seulement), Cas d'usage (calcul) |

Barre de navigation : trois onglets seulement, plus un lien discret « À propos et citation » en pied de page. Le nom du cadriciel n'apparaît pas dans l'interface (préférence de l'auteur).

### 2.1 Page 1 : Présentation (une seule page, défilement avec sommaire d'ancres)

Sommaire fixe en haut (ancres, UI-28) : Problème · Algorithmes · Contribution · Résultats · Limites · Reproduire.

| Section | Contenu | Source |
|---|---|---|
| Problème | le sac à dos 0/1 en trois phrases, l'exemple des 5 objets, l'explosion 2ⁿ, l'extension multidimensionnelle en une phrase | textes de `contenus.py`, figures du manuscrit |
| Algorithmes | AG (codage, sélection, croisement, mutation) et Q-learning (état, action, récompense, table Q) ; **l'animation pas à pas** (cadre `iframe`, option (a) de D-11) dans un bloc dépliable « Voir l'algorithme pas à pas » | `assets/animation/algorithme_pas_a_pas.html` |
| Contribution | le schéma « l'agent choisit le couple croisement + mutation à chaque génération » ; pré-entraînement hors ligne puis transfert ; trois ou quatre phrases | schéma d15 / d14 du manuscrit |
| Résultats | 4 cartes chiffrées (E1 : 0,0382 → 0,0074 % ; E2 : Jooken, mieux que la PLNE 60 s sur 4 instances ; E3 : échec du transfert ; E5 : passage à l'échelle et glouton meilleur à n ≥ 5 000), puis 3 figures au plus (écart E1, politique apprise, E3) avec leur phrase d'interprétation | figures existantes, interprétations de `contenus.py` (synchronisées avec le mémoire) |
| Limites et perspectives | portée du gain (0,0037 point), origine du gain, temps égal ; résultats de F-01 à F-03 **s'ils ont été exécutés**, sinon formulés comme perspectives | `REPONSES_POINTS_JOSUE.md`, `PLAN_CAMPAGNES_FUTURES.md` |
| Reproduire | deux boutons : « Essayer vous-même » (page 2) et « Reproduire nos expériences » (page 3) ; lien vers le dépôt public, citation | — |

Règles : aucune requête de calcul sur cette page (elle doit s'afficher en moins d'une seconde même sur l'hébergement gratuit) ; tous les résultats affichés sont **ceux du mémoire**, sans arrondi différent ; chaque figure a une légende et une phrase d'interprétation (règle du manuscrit appliquée à l'application).

### 2.2 Page 2 : Essai libre

- **Un seul écran en trois étapes** : (1) instance : classe (UC, WC, SC, ISC, ASC, SS) et taille bornée (n ≤ 200 sur l'hébergement gratuit, ≤ 1 000 en local), ou instance publiée courte ; (2) méthodes : cases à cocher limitées à AG standard, opérateurs aléatoires, QL pré-entraîné, meilleure configuration fixe, glouton, PLNE (temps plafonné) ; (3) budget : nombre d'exécutions (1 à 5), générations (≤ 200).
- **Résultats** : tableau (écart, temps), courbe de convergence, carte des actions choisies par le QL pré-entraîné pendant **cet** essai (remplace la page Politique apprise pour la partie interactive).
- **Rien n'est enregistré** côté serveur : l'essai vit dans l'état de session du visiteur ; un bouton « Télécharger les résultats (CSV) » remplace l'enregistrement en scénario.
- Tout calcul passe par `app_taipy/ressources.py` (estimation préalable, file globale, processus fils limité, arrêt possible) : **aucun changement de ce module**, seulement de nouvelles bornes par défaut adaptées à 0,1 CPU.

### 2.3 Page 3 : Expériences reproductibles (scénarios figés)

Principe : chaque scénario est une **étape clé d'une expérience du mémoire**, décrite, paramétrée et exécutée par l'auteur. Le visiteur peut le **lire** et le **reproduire en version réduite** ; il ne peut **ni créer, ni modifier, ni supprimer** de scénario.

#### Catalogue proposé (à valider par l'auteur)

| Id | Étape clé | Question de recherche | Paramètres figés de la reproduction réduite | Résultat de référence affiché |
|---|---|---|---|---|
| SF-1 | Pré-entraînement de la table Q | comment la table Q se remplit hors ligne | 1 instance d'entraînement (UC, n = 100), 4 épisodes | table Q_OOD du mémoire (48 épisodes, 36 s) |
| SF-2 | E1 : AG piloté contre AG standard sur une classe difficile | QR1, QR2 | 1 instance SC (n = 200), 3 graines : AG, aléatoire, QL pré-entraîné, oracle | moyennes E1 de la classe SC (10 graines × 9 instances) |
| SF-3 | E2 : instance de Jooken contre la PLNE | QR4 | 1 instance de Jooken n = 400, AG et QL pré-entraîné (3 graines), PLNE plafonnée | tableau des 4 instances de Jooken (PLNE 60 s) |
| SF-4 | E3 : transfert vers le sac à dos multidimensionnel | QR3 (résultat négatif) | 1 instance OR5x100, 3 graines : AG, aléatoire, QL pré-entraîné, oracle | moyennes E3 et E3-bis |
| SF-5 | E5 : passage à l'échelle | QR4 | glouton, AG, QL pré-entraîné à n = 2 000 (1 graine) | figure E5 jusqu'à n = 10 000 |
| SF-6 | Cas d'usage : admission de machines virtuelles | portée pratique | instance réelle de 300 demandes, 1 graine | tableau du cas d'usage (résultat défavorable conservé) |
| SF-7 (si F-01/F-02 exécutées) | Origine du gain : table figée et témoin des fréquences | J1, J2 | 1 instance SC, 3 graines | tableau des analyses complémentaires |

Chaque fiche affiche : la question, le protocole (graphe des tâches Taipy existant : paramètres → construire l'instance → instance → résoudre → résultats), les paramètres figés (tableau en lecture seule), le **résultat de référence** de la campagne complète, puis, après reproduction, le **résultat reproduit** à côté, avec une phrase expliquant pourquoi les valeurs diffèrent (moins de graines, moins d'instances, hasard) et ce qui doit être retrouvé (le classement, pas les décimales).

#### Mise en œuvre envisagée (Taipy 4.1.1)

- **Définition** : fichier `app_taipy/scenarios_figes.py` (ou `.toml`) listant les scénarios (id, titre, textes, paramètres, chemin du résultat de référence). Source unique : ni l'interface ni le visiteur ne le modifient.
- **Création au démarrage** : à `on_init` de l'application (une fois par serveur), création ou mise à jour des scénarios Taipy correspondants, étiquetés (`tags`) « figé », avec les paramètres et les résultats de référence écrits dans les nœuds de données. Si un scénario existe déjà avec les mêmes paramètres, il n'est pas recréé (idempotence).
- **Lecture seule** : suppression des boutons et callbacks `create_scenario` et `delete_scenario` ; les nœuds de données des scénarios figés ne sont jamais réécrits par l'interface. À vérifier dans Taipy 4.1.1 : propriété `editable` des nœuds de données, verrouillage effectif côté serveur (un callback non exposé ne suffit pas si une autre page peut écrire).
- **Reproduction sans écriture partagée** : la reproduction réduite n'écrit **pas** dans le scénario figé (sinon deux visiteurs écraseraient leurs résultats). Deux options :
  - (a) **proposée** : la reproduction lit les paramètres du scénario figé, exécute les mêmes fonctions (`backend.task_build_instance`, `backend.task_solve`) par `ressources.py` dans le processus fils, et garde le résultat dans l'**état de session** du visiteur ; le scénario Taipy sert de définition et de vitrine du graphe des tâches ;
  - (b) copie éphémère du scénario par session (`tp.create_scenario` puis suppression à la déconnexion) : plus « Taipy », mais risque de scénarios orphelins sur disque et de charge ; à écarter sauf démonstration explicite de la fonction scénario.
- **Résultats de référence pré-calculés** : extraits des fichiers de résultats des campagnes (`results/…/runs_gap.csv`) par un script de préparation `app_taipy/preparer_references.py`, enregistrés dans `app_taipy/assets/references/` (petits CSV) ; aucun calcul long au démarrage.
- **Garde-fous** : bouton « Reproduire » désactivé pendant un calcul ; durée estimée affichée avant lancement ; une seule reproduction à la fois par visiteur ; refus avec message si la file globale est pleine (comportement actuel de `ressources.py`).

## 3. Contraintes à respecter

| Contrainte | Conséquence pour le plan |
|---|---|
| Hébergement Render gratuit : 512 Mo, 0,1 CPU | reproductions réduites (≤ 30 s estimées sur Render, à mesurer) ; page 1 sans calcul ; bornes de l'essai libre réduites |
| Tout calcul lourd par `ressources.py` | aucune exécution dans le fil du serveur web |
| `RLIMIT_AS` < 1 Go empêche de charger NumPy/SciPy | ne pas abaisser le plancher codé |
| Taipy 4.1.1 : tableau initialisé vide = colonnes figées ; pas de `Scattergl` ; `css_file` relatif ; `iframe` impossible dans une page Markdown (texte brut) → page `Html` ou contrôle `part` avec page partielle | à appliquer à la page 1 (animation) |
| Interprétations synchronisées avec le mémoire | `contenus.py` reste la source des textes ; toute phrase d'interprétation de figure identique à celle du mémoire |
| Préférences de l'auteur | pas de « Taipy » dans l'interface ; police Montserrat 19/23 ; thème clair et sombre ; tout en français |
| Mobile | les trois pages lisibles à 390 px de large (testé avec Playwright, port ≠ 5060) |

## 4. Étapes de mise en œuvre proposées

Toutes les étapes se font d'abord dans la **version UX** (`03_REALISATION_RL_GA_KP_UX/`, branche `ux-ui`), puis sont reportées dans l'application principale après validation de l'auteur.

| Étape | Contenu | Effort estimé | Vérification |
|---|---|---|---|
| A-1 | Maquette textuelle de la page 1 (plan des sections et textes, sans code) soumise à l'auteur | 0,5 j | relecture de l'auteur |
| A-2 | Page 1 : sections, sommaire d'ancres, cartes de résultats, animation dépliable | 1 j | Playwright clair/sombre/mobile ; temps d'affichage < 1 s |
| A-3 | Page 2 : fusion Instance + Comparaison, état de session, export CSV, bornes 0,1 CPU | 1 j | tests de `ressources.py` inchangés ; essai complet sur Render ou en local avec `cpulimit` à 10 % |
| A-4 | `preparer_references.py` et petits CSV de référence | 0,5 j | valeurs identiques à celles du mémoire (test automatique) |
| A-5 | Page 3 : `scenarios_figes.py`, création idempotente au démarrage, fiches, reproduction en session | 1,5 j | test : aucune route ou callback de création ou suppression ; deux sessions simultanées sans interférence |
| A-6 | Suppression des anciennes pages (Hypothèses, Scénarios en écriture, Instance, Comparaison séparées) et redirections des anciennes adresses vers les nouvelles pages | 0,5 j | liens de la vitrine et du mémoire toujours valides |
| A-7 | Tests : mise à jour de `test_application.py` (trois pages), nouveaux tests (lecture seule, références, idempotence) ; les 36 tests + nouveaux passent | 0,5 j | `unittest discover` |
| A-8 | Documentation : `README.md`, `CHANGELOG.md`, `DEPLOIEMENT.md`, numéro de version de l'application (proposition : 1.1.0, changement d'architecture) | 0,5 j | relecture |
| A-9 | Report dans l'application principale, déploiement par l'auteur (aucun déploiement par l'assistant) | 0,5 j | — |

Total estimé : **6 à 7 jours de travail**, découpables (A-1 et A-2 seules apportent déjà l'essentiel de la simplification).

## 5. Effets sur le mémoire et la soutenance

- **Chapitre 6 (implémentation)** : la description de l'application et **sept captures** (`app_accueil`, `app_instance`, `app_comparaison`, `app_politique`, `app_resultats_cas_duo`, `app_hypotheses`, `app_scenarios`) correspondent à l'architecture actuelle ; le chapitre 7 utilise `app_cas_usage`. Si la refonte est faite **avant** le dépôt de la 1.0.4, il faut réécrire la section, refaire les captures (`captures.py`, en thème clair), recopier les captures dans `04_MANUSCRIT/figures/` et recompiler. Sinon, garder la description de la version 1.0.1, qui reste exacte pour la version archivée (lien GitHub de l'annexe vers l'étiquette correspondante).
- **Soutenance** : captures de l'application dans la présentation (Marp, Beamer, PPTX Morph) ; démonstration simplifiée : page 1 puis un scénario figé (SF-2) pendant la soutenance.
- **Vitrine statique** (Hugging Face) : alignée sur la page 1.

## 6. Correspondance avec `PLAN_AMELIORATIONS_UI.md`

Repris : UI-28 (ancres sur la page longue), UI-31 (visite guidée réduite à la page 1), suggestions de pédagogie et de narration (section A). Rendu caduc : UI-29 (regroupement des pages en familles) remplacé par l'architecture en trois pages. Inchangés : accessibilité (section G).

## 7. Décisions à prendre par l'auteur avant l'implémentation

| Réf. | Question | Proposition |
|---|---|---|
| A-D1 | Les trois pages et leur contenu (tableau du § 2) | à valider, en particulier la suppression de la page Hypothèses |
| A-D2 | Catalogue des scénarios figés (SF-1 à SF-7) | valider la liste et l'ordre |
| A-D3 | Reproduction en session (option a) plutôt que copie éphémère (option b) | option (a) |
| A-D4 | Refonte avant ou après le dépôt de la 1.0.4 du mémoire (impact sur le chapitre 6 et les captures) | après le dépôt, sauf si la date de soutenance le permet |
| A-D5 | Garder la page « Comprendre l'algorithme » séparée ou l'intégrer à la page 1 | intégrée (bloc dépliable) |
