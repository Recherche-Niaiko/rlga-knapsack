# Plan d'améliorations de l'interface de l'application (versions futures)

Document de suggestions rédigé le 30 octobre 2026, à partir de l'analyse de huit applications ou sites de projets de recherche.
**Aucune de ces suggestions n'est implémentée.** Ce plan sert à choisir, ordonner et planifier les prochaines versions de l'application ; chaque suggestion porte un identifiant (`UI-nn`) pour pouvoir être cochée, reportée ou rejetée.

Légende : **Effort** S (moins d'une demi-journée), M (1 à 2 jours), L (plus de 2 jours) · **Priorité** 🔴 forte, 🟠 moyenne, 🟢 faible · **Statut** `[ ]` à décider, `[x]` retenu et fait, `[-]` rejeté.

---

## 1. Périmètre et limites de l'analyse

Application visée : l'application Taipy de ce dépôt, avec ses neuf pages (Accueil, Instance, Comparaison, Politique apprise, Résultats, Cas d'usage, Hypothèses, Scénarios, À propos), son thème clair/sombre, son calcul en processus séparé (file, limites de ressources) et ses textes d'interprétation de figures (`app_taipy/contenus.py`).

| Source | Ce qui a pu être lu | Limites |
|---|---|---|
| Explorables de PAIR (Google) | index et trois essais (biais caché, saillance, calibration de l'incertitude), en texte | styles et widgets non visibles ; interactions déduites de la prose |
| CNN Explainer | page rendue par un navigateur : capture d'écran et texte complet | aucune interaction testée ; texte et structure seulement |
| Space Hugging Face « delayed-obs-rl-repro » | page rendue (capture et premier écran), liste des fichiers | contenu des sous-pages et du journal non parcouru |
| Space Hugging Face « Portfolio-Optimization… » | application Gradio rendue (onglet 1 : capture et texte), fichier README | onglets 2 à 4 non ouverts ; contrôles et valeurs par défaut non lus |
| Interactive DeepRL Demo | texte extrait de la page | contrôles dessinés en canevas et tutoriel « Getting Started » non lus |
| OpenWebRL | texte extrait de la page | aucune interaction visible dans le texte ; style et couleurs non vus |
| OR Toolkit (SMU), page blp | formulaire de saisie d'un modèle | résultats, aide et sensibilité non lus (soumission du formulaire non testée) |
| Google OR-Tools (documentation) | accueil et guide du sac à dos, en français | boutons « copier », animation de l'exemple et pages Exemples/Référence non vus |

Les constats ci-dessous sont donc **des observations réelles pour ce qui a été lu**, et des **hypothèses de conception** là où la source n'a pas pu être inspectée (signalées par « à vérifier »). Aucune des applications n'est identique à la nôtre : seules des idées d'interface sont reprises, jamais du contenu.

---

## 2. Enseignements par source

### 2.1 Explorables de PAIR
- Chaque essai est découpé en courtes sections à une idée : une prémisse en langage simple, puis un widget, puis une lecture du résultat en une à trois phrases.
- Les titres sont souvent des questions (« Les prédictions d'un modèle sont-elles des probabilités ? ») et la page commence par une situation que le lecteur peut trancher lui-même avant de cliquer (prédire, puis révéler).
- Des consignes à l'impératif sont placées à côté du widget (« survolez… », « modifiez les seuils… »).
- Les détails méthodologiques sont repoussés en notes numérotées ; chaque essai se termine par un bloc « à citer comme » avec BibTeX.
- À noter pour nous : les interactions décrites reposent sur le survol, sans alternative clavier mentionnée.

### 2.2 CNN Explainer
- Une vue d'ensemble permanente du réseau (toutes les couches en une ligne), un sélecteur d'image d'exemple en haut, un bouton « Show detail » et un sélecteur d'échelle d'abstraction (Unit / Module / Global).
- Les valeurs sont encodées par une échelle divergente rouge–bleu avec légende chiffrée sous chaque couche.
- Le texte explicatif, long, est placé sous la visualisation ; la page garde la visualisation visible en premier.
- Une vidéo de démonstration est intégrée.

### 2.3 Space « delayed-obs-rl-repro »
- Page unique de type journal : barre latérale sombre avec arbre de sections, panneau principal avec un « résumé exécutif » daté, des affirmations marquées *VERIFIED*, et un paragraphe « limites honnêtes ».
- Un encadré « périmètre et coût » compare « cette reproduction » et « la réplication complète » ; une ligne de commande permet de relire le journal depuis un terminal ; un bouton « copier pour un agent » exporte une version compacte.

### 2.4 Space « Portfolio-Optimization… » (Gradio)
- Quatre onglets : tableau de bord en direct, prévision et analyse, analyste de données historiques, simulation historique.
- Premier onglet : deux indicateurs en tête, courbe agent contre référence (benchmark), anneau de répartition actuelle, tableau des dernières transactions.
- Le README affiche une comparaison avec la stratégie de référence en colonne, la meilleure valeur en gras, le coût de transaction et la fenêtre de test énoncés, et une section « parcours de recherche » qui liste cinq hypothèses ayant échoué.

### 2.5 Interactive DeepRL Demo
- Démo entièrement côté navigateur (agents pré-entraînés rejoués, pas d'apprentissage en direct).
- Cases « Draw joints / lidars / observations / rewards » : une case par couche d'information superposable.
- Environnement personnalisable (curseurs groupés sous des titres), enregistrement d'un environnement sous un nom et une description, rechargement ou téléchargement en JSON ; bascule English/Français ; bloc de citation BibTeX.

### 2.6 OpenWebRL
- Page unique avec navigation par ancres (Résumé, Méthode, Résultats, Dynamique, Ablations, Cas, BibTeX).
- Rangée de cartes de chiffres clés avec écart par rapport à une référence ; chaque analyse suit le schéma « question en sous-titre → figure → légende qui précise le cadre d'évaluation → paragraphe « Constat » en gras ».
- Tableau avec meilleure valeur en gras et seconde soulignée, notes de source par ligne ; rangée de boutons Article / Code / Données / Modèles ; BibTeX copiable.

### 2.7 OR Toolkit (SMU)
- Formulaire minimal : titre du modèle, zone de saisie pré-remplie d'un exemple lisible dont les contraintes sont nommées, lien d'aide à côté du formulaire.

### 2.8 Documentation Google OR-Tools
- Navigation latérale organisée par famille de problèmes avec une page « Présentation » par famille, puis une page par problème (sacs à dos, plusieurs sacs, bin packing).
- Page type : définition, exemple chiffré (50 objets, capacité 850), étapes calquées sur le programme (données, solveur, appel, résultat), sortie attendue reproduite telle quelle (valeur totale, poids total, objets emballés), programme complet en fin de page, remarque sur les données entières, pied de page daté avec licence.
- Fil d'Ariane, sélecteur de langue (plus de vingt) accompagné d'un avertissement sur les traductions automatiques.

---

## 3. Suggestions d'amélioration

### A. Pédagogie et narration

- [ ] **UI-01 · Titres sous forme de question et phrase de promesse** — Chaque page s'ouvre par la question à laquelle elle répond (ex. Comparaison : « L'agent bat-il l'algorithme standard sur *cette* instance ? ») suivie d'une phrase annonçant ce que l'utilisateur va voir. *Inspiré de* PAIR, OpenWebRL. *Pages* toutes. *Effort* S · *Priorité* 🟠 · *Risque* faible ; textes à valider (cohérence avec les questions QR1 à QR5 du mémoire).
- [ ] **UI-02 · Consignes à l'impératif à côté de chaque contrôle** — Un court texte d'aide placé au-dessus de chaque groupe de contrôles (« Essayez une classe SC pour voir le glouton perdre son pouvoir discriminant »). *Inspiré de* PAIR. *Pages* Instance, Comparaison, Politique. *Effort* S · 🟠.
- [ ] **UI-03 · Prédire puis révéler (page Politique)** — Avant d'afficher la table Q apprise, demander à l'utilisateur de choisir l'opérateur qu'il pense préféré dans un état donné (diversité faible, stagnation élevée…), puis afficher la préférence réelle de l'agent. *Inspiré de* PAIR (saillance). *Effort* M · 🟢 · *Remarque* utile surtout pour la soutenance et la formation ; ne doit pas gêner la lecture directe (bouton « Tout afficher »).
- [ ] **UI-04 · Phrase « Constat » sous chaque graphique** — Une phrase de lecture en gras, distincte du texte d'interprétation déjà présent (`contenus.py`) : ce qu'il faut retenir en une ligne. *Inspiré de* OpenWebRL. *Effort* S · 🔴. *Contrainte* à maintenir synchronisée avec le mémoire (règle de synchronisation des interprétations de figures).
- [ ] **UI-05 · Cadre d'évaluation dans chaque légende** — Préciser sous chaque figure : campagne, nombre d'instances, nombre d'exécutions, budget, référence de l'écart. *Inspiré de* OpenWebRL, Portfolio (coût et fenêtre de test énoncés). *Effort* S · 🔴 · *Bénéfice* cohérent avec l'honnêteté scientifique du mémoire.
- [ ] **UI-06 · Détails méthodologiques repliables** — Déplacer les paragraphes de méthode (formules, protocole, tests statistiques) dans des volets repliables sous la figure, avec un titre explicite. *Inspiré de* PAIR (notes numérotées), CNN Explainer (long texte sous la vue). *Effort* M · 🟠 · *Risque* le composant « volet » de Taipy doit être testé avec le thème sombre et la mise en page actuelle.
- [ ] **UI-07 · Remarques de mise en garde (« Remarque »)** — Un encadré standard pour les contraintes pratiques (ex. « la programmation dynamique exige des poids entiers et une capacité modérée »). *Inspiré de* OR-Tools. *Effort* S · 🟢. Le style d'encadré existe déjà (`.callout`).
- [ ] **UI-08 · Info-bulles de glossaire sur les sigles** — Survol ou focus sur un sigle (AG, QL, UCB1, UX+BF3, PLNE…) affichant sa définition issue de `nomenclature.xlsx`. *Inspiré de* CNN Explainer (explication attachée aux éléments). *Effort* M · 🟠 · *Contrainte* accessibilité (voir UI-32 et UI-33) et source unique du glossaire.

### B. Visualisation du fonctionnement

- [ ] **UI-09 · Vue d'ensemble « instance → AG → agent → résultat » avec détail à la demande** — Un schéma permanent du pipeline, chaque bloc cliquable ouvrant son détail (paramètres, état courant, dernière valeur). *Inspiré de* CNN Explainer (vue d'ensemble puis détail). *Page* Accueil ou Comparaison. *Effort* L · 🟠 · *Faisabilité* à vérifier : Taipy n'offre pas de graphe cliquable natif ; envisager un schéma SVG avec des boutons associés.
- [ ] **UI-10 · Rejouer l'évolution d'une exécution** — Un curseur de génération (0 à 200) affichant, pour la méthode choisie, le meilleur individu, la diversité, l'opérateur choisi par l'agent et la valeur courante. *Inspiré de* DeepRL Demo (visualiser l'agent), CNN Explainer (interaction temporelle). *Page* Comparaison. *Effort* L · 🟠 · *Prérequis* conserver l'historique complet de l'exécution (déjà produit pour les courbes de convergence, à confirmer).
- [ ] **UI-11 · Couches superposables sur la table Q** — Cases « Valeurs Q », « Politique gloutonne », « Nombre de visites par état », comme les cases « Draw… » de la démo. *Inspiré de* DeepRL Demo. *Page* Politique apprise. *Effort* M · 🟠 · *Prérequis* disposer des compteurs de visites par état (non enregistrés aujourd'hui ? à vérifier dans les résultats d'entraînement).
- [ ] **UI-12 · Répartition des opérateurs au fil des générations** — Aires empilées montrant la part de chaque couple (croisement, mutation) choisie par génération, par contrôleur (aléatoire, UCB1, QL). *Inspiré de* Portfolio (aires empilées de l'allocation), qui explique un comportement et pas seulement un score. *Page* Politique ou Comparaison. *Effort* M · 🟠 · *Lien mémoire* figure sur la fréquence des couples d'opérateurs (chapitre 7).
- [ ] **UI-13 · Vue « quels objets ? » par méthode** — Nuage profit–poids avec les objets retenus par chaque méthode en couleur et mise en évidence des objets sur lesquels deux méthodes divergent. *Page* Comparaison. *Effort* M · 🟠 · *Bénéfice* rend visible la différence entre solutions voisines (écarts de 0,01 % invisibles dans un tableau).
- [ ] **UI-14 · Échelle de lecture unique et légendée** — Fixer un encodage de couleur par grandeur (écart, rang, valeur Q), avec légende chiffrée sous chaque graphique, et l'énoncer dans le texte avant la figure. *Inspiré de* CNN Explainer (légendes chiffrées), PAIR (encodage énoncé d'abord). *Effort* S · 🟠 · *Contrainte* palette lisible en thème clair, sombre et pour les daltoniens.

### C. Comparaison et résultats

- [ ] **UI-15 · Rangée de cartes avec écart à la référence** — En tête de la page Comparaison et de Résultats : valeur de la méthode apprise, valeur de l'AG standard et écart relatif, avec une ligne de contexte. *Inspiré de* OpenWebRL, Portfolio. *Effort* S · 🟠 · Les cartes d'indicateurs existent (`.kpi-card`).
- [ ] **UI-16 · Tableaux : meilleure valeur en gras, seconde soulignée, notes de source** — Mise en forme uniforme des tableaux de résultats, avec une colonne ou une note indiquant d'où vient chaque ligne (campagne, référence). *Inspiré de* OpenWebRL, Portfolio. *Effort* M · 🟠 · *Contrainte* cohérence avec la mise en valeur déjà présente dans les tableaux du mémoire (vert, rouge).
- [ ] **UI-17 · Sortie « attendue » verbatim sur une instance** — Panneau reproduisant, pour une même instance, la valeur totale, le poids total et la liste des objets pour AG+QL, programmation dynamique et PLNE, à la manière d'une sortie de programme. *Inspiré de* OR-Tools. *Page* Instance ou Comparaison. *Effort* M · 🔴 · *Bénéfice* lecture immédiate de la réponse à « la PLNE est-elle toujours meilleure ? ».
- [ ] **UI-18 · Page ou section « Résultats négatifs et hypothèses écartées »** — Présenter explicitement ce qui n'a pas marché (QL en ligne = hasard, échec du transfert vers le sac à dos multidimensionnel, glouton meilleur à n ≥ 5 000, cas des machines virtuelles). *Inspiré de* Portfolio (« parcours de recherche »), journal « limites honnêtes ». *Effort* S · 🔴 · *Lien* règle d'honnêteté scientifique du projet ; ces résultats sont déjà dans la page Hypothèses, il s'agit de les rendre plus visibles.
- [ ] **UI-19 · Séparer « en direct » et « historique »** — Distinguer visuellement l'exécution lancée par l'utilisateur et les résultats des campagnes précalculées. *Inspiré de* Portfolio (tableau de bord en direct et simulation historique). *Effort* S · 🟢 · *Remarque* déjà partiellement le cas (Comparaison / Résultats) ; il s'agit d'un marquage plus net (étiquette, couleur).

### D. Reproductibilité, export et citation

- [ ] **UI-20 · Bouton « Exporter la configuration et la graine »** — Téléchargement d'un fichier JSON (version de l'application, instance, paramètres, graine, budget) permettant de refaire exactement une exécution. *Inspiré de* DeepRL Demo (export JSON), Space « delayed-obs » (journal relisible). *Effort* M · 🔴 · *Bénéfice* reproductibilité, cœur du mémoire.
- [ ] **UI-21 · Import d'une configuration exportée** — Contrepartie de UI-20 : recharger un fichier JSON pour recréer l'instance et les réglages. *Effort* M · 🟠 · *Dépend de* UI-20 · *Risque* validation des fichiers importés (taille, format, valeurs bornées) pour ne pas contourner les limites de ressources.
- [ ] **UI-22 · Enregistrer une instance générée avec nom et description** — Dialogue « Nom / Description / Enregistrer » ; liste des instances enregistrées, rechargeables ou téléchargeables. *Inspiré de* DeepRL Demo. *Page* Instance et Scénarios. *Effort* M · 🟠 · *Lien* la page Scénarios gère déjà des scénarios Taipy ; éviter un doublon.
- [ ] **UI-23 · Bloc « Citer cette application » et rangée de liens** — Bouton « copier » BibTeX et ligne Article / Code / Données / Version, avec date de dernière mise à jour et licence en pied de page. *Inspiré de* PAIR, OpenWebRL, DeepRL Demo, OR-Tools. *Page* À propos et pied de page commun. *Effort* S · 🟠.
- [ ] **UI-24 · Titre donné à chaque exécution** — Champ « titre » facultatif pour nommer une exécution (par exemple « SC, n = 500, graine 12 ») et les retrouver dans l'historique. *Inspiré de* OR Toolkit (champ de titre du modèle). *Effort* S · 🟢.

### E. Présentation du problème d'optimisation

- [ ] **UI-25 · Modèle mathématique à côté de l'instance** — Afficher le modèle (maximiser Σ vᵢxᵢ sous Σ wᵢxᵢ ≤ C, ou version multidimensionnelle) avec les valeurs de l'instance courante. *Inspiré de* OR-Tools (définition puis exemple chiffré), OR Toolkit (modèle lisible). *Page* Instance. *Effort* M · 🟠 · *Faisabilité* rendu des formules à vérifier avec Taipy (texte formaté ou image pré-rendue).
- [ ] **UI-26 · Exemple de départ chiffré avant toute exécution** — Une petite instance fixée (quelques objets, capacité) montrant la solution optimale et le raisonnement du glouton, avant d'inviter à générer sa propre instance. *Inspiré de* OR-Tools. *Page* Accueil ou Instance. *Effort* M · 🟠.
- [ ] **UI-27 · Contraintes nommées pour le sac à dos multidimensionnel** — Étiqueter les ressources (poids, volume ; processeur, mémoire, stockage) dans les résultats pour relire chaque contrainte. *Inspiré de* OR Toolkit. *Page* Cas d'usage. *Effort* S · 🟢.

### F. Navigation et architecture de l'information

- [ ] **UI-28 · Navigation interne par ancres sur les pages longues** — Liste d'ancres (Paramètres, Résultats, Interprétation…) en haut des pages Comparaison, Politique et Hypothèses. *Inspiré de* OpenWebRL. *Effort* S · 🟠.
- [ ] **UI-29 · Regroupement des pages par familles** — Entrées de menu groupées (Explorer : Instance ; Comparer : Comparaison, Politique ; Résultats : Résultats, Hypothèses, Cas d'usage ; Outils : Scénarios) et fil d'Ariane. *Inspiré de* OR-Tools (famille puis problème). *Effort* M · 🟠 · *Risque* la barre d'onglets actuelle est volontairement simple ; tester sur écran étroit (déjà géré par la version UX).
- [ ] **UI-30 · Bascule de langue français / anglais** — Interface bilingue, avec avertissement si la traduction est automatique. *Inspiré de* DeepRL Demo (English/Français), OR-Tools (sélecteur de langue). *Effort* L · 🟢 · *Remarque* utile pour une diffusion internationale ; impose de traduire aussi `contenus.py` et de maintenir deux jeux de textes synchronisés avec le mémoire.
- [ ] **UI-31 · Visite guidée de première utilisation** — Court parcours en quatre ou cinq étapes (générer, lancer, comparer, lire la politique) proposé à la première visite et rappelable. *Inspiré de* DeepRL Demo (« Getting Started »), CNN Explainer (vidéo). *Effort* M · 🟠 · *Lien* le guide `docs/guide_parcours_plateforme.md` fournit déjà le contenu.

### G. Accessibilité et robustesse

- [ ] **UI-32 · Alternative textuelle pour chaque graphique interactif** — Tableau de données ou description pour chaque courbe, carte de chaleur et nuage, accessible au clavier. *Inspiré de* la réserve observée sur PAIR (interactions au survol seulement). *Effort* M · 🔴 · *Lien* travail d'accessibilité engagé dans la version UX (WCAG 2.2).
- [ ] **UI-33 · Aucune information uniquement au survol** — Vérifier que toute info-bulle est aussi disponible au focus et au toucher. *Effort* S · 🔴.
- [ ] **UI-34 · Palette sûre pour les daltoniens** — Valider les échelles (rouge–bleu divergente notamment) avec une simulation de daltonisme, et doubler la couleur par une forme ou une étiquette. *Effort* S · 🟠.
- [ ] **UI-35 · Mode « démonstration » précalculé** — Rejeu de résultats déjà calculés (courbes, politiques) sans serveur de calcul, pour la page vitrine statique (Hugging Face Space statique) et pour la soutenance en cas de panne. *Inspiré de* DeepRL Demo (agents rejoués dans le navigateur). *Effort* L · 🟠 · *Lien* dossier `vitrine/` existant ; données à exporter en JSON.

### H. Idées examinées et écartées

- **Explications générées par un modèle de langage** (Portfolio, « analyste de risque ») : non retenu. Les justifications automatiques ne sont pas validées, et le mémoire exige une déclaration d'usage de l'IA exacte.
- **Tableau de bord « en direct » avec données de marché** : sans objet pour ce projet.
- **Arbre de sections latéral de type journal** (Space « delayed-obs ») : intéressant pour un compte rendu d'expériences, mais redondant avec le menu actuel ; à reconsidérer si le nombre de pages augmente.
- **Calcul côté navigateur de l'algorithme génétique** : hors de portée de Taipy ; seul le rejeu de résultats précalculés est envisagé (UI-35).
- **Bouton « copier pour un agent »** : non retenu à ce stade (pas de besoin identifié).

---

## 4. Proposition de regroupement en versions

| Version proposée | Contenu | Raison |
|---|---|---|
| **Prochaine mineure (textes et petits ajouts)** | UI-01, 02, 04, 05, 07, 14, 15, 18, 23, 24, 28, 33 | Peu d'effort, fort gain de clarté, sans changement d'architecture |
| **Mineure suivante (reproductibilité et lecture des résultats)** | UI-16, 17, 20, 21, 25, 26, 32, 34 | Renforce l'argument de reproductibilité et l'accessibilité |
| **Mineure ultérieure (visualisations)** | UI-10, 11, 12, 13, 22, 29, 31 | Demande des données supplémentaires (historique complet, visites par état) et des tests visuels |
| **Longue échéance** | UI-09, 30, 35 | Fort effort ou dépendance externe (traduction, vitrine statique) |

Retours à déterminer avec l'auteur : l'ordre réel dépend de la date de soutenance (non fixée) et des corrections du mémoire encore en cours.

---

## 5. Règles à respecter pour toute implémentation

- Aucun mot « Taipy » dans l'interface visible ; polices et tailles conformes aux préférences déjà arrêtées pour la plateforme (Montserrat 19/23).
- Tout texte d'interprétation d'une figure modifié dans l'application doit l'être aussi dans le mémoire, et inversement (`contenus.py` ↔ chapitre 7).
- Aucun chiffre modifié sans relancer la campagne ; les résultats négatifs restent affichés.
- Tout calcul lourd continue de passer par `ressources.py` (processus séparé, file, limites) ; une fonction d'import (UI-21) ne doit jamais contourner ces limites.
- Les nouvelles fonctions sont d'abord développées dans la version UX (`03_REALISATION_RL_GA_KP_UX/`), comparées à la version de référence, puis reportées.
- Tests : étendre `tests/` (application, ressources) et rejouer les captures (`app_taipy/captures.py`) après chaque lot.

---

## 6. Sources consultées (30 octobre 2026)

- Explorables de PAIR : <https://pair.withgoogle.com/explorables/>
- CNN Explainer : <https://poloclub.github.io/cnn-explainer/>
- Space « icml26-delayed-obs-rl-repro » : <https://huggingface.co/spaces/Crusadersk/icml26-delayed-obs-rl-repro>
- Space « Portfolio-Optimization-with-Deep-Reinforcement-Learning » : <https://huggingface.co/spaces/DanielKiani/Portfolio-Optimization-with-Deep-Reinforcement-Learning>
- Interactive DeepRL Demo : <https://developmentalsystems.org/Interactive_DeepRL_Demo/>
- OpenWebRL : <https://openwebrl.github.io/>
- OR Toolkit (SMU), programmation linéaire binaire : <https://s2.smu.edu/~barr/ortoolkit/blp.html>
- Documentation Google OR-Tools : <https://developers.google.com/optimization?hl=fr>
