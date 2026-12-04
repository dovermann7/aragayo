/* aragayo.com core client behaviors: theme, KaTeX, search dialog, filters, wikilink previews */

document.addEventListener("DOMContentLoaded", () => {
  const lang = document.body.dataset.lang || "ko";

  // 1. Theme Toggle (Light-first default)
  const themeBtn = document.getElementById("theme-toggle-btn");
  if (themeBtn) {
    themeBtn.addEventListener("click", () => {
      const current = document.documentElement.getAttribute("data-theme") || "light";
      const next = current === "light" ? "dark" : "light";
      document.documentElement.setAttribute("data-theme", next);
      localStorage.setItem("aragayo-theme", next);
      window.dispatchEvent(new CustomEvent("aragayo-theme-change", { detail: { theme: next } }));
    });
  }

  // 2. Render KaTeX Math
  const runKatex = () => {
    if (typeof window.renderMathInElement === "function") {
      window.renderMathInElement(document.body, {
        delimiters: [
          { left: "\\[", right: "\\]", display: true },
          { left: "\\(", right: "\\)", display: false },
        ],
        throwOnError: false,
      });
    }
  };
  runKatex();
  window.addEventListener("load", runKatex);

  // 3. Domain Filter (Essays / Garden)
  const filterBtns = document.querySelectorAll(".filter-btn");
  const grid = document.getElementById("filterable-grid");
  if (filterBtns.length && grid) {
    const applyFilter = (domain) => {
      filterBtns.forEach((b) => b.classList.toggle("active", b.dataset.filter === domain));
      grid.querySelectorAll(".doc-card").forEach((card) => {
        const show = domain === "all" || card.dataset.domain === domain;
        card.style.display = show ? "" : "none";
      });
    };
    filterBtns.forEach((btn) => {
      btn.addEventListener("click", () => applyFilter(btn.dataset.filter || "all"));
    });
    const params = new URLSearchParams(window.location.search);
    const initial = params.get("domain");
    if (initial) applyFilter(initial);
  }

  // 4. Search Dialog (native <dialog> + Cmd/Ctrl+K + backdrop click dismiss)
  const searchDialog = document.getElementById("search-dialog");
  const openSearchBtn = document.getElementById("open-search-btn");
  const closeSearchBtn = document.getElementById("close-search-btn");
  const searchInput = document.getElementById("search-input");
  const searchResults = document.getElementById("search-results");
  let searchIndex = null;

  const ensureSearchIndex = async () => {
    if (searchIndex) return searchIndex;
    try {
      const res = await fetch(`/data/search-${lang}.json`);
      searchIndex = await res.json();
    } catch {
      searchIndex = [];
    }
    return searchIndex;
  };

  const renderSearchResults = (query) => {
    if (!searchResults || !searchIndex) return;
    const q = query.trim().toLowerCase();
    const matches = q
      ? searchIndex.filter((item) => {
          const hay = `${item.title} ${item.summary} ${item.domain} ${item.tags.join(" ")} ${item.body}`.toLowerCase();
          return hay.includes(q);
        })
      : searchIndex.slice(0, 6);

    if (!matches.length) {
      searchResults.innerHTML = `<p class="muted" style="padding:1rem">${searchResults.dataset.empty || "No results"}</p>`;
      return;
    }
    searchResults.innerHTML = matches
      .slice(0, 10)
      .map(
        (m) => `
        <a class="search-result-item" href="${m.url}">
          <div class="search-result-meta">${m.domain} · ${m.collection}</div>
          <div class="search-result-title">${m.title}</div>
          <div class="search-result-summary">${m.summary}</div>
        </a>`
      )
      .join("");
  };

  const openSearch = async () => {
    if (!searchDialog) return;
    await ensureSearchIndex();
    searchDialog.showModal();
    renderSearchResults(searchInput ? searchInput.value : "");
    if (searchInput) searchInput.focus();
  };

  if (openSearchBtn) openSearchBtn.addEventListener("click", openSearch);
  if (closeSearchBtn && searchDialog) closeSearchBtn.addEventListener("click", () => searchDialog.close());
  if (searchDialog) {
    searchDialog.addEventListener("click", (e) => {
      if (e.target === searchDialog) searchDialog.close();
    });
  }
  if (searchInput) {
    searchInput.addEventListener("input", () => renderSearchResults(searchInput.value));
  }
  document.addEventListener("keydown", (e) => {
    if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {
      e.preventDefault();
      if (searchDialog && searchDialog.open) searchDialog.close();
      else openSearch();
    }
  });

  // 5. Wikilink Hover Preview Popover
  const previewBox = document.getElementById("link-preview");
  const wikilinks = document.querySelectorAll(".wikilink[data-preview-slug]");
  if (previewBox && wikilinks.length) {
    let previews = null;
    const loadPreviews = async () => {
      if (previews) return previews;
      try {
        const res = await fetch(`/data/previews-${lang}.json`);
        previews = await res.json();
      } catch {
        previews = {};
      }
      return previews;
    };

    wikilinks.forEach((link) => {
      link.addEventListener("mouseenter", async (e) => {
        const data = await loadPreviews();
        const item = data[link.dataset.previewSlug];
        if (!item) return;
        previewBox.innerHTML = `
          <div class="link-preview-domain" style="color:${item.color}">${item.domain}</div>
          <div class="link-preview-title">${item.title}</div>
          <div class="link-preview-summary">${item.summary}</div>
        `;
        previewBox.hidden = false;
        const rect = link.getBoundingClientRect();
        const top = Math.min(window.innerHeight - 150, rect.bottom + 10);
        const left = Math.min(window.innerWidth - 340, Math.max(12, rect.left));
        previewBox.style.top = `${top}px`;
        previewBox.style.left = `${left}px`;
      });
      link.addEventListener("mouseleave", () => {
        previewBox.hidden = true;
      });
    });
  }
});
