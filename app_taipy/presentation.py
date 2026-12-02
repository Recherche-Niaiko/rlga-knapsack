# SPDX-License-Identifier: MIT
# Copyright (c) 2026 RALAIVAO Niaiko Michaël
"""Page « Présentation » : une seule page, sans aucun calcul, qui présente le problème, les algorithmes, la
contribution, les résultats, les limites et la fiche « À propos » (auteur, encadrement, architecture,
documents). Les chiffres viennent de contenus.py (synchronisé avec le mémoire)
et les figures de assets/figures/ (script preparer_references.py)."""
from __future__ import annotations

from contenus import CAMPAGNES, FIGURES


def fr(x: float, nd: int = 4) -> str:
    return f"{x:,.{nd}f}".replace(",", " ").replace(".", ",")


def _k(camp: str) -> dict:
    return {t: v for t, v in CAMPAGNES[camp]["kpis"]}


def _figure(fid: str, alt: str) -> str:
    _, titre, lecture = FIGURES[fid]
    return f"""<div class="figure figure-medium">
<img class="img-clair" src="/assets/figures/{fid}.png" alt="{alt}" loading="lazy"></img>
<img class="img-sombre" src="/assets/figures/{fid}_sombre.png" alt="{alt}" loading="lazy"></img>
<p class="legende"><b>{titre}.</b></p>
</div>
<p class="interpretation-txt"><b>Lecture.</b> {lecture}</p>"""


def construire(github_url: str, version: str) -> str:
    e1, e2, e3 = _k("E1 : KP générés"), _k("E2 : Instances de référence"), _k("E3 : Sac à dos multidimensionnel")
    cartes = f"""
<div class="cartes">
<article class="carte carte-ok"><h3>E1 · 54 instances générées</h3>
<p class="valeur">{fr(e1["AG standard"])} % → <b>{fr(e1["QL pré-entraîné"])} %</b></p>
<p class="comp">AG standard → QL pré-entraîné ; opérateurs aléatoires : {fr(e1["Opérateurs aléatoires"])} %</p>
<p>Le pré-entraînement est la meilleure méthode apprise ; le Q-learning en ligne ne fait pas mieux que le hasard.</p></article>
<article class="carte carte-ok"><h3>E2 · 31 instances de référence</h3>
<p class="valeur"><b>{fr(e2["QL pré-entraîné"])} %</b></p>
<p class="comp">AG standard : {fr(e2["AG standard"])} % ; opérateurs aléatoires : {fr(e2["Opérateurs aléatoires"])} %</p>
<p>Meilleure moyenne ; meilleur que la PLNE limitée à 60 s sur quatre instances de Jooken.</p></article>
<article class="carte carte-limite"><h3>E3 · sac à dos multidimensionnel</h3>
<p class="valeur">{fr(e3["AG standard"], 3)} % → {fr(e3["QL pré-entraîné"], 3)} %</p>
<p class="comp">58 instances ; opérateurs aléatoires : {fr(e3["Opérateurs aléatoires"], 3)} %</p>
<p><b>Le transfert échoue :</b> aucun gain propre du pré-entraînement ; la PLNE reste meilleure.</p></article>
<article class="carte carte-limite"><h3>E5 · passage à l'échelle</h3>
<p class="valeur">3 à 8 fois meilleur que l'AG standard</p>
<p class="comp">jusqu'à 10 000 objets</p>
<p>À budget fixe, le glouton devient meilleur que tous les algorithmes génétiques dès 5 000 objets.</p></article>
</div>"""
    limites = """
<table class="tableau-limites">
<caption>Limites relevées, avec ce que montrent les résultats pour chacune</caption>
<thead><tr><th scope="col">Point</th><th scope="col">Ce que montrent les résultats</th></tr></thead>
<tbody>
<tr><th scope="row">Portée du gain</th><td>Faible en valeur absolue (0,0037 point de pourcentage sur E1) ; avantage incertain sur E2 ; aucun gain face au témoin aléatoire sur E3.</td></tr>
<tr><th scope="row">Table figée pendant le test</th><td>Sur E1, la table figée fait aussi bien que la table ajustée pendant l'exécution (0,0072 % contre 0,0074 %, différence non significative) : le gain vient de la politique apprise hors ligne.</td></tr>
<tr><th scope="row">Origine du gain</th><td>Un témoin sans état, qui reproduit les fréquences d'opérateurs de la politique, est dépassé par l'agent lorsque ces fréquences viennent des instances d'entraînement (0,0104 % contre 0,0074 %) ; avec des fréquences calquées sur les instances de test, la différence n'est plus significative. Le résultat dépend donc de la source des fréquences.</td></tr>
<tr><th scope="row">Temps de calcul égal</th><td>À temps de calcul égal (4 s par exécution sur E1, un seul processus), le classement est inchangé : le pilotage réalise 14 % de générations de moins que l'algorithme standard et reste nettement meilleur que lui (0,0069 % contre 0,0375 %), mais l'écart avec les opérateurs aléatoires reste faible (0,0105 %). Le budget est environ trois fois plus grand que celui des campagnes à 200 générations. Sur le sac à dos multidimensionnel, la PLNE à 2 s reste meilleure.</td></tr>
<tr><th scope="row">Transfert</th><td>Non établi vers le sac à dos multidimensionnel ; sur le cas des machines virtuelles, la PLNE reste meilleure.</td></tr>
</tbody></table>"""
    # La balise <head> charge le défilement doux du sommaire (Taipy la transmet au navigateur).
    return f"""<head><script src="/assets/js/ancres.js" defer="defer"></script></head>
<body>
<div class="page-presentation">
<header class="bandeau">
<h1>Un algorithme génétique qui apprend à choisir ses opérateurs</h1>
<p class="sous-titre">Résolution du problème de sac à dos par un algorithme génétique dont les opérateurs sont choisis, à chaque génération, par un agent d'apprentissage par renforcement.</p>
<p class="actions"><a class="bouton bouton-plein" href="/essai">Essayer vous-même</a><a class="bouton" href="/experiences">Reproduire nos expériences</a></p>
<p class="contexte">Mémoire de Master Recherche en Informatique · École Nationale d'Informatique, Université de Fianarantsoa · laboratoire LIMAD, équipe GLoRIA</p>
</header>

<nav class="sommaire" aria-label="Sommaire de la page">
<a href="#probleme">Problème</a><a href="#algorithmes">Algorithmes</a><a href="#contribution">Contribution</a><a href="#resultats">Résultats</a><a href="#limites">Limites</a><a href="#reproduire">Reproduire</a><a href="#a-propos">À propos</a>
</nav>

<section id="probleme" class="bloc">
<h2>Le problème</h2>
<p>Le problème du sac à dos consiste à choisir, parmi n objets caractérisés par un profit et un poids, ceux qui maximisent le profit total sans dépasser la capacité du sac. Chaque objet est pris ou laissé : pour 40 objets, il existe déjà plus de mille milliards de combinaisons, et ce nombre double à chaque objet ajouté (2<sup>n</sup>).</p>
<p>Le problème est difficile (NP-difficile) et sa difficulté dépend des données : lorsque les profits sont fortement corrélés aux poids, tous les objets se ressemblent et l'heuristique gloutonne ne sait plus les départager. Le sac à dos multidimensionnel, avec plusieurs contraintes de ressources, est encore plus difficile.</p>
</section>

<section id="algorithmes" class="bloc">
<h2>Les algorithmes</h2>
<div class="deux-colonnes">
<div><h3>L'algorithme génétique</h3>
<p>Une population de solutions (suites de 0 et de 1) évolue génération après génération : sélection des meilleures, croisement de deux parents, mutation, puis réparation des solutions qui dépassent la capacité. Le meilleur individu est toujours conservé.</p></div>
<div><h3>Le Q-learning</h3>
<p>Un agent observe la population (diversité, stagnation, avancement : 27 états) et choisit l'un des 9 couples (croisement, mutation). Sa récompense est l'amélioration du meilleur individu ; il retient ses préférences dans une table Q.</p></div>
</div>
<details class="deplier">
<summary><span class="deplier-texte"><span class="deplier-titre">Voir l'algorithme pas à pas</span><span class="deplier-indice">Explications animées et plus approfondies, en 10 étapes interactives · mode lecture sur toute la fenêtre</span></span><span class="badge-anim">Animation</span><span class="chevron" aria-hidden="true"></span></summary>
<p>Sur un exemple de cinq objets, l'animation déroule le codage, l'évaluation, la sélection, le croisement, la mutation et l'élitisme, puis le choix du couple d'opérateurs par l'agent. Les calculs se font dans votre navigateur : rien n'est envoyé au serveur. Le bouton « Mode lecture » affiche l'animation sur toute la fenêtre, à la manière d'un lecteur de diapositives (flèches du clavier pour changer d'étape, Échap ou « Fermer » pour revenir à la page).</p>
<iframe class="anim-frame" src="/assets/animation/algorithme_pas_a_pas.html" title="Animation pas à pas de l'algorithme génétique et du pilotage par Q-learning" loading="lazy"></iframe>
</details>
</section>

<section id="contribution" class="bloc">
<h2>La contribution</h2>
<p><b>À chaque génération, l'agent observe l'état de la population et choisit le couple d'opérateurs à appliquer.</b></p>
<div class="trois-cartes">
<article class="carte"><h3>1 · Pilotage par un agent</h3><p>Le choix des opérateurs, habituellement fixé à la main, devient une décision apprise.</p></article>
<article class="carte"><h3>2 · Pré-entraînement hors ligne</h3><p>La table Q est apprise sur des instances faciles, puis réutilisée comme point de départ.</p></article>
<article class="carte"><h3>3 · Transfert évalué honnêtement</h3><p>Le transfert est testé sur des instances plus difficiles et sur un autre problème ; l'échec vers le sac à dos multidimensionnel est conservé.</p></article>
</div>
<p>Le gain mesuré est faible en valeur absolue : voir la section « Limites et perspectives ».</p>
</section>

<section id="resultats" class="bloc">
<h2>Les résultats</h2>
<p>Écart moyen à la meilleure valeur connue (plus il est faible, meilleure est la méthode).</p>
{cartes}
{_figure("fig01_e1_ecart_par_classe", "Écart moyen à l'optimum par classe d'instances et par méthode sur la campagne E1")}
{_figure("fig04_politique_actions", "Fréquence des neuf couples d'opérateurs par phase de la recherche")}
{_figure("fig03_e3_ecart_par_classe", "Écart moyen à la référence sur le sac à dos multidimensionnel (campagne E3)")}
</section>

<section id="limites" class="bloc">
<h2>Limites et perspectives</h2>
{limites}
</section>

<section id="reproduire" class="bloc">
<h2>Reproduire et citer</h2>
<p class="actions"><a class="bouton bouton-plein" href="/essai">Essayer vous-même</a><a class="bouton" href="/experiences">Reproduire nos expériences</a></p>
<p>Code, données et résultats : <a href="{github_url}">{github_url}</a> · version déployée : {version}.</p>
<p class="citation">RALAIVAO, N. M. (2026). <em>Intégration de l'apprentissage par renforcement dans l'algorithme génétique pour la résolution du problème de sac à dos complexe</em> [Mémoire de Master Recherche en Informatique, École Nationale d'Informatique, Université de Fianarantsoa].</p>
</section>

<section id="a-propos" class="bloc">
<h2>À propos</h2>
<div class="deux-colonnes">
<div class="carte">
<h3>Le projet</h3>
<p class="titre-memoire">Intégration de l'apprentissage par renforcement dans l'algorithme génétique pour la résolution du problème de sac à dos complexe</p>
<p>Mémoire de Master Recherche en Informatique.</p>
<ul class="fiche">
<li><b>Auteur :</b>RALAIVAO Niaiko Michaël</li>
<li><b>Encadrement :</b>Pr MAHATODY Thomas ; Dr RABETAFIKA Louis Haja ; Dr RATOVONDRAHONA Alain Josué</li>
<li><b>Établissement :</b>École Nationale d'Informatique, Université de Fianarantsoa</li>
<li><b>Laboratoire :</b>LIMAD, équipe GLoRIA (Génie Logiciel et Recherche émergente en Intelligence Artificielle)</li>
</ul>
<h3 class="sous-bloc">Documents</h3>
<p class="telechargements"><taipy:file_download label="Analyse des résultats (PDF)">{{doc_resultats}}</taipy:file_download>
<taipy:file_download label="Discussion (PDF)">{{doc_discussion}}</taipy:file_download></p>
<p>Technologies : Python, NumPy, SciPy (solveur HiGHS), Pandas, Matplotlib et Plotly.</p>
</div>
<div class="carte">
<h3>Architecture de la plateforme</h3>
<div class="figure">
<img class="img-clair" src="/assets/architecture_plateforme.png" alt="Architecture de la plateforme : interface, file de calcul, processus séparés et résultats figés" loading="lazy"></img>
<img class="img-sombre" src="/assets/architecture_plateforme_sombre.png" alt="Architecture de la plateforme (thème sombre)" loading="lazy"></img>
</div>
<p>Les calculs demandés depuis l'interface passent par une file et s'exécutent dans des processus séparés, avec des limites de temps et de mémoire ; les expériences reproductibles relisent des résultats figés.</p>
</div>
</div>
</section>
</div>
</body>
"""
