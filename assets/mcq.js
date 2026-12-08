/* MCQ bank browser: filter + reveal answers. */
(function () {
  "use strict";
  var esc = window.ETEsc, S = window.ETStore;
  var pool = window.ET_QUESTIONS || [], subjects = window.ET_SUBJECTS || {};
  var list = document.getElementById("mcq-list");
  if (!list) return;
  var params = new URLSearchParams(location.search);
  var shown = 20;
  function current() {
    var subject = document.getElementById("f-subject").value;
    var topic = document.getElementById("f-topic").value;
    var difficulty = document.getElementById("f-difficulty").value;
    var category = document.getElementById("f-category").value;
    var q = document.getElementById("f-q").value.trim().toLowerCase();
    return pool.filter(function (x) {
      if (subject && x.subject_slug !== subject) return false;
      if (topic && x.topic_slug !== topic) return false;
      if (difficulty && x.difficulty !== difficulty) return false;
      if (category && (x.exam_categories || []).indexOf(category) === -1) return false;
      if (q && x.question.toLowerCase().indexOf(q) === -1) return false;
      return true;
    });
  }
  function render() {
    var items = current();
    document.getElementById("mcq-count").textContent =
      items.length + " question" + (items.length === 1 ? "" : "s") + " found (of " + pool.length + " in the bank)";
    var letters = ["A", "B", "C", "D"];
    list.innerHTML = items.slice(0, shown).map(function (x, idx) {
      return '<article class="mcq"><p><span class="badge">' + esc(subjects[x.subject_slug] || x.subject_slug) +
        '</span> <span class="badge grey">' + esc(x.topic || "") + '</span> <span class="badge grey">' + esc(x.difficulty) +
        '</span> <span class="badge amber">' + esc(x.label) + " question</span></p>" +
        '<p class="q">' + esc(x.question) + '</p><div class="options">' +
        x.options.map(function (o, i) {
          return '<button type="button" data-q="' + idx + '" data-opt="' + i + '"><span class="opt-letter">' +
            letters[i] + ".</span><span>" + esc(o) + "</span></button>";
        }).join("") + "</div>" +
        '<div class="explain show" id="ex-' + idx + '"><strong>Correct answer: ' + letters[x.answer_index] + ". " +
        esc(x.options[x.answer_index]) + "</strong><br>" + esc(x.explanation) +
        '<br><small>' + esc(x.source_note || "") + ' · <a href="../topics/' + esc(x.topic_slug) + '.html">Revise this topic</a></small></div>' +
        '<div class="mcq-actions"><button type="button" class="btn ghost small" data-reveal="' + idx + '">Hide answer &amp; explanation</button>' +
        '<button type="button" class="btn ghost small" data-bookmark="' + esc(x.id) + '">' +
        (S.bookmarks().indexOf(x.id) >= 0 ? "🔖 Bookmarked" : "🔖 Bookmark") + "</button></div></article>";
    }).join("") || '<div class="empty"><h3>No questions match these filters</h3><p>Try removing a filter.</p></div>';
    var more = document.getElementById("mcq-more");
    more.style.display = items.length > shown ? "" : "none";
    list.querySelectorAll("[data-reveal]").forEach(function (b) {
      b.addEventListener("click", function () {
        var ex = document.getElementById("ex-" + b.dataset.reveal);
        ex.classList.toggle("show");
        b.innerHTML = ex.classList.contains("show") ? "Hide answer &amp; explanation" : "Show answer &amp; explanation";
      });
    });
    list.querySelectorAll("[data-bookmark]").forEach(function (b) {
      b.addEventListener("click", function () { S.toggleBookmark(b.dataset.bookmark); render(); });
    });
    list.querySelectorAll("[data-opt]").forEach(function (b) {
      b.addEventListener("click", function () {
        var x = items[parseInt(b.dataset.q, 10)], i = parseInt(b.dataset.opt, 10);
        var card = b.closest(".mcq");
        card.querySelectorAll("[data-opt]").forEach(function (o) { o.classList.remove("sel", "correct", "wrong"); });
        b.classList.add(i === x.answer_index ? "correct" : "wrong");
        card.querySelectorAll("[data-opt]")[x.answer_index].classList.add("correct");
        document.getElementById("ex-" + b.dataset.q).classList.add("show");
      });
    });
  }
  ["f-subject", "f-topic", "f-difficulty", "f-category", "f-q"].forEach(function (id) {
    var el = document.getElementById(id);
    el.addEventListener("input", function () { shown = 20; render(); });
    el.addEventListener("change", function () { shown = 20; render(); });
  });
  document.getElementById("mcq-more").addEventListener("click", function () { shown += 20; render(); });
  // topic options depend on subject
  var topicSel = document.getElementById("f-topic");
  function fillTopics() {
    var subject = document.getElementById("f-subject").value;
    var seen = {};
    pool.forEach(function (x) {
      if (!subject || x.subject_slug === subject) seen[x.topic_slug] = x.topic;
    });
    var cur = topicSel.value;
    topicSel.innerHTML = '<option value="">All topics</option>' + Object.keys(seen).sort().map(function (k) {
      return '<option value="' + esc(k) + '">' + esc(seen[k]) + "</option>";
    }).join("");
    topicSel.value = seen[cur] ? cur : "";
  }
  document.getElementById("f-subject").addEventListener("change", fillTopics);
  if (params.get("subject")) document.getElementById("f-subject").value = params.get("subject");
  fillTopics();
  if (params.get("topic")) topicSel.value = params.get("topic");
  if (params.get("category")) document.getElementById("f-category").value = params.get("category");
  render();
})();
