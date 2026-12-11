/* Pakistan Exam Hub shared UI + browser-local storage helpers. No data leaves the browser. */
(function () {
  "use strict";
  var burger = document.querySelector(".burger");
  var nav = document.querySelector("nav.main");
  if (burger && nav) burger.addEventListener("click", function () {
    var open = nav.classList.toggle("open");
    burger.setAttribute("aria-expanded", open ? "true" : "false");
  });
  document.querySelectorAll(".has-drop > button").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var li = btn.parentElement, was = li.classList.contains("open");
      document.querySelectorAll(".has-drop.open").forEach(function (x) { x.classList.remove("open"); });
      if (!was) li.classList.add("open");
      btn.setAttribute("aria-expanded", was ? "false" : "true");
    });
  });
  function read(key, fallback) {
    try { var v = localStorage.getItem(key); return v ? JSON.parse(v) : fallback; }
    catch (e) { return fallback; }
  }
  function write(key, value) { try { localStorage.setItem(key, JSON.stringify(value)); } catch (e) {} }
  window.ETStore = {
    read: read, write: write,
    history: function () { return read("et_history", []); },
    addAttempt: function (a) { var h = read("et_history", []); h.unshift(a); write("et_history", h.slice(0, 200)); },
    bookmarks: function () { return read("et_bookmarks", []); },
    toggleBookmark: function (id) {
      var b = read("et_bookmarks", []), i = b.indexOf(id);
      if (i >= 0) b.splice(i, 1); else b.push(id);
      write("et_bookmarks", b); return i < 0;
    },
    incorrect: function () { return read("et_incorrect", []); },
    setIncorrect: function (ids) { write("et_incorrect", Array.from(new Set(ids)).slice(0, 1000)); },
    recentNotes: function () { return read("et_recent_notes", []); },
    addRecentNote: function (slug, title) {
      var r = read("et_recent_notes", []).filter(function (x) { return x.slug !== slug; });
      r.unshift({ slug: slug, title: title, date: new Date().toISOString() });
      write("et_recent_notes", r.slice(0, 20));
    },
    daily: function () { return read("et_daily", {}); },
    setDaily: function (d) { write("et_daily", d); },
    clearAll: function () {
      ["et_history","et_bookmarks","et_incorrect","et_recent_notes","et_daily",
       "peh_reader_font","peh_reader_theme","peh_reader_pos","peh_reader_bookmarks","peh_reader_lastpage"].forEach(function (k) {
        try { localStorage.removeItem(k); } catch (e) {}
      });
    }
  };
  window.ETEsc = function (s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  };
})();
