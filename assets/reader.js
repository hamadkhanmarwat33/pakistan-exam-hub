/* Pakistan Exam Hub study reader: font size (inc/dec/reset), reading themes
   (light / comfort / dark), search-in-resource, resource bookmarks,
   reading progress, resume-last-page. Vanilla JS, browser-local only,
   no data leaves the device. Works with sensible defaults when
   localStorage is unavailable. */
(function () {
  "use strict";
  var body = document.getElementById("reader-body");
  if (!body) return;
  var FONT_KEY = "peh_reader_font", THEME_KEY = "peh_reader_theme",
      POS_KEY = "peh_reader_pos", BM_KEY = "peh_reader_bookmarks",
      LAST_KEY = "peh_reader_lastpage";
  function store(k, v) { try { localStorage.setItem(k, v); } catch (e) {} }
  function read(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  function readJSON(k, fallback) {
    try { var v = localStorage.getItem(k); return v ? JSON.parse(v) : fallback; }
    catch (e) { return fallback; }
  }
  var toolbar = document.querySelector(".reader-toolbar");
  var resourceId = toolbar ? toolbar.getAttribute("data-resource-id") : null;
  var resourceTitle = toolbar ? toolbar.getAttribute("data-resource-title") : "";
  var pageNo = toolbar ? parseInt(toolbar.getAttribute("data-page") || "1", 10) : 1;
  var totalPages = toolbar ? parseInt(toolbar.getAttribute("data-total") || "1", 10) : 1;
  if (!(pageNo >= 1)) pageNo = 1;
  if (!(totalPages >= 1)) totalPages = 1;

  /* ---- Font size (persisted), default 18, range 15-24 ---- */
  var DEFAULT_FONT = 18;
  var size = parseInt(read(FONT_KEY) || String(DEFAULT_FONT), 10);
  if (!(size >= 15 && size <= 24)) size = DEFAULT_FONT;
  function applyFont() { body.style.fontSize = size + "px"; store(FONT_KEY, String(size)); }
  applyFont();

  /* ---- Reading theme: light -> comfort -> dark, persisted ---- */
  var THEMES = ["light", "comfort", "dark"];
  var LABELS = { light: "Light theme", comfort: "Comfort theme", dark: "Dark theme" };
  function currentTheme() {
    var t = read(THEME_KEY);
    return THEMES.indexOf(t) >= 0 ? t : "light";
  }
  function applyTheme() {
    var t = currentTheme();
    document.body.classList.toggle("reader-comfort", t === "comfort");
    document.body.classList.toggle("reader-dark", t === "dark");
    var btn = document.querySelector('[data-reader="theme"]');
    if (btn) btn.textContent = "Theme: " + LABELS[t];
  }
  applyTheme();

  /* ---- Bookmark this resource (persisted) ---- */
  var bmBtn = document.querySelector('[data-reader="bookmark"]');
  function bookmarks() { return readJSON(BM_KEY, []); }
  function isBookmarked() {
    if (!resourceId) return false;
    return bookmarks().some(function (b) { return b.id === resourceId; });
  }
  function paintBookmark() {
    if (!bmBtn) return;
    var on = isBookmarked();
    bmBtn.textContent = on ? "★ Bookmarked" : "☆ Bookmark";
    bmBtn.classList.toggle("bookmarked", on);
    bmBtn.setAttribute("aria-pressed", on ? "true" : "false");
  }
  function toggleBookmark() {
    if (!resourceId) return;
    var list = bookmarks();
    var i = -1;
    list.forEach(function (b, j) { if (b.id === resourceId) i = j; });
    if (i >= 0) list.splice(i, 1);
    else list.unshift({ id: resourceId, title: resourceTitle || document.title,
                        url: location.pathname, page: pageNo, total: totalPages,
                        saved: new Date().toISOString().slice(0, 10) });
    store(BM_KEY, JSON.stringify(list.slice(0, 100)));
    paintBookmark();
  }
  paintBookmark();

  /* ---- Search within this resource: highlight + jump between matches ---- */
  var marks = [], current = -1;
  function clearMarks() {
    marks.forEach(function (m) {
      var t = document.createTextNode(m.textContent);
      if (m.parentNode) m.parentNode.replaceChild(t, m);
    });
    marks = []; current = -1;
    body.normalize();
  }
  function search(q) {
    clearMarks();
    var count = document.getElementById("reader-q-count");
    if (!q || q.length < 2) { if (count) count.textContent = ""; return; }
    var walker = document.createTreeWalker(body, NodeFilter.SHOW_TEXT, {
      acceptNode: function (n) {
        return n.parentNode && !/SCRIPT|STYLE|MARK/.test(n.parentNode.nodeName)
          ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_REJECT;
      }
    });
    var nodes = [], n;
    while ((n = walker.nextNode())) nodes.push(n);
    var needle = q.toLowerCase();
    nodes.forEach(function (node) {
      var text = node.nodeValue, lower = text.toLowerCase(), idx = lower.indexOf(needle);
      if (idx < 0) return;
      var frag = document.createDocumentFragment(), pos = 0;
      while (idx >= 0) {
        frag.appendChild(document.createTextNode(text.slice(pos, idx)));
        var mark = document.createElement("mark");
        mark.className = "reader-hit";
        mark.textContent = text.slice(idx, idx + needle.length);
        frag.appendChild(mark); marks.push(mark);
        pos = idx + needle.length;
        idx = lower.indexOf(needle, pos);
      }
      frag.appendChild(document.createTextNode(text.slice(pos)));
      node.parentNode.replaceChild(frag, node);
    });
    if (count) count.textContent = marks.length ? marks.length + " match" + (marks.length > 1 ? "es" : "") : "No matches";
    if (marks.length) jump(0);
  }
  function jump(i) {
    if (!marks.length) return;
    current = ((i % marks.length) + marks.length) % marks.length;
    marks.forEach(function (m, j) { m.classList.toggle("active", j === current); });
    if (marks[current].scrollIntoView) {
      try { marks[current].scrollIntoView({ block: "center", behavior: "smooth" }); } catch (e) {}
    }
    var count = document.getElementById("reader-q-count");
    if (count) count.textContent = (current + 1) + " of " + marks.length;
  }

  document.querySelectorAll("[data-reader]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var action = btn.getAttribute("data-reader");
      if (action === "font-inc") { size = Math.min(24, size + 1); applyFont(); }
      else if (action === "font-dec") { size = Math.max(15, size - 1); applyFont(); }
      else if (action === "font-reset") { size = DEFAULT_FONT; applyFont(); }
      else if (action === "theme") {
        var next = THEMES[(THEMES.indexOf(currentTheme()) + 1) % THEMES.length];
        store(THEME_KEY, next);
        applyTheme();
      }
      else if (action === "bookmark") { toggleBookmark(); }
      else if (action === "search") {
        var input = document.getElementById("reader-q");
        search(input ? input.value.trim() : "");
      } else if (action === "search-next") {
        if (marks.length) jump(current + 1);
        else {
          var input2 = document.getElementById("reader-q");
          search(input2 ? input2.value.trim() : "");
        }
      }
    });
  });
  var qInput = document.getElementById("reader-q");
  if (qInput) qInput.addEventListener("keydown", function (e) {
    if (e.key === "Enter") { e.preventDefault(); search(qInput.value.trim()); }
  });

  /* ---- Table of contents: collapsed on small screens ---- */
  var tocWrap = document.querySelector(".reader-toc-wrap");
  if (tocWrap && window.innerWidth <= 640) tocWrap.removeAttribute("open");

  /* ---- Reading position: restore scroll + progress bar ---- */
  var positions = readJSON(POS_KEY, {});
  var key = location.pathname;
  var bar = document.getElementById("reader-progress-bar");
  var pctText = document.getElementById("reader-progress-text");
  function progressPct() {
    var doc = document.documentElement;
    var max = doc.scrollHeight - doc.clientHeight;
    if (max <= 0) return 100;
    return Math.max(0, Math.min(100, Math.round((window.scrollY || doc.scrollTop) / max * 100)));
  }
  function paintProgress() {
    var pct = progressPct();
    if (bar) bar.style.width = pct + "%";
    if (pctText) pctText.textContent = pct + "% read";
    return pct;
  }
  if (!location.hash && positions[key] && positions[key].y > 400) {
    window.scrollTo(0, positions[key].y);
    paintProgress();
  }
  paintProgress();
  var saveTimer = null;
  window.addEventListener("scroll", function () {
    paintProgress();
    if (saveTimer) return;
    saveTimer = setTimeout(function () {
      saveTimer = null;
      positions[key] = { y: Math.round(window.scrollY), pct: progressPct() };
      var keys = Object.keys(positions);
      if (keys.length > 60) delete positions[keys[0]];
      store(POS_KEY, JSON.stringify(positions));
    }, 400);
  }, { passive: true });

  /* ---- Resume reading from the last visited page of this resource ---- */
  if (resourceId && totalPages > 1) {
    var last = readJSON(LAST_KEY, {});
    var prev = last[resourceId];
    if (prev && prev.page && prev.page !== pageNo && prev.url) {
      var note = document.createElement("p");
      note.className = "reader-resume";
      note.innerHTML = "You last read Page " + prev.page + " of " + totalPages + " of this resource. " +
        '<a href="' + prev.url.replace(/"/g, "") + '">Resume Page ' + prev.page + " →</a>";
      if (toolbar) toolbar.parentNode.insertBefore(note, toolbar);
    }
    last[resourceId] = { page: pageNo, url: location.pathname, title: resourceTitle || document.title };
    store(LAST_KEY, JSON.stringify(last));
  }
})();
