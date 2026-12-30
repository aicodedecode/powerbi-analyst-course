/* Module quizzes and the PL-300 style mock exam. Requires app.js (window.PBI). */
(function () {
  "use strict";

  function $(s, r) { return (r || document).querySelector(s); }
  function $all(s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); }
  function live(msg) { var l = document.getElementById("live-region"); if (l) { l.textContent = ""; setTimeout(function () { l.textContent = msg; }, 30); } }
  function sameSet(a, b) { if (a.length !== b.length) return false; var x = a.slice().sort(), y = b.slice().sort(); for (var i = 0; i < x.length; i++) if (x[i] !== y[i]) return false; return true; }

  function optionHTML(q, qi, prefix) {
    var multi = q.answer.length > 1;
    return q.options.map(function (o, oi) {
      var id = prefix + "-q" + qi + "-o" + oi;
      return '<label class="opt" for="' + id + '"><input type="' + (multi ? "checkbox" : "radio") + '" id="' + id + '" name="' + prefix + "-q" + qi + '" value="' + oi + '"><span class="opt-text">' + o + '</span><span class="opt-flag" aria-hidden="true"></span></label>';
    }).join("");
  }
  function picked(container, name) {
    return $all('input[name="' + name + '"]:checked', container).map(function (i) { return Number(i.value); });
  }
  function markOptions(container, name, q, chosen) {
    $all('input[name="' + name + '"]', container).forEach(function (inp) {
      var oi = Number(inp.value), lab = inp.closest(".opt"), flag = lab.querySelector(".opt-flag");
      var isAns = q.answer.indexOf(oi) !== -1, isPick = chosen.indexOf(oi) !== -1;
      lab.classList.toggle("is-correct", isAns);
      lab.classList.toggle("is-wrong", isPick && !isAns);
      flag.textContent = isAns ? "Correct answer" : (isPick ? "Your answer" : "");
      inp.disabled = true;
    });
  }

  function shuffle(a) { a = a.slice(); for (var i = a.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)); var t = a[i]; a[i] = a[j]; a[j] = t; } return a; }

  /* ---------------- module quiz: shuffled per attempt, with three interleaved questions from earlier modules */
  function initQuiz() {
    var host = document.getElementById("quiz");
    var dataEl = document.getElementById("quiz-data");
    if (!host || !dataEl) return;
    var data = JSON.parse(dataEl.textContent);
    var own = shuffle(data.questions).map(function (q) { return Object.assign({}, q, { own: true }); });
    var pool = shuffle(data.mixed || []), mixed = [], usedFrom = {};
    pool.forEach(function (q) { if (mixed.length < 3 && !usedFrom[q.from]) { usedFrom[q.from] = 1; mixed.push(q); } });
    pool.forEach(function (q) { if (mixed.length < 3 && mixed.indexOf(q) === -1) mixed.push(q); });
    var qs = own.slice();
    mixed.forEach(function (q, k) {
      var pos = Math.round((k + 1) * qs.length / (mixed.length + 1));
      qs.splice(pos, 0, Object.assign({}, q, { own: false }));
    });
    window.PBIQuiz = { questions: qs }; /* the order shown in this attempt (used by the tests) */
    var form = document.createElement("form");
    form.className = "quiz"; form.noValidate = true;
    form.innerHTML = qs.map(function (q, qi) {
      var multi = q.answer.length > 1;
      return '<div class="q-card' + (q.own ? '' : ' is-mixed') + '" id="qc-' + qi + '">' + (q.own ? '' : '<p class="q-tag">Mixed review from ' + q.from + '</p>') + '<fieldset><legend><span class="q-num">' + (qi + 1) + '.</span>' + q.q +
        (multi ? '<span class="q-hint">Select ' + q.answer.length + ' answers.</span>' : '') + '</legend>' + optionHTML(q, qi, "m") + '</fieldset><div class="q-explain" hidden></div></div>';
    }).join("") +
      '<div class="quiz-msg" role="status" aria-live="polite"></div>' +
      '<div class="btn-row"><button type="submit" class="btn btn-primary" id="quiz-submit">Check answers</button>' +
      '<button type="button" class="btn btn-secondary" id="quiz-retry" hidden>Retake quiz</button></div>' +
      '<div id="quiz-result" tabindex="-1"></div>';
    host.innerHTML = "";
    host.appendChild(form);
    var best = window.PBI ? window.PBI.store.get().quiz[data.module] : null;
    var prior = $("#quiz-prior");
    if (prior && best != null) prior.textContent = "Your best score so far: " + best + "%.";

    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var unanswered = qs.filter(function (q, qi) { return picked(form, "m-q" + qi).length === 0; }).length;
      var msg = $(".quiz-msg", form);
      if (unanswered && !form.hasAttribute("data-warned")) {
        form.setAttribute("data-warned", "1");
        msg.textContent = unanswered + (unanswered === 1 ? " question is" : " questions are") + " unanswered. Answer them, or press Check answers again to submit anyway.";
        var firstEmpty = qs.findIndex(function (q, qi) { return picked(form, "m-q" + qi).length === 0; });
        var fi = $("#qc-" + firstEmpty + " input", form); if (fi) fi.focus();
        return;
      }
      msg.textContent = "";
      var correct = 0, mixedRight = 0, ownCount = 0;
      qs.forEach(function (q, qi) {
        var ch = picked(form, "m-q" + qi);
        var ok = sameSet(ch, q.answer);
        if (q.own) { ownCount++; if (ok) correct++; } else if (ok) mixedRight++;
        markOptions(form, "m-q" + qi, q, ch);
        var ex = $("#qc-" + qi + " .q-explain", form);
        ex.hidden = false;
        ex.className = "q-explain " + (ok ? "ok" : "no");
        ex.innerHTML = "<p><strong>" + (ok ? "Correct." : (ch.length ? "Not quite." : "Not answered.")) + "</strong> " + q.explain + "</p>" +
          (!q.own && !ok ? '<p class="q-revisit">Revisit <a href="' + q.fromUrl + '">' + q.from + "</a>.</p>" : "");
      });
      var pct = Math.round(correct / ownCount * 100);
      var pass = pct >= (window.PBI ? window.PBI.pass : 70);
      var bestNow = window.PBI ? window.PBI.store.setQuiz(data.module, pct) : pct;
      var res = $("#quiz-result", form);
      res.className = "quiz-result " + (pass ? "pass" : "fail");
      var mixedLine = mixed.length ? "<p>Mixed review from earlier modules: " + mixedRight + " of " + mixed.length + " right (not counted in the score). " +
        (mixedRight < mixed.length ? "Older topics fade without practice; the links under those questions take you back." : "Earlier topics are holding up well.") + "</p>" : "";
      res.innerHTML = '<div class="score">' + pct + '%</div><p>' + correct + " of " + ownCount + " module questions correct. " +
        (pass ? "You passed this module quiz. " : "Below the 70% pass mark this time. Read the explanations for the ones you missed, look at those lessons again, then retake it: the questions come in a new order. ") +
        "Best score: " + bestNow + "%.</p>" + mixedLine + (data.next ? '<p><a href="' + data.next.url + '">' + (pass ? "Continue to " : "Or move on to ") + data.next.title + "</a></p>" : "");
      $("#quiz-submit").hidden = true;
      $("#quiz-retry").hidden = false;
      res.focus();
      live("Quiz scored: " + pct + " percent. " + (pass ? "Passed." : "Not passed yet."));
    });
    $("#quiz-retry", form).addEventListener("click", function () {
      initQuizReset(host, dataEl);
    });
  }
  function initQuizReset() { var host = document.getElementById("quiz"); host.innerHTML = ""; initQuiz(); var f = $("#quiz input"); if (f) f.focus(); window.scrollTo(0, host.offsetTop - 80); }

  /* ---------------- mock exam */
  var EXAM_KEY = "pbi-exam-session";
  function initExam() {
    var host = document.getElementById("exam");
    var dataEl = document.getElementById("exam-data");
    if (!host || !dataEl) return;
    var data = JSON.parse(dataEl.textContent);
    var Q = data.questions;
    var DURATION = (data.minutes || 100) * 60;
    var state = null, tick = null;

    function saveSession() { try { sessionStorage.setItem(EXAM_KEY, JSON.stringify(state)); } catch (e) { /* ignore */ } }
    function clearSession() { try { sessionStorage.removeItem(EXAM_KEY); } catch (e) { /* ignore */ } }
    function loadSession() { try { return JSON.parse(sessionStorage.getItem(EXAM_KEY) || "null"); } catch (e) { return null; } }

    function intro() {
      clearInterval(tick);
      var s = window.PBI ? window.PBI.store.get() : null;
      var best = s && s.exam.best != null ? s.exam.best + "%" : "not taken yet";
      var resume = loadSession();
      host.innerHTML = '<div class="notice"><p><strong>' + Q.length + ' questions, ' + (DURATION / 60) + ' minutes.</strong> Questions cover the four PL-300 skill areas in roughly the official weighting. Some questions ask for more than one answer. You can flag questions, jump around with the question grid, and review everything at the end. Pass mark here: 70%.</p><p class="muted">Your best score: ' + best + '.</p></div>' +
        '<div class="btn-row">' + (resume && !resume.submitted ? '<button type="button" class="btn btn-primary" id="exam-resume">Resume exam in progress</button><button type="button" class="btn btn-secondary" id="exam-start">Start a new attempt</button>' : '<button type="button" class="btn btn-primary" id="exam-start">Start the mock exam</button>') + '</div>';
      $("#exam-start").addEventListener("click", function () { start(); });
      var r = $("#exam-resume"); if (r) r.addEventListener("click", function () { state = resume; run(); });
    }

    function start() {
      var order = Q.map(function (_, i) { return i; });
      for (var i = order.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)); var t = order[i]; order[i] = order[j]; order[j] = t; }
      state = { order: order, answers: {}, flags: {}, current: 0, startedAt: Date.now(), submitted: false };
      saveSession();
      run();
    }

    function remaining() { return Math.max(0, DURATION - Math.floor((Date.now() - state.startedAt) / 1000)); }
    function mmss(s) { var m = Math.floor(s / 60), x = s % 60; return (m < 10 ? "0" : "") + m + ":" + (x < 10 ? "0" : "") + x; }

    function run() {
      document.body.classList.add("exam-running");
      host.innerHTML = '<div class="exam-bar" role="region" aria-label="Exam status"><div><span class="muted">Time left</span> <span class="timer" id="exam-timer" role="timer" aria-live="off">--:--</span></div><div class="muted" id="exam-count"></div><button type="button" class="btn btn-secondary" id="exam-finish">Finish and score</button></div>' +
        '<div id="exam-confirm" class="notice warn" hidden role="alertdialog" aria-labelledby="exam-confirm-msg"><p id="exam-confirm-msg"></p><div class="btn-row"><button type="button" class="btn btn-primary" id="exam-confirm-yes">Submit exam</button><button type="button" class="btn btn-secondary" id="exam-confirm-no">Keep working</button></div></div>' +
        '<nav aria-label="Question grid"><div class="palette" id="exam-palette"></div></nav><div id="exam-q"></div>';
      var pal = $("#exam-palette");
      pal.innerHTML = state.order.map(function (_, i) { return '<button type="button" data-i="' + i + '" aria-label="Question ' + (i + 1) + '">' + (i + 1) + "</button>"; }).join("");
      pal.addEventListener("click", function (e) { var b = e.target.closest("button"); if (b) { saveCurrent(); state.current = Number(b.getAttribute("data-i")); showQ(true); } });
      $("#exam-finish").addEventListener("click", askFinish);
      $("#exam-q").addEventListener("change", function () { saveCurrent(); paintPalette(); });
      $("#exam-confirm-yes").addEventListener("click", function () { saveCurrent(); finish(false); });
      $("#exam-confirm-no").addEventListener("click", function () { $("#exam-confirm").hidden = true; $("#exam-finish").focus(); });
      showQ(false);
      clearInterval(tick);
      updateTimer();
      tick = setInterval(updateTimer, 1000);
    }

    function updateTimer() {
      var r = remaining();
      var t = $("#exam-timer");
      if (!t) { clearInterval(tick); return; }
      t.textContent = mmss(r);
      t.classList.toggle("is-low", r <= 300);
      if (r === 300) live("Five minutes remaining.");
      if (r <= 0) { saveCurrent(); finish(true); }
    }

    function askFinish() {
      saveCurrent();
      var un = state.order.filter(function (_, i) { var a = state.answers[i]; return !a || !a.length; }).length;
      var fl = Object.keys(state.flags).filter(function (k) { return state.flags[k]; }).length;
      $("#exam-confirm-msg").textContent = (un ? un + " unanswered. " : "All questions answered. ") + (fl ? fl + " flagged for review. " : "") + "Submit the exam now?";
      $("#exam-confirm").hidden = false;
      $("#exam-confirm-yes").focus();
    }

    function saveCurrent() {
      var box = $("#exam-q");
      if (!box || !state || state.submitted) return;
      var ch = picked(box, "x-cur");
      state.answers[state.current] = ch;
      saveSession();
    }

    function paintPalette() {
      $all("#exam-palette button").forEach(function (b, i) {
        var a = state.answers[i];
        b.classList.toggle("answered", !!(a && a.length));
        b.classList.toggle("flagged", !!state.flags[i]);
        var fi = b.querySelector(".flag-ico");
        if (state.flags[i] && !fi) b.insertAdjacentHTML("beforeend", '<svg class="flag-ico" viewBox="0 0 12 12" aria-hidden="true"><path d="M2.5 11V1.5M2.5 2h6.5l-1.6 2.3L9 6.5H2.5" fill="currentColor" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round"/></svg>');
        else if (!state.flags[i] && fi) fi.remove();
        b.classList.toggle("current", i === state.current);
        if (i === state.current) b.setAttribute("aria-current", "step"); else b.removeAttribute("aria-current");
        b.setAttribute("aria-label", "Question " + (i + 1) + (a && a.length ? ", answered" : ", not answered") + (state.flags[i] ? ", flagged" : ""));
      });
      var answered = state.order.filter(function (_, i) { var a = state.answers[i]; return a && a.length; }).length;
      $("#exam-count").textContent = answered + " of " + state.order.length + " answered";
    }

    function showQ(focus) {
      var i = state.current, q = Q[state.order[i]];
      var multi = q.answer.length > 1;
      var box = $("#exam-q");
      box.innerHTML = '<div class="q-card"><fieldset><legend><span class="q-num">Question ' + (i + 1) + ' of ' + state.order.length + '.</span> <span class="muted">' + q.domain + '</span><br>' + q.q +
        (multi ? '<span class="q-hint">Select ' + q.answer.length + ' answers.</span>' : '') + '</legend>' + optionHTML(q, 0, "x").replace(/name="x-q0"/g, 'name="x-cur"') + '</fieldset>' +
        '<div class="exam-nav"><button type="button" class="btn btn-secondary" id="x-prev"' + (i === 0 ? " disabled" : "") + '>Previous</button>' +
        '<button type="button" class="btn btn-ghost" id="x-flag" aria-pressed="' + (state.flags[i] ? "true" : "false") + '">' + (state.flags[i] ? "Unflag question" : "Flag for review") + '</button>' +
        (i < state.order.length - 1 ? '<button type="button" class="btn btn-primary" id="x-next">Next question</button>' : '<button type="button" class="btn btn-primary" id="x-end">Review and finish</button>') + '</div></div>';
      var prev = state.answers[i] || [];
      $all('input[name="x-cur"]', box).forEach(function (inp) { if (prev.indexOf(Number(inp.value)) !== -1) inp.checked = true; });
      $("#x-prev").addEventListener("click", function () { saveCurrent(); state.current--; showQ(true); });
      var nx = $("#x-next"); if (nx) nx.addEventListener("click", function () { saveCurrent(); state.current++; showQ(true); });
      var en = $("#x-end"); if (en) en.addEventListener("click", askFinish);
      $("#x-flag").addEventListener("click", function () { state.flags[i] = !state.flags[i]; saveSession(); showQ(false); $("#x-flag").focus(); });
      paintPalette();
      if (focus) { var leg = $("legend", box); leg.setAttribute("tabindex", "-1"); leg.focus(); }
    }

    function finish(timedOut) {
      clearInterval(tick);
      document.body.classList.remove("exam-running");
      state.submitted = true;
      clearSession();
      var correct = 0, byDomain = {};
      state.order.forEach(function (qi, i) {
        var q = Q[qi], a = state.answers[i] || [];
        var ok = sameSet(a, q.answer);
        if (ok) correct++;
        var d = byDomain[q.domain] || (byDomain[q.domain] = { c: 0, n: 0 });
        d.n++; if (ok) d.c++;
      });
      var pct = Math.round(correct / state.order.length * 100);
      var pass = pct >= 70;
      var used = Math.min(DURATION, Math.floor((Date.now() - state.startedAt) / 1000));
      var best = window.PBI ? window.PBI.store.setExam(pct, { correct: correct, total: state.order.length, seconds: used }) : pct;
      var REV = data.revise || {};
      var rows = Object.keys(byDomain).map(function (k) {
        var d = byDomain[k], p = Math.round(d.c / d.n * 100);
        var links = (REV[k] || []).map(function (r) { return '<a href="' + r.u + '">' + r.t + "</a>"; }).join(", ");
        return "<tr><td>" + k + '</td><td class="num">' + d.c + " / " + d.n + '</td><td class="num">' + p + "%</td><td>" + (p >= 70 ? '<span class="muted">On track</span>' : links) + "</td></tr>";
      }).join("");
      host.innerHTML = '<div class="quiz-result ' + (pass ? "pass" : "fail") + '" id="exam-result" tabindex="-1"><div class="score">' + pct + '%</div><p>' + (timedOut ? "Time is up. " : "") + correct + " of " + state.order.length + " correct in " + mmss(used) + ". " +
        (pass ? "Pass. That is a strong signal you are ready to book PL-300." : "Below the 70% pass mark this time. The table shows which skill areas cost the most marks and which module to revise for each.") + " Best score: " + best + "%.</p>" +
        (pass ? '<p><a href="../certificate/">Check your certificate eligibility</a></p>' : "") + "</div>" +
        '<h2>Score by skill area</h2><div class="table-wrap"><table class="domain-table"><thead><tr><th scope="col">Skill area</th><th scope="col" class="num">Correct</th><th scope="col" class="num">Score</th><th scope="col">Revise</th></tr></thead><tbody>' + rows + "</tbody></table></div>" +
        '<div class="btn-row no-print"><button type="button" class="btn btn-primary" id="exam-again">Take a new attempt</button></div>' +
        '<h2>Review every question</h2><div id="exam-review"></div>';
      var rv = $("#exam-review");
      rv.innerHTML = state.order.map(function (qi, i) {
        var q = Q[qi], a = state.answers[i] || [], ok = sameSet(a, q.answer);
        return '<div class="q-card" id="rv-' + i + '"><fieldset><legend><span class="q-num">' + (i + 1) + '.</span> <span class="muted">' + q.domain + "</span><br>" + q.q + "</legend>" +
          optionHTML(q, i, "r") + '</fieldset><div class="q-explain ' + (ok ? "ok" : "no") + '"><p><strong>' + (ok ? "Correct." : a.length ? "Incorrect." : "Not answered.") + "</strong> " + q.explain + "</p></div></div>";
      }).join("");
      state.order.forEach(function (qi, i) {
        var a = state.answers[i] || [];
        $all('input[name="r-q' + i + '"]', rv).forEach(function (inp) { if (a.indexOf(Number(inp.value)) !== -1) inp.checked = true; });
        markOptions(rv, "r-q" + i, Q[qi], a);
      });
      $("#exam-again").addEventListener("click", start);
      $("#exam-result").focus();
      live("Exam scored: " + pct + " percent.");
    }

    intro();
  }

  function init() { initQuiz(); initExam(); }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
