// SPDX-License-Identifier: MIT
// Progressive enhancements for the CritX development guidelines shell:
// theme selection, chapter filtering, GFM callouts, responsive tables,
// scroll-spy TOC, responsive disclosures, and code copy controls.

(() => {
  "use strict";

  const root = document.documentElement;
  const STORAGE_KEY = "critx-guidelines-reading-v1";

  const readPrefs = () => {
    try {
      const raw = window.localStorage.getItem(STORAGE_KEY);
      const value = raw && JSON.parse(raw);
      return value && typeof value === "object" && !Array.isArray(value) ? value : {};
    } catch {
      return {};
    }
  };

  const notices = document.querySelectorAll("[data-reading-notice]");
  const writePrefs = (prefs) => {
    try {
      window.localStorage.setItem(STORAGE_KEY, JSON.stringify(prefs));
      for (const notice of notices) notice.textContent = "";
    } catch {
      for (const notice of notices) {
        notice.textContent = "Reading options apply to this page only. Allow site storage to save them.";
      }
    }
  };

  const effectiveTheme = (pref) => {
    if (pref === "dark" || pref === "light") return pref;
    return window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches
      ? "dark"
      : "light";
  };

  const prefs = readPrefs();
  const params = new URLSearchParams(window.location.search);
  const urlTheme = params.get("theme");
  if (urlTheme === "dark" || urlTheme === "light") {
    prefs.theme = urlTheme;
  }

  const toggleBtn = document.querySelector("[data-theme-toggle]");
  const toggleLabel = document.querySelector("[data-theme-label]");
  const optionsDetails = document.querySelector("[data-reading-options]");
  const optionsForm = optionsDetails ? optionsDetails.querySelector("form") : null;

  const applyPrefs = () => {
    if (prefs.theme === "dark" || prefs.theme === "light") {
      root.setAttribute("data-theme", prefs.theme);
    } else {
      root.removeAttribute("data-theme");
    }

    if (prefs.spacing === "relaxed") {
      root.setAttribute("data-reading-spacing", "relaxed");
    } else {
      root.removeAttribute("data-reading-spacing");
    }

    if (prefs.focus === true) {
      root.setAttribute("data-reading-focus", "true");
    } else {
      root.removeAttribute("data-reading-focus");
    }

    const active = effectiveTheme(prefs.theme);
    if (toggleLabel) {
      toggleLabel.textContent = active === "dark" ? "Dark" : "Light";
    }
    if (toggleBtn) {
      toggleBtn.setAttribute(
        "aria-label",
        active === "dark" ? "Switch to light appearance" : "Switch to dark appearance"
      );
    }

    if (optionsForm) {
      const themeSelect = optionsForm.elements.namedItem("theme");
      const spacingSelect = optionsForm.elements.namedItem("spacing");
      const focusInput = optionsForm.elements.namedItem("focus");
      if (themeSelect) themeSelect.value = prefs.theme || "system";
      if (spacingSelect) spacingSelect.value = prefs.spacing || "standard";
      if (focusInput) focusInput.checked = Boolean(prefs.focus);
    }
  };

  if (toggleBtn) {
    toggleBtn.hidden = false;
    toggleBtn.addEventListener("click", () => {
      const next = effectiveTheme(prefs.theme) === "dark" ? "light" : "dark";
      prefs.theme = next;
      writePrefs(prefs);
      applyPrefs();
    });
  }

  if (optionsDetails && optionsForm) {
    optionsDetails.hidden = false;
    optionsForm.addEventListener("change", () => {
      const themeVal = optionsForm.elements.namedItem("theme").value;
      const spacingVal = optionsForm.elements.namedItem("spacing").value;
      const focusVal = optionsForm.elements.namedItem("focus").checked;
      prefs.theme = themeVal === "system" ? undefined : themeVal;
      prefs.spacing = spacingVal === "standard" ? undefined : spacingVal;
      prefs.focus = focusVal ? true : undefined;
      writePrefs(prefs);
      applyPrefs();
    });
    optionsForm.addEventListener("reset", () => {
      window.setTimeout(() => {
        delete prefs.theme;
        delete prefs.spacing;
        delete prefs.focus;
        writePrefs(prefs);
        applyPrefs();
      }, 0);
    });
    document.addEventListener("click", (event) => {
      if (optionsDetails.open && !optionsDetails.contains(event.target)) {
        optionsDetails.open = false;
      }
    });
    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape" && optionsDetails.open) {
        optionsDetails.open = false;
      }
    });
  }

  if (window.matchMedia) {
    window.matchMedia("(prefers-color-scheme: dark)").addEventListener("change", () => {
      if (!prefs.theme) applyPrefs();
    });
  }

  applyPrefs();

  // Responsive disclosure state for sidebar navigation and TOC rail
  const navDetails = document.querySelector("[data-guide-navigation]");
  const tocDetails = document.querySelector("[data-page-contents]");
  const desktopNavMq = window.matchMedia("(min-width: 58.01rem)");
  const desktopTocMq = window.matchMedia("(min-width: 80rem)");

  const syncDisclosures = () => {
    if (navDetails) {
      navDetails.open = desktopNavMq.matches;
    }
    if (tocDetails) {
      tocDetails.open = desktopTocMq.matches;
    }
  };
  desktopNavMq.addEventListener("change", syncDisclosures);
  desktopTocMq.addEventListener("change", syncDisclosures);
  syncDisclosures();

  // Live chapter filter in header
  const searchForm = document.querySelector("[data-guide-search]");
  if (searchForm && navDetails) {
    const input = searchForm.querySelector("input[type='search']");
    const status = searchForm.querySelector("[role='status']");
    const navLists = Array.from(navDetails.querySelectorAll("ul[data-nav-list]"));
    searchForm.hidden = false;

    const filterChapters = () => {
      const query = (input.value || "").trim().toLowerCase();
      let visibleCount = 0;

      for (const ul of navLists) {
        const key = ul.getAttribute("data-nav-list");
        const heading = navDetails.querySelector(`[data-nav-group="${key}"]`);
        let groupVisible = 0;
        for (const li of ul.querySelectorAll("li")) {
          const text = (li.textContent || "").toLowerCase();
          const match = !query || text.includes(query);
          li.hidden = !match;
          if (match) {
            groupVisible += 1;
            visibleCount += 1;
          }
        }
        if (heading) {
          heading.hidden = groupVisible === 0;
        }
      }

      if (query) {
        if (!desktopNavMq.matches) navDetails.open = true;
        status.textContent =
          visibleCount === 0
            ? "No matching chapters"
            : `${visibleCount} ${visibleCount === 1 ? "chapter" : "chapters"} match`;
      } else {
        status.textContent = "";
      }
    };

    input.addEventListener("input", filterChapters);
    searchForm.addEventListener("submit", (event) => {
      event.preventDefault();
      const firstVisible = navDetails.querySelector("ul[data-nav-list] li:not([hidden]) a");
      if (firstVisible) {
        window.location.href = firstVisible.href;
      }
    });

    document.addEventListener("keydown", (event) => {
      const tag = event.target && event.target.tagName;
      if (
        event.key === "/" &&
        !event.ctrlKey &&
        !event.metaKey &&
        !event.altKey &&
        tag !== "INPUT" &&
        tag !== "TEXTAREA" &&
        tag !== "SELECT"
      ) {
        event.preventDefault();
        input.focus();
      } else if (event.key === "Escape" && document.activeElement === input) {
        input.value = "";
        filterChapters();
        input.blur();
      }
    });
  }

  // Upgrade GFM callout blockquotes ([!NOTE], [!TIP], [!IMPORTANT], [!WARNING], [!CAUTION])
  const CALLOUT_RE = /^\s*\[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]\s*/i;
  const CALLOUT_LABELS = {
    note: "Note",
    tip: "Tip",
    important: "Important",
    warning: "Warning",
    caution: "Caution"
  };

  for (const bq of document.querySelectorAll(".guide-article blockquote")) {
    const firstP = bq.querySelector(":scope > p:first-child");
    if (!firstP) continue;
    const firstNode = firstP.firstChild;
    if (!firstNode || firstNode.nodeType !== Node.TEXT_NODE) continue;
    const match = firstNode.textContent.match(CALLOUT_RE);
    if (!match) continue;

    const kind = match[1].toLowerCase();
    bq.setAttribute("data-callout", kind);
    firstNode.textContent = firstNode.textContent.replace(CALLOUT_RE, "");
    if (firstP.firstChild && firstP.firstChild.nodeName === "BR") {
      firstP.firstChild.remove();
    }
    const title = document.createElement("p");
    title.className = "callout-title";
    title.textContent = CALLOUT_LABELS[kind] || kind;
    bq.insertBefore(title, firstP);
    if (!firstP.textContent.trim() && firstP.children.length === 0) {
      firstP.remove();
    }
  }

  // Match the native target, not the row position or the environment prose.
  const platforms = document.getElementById("platform-icons");
  if (platforms) {
    const icons = new Map(Array.from(platforms.content.children, icon => [icon.dataset.target, icon]));
    for (const target of document.querySelectorAll(".guide-article td:first-child > code")) {
      const icon = icons.get(target.textContent);
      if (icon) target.parentElement.nextElementSibling.prepend(icon);
    }
  }

  // Ensure every bare article table sits inside a horizontal scroll wrapper
  for (const table of document.querySelectorAll(".guide-article table")) {
    if (table.closest(".table-scroll")) continue;
    const wrapper = document.createElement("div");
    wrapper.className = "table-scroll";
    wrapper.setAttribute("tabindex", "0");
    table.parentNode.insertBefore(wrapper, table);
    wrapper.appendChild(table);
  }

  // Wrap fenced code blocks with a non-scrolling toolbar for the copy button
  if (navigator.clipboard) {
    for (const pre of document.querySelectorAll(".guide-article pre")) {
      if (pre.closest(".rgd-book") || pre.closest(".code-block")) continue;
      const code = pre.querySelector("code");
      if (!code) continue;
      const wrapper = document.createElement("div");
      wrapper.className = "code-block";
      const bar = document.createElement("div");
      bar.className = "code-block-bar";
      const syntax = (code.getAttribute("data-syntax") || "").trim();
      if (syntax) {
        const lang = document.createElement("span");
        lang.className = "code-block-lang";
        lang.textContent = syntax;
        bar.appendChild(lang);
      }
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "code-copy-btn";
      btn.textContent = "Copy";
      const result = document.createElement("span");
      result.setAttribute("role", "status");
      let clearResult;
      btn.addEventListener("click", async () => {
        window.clearTimeout(clearResult);
        try {
          await navigator.clipboard.writeText(code.textContent || "");
          result.textContent = "Copied";
          clearResult = window.setTimeout(() => { result.textContent = ""; }, 1600);
        } catch {
          result.textContent = "Could not copy. Select the code and copy it manually.";
        }
      });
      bar.append(result, btn);
      pre.parentNode.insertBefore(wrapper, pre);
      wrapper.appendChild(bar);
      wrapper.appendChild(pre);
    }
  }

  // On-page TOC scroll-spy highlighting
  if (tocDetails && "IntersectionObserver" in window) {
    const tocLinks = Array.from(tocDetails.querySelectorAll("a[href^='#']"));
    const pairs = tocLinks
      .map((link) => {
        const id = decodeURIComponent(link.getAttribute("href").slice(1));
        const target = document.getElementById(id);
        return target ? { link, target } : null;
      })
      .filter(Boolean);

    if (pairs.length > 0) {
      const setCurrent = (activeLink) => {
        for (const { link } of pairs) {
          if (link === activeLink) {
            link.setAttribute("aria-current", "location");
          } else {
            link.removeAttribute("aria-current");
          }
        }
      };

      const setCurrentHeading = (heading) => {
        const match = pairs.find((pair) => pair.target === heading);
        if (match) setCurrent(match.link);
      };

      const map = document.querySelector(".cx-guide-map");
      const updateCurrent = (entries = []) => {
        // Two groups can share a row, and the last row may never reach the
        // observer's top band. Prefer the selected group while it is in view.
        const heading = map?.querySelector("h3:target");
        if (heading) {
          const { top, bottom } = heading.getBoundingClientRect();
          if (bottom > 0 && top < window.innerHeight) {
            setCurrentHeading(heading);
            return;
          }
        }

        const visible = entries
          .filter((e) => e.isIntersecting)
          .sort((a, b) => a.boundingClientRect.top - b.boundingClientRect.top);
        if (visible.length) setCurrentHeading(visible[0].target);
      };

      if (map) window.addEventListener("hashchange", () => updateCurrent());
      const observer = new IntersectionObserver(updateCurrent, {
        rootMargin: "-80px 0px -65% 0px", threshold: 0
      });
      for (const { target } of pairs) {
        observer.observe(target);
      }
    }
  }
})();
