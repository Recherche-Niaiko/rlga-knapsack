# Retours de l'auteur sur la version UX

- `RESEARCH_WEB_APP_FOCUS_PROBLEM.png` (30/10/2026) : page « Instance », champ « Graine aléatoire » au focus, version UX (port 5001) : double contour (règle `:focus-visible` globale ajoutée à celle de Material UI).
  Correction : cadre de focus ajouté limité aux boutons, liens et onglets ; règles propres aux champs numériques (hauteur, boutons +/−) et `::selection` retirées. Les champs de saisie reprennent leur rendu d'origine.
