# Plan : page « Comprendre l'algorithme » en version Taipy native (option b de la décision D-11)

Décision de l'auteur du 24/11/2026 : l'option (a) (page HTML intégrée par un cadre `iframe`, déjà réalisée dans la branche `ux-ui`) est retenue pour le moment ; l'option (b) est **planifiée** pour le long terme, si l'animation HTML convainc. Aucun développement n'est lancé ici.

## 1. Objectif

Montrer le **vrai code** en action : chaque clic exécute une étape de l'algorithme génétique avec `GeneticAlgorithm` (`rlga_kp/ga.py` : `init_population`, `evaluate`, `repair`, `tournament`, `crossover`, `mutate`, `observation`) et, pour le pilotage, un contrôleur de `rlga_kp/controllers.py` (`QLearningController` chargé avec `Q_OOD.json`), sur la petite instance de cinq objets de l'animation.

## 2. Principe

- État de session Taipy : instance, population courante, génération, dernier état observé, dernière action, valeurs de la ligne de la table Q consultée, historique des meilleurs profits.
- Un bouton « Étape suivante » exécute **une génération** découpée en sous-étapes (évaluation, sélection, croisement, mutation, élitisme) ; un bouton « Précédent » restitue l'état mémorisé (pile d'états) sans recalcul.
- Rendu : tableau de la population (gènes colorés), jauges de diversité et de stagnation, barres de la ligne de la table Q consultée (composant `chart` ou tableau stylé), graphique de la courbe du meilleur profit.
- Graine fixe modifiable (reproductibilité), bouton « Tirage différent ».

## 3. Contraintes à respecter

| Contrainte | Conséquence |
|---|---|
| Taipy 4.1.1 : une interaction = un aller-retour serveur | latence perceptible ; pas d'animation fluide, seulement des changements d'état ; transitions CSS sur les classes pour atténuer |
| Pas de `Scattergl` (WebGL) | graphiques en SVG seulement |
| Tableau initialisé vide = colonnes figées | initialiser avec des valeurs factices de la bonne forme |
| Render gratuit : 512 Mo, 0,1 CPU | calcul minuscule (5 objets, 4 individus) : exécution directe acceptable, mais toute option « 100 générations d'un clic » passe par `app_taipy/ressources.py` (processus séparé, file, limites) |
| `RLIMIT_AS` < 1 Go empêche NumPy/SciPy | ne pas abaisser la limite pour ce processus |
| État partagé entre utilisateurs | état de session par `State`, jamais global |
| Thème clair/sombre | variables CSS existantes de l'application |

## 4. Étapes proposées

1. **Prototype** (1 jour) : une page avec population + bouton d'étape ; vérifier la latence sur Render et en local.
2. **Cohérence** : les exemples numériques du mémoire (mots 11010, 10100…) doivent être reproductibles avec une graine donnée ; sinon l'afficher clairement (« exemple tiré au hasard »).
3. **Étape Q-learning** : charger la table figée, afficher la ligne de l'état courant et l'action choisie (ε = 0 pour l'affichage, avec l'option ε = 0,05 comme dans les expériences).
4. **Tests** : tests unitaires de la logique d'étape (indépendante de l'interface), test de l'application (Playwright, port ≠ 5060), ajout aux 36 tests existants.
5. **Décision de remplacement** : comparer à la version HTML (fluidité, fidélité, charge) ; si la version native est retenue, retirer le cadre `iframe` ; sinon la conserver comme page « Code en action » complémentaire.

## 5. Critères d'arrêt

Latence d'une étape > 500 ms sur l'hébergement gratuit, ou consommation mémoire > 60 % de 512 Mo : conserver l'option (a).
