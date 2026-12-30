// SPDX-License-Identifier: MIT
// Progressive enhancements for the CritX development guidelines shell:
// reading options, assurance links, GFM callouts, responsive tables,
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

  const prefs = readPrefs();
  const params = new URLSearchParams(window.location.search);
  const urlTheme = params.get("theme");
  if (urlTheme === "dark" || urlTheme === "light") {
    prefs.theme = urlTheme;
  }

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

    if (optionsForm) {
      const themeSelect = optionsForm.elements.namedItem("theme");
      const spacingSelect = optionsForm.elements.namedItem("spacing");
      const focusInput = optionsForm.elements.namedItem("focus");
      if (themeSelect) themeSelect.value = prefs.theme || "system";
      if (spacingSelect) spacingSelect.value = prefs.spacing || "standard";
      if (focusInput) focusInput.checked = Boolean(prefs.focus);
    }
  };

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
  }

  for (const menu of document.querySelectorAll(".reading-options, .doc-assurance-menu")) {
    const closeOutside = (event) => {
      if (menu.open && !menu.contains(event.target)) menu.open = false;
    };
    document.addEventListener("click", closeOutside);
    document.addEventListener("focusin", closeOutside);
    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape" && menu.open) {
        menu.open = false;
        menu.querySelector("summary").focus();
      }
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

  // Keep the original syntax spans and searchable text in place. Each range
  // covers one source line, even when it wraps across several display lines.
  const sourceLines = (code) => {
    const lines = [];
    const transcript = code.querySelector(".tk-prompt") !== null;
    const walker = document.createTreeWalker(code, NodeFilter.SHOW_TEXT);
    let line;
    for (let node = walker.nextNode(); node; node = walker.nextNode()) {
      const token = node.parentElement;
      for (let start = 0; start < node.length;) {
        const newline = node.data.indexOf("\n", start);
        const end = newline < 0 ? node.length : newline + 1;
        if (!line) {
          line = { range: document.createRange(), text: "" };
          line.range.setStart(node, start);
          lines.push(line);
        }
        line.range.setEnd(node, end);
        const part = node.data.slice(start, newline < 0 ? end : newline);
        if (token.matches(".tk-prompt")) {
          line.prompt = true;
        } else {
          if (transcript && token.matches(".tk-out")) line.output = true;
          if (token.matches(".tk-op") && /^\d*<<(?!<)/.test(part)) line.redirect = line.text.length;
          line.text += part;
        }
        if (newline >= 0) line = null;
        start = end;
      }
    }
    return lines;
  };

  const copyGroups = (lines, language) => {
    const posix = ["sh", "shell", "bash", "zsh", "console"].includes(language);
    const escape = posix ? "\\" : ["powershell", "pwsh", "ps1"].includes(language) ? "`"
      : ["cmd", "bat"].includes(language) ? "^" : "";
    const groups = [];
    let delimiter;
    for (const [index, line] of lines.entries()) {
      if (line.output) continue;
      const previous = lines[index - 1];
      if (!line.prompt && previous?.continued) groups.at(-1).last = index;
      else groups.push({ first: index, last: index });

      // ReGen marks shell redirections as operators, excluding quoted <<.
      if (posix && line.redirect != null) {
        const here = /^\d*<<(-?)[ \t]*(?:'([^']+)'|"([^"]+)"|\\?([^\s;&|<>()]+))/.exec(line.text.slice(line.redirect));
        if (here) delimiter = { stripTabs: !!here[1], end: here[2] ?? here[3] ?? here[4] };
      } else if (delimiter && (delimiter.stripTabs ? line.text.replace(/^\t+/, "") : line.text) === delimiter.end) {
        delimiter = null;
      }
      let end = line.text.length;
      while (end && line.text[end - 1] === escape) end--;
      line.continued = !!delimiter || (line.text.length - end) % 2 === 1;
      if (line.prompt) line.text = line.text.trimStart();
    }
    return groups;
  };

  const writeClipboard = async (text) => {
    try {
      await navigator.clipboard.writeText(text);
      return true;
    } catch {
      // Local copies of the guide may lack the asynchronous Clipboard API.
      const field = document.createElement("textarea");
      field.readOnly = true;
      field.className = "sr-only";
      field.value = text;
      const focused = document.activeElement;
      document.body.append(field);
      field.select();
      try {
        return document.execCommand("copy");
      } catch {
        return false;
      } finally {
        field.remove();
        focused?.focus({ preventScroll: true });
      }
    }
  };

  const blocks = new Map();
  const header = document.querySelector(".site-header");
  let activeBlock;
  for (const code of document.querySelectorAll(".guide-article pre > code")) {
    if (code.closest(".rgd-book, [data-rgd], [data-rge-exploration], [data-regen-showcase], .structured-explorer")) continue;
    const pre = code.parentElement;
    const syntax = code.dataset.syntax || code.className.match(/\blanguage-([\w+#.-]+)/)?.[1] || "";
    const lines = sourceLines(code);
    const groups = copyGroups(lines, syntax.toLowerCase());
    if (!groups.length) continue;
    pre.id ||= `code-${blocks.size + 1}`;
    pre.dataset.codeTools = "";

    const tools = document.createElement("span");
    tools.className = "code-tools";
    const status = document.createElement("span");
    status.dataset.codeState = "";
    status.setAttribute("role", "status");
    const language = document.createElement("span");
    language.textContent = syntax;
    const copy = document.createElement("button");
    copy.type = "button";
    copy.textContent = "Copy";
    copy.setAttribute("aria-keyshortcuts", "ArrowUp ArrowDown Escape");
    tools.append(status, language, copy);
    pre.append(tools);

    let selected;
    let timer;
    let revision = 0;
    const groupAt = (line) => groups.find(({ first, last }) => first <= line && line <= last);
    const bounds = (line) => {
      const range = lines[line].range;
      const rect = range.getBoundingClientRect();
      const height = range.getClientRects()[0]?.height || rect.height;
      const pad = Math.max(0, (parseFloat(getComputedStyle(pre).lineHeight) - height) / 2);
      return { top: rect.top - pad, bottom: rect.bottom + pad };
    };
    const reveal = (group, center = false) => {
      const top = bounds(group.first).top;
      const bottom = bounds(group.last).bottom;
      const start = header?.getBoundingClientRect().bottom || 0;
      if (center || top < start || bottom > window.innerHeight) {
        window.scrollBy(0, (top + bottom - start - window.innerHeight) / 2);
      }
    };
    const paint = () => {
      if (!selected) return;
      const top = bounds(selected.first).top;
      const bottom = bounds(selected.last).bottom;
      pre.style.setProperty("--mark-top", `${top - pre.getBoundingClientRect().top - pre.clientTop}px`);
      pre.style.setProperty("--mark-size", `${bottom - top}px`);
    };
    const update = () => {
      delete status.dataset.error;
      if (selected) {
        const { first, last } = selected;
        pre.dataset.codeMark = "linked";
        copy.textContent = first === last ? "Copy line" : "Copy command";
        status.textContent = first === last ? `Line ${first + 1}` : `Lines ${first + 1} to ${last + 1}`;
        paint();
      } else {
        delete pre.dataset.codeMark;
        pre.style.removeProperty("--mark-top");
        pre.style.removeProperty("--mark-size");
        copy.textContent = "Copy";
        status.textContent = "";
      }
    };
    const mark = (group) => {
      if (group && activeBlock && activeBlock !== block) activeBlock.reset();
      clearTimeout(timer);
      revision++;
      selected = group;
      activeBlock = group ? block : null;
      update();
    };
    const select = (group, line = group?.first) => {
      mark(group);
      const url = new URL(location.href);
      url.hash = group ? `${pre.id}-L${line + 1}` : "";
      if (url.hash !== location.hash) history.replaceState(history.state, "", url);
    };
    const block = {
      pre, paint,
      reset: () => mark(null),
      clear: () => select(null),
      follow: (line) => {
        const group = groupAt(line);
        if (!group) return;
        for (let parent = pre.parentElement; parent; parent = parent.parentElement) {
          if (parent.tagName === "DETAILS") parent.open = true;
        }
        mark(group);
        copy.focus({ preventScroll: true });
        reveal(group, true);
      }
    };
    blocks.set(pre.id, block);

    copy.addEventListener("click", async () => {
      clearTimeout(timer);
      const request = ++revision;
      const picked = selected ? lines.slice(selected.first, selected.last + 1) : lines;
      const copied = await writeClipboard(picked.filter(line => !line.output).map(line => line.text).join("\n"));
      if (request !== revision) return;
      if (!copied) {
        update();
        status.dataset.error = "";
        status.textContent = "Copy failed. Select the text and copy it manually.";
        timer = setTimeout(update, 5000);
        return;
      }
      delete status.dataset.error;
      pre.dataset.codeMark = "copied";
      copy.textContent = "Copied";
      status.textContent = "Copied";
      timer = setTimeout(update, 1800);
    });

    pre.addEventListener("click", (event) => {
      if (tools.contains(event.target) || !window.getSelection()?.isCollapsed) return;
      const line = lines.findIndex((entry, index) => {
        if (entry.output) return false;
        const { top, bottom } = bounds(index);
        return event.clientY >= top && event.clientY < bottom;
      });
      if (line < 0) return;
      const group = groupAt(line);
      copy.focus({ preventScroll: true });
      select(group === selected ? null : group, line);
    });
    pre.addEventListener("keydown", (event) => {
      if (event.key === "Escape" && selected) block.clear();
      if (event.key !== "ArrowDown" && event.key !== "ArrowUp") return;
      event.preventDefault();
      const index = groups.indexOf(selected);
      const next = event.key === "ArrowDown" ? Math.min(index + 1, groups.length - 1)
        : index < 0 ? groups.length - 1 : Math.max(0, index - 1);
      select(groups[next]);
      reveal(groups[next]);
    });
  }

  if (blocks.size) {
    document.addEventListener("click", (event) => {
      if (activeBlock && !activeBlock.pre.contains(event.target)) activeBlock.clear();
    }, true);
    const followLine = () => {
      const hash = location.hash;
      const match = hash.length <= 512 && /^#([\w-]+)-L([1-9]\d*)$/.exec(hash);
      const block = match && blocks.get(match[1]);
      activeBlock?.reset();
      if (block) block.follow(Number(match[2]) - 1);
    };
    window.addEventListener("hashchange", followLine);
    followLine();
    if ("ResizeObserver" in window) {
      const resize = new ResizeObserver(() => activeBlock?.paint());
      for (const { pre } of blocks.values()) resize.observe(pre);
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
