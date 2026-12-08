/* Node tests for assets/logic.js — run: node tools/test_logic.js */
"use strict";
const L = require("../assets/logic.js");
let pass = 0, fail = 0;
function eq(name, got, want) {
  const ok = JSON.stringify(got) === JSON.stringify(want);
  console.log((ok ? "PASS" : "FAIL") + " " + name + (ok ? "" : ` got=${JSON.stringify(got)} want=${JSON.stringify(want)}`));
  ok ? pass++ : fail++;
}
const pool = Array.from({ length: 50 }, (_, i) => ({
  id: "q" + i, subject_slug: i % 2 ? "english-grammar" : "mathematics",
  topic_slug: "t" + (i % 5), topic: "Topic " + (i % 5),
  question: "Q" + i, options: ["a" + i, "b" + i, "c" + i, "d" + i],
  answer_index: i % 4, explanation: "e", difficulty: "Easy", label: "Practice",
  exam_categories: ["ppsc"]
}));
// shuffle preserves correct option text
for (let trial = 0; trial < 200; trial++) {
  const q = pool[trial % pool.length];
  const s = L.shuffleOptions(q);
  if (s.options[s.answer_index] !== q.options[q.answer_index]) { eq("shuffle-correct-" + trial, false, true); break; }
  if (trial === 199) eq("shuffle preserves correct answer (200 trials)", true, true);
}
// selection: count, no repeats, subject filter
const sel = L.selectQuestions(pool, { subject: "mathematics", count: 10 });
eq("select count", sel.length, 10);
eq("select no repeats", new Set(sel.map(q => q.id)).size, 10);
eq("select subject filter", sel.every(q => q.subject_slug === "mathematics"), true);
eq("select capped at pool", L.selectQuestions(pool, { count: 999 }).length, 50);
// scoring hand-computed: 4 questions, answers correct, wrong, unanswered, correct
const qs = pool.slice(0, 4).map(q => ({ ...q }));
const answers = [qs[0].answer_index, (qs[1].answer_index + 1) % 4, null, qs[3].answer_index];
let r = L.scoreAttempt(qs, answers, { correct: 1, incorrect: -0.25, unanswered: 0 });
eq("score correct", r.correct, 2); eq("score incorrect", r.incorrect, 1);
eq("score unanswered", r.unanswered, 1); eq("score attempted", r.attempted, 3);
eq("negative marking obtained (2 - 0.25)", r.obtained, 1.75);
eq("max marks", r.maxMarks, 4); eq("percentage", r.percentage, 43.75);
eq("accuracy 2/3", r.accuracy, 66.67);
r = L.scoreAttempt(qs, answers, { correct: 2, incorrect: -0.5, unanswered: 0 });
eq("alt scheme obtained (4 - 0.5)", r.obtained, 3.5); eq("alt scheme max", r.maxMarks, 8);
r = L.scoreAttempt(qs, [null, null, null, null], { correct: 1, incorrect: -0.25, unanswered: 0 });
eq("all unanswered obtained", r.obtained, 0); eq("all unanswered accuracy", r.accuracy, 0);
// daily determinism
const d1 = L.dailyQuestions(pool, "2026-12-09", "gk", 10).map(q => q.id);
const d2 = L.dailyQuestions(pool, "2026-12-09", "gk", 10).map(q => q.id);
const d3 = L.dailyQuestions(pool, "2026-12-10", "gk", 10).map(q => q.id);
eq("daily same date same set", d1, d2);
eq("daily different date differs", JSON.stringify(d1) !== JSON.stringify(d3), true);
// history summary hand-computed
const hist = [
  { total: 10, correct: 8, incorrect: 2, unanswered: 0, percentage: 80,
    perSubject: { mathematics: { total: 10, correct: 8, incorrect: 2 } }, perTopic: {} },
  { total: 10, correct: 5, incorrect: 4, unanswered: 1, percentage: 50,
    perSubject: { mathematics: { total: 10, correct: 5, incorrect: 4 } }, perTopic: {} }
];
const s = L.summarizeHistory(hist);
eq("history attempts", s.attempts, 2); eq("history correct", s.correct, 13);
eq("history accuracy 13/19", s.accuracy, 68.42);
eq("history average", s.averagePercentage, 65); eq("history best", s.bestPercentage, 80);
eq("history empty", L.summarizeHistory([]).attempts, 0);
console.log(`\n${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
