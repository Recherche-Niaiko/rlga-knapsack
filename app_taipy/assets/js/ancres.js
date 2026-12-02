/* SPDX-License-Identifier: MIT
 * Copyright (c) 2026 RALAIVAO Niaiko Michaël
 * Sommaire de la page « Présentation » : les liens « #section » défilent en douceur jusqu'à la section
 * correspondante, sans rechargement ni retour à la page d'accueil (le routeur de l'application
 * interprète sinon « /#section » comme une nouvelle adresse). La section atteinte apparaît par un
 * léger fondu ascendant ; le lien du sommaire correspondant à la section visible est mis en évidence.
 * Chargé par la balise <head> de la page ; protégé contre un double chargement.
 */
(function () {
  if (window.__ancresPresentation) return;
  window.__ancresPresentation = true;
  var reduit = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  function cible(id) {
    var el = document.getElementById(id);
    return el && el.closest(".page-presentation") ? el : null;
  }

  function atteindre(el, id, historique) {
    el.scrollIntoView({ behavior: reduit ? "auto" : "smooth", block: "start" });
    if (historique) {
      try { history.replaceState(history.state, "", location.pathname + location.search + "#" + id); } catch (e) {}
    }
    if (!reduit) {
      el.classList.remove("section-atteinte");
      void el.offsetWidth;            /* relance l'animation si l'on clique deux fois sur le même lien */
      el.classList.add("section-atteinte");
      el.addEventListener("animationend", function () { el.classList.remove("section-atteinte"); }, { once: true });
    }
  }

  /* Phase de capture : le clic est traité avant le routeur de l'application. */
  document.addEventListener("click", function (ev) {
    if (ev.defaultPrevented || ev.button !== 0 || ev.metaKey || ev.ctrlKey || ev.shiftKey || ev.altKey) return;
    var a = ev.target.closest && ev.target.closest('a[href^="#"]');
    if (!a) return;
    var id = decodeURIComponent(a.getAttribute("href").slice(1));
    var el = id && cible(id);
    if (!el) return;
    ev.preventDefault();
    ev.stopPropagation();
    atteindre(el, id, true);
  }, true);

  /* Lien du sommaire actif selon la section visible. */
  var observateur = null, suivi = null;
  function suivre() {
    var liens = document.querySelectorAll(".page-presentation .sommaire a[href^='#']");
    if (!liens.length || !("IntersectionObserver" in window)) return false;
    if (liens[0] === suivi) return true;   /* déjà suivi (la page n'a pas été reconstruite) */
    suivi = liens[0];
    if (observateur) observateur.disconnect();
    observateur = new IntersectionObserver(function (entrees) {
      entrees.forEach(function (e) {
        if (!e.isIntersecting) return;
        liens.forEach(function (l) {
          l.classList.toggle("actif", l.getAttribute("href") === "#" + e.target.id);
        });
      });
    }, { rootMargin: "-30% 0px -60% 0px" });
    liens.forEach(function (l) {
      var s = cible(l.getAttribute("href").slice(1));
      if (s) observateur.observe(s);
    });
    return true;
  }

  /* Adresse ouverte directement avec une ancre (/presentation#resultats) : attendre le rendu de la page. */
  var essais = 0;
  var minuterie = setInterval(function () {
    essais += 1;
    if (suivre() || essais > 50) {
      clearInterval(minuterie);
      var id = location.hash.slice(1);
      var el = id && cible(decodeURIComponent(id));
      if (el) atteindre(el, id, false);
      /* Retour sur la page après un changement d'onglet : le sommaire est reconstruit. */
      setInterval(suivre, 1000);
    }
  }, 100);
})();
