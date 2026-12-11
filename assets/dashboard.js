/* Guest dashboard + analytics from browser-local history only. */
(function () {
  "use strict";
  var L = window.ETLogic, S = window.ETStore, esc = window.ETEsc;
  var subjects = window.ET_SUBJECTS || {};
  function name(slug) { return subjects[slug] || slug; }
  function barRows(obj, labelFn, linkFn) {
    var keys = Object.keys(obj).sort(function (a, b) {
      return (obj[a].correct / Math.max(1, obj[a].total)) - (obj[b].correct / Math.max(1, obj[b].total));
    });
    if (!keys.length) return "<p>No data yet.</p>";
    return keys.map(function (k) {
      var b = obj[k], pct = b.total ? Math.round(b.correct / b.total * 100) : 0;
      var cls = pct < 50 ? "weak" : pct >= 75 ? "strong" : "";
      var label = esc(labelFn(k, b));
      if (linkFn) label = '<a href="' + linkFn(k, b) + '">' + label + "</a>";
      return '<div class="bar-row"><span>' + label + '</span><span class="bar"><div class="' + cls +
        '" style="width:' + pct + '%"></div></span><span>' + pct + "% (" + b.correct + "/" + b.total + ")</span></div>";
    }).join("");
  }
  function render() {
    var el = document.getElementById("dashboard-app");
    if (!el) return;
    var history = S.history();
    var sum = L.summarizeHistory(history);
    var html = "";
    if (!history.length) {
      html += '<div class="empty"><h3>No attempts yet — your dashboard is empty</h3>' +
        "<p>This is a guest dashboard. When you take a mock test or smart practice session, your results are saved <strong>in this browser only</strong> and your statistics will appear here. Nothing is uploaded, and there is no account or cross-device sync.</p>" +
        '<p><a class="btn" href="../practice-tests/index.html">Take your first mock test</a> ' +
        '<a class="btn secondary" href="../practice-tests/index.html?mode=smart">Smart practice</a></p></div>';
    } else {
      html += '<div class="stat-grid">' +
        '<div class="stat"><b>' + sum.attempts + '</b><span>Tests attempted</span></div>' +
        '<div class="stat"><b>' + sum.totalQuestions + '</b><span>Questions seen</span></div>' +
        '<div class="stat"><b>' + sum.correct + '</b><span>✓ Correct</span></div>' +
        '<div class="stat"><b>' + sum.incorrect + '</b><span>✗ Incorrect</span></div>' +
        '<div class="stat"><b>' + sum.accuracy + '%</b><span>Overall accuracy</span></div>' +
        '<div class="stat"><b>' + sum.averagePercentage + '%</b><span>Average score</span></div>' +
        '<div class="stat"><b>' + sum.bestPercentage + '%</b><span>Best score</span></div></div>';
      // trend: last 10 attempts, oldest to newest
      var recent = history.slice(0, 10).reverse();
      html += "<h3>Recent score trend (last " + recent.length + " attempts)</h3>";
      html += recent.map(function (a) {
        var pct = Math.max(0, Math.min(100, a.percentage || 0));
        return '<div class="bar-row"><span>' + esc(new Date(a.date).toLocaleDateString()) + '</span><span class="bar"><div style="width:' +
          pct + '%"></div></span><span>' + (a.percentage || 0) + "%</span></div>";
      }).join("");
      html += "<h3>Subject-wise performance (weakest first)</h3>" +
        barRows(sum.perSubject, function (k) { return name(k); }, function (k) { return "../subjects/" + k + ".html"; });
      html += "<h3>Topic-wise performance (weakest first)</h3>" +
        barRows(sum.perTopic, function (k, b) { return (b.topic || k); }, function (k) { return "../topics/" + k + ".html"; });
      var weakSubjects = Object.keys(sum.perSubject).filter(function (k) {
        var b = sum.perSubject[k]; return b.total >= 3 && b.correct / b.total < 0.6;
      });
      var strongSubjects = Object.keys(sum.perSubject).filter(function (k) {
        var b = sum.perSubject[k]; return b.total >= 3 && b.correct / b.total >= 0.8;
      });
      html += '<div class="grid"><div class="card"><h3>Weak areas to improve</h3>' +
        (weakSubjects.length ? "<ul class='tight'>" + weakSubjects.map(function (k) {
          return '<li><a href="../subjects/' + k + '.html">' + esc(name(k)) + '</a> — <a href="../practice-tests/index.html?mode=smart&subject=' + k + '">practise now</a></li>';
        }).join("") + "</ul>" : "<p>No subject is below 60% yet (minimum 3 questions). Keep practising mixed tests.</p>") + "</div>" +
        '<div class="card"><h3>Strong subjects</h3>' +
        (strongSubjects.length ? "<ul class='tight'>" + strongSubjects.map(function (k) {
          return "<li>" + esc(name(k)) + "</li>";
        }).join("") + "</ul>" : "<p>Subjects where you score 80%+ (minimum 3 questions) will appear here.</p>") + "</div></div>";
      html += "<h3>Exam history</h3><div class='table-scroll'><table><thead><tr><th>Date</th><th>Test</th><th>Score</th><th>%</th><th>Correct</th><th>Incorrect</th><th>Unanswered</th></tr></thead><tbody>" +
        history.slice(0, 30).map(function (a) {
          return "<tr><td>" + esc(new Date(a.date).toLocaleString()) + "</td><td>" + esc(a.title) + "</td><td>" +
            a.obtained + "/" + a.maxMarks + "</td><td>" + a.percentage + "%</td><td>" + a.correct + "</td><td>" +
            a.incorrect + "</td><td>" + a.unanswered + "</td></tr>";
        }).join("") + "</tbody></table></div>";
    }
    // Learning tools (always shown)
    var bookmarks = S.bookmarks(), incorrect = S.incorrect(), recentNotes = S.recentNotes();
    var savedReading = [];
    try { savedReading = JSON.parse(localStorage.getItem("peh_reader_bookmarks") || "[]"); } catch (e) { savedReading = []; }
    html += '<h2 style="margin-top:34px">My learning tools</h2><div class="grid">' +
      '<div class="card"><h3>📖 Saved reading (' + savedReading.length + ")</h3>" +
      (savedReading.length ? "<ul class='tight'>" + savedReading.map(function (b) {
          return '<li><a href="../' + esc(b.url.replace(/^\//, "")) + '">' + esc(b.title) + "</a> — Page " + (b.page || 1) + " of " + (b.total || 1) + "</li>";
        }).join("") + "</ul><p>Bookmark any resource from its reading toolbar to save it here.</p>"
        : "<p>Bookmark any study resource from its reading toolbar and it will be saved here for quick return.</p>") + "</div>" +
      '<div class="card"><h3>🔖 Bookmarked questions (' + bookmarks.length + ")</h3>" +
      (bookmarks.length ? '<p>Questions you saved during practice.</p><p><a class="btn small" href="../practice-tests/index.html?mode=bookmarks">Practise bookmarks</a></p>'
        : "<p>Bookmark any question during a test or practice session and it will be saved here.</p>") + "</div>" +
      '<div class="card"><h3>✗ Incorrect-question collection (' + incorrect.length + ")</h3>" +
      (incorrect.length ? '<p>Questions you answered incorrectly. They leave this list when you answer them correctly.</p><p><a class="btn small" href="../practice-tests/index.html?mode=incorrect">Retry incorrect questions</a></p>'
        : "<p>Questions you get wrong will collect here for targeted revision.</p>") + "</div>" +
      '<div class="card"><h3>Recently viewed study notes</h3>' +
      (recentNotes.length ? "<ul class='tight'>" + recentNotes.map(function (n) {
          return '<li><a href="../study-notes/' + esc(n.slug) + '.html">' + esc(n.title) + "</a></li>";
        }).join("") + "</ul>" : "<p>Notes you open will appear here for quick return.</p>") + "</div>" +
      '<div class="card"><h3>Quick practice</h3><p>Jump straight into practice:</p><p>' +
      '<a class="btn small" href="../practice-tests/index.html">Mock test</a> ' +
      '<a class="btn small ghost" href="../practice-tests/index.html?mode=smart">Smart practice</a> ' +
      '<a class="btn small ghost" href="../daily-challenge/index.html">Daily challenge</a></p></div></div>';
    html += '<div class="notice info"><h3>How your data is stored</h3><p>Your attempts, bookmarks and progress are stored only in this browser (localStorage). ' +
      "There is no account, no server copy and no sync between devices. Clearing your browser data will delete this history. " +
      'See our <a href="../privacy-policy.html">Privacy Policy</a>.</p>' +
      '<p><button type="button" class="btn danger small" id="clear-data">Delete all my local data</button></p></div>';
    el.innerHTML = html;
    var btn = document.getElementById("clear-data");
    if (btn) btn.addEventListener("click", function () {
      if (window.confirm("Delete all Pakistan Exam Hub data stored in this browser? This cannot be undone.")) {
        S.clearAll(); render();
      }
    });
  }
  render();
})();
