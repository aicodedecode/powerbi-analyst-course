/* Learning layer: lesson self-checks, spaced review (1/3/7/14 days), the starting-point
   self-assessment, and the study-days strip. Vanilla JS, saved in localStorage only. */
(function () {
  "use strict";
  var KEY = "pbi-learn-v1";
  var INTERVALS = [1, 3, 7, 14];
  var SESSION_MAX = 10;
  var doc = document.documentElement;
  var ROOT = doc.getAttribute("data-root") || "./";
  var COURSE = window.COURSE || { modules: [] };
  var DAY_NAMES = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"];
  var MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];

  var storageOK = (function () {
    try { localStorage.setItem("pbi-test", "1"); localStorage.removeItem("pbi-test"); return true; } catch (e) { return false; }
  })();

  function $(s, r) { return (r || document).querySelector(s); }
  function $all(s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); }
  function live(msg) { var l = document.getElementById("live-region"); if (l) { l.textContent = ""; setTimeout(function () { l.textContent = msg; }, 30); } }
  function esc(t) { return String(t).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); }
  function plural(n, one, many) { return n + " " + (n === 1 ? one : (many || one + "s")); }

  /* ---------------- storage */
  function blank() { return { checks: {}, review: {}, days: [], plan: null }; }
  function load() {
    try {
      var s = JSON.parse(localStorage.getItem(KEY) || "null");
      if (!s || typeof s !== "object") return blank();
      var b = blank();
      for (var k in b) { if (!(k in s) || s[k] === undefined) s[k] = b[k]; }
      if (!Array.isArray(s.days)) s.days = [];
      return s;
    } catch (e) { return blank(); }
  }
  function save(s) { try { localStorage.setItem(KEY, JSON.stringify(s)); } catch (e) { /* storage blocked or full */ } }

  /* ---------------- dates (local calendar days) */
  function pad(n) { return (n < 10 ? "0" : "") + n; }
  function ymd(d) { return d.getFullYear() + "-" + pad(d.getMonth() + 1) + "-" + pad(d.getDate()); }
  function parse(str) { var p = str.split("-"); return new Date(+p[0], +p[1] - 1, +p[2]); }
  function today() { return ymd(new Date()); }
  function addDays(str, n) { var d = parse(str); d.setDate(d.getDate() + n); return ymd(d); }
  function nice(str) {
    var t = today();
    if (str === addDays(t, 1)) return "tomorrow";
    var d = parse(str);
    return DAY_NAMES[(d.getDay() + 6) % 7].slice(0, 3) + " " + d.getDate() + " " + MONTHS[d.getMonth()];
  }
  function weekDays() {
    var d = new Date();
    var mon = new Date(d.getFullYear(), d.getMonth(), d.getDate() - ((d.getDay() + 6) % 7));
    var out = [];
    for (var i = 0; i < 7; i++) { var x = new Date(mon); x.setDate(mon.getDate() + i); out.push(ymd(x)); }
    return out;
  }

  /* ---------------- study days */
  function markDay() {
    var s = load(), t = today();
    if (s.days.indexOf(t) === -1) {
      s.days.push(t);
      if (s.days.length > 500) s.days = s.days.slice(-500);
      save(s);
    }
    paintWeek();
  }
  function daysThisWeek(s) { var wk = weekDays(); return wk.filter(function (d) { return s.days.indexOf(d) !== -1; }); }

  function paintWeek() {
    var strip = $(".week");
    var s = load();
    var wk = weekDays(), t = today();
    var on = daysThisWeek(s);
    if (strip) {
      $all(".wk-day", strip).forEach(function (el, i) {
        el.classList.toggle("is-on", s.days.indexOf(wk[i]) !== -1);
        el.classList.toggle("is-today", wk[i] === t);
      });
      var names = on.map(function (d) { return DAY_NAMES[wk.indexOf(d)]; });
      strip.setAttribute("aria-label", names.length ? "Studied this week on " + names.join(", ") : "No study days yet this week");
    }
    var note = $("[data-week-note]");
    if (note) {
      var n = on.length, goal = s.plan ? s.plan.days : 0, txt;
      if (!n) txt = "A new week. Any lesson, quick check, quiz or review counts as a study day.";
      else if (goal && n < goal) txt = n + " of " + goal + " planned study days this week.";
      else if (goal) txt = plural(n, "study day") + " this week, which meets your plan.";
      else txt = plural(n, "study day") + " this week.";
      if (s.days.length > n) txt += " " + plural(s.days.length, "day") + " in total.";
      note.textContent = txt;
    }
  }

  /* ---------------- spaced review scheduling */
  function firstSeen(s, key) {
    if (!s.review[key]) s.review[key] = { stage: 0, due: addDays(today(), INTERVALS[0]), seen: today() };
  }
  function reviewed(s, key, correct) {
    var r = s.review[key] || (s.review[key] = { stage: 0, seen: today() });
    var t = today();
    if (correct) {
      r.stage = (r.stage || 0) + 1;
      if (r.stage >= INTERVALS.length) { r.done = true; r.due = null; }
      else { r.done = false; r.due = addDays(t, INTERVALS[r.stage]); }
    } else {
      r.stage = 0; r.done = false; r.due = addDays(t, INTERVALS[0]);
    }
    r.last = t;
  }

  function feedbackHTML(ok, chosenText, rightText, explain) {
    return "<p><strong>" + (ok ? "Correct." : "Not quite.") + "</strong> " +
      (ok ? "" : "The answer is: " + rightText + ". ") + explain + "</p>";
  }
  function markOpts(box, name, answer, chosen) {
    $all('input[name="' + name + '"]', box).forEach(function (inp) {
      var oi = Number(inp.value), lab = inp.closest(".opt"), flag = lab.querySelector(".opt-flag");
      lab.classList.toggle("is-correct", oi === answer);
      lab.classList.toggle("is-wrong", oi === chosen && oi !== answer);
      flag.textContent = oi === answer ? "Correct answer" : (oi === chosen ? "Your answer" : "");
      inp.disabled = true;
      if (oi === chosen) inp.checked = true;
    });
  }

  /* ---------------- lesson self-checks */
  function initChecks() {
    var sec = $("[data-checks]");
    if (!sec) return;
    var lessonId = sec.getAttribute("data-checks");
    var data;
    try { data = JSON.parse($(".checks-data", sec).textContent); } catch (e) { return; }
    var cards = $all(".check", sec);
    var summary = $(".checks-summary", sec);
    var resetBtn = $(".checks-reset", sec);

    function optText(card, oi) { var el = $all(".opt-text", card)[oi]; return el ? el.innerHTML : ""; }
    function show(card, qi, chosen) {
      var d = data[qi], ok = chosen === d.a;
      markOpts(card, "ck-" + qi, d.a, chosen);
      var ex = $(".q-explain", card);
      ex.hidden = false;
      ex.className = "q-explain " + (ok ? "ok" : "no");
      ex.innerHTML = feedbackHTML(ok, optText(card, chosen), optText(card, d.a), d.e);
      return ok;
    }
    function paintSummary() {
      var s = load(), mine = s.checks[lessonId] || {};
      var answered = Object.keys(mine).length, right = 0;
      Object.keys(mine).forEach(function (k) { if (mine[k] === data[k].a) right++; });
      resetBtn.hidden = answered === 0;
      if (answered < data.length) { summary.textContent = answered ? answered + " of " + data.length + " answered." : ""; return; }
      var n = data.length, msg;
      if (right === n) msg = right + " of " + n + " right. They come back tomorrow, then less often each time you get them right.";
      else if (right * 2 >= n) msg = right + " of " + n + " right. The explanations above show what to look at again. All of these come back for review tomorrow.";
      else msg = right + " of " + n + " right. Good to find out now rather than in an interview: reread the sections these questions are about, then choose Try these again.";
      summary.textContent = msg;
    }
    function restore() {
      var mine = load().checks[lessonId] || {};
      cards.forEach(function (card, qi) {
        if (mine[qi] != null) show(card, qi, mine[qi]);
      });
      paintSummary();
    }
    cards.forEach(function (card, qi) {
      card.addEventListener("change", function (e) {
        var inp = e.target;
        if (!inp || inp.name !== "ck-" + qi || inp.disabled) return;
        var chosen = Number(inp.value);
        var ok = show(card, qi, chosen);
        var s = load();
        s.checks[lessonId] = s.checks[lessonId] || {};
        s.checks[lessonId][qi] = chosen;
        firstSeen(s, lessonId + "#" + qi);
        save(s);
        markDay();
        paintSummary();
        live(ok ? "Correct." : "Not quite. Explanation shown below the question.");
      });
    });
    resetBtn.addEventListener("click", function () {
      var s = load();
      delete s.checks[lessonId];
      save(s);
      cards.forEach(function (card, qi) {
        $all('input[name="ck-' + qi + '"]', card).forEach(function (inp) {
          inp.disabled = false; inp.checked = false;
          var lab = inp.closest(".opt"); lab.classList.remove("is-correct", "is-wrong"); lab.querySelector(".opt-flag").textContent = "";
        });
        var ex = $(".q-explain", card); ex.hidden = true; ex.innerHTML = "";
      });
      paintSummary();
      var first = $("input", sec); if (first) first.focus();
    });
    restore();
  }

  /* ---------------- review today */
  var checksPromise = null;
  function loadChecks() {
    if (window.PBI_CHECKS) return Promise.resolve(window.PBI_CHECKS);
    if (checksPromise) return checksPromise;
    checksPromise = new Promise(function (resolve, reject) {
      var sc = document.createElement("script");
      sc.src = ROOT + "assets/js/checks-data.js";
      sc.onload = function () { window.PBI_CHECKS ? resolve(window.PBI_CHECKS) : reject(new Error("empty")); };
      sc.onerror = function () { checksPromise = null; reject(new Error("load failed")); };
      document.head.appendChild(sc);
    });
    return checksPromise;
  }
  function firstLessonUrl() {
    var m = COURSE.modules[0];
    return m && m.lessons[0] ? ROOT + m.lessons[0].url : ROOT + "course/";
  }

  function initReview() {
    var el = $("[data-review]");
    if (!el) return;
    var status = $(".review-status", el), body = $(".review-body", el);
    if (!storageOK) {
      el.classList.add("is-error");
      status.textContent = "Reviews are off in this browser.";
      body.innerHTML = "<p>Your browser is blocking saved data (this happens in some private windows), so questions cannot be scheduled for review. Open the course in a normal window to use it.</p>";
      return;
    }
    el.classList.add("is-loading");
    loadChecks().then(function (data) {
      el.classList.remove("is-loading");
      overview(el, data);
    }, function () {
      el.classList.remove("is-loading");
      el.classList.add("is-error");
      status.textContent = "Review questions could not load.";
      body.innerHTML = '<p>Check your connection, then reload the page. Your schedule is safe; nothing was lost.</p><div class="btn-row"><button type="button" class="btn btn-secondary" data-review-retry>Try again</button></div>';
      $("[data-review-retry]", body).addEventListener("click", function () { el.classList.remove("is-error"); status.textContent = "Loading your review questions…"; body.innerHTML = ""; initReview(); });
    });
  }

  function dueList(s, data) {
    var t = today();
    return Object.keys(s.review).filter(function (k) {
      var r = s.review[k], lid = k.split("#")[0], qi = Number(k.split("#")[1]);
      return r && !r.done && r.due && r.due <= t && data[lid] && data[lid].q[qi];
    }).sort(function (a, b) { return s.review[a].due < s.review[b].due ? -1 : s.review[a].due > s.review[b].due ? 1 : 0; });
  }

  function paintCounts(el, s, keys) {
    var box = $(".review-counts", el);
    if (!box) return;
    if (!keys.length) { box.innerHTML = ""; return; }
    var t = today(), wk = addDays(t, 7), due = 0, soon = 0, done = 0;
    keys.forEach(function (k) {
      var r = s.review[k];
      if (r.done) done++;
      else if (r.due && r.due <= t) due++;
      else if (r.due && r.due <= wk) soon++;
    });
    box.innerHTML = "<div><dt>Due today</dt><dd>" + due + "</dd></div><div><dt>Next 7 days</dt><dd>" + soon + "</dd></div><div><dt>Fully learned</dt><dd>" + done + "</dd></div>";
  }

  function overview(el, data) {
    var status = $(".review-status", el), body = $(".review-body", el);
    var s = load();
    var keys = Object.keys(s.review).filter(function (k) { return data[k.split("#")[0]]; });
    paintCounts(el, s, keys);
    el.classList.remove("has-due");
    if (!keys.length) {
      status.textContent = "Nothing to review yet.";
      body.innerHTML = "<p>Each lesson ends with two or three quick questions. Answer them, and they come back here after 1, 3, 7 and 14 days. Recalling something just as you start to forget it is one of the most reliable ways to make it stick.</p>" +
        '<div class="btn-row"><a class="btn btn-secondary" href="' + firstLessonUrl() + '">Open the first lesson</a></div>';
      return;
    }
    var due = dueList(s, data);
    var learned = keys.filter(function (k) { return s.review[k].done; }).length;
    var learnedTxt = learned ? " " + plural(learned, "question") + " fully learned so far." : "";
    if (!due.length) {
      var next = keys.map(function (k) { return s.review[k]; }).filter(function (r) { return !r.done && r.due; })
        .sort(function (a, b) { return a.due < b.due ? -1 : 1; });
      status.textContent = "Nothing due today.";
      if (next.length) {
        var nd = next[0].due, cnt = next.filter(function (r) { return r.due === nd; }).length;
        body.innerHTML = "<p>Next review: " + plural(cnt, "question") + " " + (nice(nd) === "tomorrow" ? "tomorrow" : "on " + nice(nd)) + "." + learnedTxt + "</p>";
      } else {
        body.innerHTML = "<p>Every question you have answered is fully learned." + learnedTxt + " New ones appear when you answer the checks in more lessons.</p>";
      }
      return;
    }
    el.classList.add("has-due");
    var n = Math.min(due.length, SESSION_MAX);
    var lessons = {};
    due.forEach(function (k) { lessons[k.split("#")[0]] = true; });
    status.textContent = plural(due.length, "question") + " due today.";
    body.innerHTML = "<p>From " + plural(Object.keys(lessons).length, "lesson") + " you have studied. It takes about " + Math.max(1, Math.round(n * 0.5)) + " " + (Math.round(n * 0.5) > 1 ? "minutes" : "minute") + "." + learnedTxt + "</p>" +
      '<div class="btn-row"><button type="button" class="btn btn-primary" data-review-start>Start review' + (due.length > n ? " (" + n + " of " + due.length + ")" : "") + "</button></div>";
    $("[data-review-start]", body).addEventListener("click", function () { session(el, data, due.slice(0, n)); });
  }

  function session(el, data, keys) {
    var status = $(".review-status", el), body = $(".review-body", el);
    var i = 0, right = 0, missed = [];
    function card() {
      var k = keys[i], lid = k.split("#")[0], qi = Number(k.split("#")[1]);
      var L = data[lid], q = L.q[qi];
      status.textContent = "Question " + (i + 1) + " of " + keys.length;
      body.innerHTML = '<div class="q-card rv-card"><p class="rv-from">From <a href="' + ROOT + L.u + '">' + esc(L.t) + "</a> (module " + L.m + ")</p>" +
        '<fieldset><legend id="rv-legend" tabindex="-1">' + q.q + "</legend>" +
        q.o.map(function (o, oi) { return '<label class="opt" for="rv-' + oi + '"><input type="radio" id="rv-' + oi + '" name="rv-cur" value="' + oi + '"><span class="opt-text">' + o + '</span><span class="opt-flag" aria-hidden="true"></span></label>'; }).join("") +
        '</fieldset><div class="q-explain" hidden></div><div class="btn-row rv-actions" hidden><button type="button" class="btn btn-primary" data-rv-next>' + (i + 1 < keys.length ? "Next question" : "See how you did") + "</button></div></div>";
      var c = $(".rv-card", body);
      c.addEventListener("change", function (e) {
        var inp = e.target;
        if (!inp || inp.name !== "rv-cur" || inp.disabled) return;
        var chosen = Number(inp.value), ok = chosen === q.a;
        markOpts(c, "rv-cur", q.a, chosen);
        var ex = $(".q-explain", c);
        ex.hidden = false; ex.className = "q-explain " + (ok ? "ok" : "no");
        ex.innerHTML = feedbackHTML(ok, q.o[chosen], q.o[q.a], q.e);
        var s = load(); reviewed(s, k, ok); save(s);
        paintCounts(el, s, Object.keys(s.review).filter(function (x) { return data[x.split("#")[0]]; }));
        if (ok) right++; else if (missed.indexOf(lid) === -1) missed.push(lid);
        markDay();
        $(".rv-actions", c).hidden = false;
        $("[data-rv-next]", c).focus();
        live(ok ? "Correct." : "Not quite. Explanation shown.");
      });
      $("[data-rv-next]", c).addEventListener("click", function () { i++; if (i < keys.length) { card(); $("#rv-legend").focus(); } else done(); });
    }
    function done() {
      status.textContent = "Review finished: " + right + " of " + keys.length + " right.";
      var msg = right === keys.length
        ? "All right. Each one now waits longer before it comes back: 3, 7, then 14 days."
        : "The " + (keys.length - right === 1 ? "one" : keys.length - right) + " you missed come" + (keys.length - right === 1 ? "s" : "") + " back tomorrow. Missing a review is useful: it shows exactly what to look at again.";
      var links = missed.map(function (lid) { return '<li><a href="' + ROOT + data[lid].u + '">' + esc(data[lid].t) + "</a></li>"; }).join("");
      body.innerHTML = '<div class="rv-done" tabindex="-1"><p>' + msg + "</p>" + (links ? "<p>Worth a second look:</p><ul>" + links + "</ul>" : "") +
        '<div class="btn-row"><button type="button" class="btn btn-secondary" data-rv-back>Back to the review summary</button></div></div>';
      $(".rv-done", body).focus();
      $("[data-rv-back]", body).addEventListener("click", function () { overview(el, data); el.scrollIntoView({ block: "nearest" }); });
      live("Review finished. " + right + " of " + keys.length + " right.");
    }
    card();
    $("#rv-legend").focus();
  }

  /* ---------------- starting-point self-assessment */
  var KEYS = ["excel", "pbi", "dax", "goal", "hours"];
  function computePlan(a) {
    var start = 0, note = "";
    if (a.dax === 2) { start = 6; note = "Take the module 4 and module 5 quizzes first. If you score under 70% on either, start with that module instead."; }
    else if (a.dax === 1) { start = 4; note = "Take the module 3 quiz first. If you score under 70%, start with module 3 instead."; }
    else if (a.pbi >= 1) { start = 3; note = "Take the module 2 quiz first. If you score under 70%, start with module 2 instead."; }
    else if (a.excel === 2) { note = "Set up in module 0, then take the module 1 quiz. If you pass, go straight to module 2."; }
    else if (a.excel === 0) { note = "Module 1 covers the Excel and data basics everything else builds on, so take your time with it."; }
    else { note = "Work through the modules in order; each one builds on the last."; }
    var mods = COURSE.modules;
    var end = a.goal === 1 ? Math.min(10, mods.length - 1) : a.goal === 2 ? Math.min(9, mods.length - 1) : mods.length - 1;
    var minutes = 0, lessons = 0;
    for (var i = start; i <= end && i < mods.length; i++) {
      if (a.goal === 1 && i === 9) continue;
      mods[i].lessons.forEach(function (l) { minutes += l.min || 15; lessons++; });
    }
    var hpw = [4, 8, 12][a.hours] || 8, days = [3, 4, 5][a.hours] || 4;
    var weeks = Math.max(1, Math.ceil((minutes * 2 / 60) / hpw));
    var finish = a.goal === 0
      ? "Start the first portfolio project when you reach module 4 (projects take 8 to 25 hours each, on top of this estimate), and keep module 11, the job search, for your last two weeks."
      : a.goal === 1
        ? "Finish with module 10 and two timed attempts at the mock exam before you book PL-300."
        : "Spend extra time on the lessons that match your daily work; the portfolio projects are optional practice.";
    return { answers: a, start: start, end: end, hpw: hpw, days: days, weeks: weeks, lessons: lessons, perWeek: Math.ceil(lessons / weeks), note: note, finish: finish, at: today() };
  }
  function planHeadline(p) {
    var m = COURSE.modules[p.start];
    return m ? "Start with module " + m.num + ": " + m.title : "Start with module 0";
  }
  function resultHTML(p, hl) {
    var m = COURSE.modules[p.start];
    return "<h" + hl + ' class="ob-head">' + esc(planHeadline(p)) + "</h" + hl + ">" +
      "<p>" + esc(p.note) + "</p>" +
      '<dl class="ob-plan"><div><dt>Weekly pace</dt><dd>About ' + p.hpw + " hours over " + p.days + " days</dd></div>" +
      "<div><dt>Lessons a week</dt><dd>About " + p.perWeek + "</dd></div>" +
      "<div><dt>Lessons finished in</dt><dd>About " + plural(p.weeks, "week") + "</dd></div></dl>" +
      "<p>" + esc(p.finish) + "</p>" +
      '<div class="btn-row"><a class="btn btn-primary" href="' + ROOT + (m ? m.url : "course/") + '">Open module ' + (m ? m.num : "0") + '</a><button type="button" class="btn btn-secondary" data-ob-edit>Change my answers</button></div>' +
      '<p class="ob-small">The estimate counts each lesson twice: once to read and once to practise in Power BI. If a week gets busy, keep the days and shorten the sessions; steady beats fast.</p>';
  }
  function paintPlanSummary() {
    var el = $("[data-plan-summary]");
    if (!el) return;
    var p = load().plan;
    var btn = $("[data-onboard-reopen]");
    if (!p) { el.innerHTML = "<p>Answer five questions to get a starting module and a weekly pace.</p>"; if (btn) btn.textContent = "Find my starting point"; return; }
    var m = COURSE.modules[p.start];
    el.innerHTML = "<p><strong>" + esc(planHeadline(p)) + "</strong></p><p>About " + p.hpw + " hours a week over " + p.days + " days; about " + plural(p.weeks, "week") + " of lessons.</p>" +
      (m ? '<p><a href="' + ROOT + m.url + '">Open module ' + m.num + "</a></p>" : "");
    if (btn) btn.textContent = "Change my plan";
  }
  function initOnboard() {
    $all("[data-onboard]").forEach(function (sec) {
      var form = $("form", sec), res = $(".ob-result", sec), err = $(".ob-error", sec);
      var title = sec.querySelector(".onboard-title");
      var hl = title ? Math.min(6, Number(title.tagName.charAt(1)) + 1) : 3;
      var prefix = sec.getAttribute("data-onboard");
      function fill(a) {
        KEYS.forEach(function (k) { var r = form.querySelector('input[name="' + prefix + "-" + k + '"][value="' + a[k] + '"]'); if (r) r.checked = true; });
      }
      function showResult(p, focus) {
        res.innerHTML = resultHTML(p, hl);
        res.hidden = false; form.hidden = true;
        $("[data-ob-edit]", res).addEventListener("click", function () {
          res.hidden = true; form.hidden = false;
          var f = $("input:checked", form) || $("input", form); if (f) f.focus();
        });
        if (focus) res.focus();
      }
      var s = load();
      if (s.plan && s.plan.answers) { fill(s.plan.answers); showResult(s.plan, false); }
      form.addEventListener("submit", function (e) {
        e.preventDefault();
        var a = {}, missing = [];
        KEYS.forEach(function (k, i) {
          var r = form.querySelector('input[name="' + prefix + "-" + k + '"]:checked');
          if (r) a[k] = Number(r.value); else missing.push(i + 1);
        });
        $all(".ob-q", form).forEach(function (fs, i) { fs.classList.toggle("is-missing", missing.indexOf(i + 1) !== -1); });
        if (missing.length) {
          err.textContent = "Answer all five to get a suggestion. Still open: question " + missing.join(", ") + ".";
          var first = form.querySelectorAll(".ob-q")[missing[0] - 1].querySelector("input"); if (first) first.focus();
          return;
        }
        err.textContent = "";
        var p = computePlan(a);
        var st = load(); st.plan = p; save(st);
        showResult(p, true);
        paintPlanSummary(); paintWeek();
        live(planHeadline(p));
      });
    });
    var reopen = $("[data-onboard-reopen]");
    if (reopen) reopen.addEventListener("click", function () {
      doc.classList.add("show-onboard");
      var sec = $(".hero-onboard [data-onboard]");
      if (sec) {
        var res = $(".ob-result", sec), form = $("form", sec);
        res.hidden = true; form.hidden = false;
        var f = $("input:checked", form) || $("input", form); if (f) f.focus();
      }
    });
  }

  /* ---------------- lesson completion message */
  function initComplete() {
    var btn = $(".complete-btn"), msg = $(".complete-msg");
    if (!btn || !msg) return;
    var base = msg.textContent;
    function paint(justNow) {
      if (btn.getAttribute("aria-pressed") === "true") {
        var n = daysThisWeek(load()).length;
        msg.textContent = (justNow ? "Lesson complete. " : "You completed this lesson. ") + (n ? "You have studied on " + plural(n, "day") + " this week." : "");
      } else msg.textContent = base;
    }
    btn.addEventListener("click", function () {
      if (btn.getAttribute("aria-pressed") === "true") markDay();
      paint(true);
    });
    paint(false);
  }

  window.PBILearn = {
    markDay: markDay, load: load, plan: computePlan,
    reset: function () { try { localStorage.removeItem(KEY); } catch (e) { /* ignore */ } paintWeek(); paintPlanSummary(); }
  };

  function init() {
    initChecks();
    initReview();
    initOnboard();
    initComplete();
    paintWeek();
    paintPlanSummary();
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
