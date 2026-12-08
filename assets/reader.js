/* Pakistan Exam Hub study reader: font size, comfort theme, search-in-resource,
   reading-position restore. Vanilla JS, browser-local only, no data leaves the device. */
(function () {
  "use strict";
  var body = document.getElementById("reader-body");
  if (!body) return;
  var FONT_KEY = "peh_reader_font", THEME_KEY = "peh_reader_theme", POS_KEY = "peh_reader_pos";
  function store(k, v) { try { localStorage.setItem(k, v); } catch (e) {} }
  function read(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }

  // Font size (persisted)
  var size = parseInt(read(FONT_KEY) || "18", 10);
  if (!(size >= 15 && size <= 24)) size = 18;
  function applyFont() { body.style.fontSize = size + "px"; store(FONT_KEY, String(size)); }
  applyFont();

  // Comfort (sepia) theme toggle (persisted)
  function applyTheme() {
    var comfort = read(THEME_KEY) === "comfort";
    document.body.classList.toggle("reader-comfort", comfort);
    var btn = document.querySelector('[data-reader="theme"]');
    if (btn) btn.textContent = comfort ? "Light theme" : "Comfort theme";
  }
  applyTheme();

  // Search within this resource: highlight + jump between matches
  var marks = [], current = -1;
  function clearMarks() {
    marks.forEach(function (m) {
      var t = document.createTextNode(m.textContent);
      m.parentNode.replaceChild(t, m);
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
    marks[current].scrollIntoView({ block: "center", behavior: "smooth" });
    var count = document.getElementById("reader-q-count");
    if (count) count.textContent = (current + 1) + " of " + marks.length;
  }

  document.querySelectorAll("[data-reader]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var action = btn.getAttribute("data-reader");
      if (action === "font-inc") { size = Math.min(24, size + 1); applyFont(); }
      else if (action === "font-dec") { size = Math.max(15, size - 1); applyFont(); }
      else if (action === "theme") {
        store(THEME_KEY, read(THEME_KEY) === "comfort" ? "light" : "comfort");
        applyTheme();
      } else if (action === "search") {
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

  // Reading position: remember scroll per page, restore on return (not with #anchor)
  var positions = {};
  try { positions = JSON.parse(read(POS_KEY) || "{}"); } catch (e) { positions = {}; }
  var key = location.pathname;
  if (!location.hash && positions[key] > 400) {
    window.scrollTo(0, positions[key]);
    var note = document.createElement("p");
    note.className = "reader-resume";
    note.innerHTML = "Resumed where you left off. <button type=\"button\">Back to top</button>";
    note.querySelector("button").addEventListener("click", function () {
      window.scrollTo({ top: 0, behavior: "smooth" }); note.remove();
    });
    var toolbar = document.querySelector(".reader-toolbar");
    if (toolbar) toolbar.parentNode.insertBefore(note, toolbar);
  }
  var saveTimer = null;
  window.addEventListener("scroll", function () {
    if (saveTimer) return;
    saveTimer = setTimeout(function () {
      saveTimer = null;
      positions[key] = Math.round(window.scrollY);
      var keys = Object.keys(positions);
      if (keys.length > 60) delete positions[keys[0]];
      store(POS_KEY, JSON.stringify(positions));
    }, 400);
  }, { passive: true });
})();
