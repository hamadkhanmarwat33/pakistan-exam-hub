/* Mock test + smart practice + daily challenge engine. All client-side. */
(function () {
  "use strict";
  var L = window.ETLogic, S = window.ETStore, esc = window.ETEsc;
  var pool = window.ET_QUESTIONS || [];
  var subjects = window.ET_SUBJECTS || {};
  var root = document.getElementById("exam-app");
  if (!root || !L) return;
  var params = new URLSearchParams(location.search);
  var state = null, timerId = null;

  function subjectName(slug) { return subjects[slug] || slug; }
  function fmtTime(sec) {
    sec = Math.max(0, Math.round(sec));
    var m = Math.floor(sec / 60), s = sec % 60;
    return m + ":" + (s < 10 ? "0" : "") + s;
  }

  function startTest(cfg) {
    var questions;
    if (cfg.mode === "daily") {
      var today = new Date().toISOString().slice(0, 10);
      var filtered = L.filterQuestions(pool, { subject: cfg.subject || undefined, category: cfg.category || undefined });
      questions = L.dailyQuestions(filtered.length ? filtered : pool, today, cfg.dailyKey || "daily", cfg.count);
      cfg.title = cfg.title + " — " + today;
    } else if (cfg.mode === "incorrect" || cfg.mode === "bookmarks") {
      var ids = cfg.mode === "incorrect" ? S.incorrect() : S.bookmarks();
      questions = L.selectQuestions(pool, { ids: ids, count: cfg.count || ids.length });
    } else {
      questions = L.selectQuestions(pool, { subject: cfg.subject || undefined, topic: cfg.topic || undefined,
        difficulty: cfg.difficulty, category: cfg.category || undefined, count: cfg.count });
    }
    if (!questions.length) {
      root.innerHTML = '<div class="empty"><h3>No questions match this selection yet</h3><p>Try a different subject, category or difficulty. Our question bank is growing — every question here is an original practice question.</p><p><a class="btn" href="index.html">Back to test setup</a></p></div>';
      return;
    }
    state = { cfg: cfg, questions: questions, answers: questions.map(function () { return null; }),
      review: questions.map(function () { return false; }), current: 0,
      startedAt: Date.now(), endsAt: cfg.durationMin ? Date.now() + cfg.durationMin * 60000 : null,
      submitted: false, revealed: questions.map(function () { return false; }) };
    renderExam();
    if (state.endsAt) {
      timerId = setInterval(function () {
        var left = (state.endsAt - Date.now()) / 1000;
        var el = document.getElementById("timer");
        if (el) { el.textContent = fmtTime(left); el.classList.toggle("low", left < 60); }
        if (left <= 0) { clearInterval(timerId); submit(true); }
      }, 500);
    }
    window.scrollTo(0, 0);
  }

  function renderExam() {
    var q = state.questions[state.current], cfg = state.cfg;
    var answered = state.answers.filter(function (a) { return a !== null; }).length;
    var letters = ["A", "B", "C", "D"];
    var html = '<div class="exam-top"><div class="wrap" style="display:flex;gap:16px;align-items:center;flex-wrap:wrap">' +
      "<strong>" + esc(cfg.title) + "</strong>" +
      (state.endsAt ? '<span>Time left: <span class="timer" id="timer" role="timer">' + fmtTime((state.endsAt - Date.now()) / 1000) + "</span></span>" : "<span>Untimed practice</span>") +
      "<span>Answered " + answered + " / " + state.questions.length + "</span></div>" +
      '<div class="wrap"><div class="progress" aria-hidden="true"><div style="width:' + Math.round(answered / state.questions.length * 100) + '%"></div></div></div></div>';
    html += '<div class="wrap"><p class="meta" style="color:var(--muted)">Question ' + (state.current + 1) + " of " + state.questions.length +
      " · " + esc(subjectName(q.subject_slug)) + " · " + esc(q.topic || "") + " · " + esc(q.difficulty) +
      ' · <span class="badge">' + esc(q.label) + " question</span></p>";
    html += '<div class="mcq"><p class="q">' + esc(q.question) + '</p><div class="options" role="radiogroup" aria-label="Answer options">';
    q.options.forEach(function (opt, i) {
      var cls = "";
      if (cfg.mode === "smart" && state.revealed[state.current]) {
        if (i === q.answer_index) cls = "correct";
        else if (state.answers[state.current] === i) cls = "wrong";
      } else if (state.answers[state.current] === i) cls = "sel";
      html += '<button type="button" class="' + cls + '" data-opt="' + i + '" role="radio" aria-checked="' +
        (state.answers[state.current] === i) + '"><span class="opt-letter">' + letters[i] + ".</span><span>" + esc(opt) + "</span></button>";
    });
    html += "</div>";
    if (cfg.mode === "smart" && state.revealed[state.current]) {
      var ok = state.answers[state.current] === q.answer_index;
      html += '<div class="explain show"><strong>' + (ok ? "✓ Correct." : "✗ Incorrect — correct answer: " + letters[q.answer_index] + ". " + esc(q.options[q.answer_index])) +
        "</strong><br>" + esc(q.explanation) + "</div>";
    }
    html += '<div class="mcq-actions"><button type="button" class="btn ghost small" id="btn-review">' +
      (state.review[state.current] ? "★ Marked for review" : "☆ Mark for review") + "</button>" +
      '<button type="button" class="btn ghost small" id="btn-bookmark">' +
      (S.bookmarks().indexOf(q.id) >= 0 ? "🔖 Bookmarked" : "🔖 Bookmark question") + "</button></div></div>";
    html += '<div class="exam-nav"><button type="button" class="btn secondary" id="btn-prev" ' + (state.current === 0 ? "disabled" : "") + ">← Previous</button>";
    if (state.current < state.questions.length - 1)
      html += '<button type="button" class="btn" id="btn-next">Next →</button>';
    else
      html += '<button type="button" class="btn" id="btn-submit">Submit test</button>';
    html += "</div>";
    if (state.current === state.questions.length - 1 && cfg.mode !== "smart")
      html += '<p><button type="button" class="btn danger" id="btn-submit2">Submit now</button></p>';
    html += '<h3>Question navigator</h3><div class="qnav" aria-label="Question navigator">';
    state.questions.forEach(function (_, i) {
      html += '<button type="button" data-goto="' + i + '" class="' +
        (state.answers[i] !== null ? "answered " : "") + (i === state.current ? "current " : "") +
        (state.review[i] ? "review" : "") + '" aria-label="Question ' + (i + 1) +
        (state.answers[i] !== null ? ", answered" : ", unanswered") + (state.review[i] ? ", marked for review" : "") + '">' + (i + 1) + "</button>";
    });
    html += '</div><p class="meta" style="color:var(--muted)">Filled = answered · gold underline = marked for review · outline = current question.</p></div>';
    root.innerHTML = html;
    root.querySelectorAll("[data-opt]").forEach(function (b) {
      b.addEventListener("click", function () {
        state.answers[state.current] = parseInt(b.dataset.opt, 10);
        if (cfg.mode === "smart") state.revealed[state.current] = true;
        renderExam();
      });
    });
    root.querySelectorAll("[data-goto]").forEach(function (b) {
      b.addEventListener("click", function () { state.current = parseInt(b.dataset.goto, 10); renderExam(); });
    });
    var prev = document.getElementById("btn-prev"), next = document.getElementById("btn-next");
    if (prev) prev.addEventListener("click", function () { if (state.current > 0) { state.current--; renderExam(); } });
    if (next) next.addEventListener("click", function () { if (state.current < state.questions.length - 1) { state.current++; renderExam(); } });
    ["btn-submit", "btn-submit2"].forEach(function (id) {
      var b = document.getElementById(id);
      if (b) b.addEventListener("click", function () { confirmSubmit(); });
    });
    document.getElementById("btn-review").addEventListener("click", function () {
      state.review[state.current] = !state.review[state.current]; renderExam();
    });
    document.getElementById("btn-bookmark").addEventListener("click", function () {
      S.toggleBookmark(q.id); renderExam();
    });
  }

  function confirmSubmit() {
    var unanswered = state.answers.filter(function (a) { return a === null; }).length;
    if (window.confirm("Submit this test?\n\nAnswered: " + (state.questions.length - unanswered) +
      "\nUnanswered: " + unanswered + "\n\nYou cannot change answers after submitting."))
      submit(false);
  }

  function submit(auto) {
    if (!state || state.submitted) return;
    state.submitted = true;
    if (timerId) clearInterval(timerId);
    var cfg = state.cfg;
    var marking = { correct: cfg.marksCorrect, incorrect: cfg.negative ? -Math.abs(cfg.marksNegative) : 0, unanswered: 0 };
    var r = L.scoreAttempt(state.questions, state.answers, marking);
    var timeUsed = Math.round((Date.now() - state.startedAt) / 1000);
    var attempt = { id: "a" + Date.now(), date: new Date().toISOString(), title: cfg.title,
      mode: cfg.mode, category: cfg.category || "", subject: cfg.subject || "",
      total: r.total, attempted: r.attempted, correct: r.correct, incorrect: r.incorrect,
      unanswered: r.unanswered, obtained: r.obtained, maxMarks: r.maxMarks,
      percentage: r.percentage, accuracy: r.accuracy, timeUsedSec: timeUsed,
      perSubject: r.perSubject, perTopic: r.perTopic, autoSubmitted: !!auto };
    S.addAttempt(attempt);
    // update incorrect collection
    var wrongIds = state.questions.filter(function (q, i) {
      return state.answers[i] !== null && state.answers[i] !== q.answer_index;
    }).map(function (q) { return q.id; });
    var rightIds = state.questions.filter(function (q, i) {
      return state.answers[i] === q.answer_index;
    }).map(function (q) { return q.id; });
    S.setIncorrect(S.incorrect().filter(function (id) { return rightIds.indexOf(id) === -1; }).concat(wrongIds));
    if (cfg.mode === "daily") {
      var d = S.daily(), today = new Date().toISOString().slice(0, 10);
      d[today + "|" + (cfg.dailyKey || "daily")] = { percentage: r.percentage, correct: r.correct, total: r.total };
      S.setDaily(d);
    }
    renderResult(r, timeUsed, auto);
    window.scrollTo(0, 0);
  }

  function breakdownTable(obj, labelFn) {
    var rows = Object.keys(obj).map(function (k) {
      var b = obj[k], pct = b.total ? Math.round(b.correct / b.total * 100) : 0;
      return "<tr><td>" + esc(labelFn(k, b)) + "</td><td>" + b.total + "</td><td>" + b.correct +
        "</td><td>" + b.incorrect + "</td><td>" + b.unanswered + "</td><td>" + pct + "%</td></tr>";
    }).join("");
    return '<div class="table-scroll"><table><thead><tr><th>Area</th><th>Questions</th><th>Correct</th><th>Incorrect</th><th>Unanswered</th><th>Score %</th></tr></thead><tbody>' + rows + "</tbody></table></div>";
  }

  function renderResult(r, timeUsed, auto) {
    var letters = ["A", "B", "C", "D"];
    var html = '<div class="wrap"><h2>Result — ' + esc(state.cfg.title) + "</h2>";
    if (auto) html += '<div class="notice">⏰ Time expired — your test was submitted automatically. All answers you had selected were saved.</div>';
    html += '<div class="stat-grid">' +
      '<div class="stat"><b>' + r.obtained + " / " + r.maxMarks + '</b><span>Marks obtained</span></div>' +
      '<div class="stat"><b>' + r.percentage + '%</b><span>Percentage</span></div>' +
      '<div class="stat"><b>' + r.correct + '</b><span>✓ Correct</span></div>' +
      '<div class="stat"><b>' + r.incorrect + '</b><span>✗ Incorrect</span></div>' +
      '<div class="stat"><b>' + r.unanswered + '</b><span>Unanswered</span></div>' +
      '<div class="stat"><b>' + r.accuracy + '%</b><span>Accuracy (of attempted)</span></div>' +
      '<div class="stat"><b>' + fmtTime(timeUsed) + '</b><span>Time used</span></div></div>';
    html += "<h3>Subject-wise breakdown</h3>" + breakdownTable(r.perSubject, function (k) { return subjectName(k); });
    html += "<h3>Topic-wise breakdown</h3>" + breakdownTable(r.perTopic, function (k, b) { return (b.topic || k) + " (" + subjectName(b.subject_slug) + ")"; });
    // recommendations for weak subjects
    var weak = Object.keys(r.perSubject).filter(function (k) {
      var b = r.perSubject[k]; return b.total >= 2 && b.correct / b.total < 0.6;
    });
    if (weak.length) {
      html += '<div class="notice info"><h3>Recommended next steps</h3><p>These subjects scored below 60% in this attempt. Revise the modules, then practise again:</p><ul class="tight">';
      weak.forEach(function (k) {
        html += '<li><a href="../subjects/' + esc(k) + '.html">' + esc(subjectName(k)) + ' modules &amp; notes</a> · <a href="index.html?mode=smart&subject=' + esc(k) + '">Smart practice</a></li>';
      });
      html += "</ul></div>";
    }
    html += '<p><a class="btn" href="index.html">Take another test</a> <a class="btn secondary" href="../dashboard/index.html">View dashboard</a> ' +
      '<a class="btn ghost" href="index.html?mode=incorrect">Retry my incorrect questions</a></p>';
    html += "<h3>Question-by-question review</h3>";
    state.questions.forEach(function (q, i) {
      var a = state.answers[i];
      var status = a === null ? "— Unanswered" : (a === q.answer_index ? "✓ Correct" : "✗ Incorrect");
      html += '<div class="mcq"><p><span class="badge ' + (a === q.answer_index ? "green" : "amber") + '">' + status + "</span> " +
        '<span class="badge">' + esc(subjectName(q.subject_slug)) + '</span> <span class="badge grey">' + esc(q.label) + " question</span></p>" +
        '<p class="q">' + (i + 1) + ". " + esc(q.question) + '</p><div class="options">';
      q.options.forEach(function (opt, j) {
        var cls = j === q.answer_index ? "correct" : (j === a ? "wrong" : "");
        var tag = j === q.answer_index ? " ✓ correct answer" : (j === a ? " ✗ your answer" : "");
        html += '<div class="opt ' + cls + '" style="display:flex;gap:10px;border:1.5px solid var(--line);border-radius:10px;padding:12px 14px"><span class="opt-letter">' +
          letters[j] + ".</span><span>" + esc(opt) + "<strong>" + tag + "</strong></span></div>";
      });
      html += '</div><div class="explain show"><strong>Explanation:</strong> ' + esc(q.explanation) +
        '<br><a href="../topics/' + esc(q.topic_slug) + '.html">Revise this topic: ' + esc(q.topic || q.topic_slug) + "</a></div></div>";
    });
    html += "</div>";
    root.innerHTML = html;
  }

  document.addEventListener("keydown", function (e) {
    if (!state || state.submitted) return;
    if (e.target && /INPUT|SELECT|TEXTAREA/.test(e.target.tagName)) return;
    if (e.key === "ArrowRight" && state.current < state.questions.length - 1) { state.current++; renderExam(); }
    if (e.key === "ArrowLeft" && state.current > 0) { state.current--; renderExam(); }
    var n = parseInt(e.key, 10);
    if (n >= 1 && n <= 4) {
      state.answers[state.current] = n - 1;
      if (state.cfg.mode === "smart") state.revealed[state.current] = true;
      renderExam();
    }
  });

  // Setup form wiring
  var form = document.getElementById("test-setup");
  function presetFromParams() {
    if (!form) return;
    ["mode", "category", "subject", "topic", "difficulty", "count", "duration", "title"].forEach(function (k) {
      var el = form.elements[k];
      if (el && params.get(k)) el.value = params.get(k);
    });
    if (params.get("autostart") === "1" || params.get("mode") === "daily" ||
        params.get("mode") === "incorrect" || params.get("mode") === "bookmarks") {
      form.dispatchEvent(new Event("submit", { cancelable: true }));
    }
  }
  if (form) form.addEventListener("submit", function (e) {
    e.preventDefault();
    var f = form.elements;
    var mode = f.mode.value;
    var dailyKey = params.get("daily") || "daily";
    var dailySubjects = { gk: "general-knowledge", english: "english-grammar", pakistan: "pakistan-affairs",
      science: "everyday-science", current: "general-knowledge" };
    var cfg = {
      mode: mode,
      title: f.title.value.trim() || (mode === "smart" ? "Smart Practice" : mode === "daily" ? "Daily Challenge" : "Mock Test"),
      category: f.category.value, subject: f.subject.value, topic: f.topic ? f.topic.value : "",
      difficulty: f.difficulty.value,
      count: Math.max(1, Math.min(200, parseInt(f.count.value, 10) || 20)),
      durationMin: mode === "smart" ? 0 : Math.max(0, parseInt(f.duration.value, 10) || 0),
      marksCorrect: parseFloat(f.marksCorrect.value) || 1,
      negative: f.negative.checked,
      marksNegative: parseFloat(f.marksNegative.value) || 0.25,
      dailyKey: dailyKey
    };
    if (mode === "daily" && !cfg.subject && dailySubjects[dailyKey]) cfg.subject = dailySubjects[dailyKey];
    if (mode === "daily") { cfg.count = 10; cfg.durationMin = cfg.durationMin || 10; }
    document.getElementById("setup-wrap").style.display = "none";
    startTest(cfg);
  });
  presetFromParams();
})();
