(() => {
  "use strict";
  const home = document.querySelector("[data-motion-home]");
  if (!home) return;
  const media = window.matchMedia("(prefers-reduced-motion: reduce)");
  const motionButton = document.getElementById("ka-motion-toggle");
  let paused = media.matches;
  function setPaused(value) {
    paused = Boolean(value);
    home.classList.toggle("ka-motion-paused", paused);
    if (motionButton) {
      motionButton.setAttribute("aria-pressed", String(paused));
      motionButton.innerHTML = paused ? '<span class="ka-play-icon" aria-hidden="true"></span> Resume motion' : '<span class="ka-pause-icon" aria-hidden="true"></span> Pause motion';
    }
    home.dispatchEvent(new CustomEvent("ka-motion-change", {detail:{paused}}));
  }
  if (motionButton) {motionButton.hidden = false; motionButton.addEventListener("click", () => setPaused(!paused));}
  setPaused(paused);
  media.addEventListener?.("change", event => setPaused(event.matches));

  // Reveal only elements below the fold; never hide content in browsers without IntersectionObserver.
  const revealItems = [...home.querySelectorAll(".ka-reveal")];
  if ("IntersectionObserver" in window && !media.matches) {
    const observer = new IntersectionObserver(entries => {
      for (const entry of entries) {
        if (entry.isIntersecting) {entry.target.classList.add("ka-in-view");observer.unobserve(entry.target);}
      }
    }, {threshold:.07,rootMargin:"0px 0px -15px 0px"});
    revealItems.forEach(el => {
      if (el.getBoundingClientRect().top < window.innerHeight) el.classList.add("ka-in-view");
      else observer.observe(el);
    });
    home.classList.add("ka-motion-enabled");
  }

  const filter = document.getElementById("ka-filter");
  const search = document.getElementById("ka-catalog-search");
  const cards = [...home.querySelectorAll("[data-program-kind]")];
  const buttons = [...home.querySelectorAll("[data-kind]")];
  const noResults = document.getElementById("ka-no-results");
  let currentKind = "all";
  function applyFilter(kind = currentKind, resetSearch = false) {
    currentKind = ["all","courses","internships"].includes(kind) ? kind : "all";
    if (resetSearch && search) search.value = "";
    const query = (search?.value || "").trim().toLocaleLowerCase();
    let matches = 0;
    for (const card of cards) {
      const visible = (currentKind === "all" || card.dataset.programKind === currentKind) &&
        (!query || card.textContent.toLocaleLowerCase().includes(query));
      card.hidden = !visible;
      if (visible) {matches++;card.classList.add("ka-in-view");}
    }
    buttons.forEach(button => button.setAttribute("aria-pressed", String(button.dataset.kind === currentKind)));
    if (noResults) noResults.hidden = matches > 0;
  }
  if (filter && cards.length) {
    filter.hidden = false;
    buttons.forEach(button => button.addEventListener("click", () => applyFilter(button.dataset.kind)));
    search?.addEventListener("input", () => applyFilter());
    home.querySelectorAll("[data-catalog-link]").forEach(link =>
      link.addEventListener("click", () => applyFilter(link.dataset.catalogLink, true)));
    const syncHash = () => {
      if (location.hash === "#courses-strap") applyFilter("courses", true);
      else if (location.hash === "#internships-strap") applyFilter("internships", true);
    };
    window.addEventListener("hashchange", syncHash);
    syncHash();
  }
})();
