(() => {
  "use strict";
  const home = document.querySelector("[data-motion-home]");
  if (!home) return;
  const media = window.matchMedia("(prefers-reduced-motion: reduce)");
  let paused = media.matches;
  function setPaused(value) {
    paused = Boolean(value);
    home.classList.toggle("ka-motion-paused", paused);
    home.dispatchEvent(new CustomEvent("ka-motion-change", {detail:{paused}}));
  }
  setPaused(paused);
  media.addEventListener?.("change", event => setPaused(event.matches));

  // Use the same premium illustrated hero on every device. Keep subtle depth
  // and floating animation; never replace it with the old procedural WebGL scene.
  const heroStage = document.getElementById("ka-stage");
  if (heroStage) {
    const properties = ["--hero-rx","--hero-ry","--hero-x","--hero-y"];
    const resetHero = () => properties.forEach(name => heroStage.style.removeProperty(name));
    if (matchMedia("(hover: hover) and (pointer: fine)").matches) {
      heroStage.addEventListener("pointermove", event => {
        if (paused) { resetHero(); return; }
        const rect = heroStage.getBoundingClientRect();
        const x = Math.max(-.5,Math.min(.5,(event.clientX-rect.left)/rect.width-.5));
        const y = Math.max(-.5,Math.min(.5,(event.clientY-rect.top)/rect.height-.5));
        heroStage.style.setProperty("--hero-rx", (-y*5).toFixed(2)+"deg");
        heroStage.style.setProperty("--hero-ry", (x*7).toFixed(2)+"deg");
        heroStage.style.setProperty("--hero-x", (x*10).toFixed(2)+"px");
        heroStage.style.setProperty("--hero-y", (y*8).toFixed(2)+"px");
      });
      heroStage.addEventListener("pointerleave", resetHero);
      home.addEventListener("ka-motion-change", resetHero);
    }
    if ("IntersectionObserver" in window) {
      new IntersectionObserver(entries => {
        heroStage.classList.toggle("ka-artwork-offscreen", !entries[0].isIntersecting);
      },{rootMargin:"120px"}).observe(heroStage);
    }
  }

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
    const terms = (search?.value || "").trim().toLocaleLowerCase().split(/\s+/).filter(Boolean);
    let matches = 0;
    for (const card of cards) {
      const visible = (currentKind === "all" || card.dataset.programKind === currentKind) &&
        terms.every(term => card.textContent.toLocaleLowerCase().includes(term));
      card.hidden = !visible;
      if (visible) {matches++;card.classList.add("ka-in-view");}
    }
    buttons.forEach(button => button.setAttribute("aria-pressed", String(button.dataset.kind === currentKind)));
    if (noResults) noResults.hidden = matches > 0;
    const results = document.getElementById("ka-results");
    if (results) {
      results.hidden = false;
      results.textContent = "Showing " + matches + " of " + cards.length + " featured programs";
    }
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

  // A bounded local exercise. No eval(), no backend execution, no data collection.
  const score = document.getElementById("ka-score");
  const scoreValue = document.getElementById("ka-score-value");
  const codeScore = document.getElementById("ka-code-score");
  const run = document.getElementById("ka-run-example");
  const result = document.getElementById("ka-code-result");
  const state = document.getElementById("ka-output-state");
  if (score && scoreValue && codeScore && run && result && state) {
    document.getElementById("ka-lab-input").hidden = false;
    run.hidden = false;
    let executed = Number(score.value);
    const status = (label, pending) => {
      state.replaceChildren(document.createElement("i"), document.createTextNode(label));
      state.classList.toggle("ka-awaiting", pending);
    };
    const changed = () => {
      const value = Number(score.value);
      scoreValue.textContent = String(value);
      codeScore.textContent = String(value);
      status(value === executed ? "Example result" : "Ready to run", value !== executed);
      if (value !== executed) result.textContent = "Run the example to see the new result.";
      else renderOutput(executed);
    };
    function renderOutput(value) {
      const prompt = document.createElement("span");
      prompt.className = "ka-prompt-symbol";
      prompt.setAttribute("aria-hidden","true");
      prompt.textContent = "›";
      result.replaceChildren(prompt, document.createTextNode(value >= 50 ? " Passed!" : " Try again."));
    }
    score.addEventListener("input", changed);
    run.addEventListener("click", () => {
      executed = Number(score.value);
      renderOutput(executed);
      status("Completed", false);
      const panel = result.closest(".ka-output-panel");
      panel.classList.remove("ka-output-flash");
      if (!paused) { void panel.offsetWidth; panel.classList.add("ka-output-flash"); }
      if (matchMedia("(max-width: 640px)").matches && panel.getBoundingClientRect().bottom > innerHeight - 10) {
        panel.scrollIntoView({block:"end", behavior:paused ? "instant" : "smooth"});
      }
    });
  }

  // Let students explore each phase without leaving the homepage.
  const journeyNav = home.querySelector(".ka-journey-nav");
  const journeyButtons = [...home.querySelectorAll("[data-journey]")];
  const journeyPanels = [...home.querySelectorAll("[data-journey-panel]")];
  if (journeyNav && journeyButtons.length && journeyPanels.length) {
    journeyNav.hidden = false;
    function chooseStage(name, animated) {
      journeyButtons.forEach(b => b.setAttribute("aria-pressed", String(b.dataset.journey === name)));
      journeyPanels.forEach(panel => {
        panel.hidden = panel.dataset.journeyPanel !== name;
        panel.classList.remove("ka-stage-enter");
        if (!panel.hidden && animated && !paused) {
          void panel.offsetWidth;
          panel.classList.add("ka-stage-enter");
        }
      });
    }
    journeyButtons.forEach(b => b.addEventListener("click", () => chooseStage(b.dataset.journey, true)));
    chooseStage(journeyButtons[0].dataset.journey, false);
  }
  // Subtle pointer depth on desktop only; touch devices retain a stable layout.
  if (matchMedia("(hover: hover) and (pointer: fine)").matches) {
    cards.forEach(card => {
      const art = card.querySelector(".ka-art");
      if (!art) return;
      const clear = () => { art.style.removeProperty("--card-x");art.style.removeProperty("--card-y"); };
      art.addEventListener("pointermove", e => {
        if (paused) { clear();return; }
        const rect = art.getBoundingClientRect();
        art.style.setProperty("--card-x", ((.5-(e.clientY-rect.top)/rect.height)*14).toFixed(2)+"deg");
        art.style.setProperty("--card-y", (((e.clientX-rect.left)/rect.width-.5)*16).toFixed(2)+"deg");
      });
      art.addEventListener("pointerleave", clear);
      home.addEventListener("ka-motion-change", clear);
    });
  }
})();
