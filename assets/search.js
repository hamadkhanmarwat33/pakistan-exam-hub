/* Client-side search over generated index. Results grouped by category. */
(function () {
  "use strict";
  var esc = window.ETEsc;
  var index = window.ET_SEARCH_INDEX || [];
  var out = document.getElementById("search-results");
  var input = document.getElementById("search-input");
  var filter = document.getElementById("search-filter");
  if (!out || !input) return;
  var params = new URLSearchParams(location.search);
  if (params.get("q")) input.value = params.get("q");
  function run() {
    var q = input.value.trim().toLowerCase();
    var type = filter ? filter.value : "";
    if (q.length < 2) {
      out.innerHTML = '<div class="empty"><h3>Search Pakistan Exam Hub</h3><p>Type at least 2 characters to search examinations, subjects, topic modules, study notes and MCQs.</p></div>';
      return;
    }
    var terms = q.split(/\s+/);
    var results = index.filter(function (item) {
      if (type && item.type !== type) return false;
      var hay = (item.title + " " + item.text).toLowerCase();
      return terms.every(function (t) { return hay.indexOf(t) !== -1; });
    }).map(function (item) {
      var score = item.title.toLowerCase().indexOf(q) !== -1 ? 2 : 1;
      return { item: item, score: score };
    }).sort(function (a, b) { return b.score - a.score; }).slice(0, 100);
    if (!results.length) {
      out.innerHTML = '<div class="empty"><h3>No results for "' + esc(input.value.trim()) + '"</h3><p>Check spelling, or browse <a href="../exams/index.html">examinations</a> and <a href="../subjects/index.html">subjects</a>.</p></div>';
      return;
    }
    var groups = {};
    results.forEach(function (r) { (groups[r.item.type] = groups[r.item.type] || []).push(r.item); });
    var labels = { exam: "Examinations", subject: "Subjects", topic: "Topic modules", note: "Study notes",
      mcq: "MCQs", page: "Pages", "past-paper": "Past papers", "current-affairs": "Current affairs" };
    out.innerHTML = "<p><strong>" + results.length + " result" + (results.length === 1 ? "" : "s") + "</strong></p>" +
      Object.keys(groups).map(function (type) {
        return "<h3>" + esc(labels[type] || type) + " (" + groups[type].length + ')</h3><div class="grid">' +
          groups[type].map(function (item) {
            return '<a class="card" href="' + esc(item.url) + '"><h3>' + esc(item.title) + "</h3><p>" +
              esc(item.text.slice(0, 140)) + "</p></a>";
          }).join("") + "</div>";
      }).join("");
  }
  input.addEventListener("input", run);
  if (filter) filter.addEventListener("change", run);
  run();
})();
