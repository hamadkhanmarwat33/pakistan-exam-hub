/* Pakistan Exam Hub pure logic — testable in Node and browser. No DOM here. */
(function (root, factory) {
  if (typeof module === "object" && module.exports) module.exports = factory();
  else root.ETLogic = factory();
})(typeof self !== "undefined" ? self : this, function () {
  "use strict";
  function hashSeed(str) {
    var h = 2166136261;
    for (var i = 0; i < str.length; i++) { h ^= str.charCodeAt(i); h = Math.imul(h, 16777619); }
    return h >>> 0;
  }
  function seededRng(seedStr) {
    var a = hashSeed(String(seedStr));
    return function () {
      a |= 0; a = (a + 0x6D2B79F5) | 0;
      var t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }
  function shuffle(arr, rng) {
    var a = arr.slice(); rng = rng || Math.random;
    for (var i = a.length - 1; i > 0; i--) {
      var j = Math.floor(rng() * (i + 1)); var t = a[i]; a[i] = a[j]; a[j] = t;
    }
    return a;
  }
  /* Shuffle a question's options, tracking the correct answer. */
  function shuffleOptions(q, rng) {
    var idx = shuffle(q.options.map(function (_, i) { return i; }), rng);
    return {
      id: q.id, subject_slug: q.subject_slug, topic_slug: q.topic_slug, topic: q.topic,
      question: q.question, explanation: q.explanation, difficulty: q.difficulty, label: q.label,
      options: idx.map(function (i) { return q.options[i]; }),
      answer_index: idx.indexOf(q.answer_index)
    };
  }
  function filterQuestions(pool, opts) {
    opts = opts || {};
    return pool.filter(function (q) {
      if (opts.subject && q.subject_slug !== opts.subject) return false;
      if (opts.topic && q.topic_slug !== opts.topic) return false;
      if (opts.difficulty && opts.difficulty !== "Mixed" && q.difficulty !== opts.difficulty) return false;
      if (opts.category && (q.exam_categories || []).indexOf(opts.category) === -1) return false;
      if (opts.ids && opts.ids.indexOf(q.id) === -1) return false;
      return true;
    });
  }
  function selectQuestions(pool, opts, rng) {
    var filtered = filterQuestions(pool, opts);
    var picked = shuffle(filtered, rng);
    var count = Math.min(opts.count || picked.length, picked.length);
    return picked.slice(0, count).map(function (q) { return shuffleOptions(q, rng); });
  }
  /* answers: array of chosen index or null. marking: {correct, incorrect, unanswered} */
  function scoreAttempt(questions, answers, marking) {
    marking = marking || { correct: 1, incorrect: 0, unanswered: 0 };
    var correct = 0, incorrect = 0, unanswered = 0, obtained = 0;
    var perSubject = {}, perTopic = {};
    questions.forEach(function (q, i) {
      var a = answers[i];
      var bucketS = perSubject[q.subject_slug] = perSubject[q.subject_slug] || { total: 0, correct: 0, incorrect: 0, unanswered: 0 };
      var bucketT = perTopic[q.topic_slug] = perTopic[q.topic_slug] || { total: 0, correct: 0, incorrect: 0, unanswered: 0, subject_slug: q.subject_slug, topic: q.topic };
      bucketS.total++; bucketT.total++;
      if (a === null || a === undefined) { unanswered++; bucketS.unanswered++; bucketT.unanswered++; obtained += marking.unanswered || 0; }
      else if (a === q.answer_index) { correct++; bucketS.correct++; bucketT.correct++; obtained += marking.correct; }
      else { incorrect++; bucketS.incorrect++; bucketT.incorrect++; obtained += marking.incorrect; }
    });
    var total = questions.length;
    var maxMarks = total * marking.correct;
    var attempted = correct + incorrect;
    return {
      total: total, attempted: attempted, correct: correct, incorrect: incorrect, unanswered: unanswered,
      obtained: Math.round(obtained * 100) / 100, maxMarks: maxMarks,
      percentage: maxMarks ? Math.round((obtained / maxMarks) * 10000) / 100 : 0,
      accuracy: attempted ? Math.round((correct / attempted) * 10000) / 100 : 0,
      perSubject: perSubject, perTopic: perTopic
    };
  }
  function dailyQuestions(pool, dateStr, key, count) {
    var rng = seededRng(dateStr + "|" + key);
    return selectQuestions(pool, { count: count || 10 }, rng);
  }
  function summarizeHistory(attempts) {
    var s = { attempts: attempts.length, totalQuestions: 0, correct: 0, incorrect: 0, unanswered: 0,
      accuracy: 0, averagePercentage: 0, bestPercentage: 0, perSubject: {}, perTopic: {} };
    if (!attempts.length) return s;
    var pctSum = 0;
    attempts.forEach(function (a) {
      s.totalQuestions += a.total || 0; s.correct += a.correct || 0;
      s.incorrect += a.incorrect || 0; s.unanswered += a.unanswered || 0;
      pctSum += a.percentage || 0;
      if ((a.percentage || 0) > s.bestPercentage) s.bestPercentage = a.percentage;
      Object.keys(a.perSubject || {}).forEach(function (k) {
        var b = s.perSubject[k] = s.perSubject[k] || { total: 0, correct: 0, incorrect: 0 };
        b.total += a.perSubject[k].total; b.correct += a.perSubject[k].correct; b.incorrect += a.perSubject[k].incorrect;
      });
      Object.keys(a.perTopic || {}).forEach(function (k) {
        var b = s.perTopic[k] = s.perTopic[k] || { total: 0, correct: 0, incorrect: 0, subject_slug: a.perTopic[k].subject_slug, topic: a.perTopic[k].topic };
        b.total += a.perTopic[k].total; b.correct += a.perTopic[k].correct; b.incorrect += a.perTopic[k].incorrect;
      });
    });
    var attempted = s.correct + s.incorrect;
    s.accuracy = attempted ? Math.round((s.correct / attempted) * 10000) / 100 : 0;
    s.averagePercentage = Math.round((pctSum / attempts.length) * 100) / 100;
    return s;
  }
  return { hashSeed: hashSeed, seededRng: seededRng, shuffle: shuffle, shuffleOptions: shuffleOptions,
    filterQuestions: filterQuestions, selectQuestions: selectQuestions, scoreAttempt: scoreAttempt,
    dailyQuestions: dailyQuestions, summarizeHistory: summarizeHistory };
});
