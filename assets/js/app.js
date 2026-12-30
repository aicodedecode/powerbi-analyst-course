/* Power BI Analyst Course: site behaviour (vanilla JS, no dependencies). */
(function () {
  "use strict";
  var doc = document.documentElement;
  var ROOT = doc.getAttribute("data-root") || "./";
  var KEY = "pbi-course-v1";
  var COURSE = window.COURSE || { modules: [] };
  var PASS = 70;

  /* ---------------- storage */
  function blank() { return { done: {}, quiz: {}, exam: { best: null, attempts: [] }, last: null, name: "" }; }
  function load() {
    try {
      var raw = localStorage.getItem(KEY);
      if (!raw) return blank();
      var s = JSON.parse(raw);
      var b = blank();
      for (var k in b) { if (!(k in s)) s[k] = b[k]; }
      if (!s.exam || typeof s.exam !== "object") s.exam = b.exam;
      if (!Array.isArray(s.exam.attempts)) s.exam.attempts = [];
      return s;
    } catch (e) { return blank(); }
  }
  function save(s) { try { localStorage.setItem(KEY, JSON.stringify(s)); } catch (e) { /* storage full or blocked */ } }

  var Store = {
    get: load,
    save: save,
    setDone: function (id, on) { var s = load(); if (on) s.done[id] = Date.now(); else delete s.done[id]; save(s); refreshProgress(); },
    isDone: function (id) { return !!load().done[id]; },
    setQuiz: function (mod, pct) { var s = load(); var prev = s.quiz[mod]; if (prev == null || pct > prev) s.quiz[mod] = pct; save(s); if (window.PBILearn) window.PBILearn.markDay(); refreshProgress(); return s.quiz[mod]; },
    setExam: function (pct, detail) {
      var s = load();
      s.exam.attempts.push({ pct: pct, at: Date.now(), detail: detail || null });
      if (s.exam.attempts.length > 20) s.exam.attempts = s.exam.attempts.slice(-20);
      if (s.exam.best == null || pct > s.exam.best) s.exam.best = pct;
      save(s); if (window.PBILearn) window.PBILearn.markDay(); refreshProgress(); return s.exam.best;
    },
    setLast: function (path, title) { var s = load(); s.last = { path: path, title: title, at: Date.now() }; save(s); },
    reset: function () { save(blank()); if (window.PBILearn) window.PBILearn.reset(); refreshProgress(); }
  };

  function stats() {
    var s = load();
    var total = 0, done = 0, quizzesPassed = 0, modulesDone = 0, perModule = [];
    COURSE.modules.forEach(function (m) {
      var md = 0;
      m.lessons.forEach(function (l) { total++; if (s.done[l.id]) { done++; md++; } });
      var q = s.quiz[m.id];
      var qPass = q != null && q >= PASS;
      if (qPass) quizzesPassed++;
      var complete = md === m.lessons.length && qPass;
      if (complete) modulesDone++;
      perModule.push({ id: m.id, num: m.num, title: m.title, short: m.short || m.title, done: md, total: m.lessons.length, pct: m.lessons.length ? Math.round(md / m.lessons.length * 100) : 0, quiz: q, quizPassed: qPass, complete: complete });
    });
    return {
      total: total, done: done, pct: total ? Math.round(done / total * 100) : 0,
      quizzesPassed: quizzesPassed, modules: COURSE.modules.length, modulesDone: modulesDone, perModule: perModule,
      examBest: s.exam.best, last: s.last,
      eligible: modulesDone === COURSE.modules.length && COURSE.modules.length > 0 && s.exam.best != null && s.exam.best >= PASS
    };
  }

  function setText(el, t) { if (el) el.textContent = t; }

  function refreshProgress() {
    var st = stats();
    var s = load();
    document.querySelectorAll("[data-lesson-id]").forEach(function (el) {
      el.classList.toggle("is-done", !!s.done[el.getAttribute("data-lesson-id")]);
    });
    st.perModule.forEach(function (m) {
      document.querySelectorAll('[data-module-pct="' + m.id + '"]').forEach(function (el) { el.textContent = m.pct + "%"; });
      document.querySelectorAll('[data-module-bar="' + m.id + '"]').forEach(function (el) { el.style.width = m.pct + "%"; });
      document.querySelectorAll('[data-module-count="' + m.id + '"]').forEach(function (el) { el.textContent = m.done + " of " + m.total + " lessons"; });
      document.querySelectorAll('[data-module-quiz="' + m.id + '"]').forEach(function (el) {
        el.textContent = m.quiz == null ? "Quiz not taken" : ("Quiz best " + m.quiz + "%" + (m.quizPassed ? " (passed)" : ""));
      });
    });
    document.querySelectorAll("[data-overall-pct]").forEach(function (el) { el.textContent = st.pct + "%"; });
    document.querySelectorAll("[data-overall-bar]").forEach(function (el) { el.style.width = st.pct + "%"; });
    document.querySelectorAll("[data-overall-count]").forEach(function (el) { el.textContent = st.done + " of " + st.total + " lessons"; });
    var kp = {
      lessons: st.done + " / " + st.total,
      quizzes: st.quizzesPassed + " / " + st.modules,
      exam: st.examBest == null ? "Not taken" : st.examBest + "%",
      overall: st.pct + "%"
    };
    document.querySelectorAll("[data-kpi]").forEach(function (el) { el.textContent = kp[el.getAttribute("data-kpi")] || ""; });
    document.querySelectorAll("[data-resume]").forEach(function (el) {
      if (st.last && st.last.path) {
        el.setAttribute("href", ROOT + st.last.path);
        var label = el.querySelector("[data-resume-label]");
        setText(label || el, "Resume: " + st.last.title);
      }
    });
    var cb = document.querySelector(".complete-btn");
    if (cb) {
      var on = !!s.done[cb.getAttribute("data-id")];
      cb.setAttribute("aria-pressed", on ? "true" : "false");
      cb.textContent = on ? "Completed. Mark as not done" : "Mark lesson complete";
      var badge = document.querySelector(".done-badge");
      if (badge) badge.hidden = !on;
    }
    var hc = document.getElementById("home-progress-chart");
    if (hc && window.PBIChart) {
      window.PBIChart.render(hc, {
        type: "bar", fmt: "pct0", max: 100,
        title: "Lessons completed by module",
        labels: st.perModule.map(function (m) { return m.num + " " + m.short; }),
        values: st.perModule.map(function (m) { return m.pct; })
      });
    }
    document.dispatchEvent(new CustomEvent("pbi:progress", { detail: st }));
  }

  /* ---------------- theme */
  function currentTheme() { return doc.getAttribute("data-theme") === "dark" ? "dark" : "light"; }
  function applyTheme(t) {
    doc.setAttribute("data-theme", t);
    try { localStorage.setItem("pbi-theme", t); } catch (e) { /* ignore */ }
    var meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.setAttribute("content", t === "dark" ? "#11161c" : "#f6f3ec");
    document.querySelectorAll(".theme-toggle").forEach(function (b) {
      b.setAttribute("aria-label", "Dark theme");
      b.setAttribute("aria-pressed", t === "dark" ? "true" : "false");
    });
    document.querySelectorAll(".chart[data-rendered]").forEach(function (el) { if (window.PBIChart) window.PBIChart.rerender(el); });
  }
  function initTheme() {
    applyTheme(currentTheme());
    document.querySelectorAll(".theme-toggle").forEach(function (b) {
      b.addEventListener("click", function () { applyTheme(currentTheme() === "dark" ? "light" : "dark"); });
    });
  }

  /* ---------------- menus */
  function initMobileNav() {
    var btn = document.querySelector(".nav-toggle");
    var nav = document.getElementById("mobile-nav");
    if (!btn || !nav) return;
    function close() { nav.hidden = true; btn.setAttribute("aria-expanded", "false"); document.body.style.overflow = ""; }
    btn.addEventListener("click", function () {
      var open = nav.hidden;
      nav.hidden = !open;
      btn.setAttribute("aria-expanded", open ? "true" : "false");
      document.body.style.overflow = open ? "hidden" : "";
      if (open) { var f = nav.querySelector("input, a"); if (f) f.focus(); }
    });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape" && !nav.hidden) { close(); btn.focus(); } });
    window.addEventListener("resize", function () { if (window.innerWidth >= 1000 && !nav.hidden) close(); });
  }

  function initCourseDrawer() {
    var btn = document.querySelector(".course-menu-btn");
    var side = document.querySelector(".sidebar .side-inner");
    if (!btn || !side) return;
    var drawer = null;
    function close() {
      if (!drawer) return;
      drawer.remove(); drawer = null; document.body.style.overflow = "";
      btn.setAttribute("aria-expanded", "false"); btn.focus();
    }
    btn.addEventListener("click", function () {
      if (drawer) { close(); return; }
      drawer = document.createElement("div");
      drawer.className = "course-drawer";
      drawer.setAttribute("role", "dialog");
      drawer.setAttribute("aria-modal", "true");
      drawer.setAttribute("aria-label", "Course contents");
      drawer.innerHTML = '<button type="button" class="course-drawer-backdrop" aria-label="Close course contents" tabindex="-1"></button>' +
        '<div class="course-drawer-panel"><div class="drawer-head"><strong>Course contents</strong>' +
        '<button type="button" class="icon-btn drawer-close" aria-label="Close course contents"><svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2"><path d="M6 6l12 12M18 6L6 18"/></svg></button></div></div>';
      drawer.querySelector(".course-drawer-panel").appendChild(side.cloneNode(true));
      document.body.appendChild(drawer);
      document.body.style.overflow = "hidden";
      btn.setAttribute("aria-expanded", "true");
      drawer.querySelector(".drawer-close").focus();
      drawer.querySelector(".course-drawer-backdrop").addEventListener("click", close);
      drawer.querySelector(".drawer-close").addEventListener("click", close);
      drawer.addEventListener("keydown", function (e) {
        if (e.key === "Escape") { close(); return; }
        if (e.key === "Tab") {
          var f = drawer.querySelectorAll(".course-drawer-panel a, .course-drawer-panel button, .course-drawer-panel summary");
          if (!f.length) return;
          var first = f[0], last = f[f.length - 1];
          if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
          else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
        }
      });
    });
  }

  /* ---------------- code copy */
  function initCopy() {
    document.querySelectorAll(".code-block").forEach(function (block) {
      var pre = block.querySelector("pre");
      if (!pre || block.querySelector(".copy-btn")) return;
      var b = document.createElement("button");
      b.type = "button"; b.className = "copy-btn"; b.textContent = "Copy";
      b.setAttribute("aria-label", "Copy code to clipboard");
      b.addEventListener("click", function () {
        var text = pre.innerText.replace(/\n$/, "");
        var done = function () {
          b.textContent = "Copied"; b.classList.add("is-copied");
          var live = document.getElementById("live-region"); if (live) live.textContent = "Code copied to clipboard";
          setTimeout(function () { b.textContent = "Copy"; b.classList.remove("is-copied"); }, 1600);
        };
        if (navigator.clipboard && window.isSecureContext) {
          navigator.clipboard.writeText(text).then(done, function () { fallbackCopy(text); done(); });
        } else { fallbackCopy(text); done(); }
      });
      block.appendChild(b);
    });
  }
  function fallbackCopy(text) {
    var ta = document.createElement("textarea");
    ta.value = text; ta.setAttribute("readonly", ""); ta.style.position = "fixed"; ta.style.opacity = "0";
    document.body.appendChild(ta); ta.select();
    try { document.execCommand("copy"); } catch (e) { /* ignore */ }
    ta.remove();
  }

  /* ---------------- lesson page */
  function initLesson() {
    var body = document.body;
    var id = body.getAttribute("data-lesson-id");
    var path = body.getAttribute("data-path");
    var title = body.getAttribute("data-title");
    if (path && title && (id || body.hasAttribute("data-track"))) Store.setLast(path, title);
    var cb = document.querySelector(".complete-btn");
    if (cb) {
      cb.addEventListener("click", function () {
        var on = cb.getAttribute("aria-pressed") !== "true";
        Store.setDone(cb.getAttribute("data-id"), on);
        var live = document.getElementById("live-region");
        if (live) live.textContent = on ? "Lesson marked complete" : "Lesson marked not done";
      });
    }
  }

  function initToc() {
    var links = document.querySelectorAll(".toc a");
    if (!links.length || !("IntersectionObserver" in window)) return;
    var map = {};
    links.forEach(function (a) { map[a.getAttribute("href").slice(1)] = a; });
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting && map[en.target.id]) {
          links.forEach(function (l) { l.classList.remove("is-active"); });
          map[en.target.id].classList.add("is-active");
        }
      });
    }, { rootMargin: "-80px 0px -70% 0px" });
    Object.keys(map).forEach(function (k) { var h = document.getElementById(k); if (h) io.observe(h); });
  }

  /* ---------------- search */
  var indexPromise = null;
  function loadIndex() {
    if (window.SEARCH_INDEX) return Promise.resolve(window.SEARCH_INDEX);
    if (indexPromise) return indexPromise;
    indexPromise = new Promise(function (resolve) {
      var s = document.createElement("script");
      s.src = ROOT + "assets/js/search-index.js";
      s.onload = function () { resolve(window.SEARCH_INDEX || []); };
      s.onerror = function () { indexPromise = null; resolve([]); };
      document.head.appendChild(s);
    });
    return indexPromise;
  }
  function norm(t) { return (t || "").toLowerCase().normalize("NFKD").replace(/[\u0300-\u036f]/g, ""); }
  function escapeHtml(t) { return String(t).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); }
  function search(index, q) {
    var terms = norm(q).split(/\s+/).filter(function (t) { return t.length > 0; });
    if (!terms.length) return [];
    var out = [];
    index.forEach(function (d) {
      var t = norm(d.t), h = norm(d.h || ""), x = norm(d.x || ""), score = 0, ok = true;
      for (var i = 0; i < terms.length; i++) {
        var term = terms[i], sc = 0;
        if (t.indexOf(term) !== -1) sc += 12 + (t.indexOf(term) === 0 ? 4 : 0);
        if (h.indexOf(term) !== -1) sc += 5;
        var pos = x.indexOf(term);
        if (pos !== -1) { sc += 1 + Math.min(4, x.split(term).length - 1) * 0.5; }
        if (!sc) { ok = false; break; }
        score += sc;
      }
      if (ok) out.push({ d: d, score: score });
    });
    out.sort(function (a, b) { return b.score - a.score; });
    return out.map(function (o) { return o.d; });
  }
  function snippet(d, q) {
    var terms = norm(q).split(/\s+/).filter(Boolean);
    var x = d.x || "";
    var nx = norm(x);
    var pos = -1;
    for (var i = 0; i < terms.length && pos === -1; i++) pos = nx.indexOf(terms[i]);
    var start = Math.max(0, pos - 60);
    var s = (start > 0 ? "…" : "") + x.substr(start, 170) + (x.length > start + 170 ? "…" : "");
    return highlight(s, terms);
  }
  function highlight(text, terms) {
    var h = escapeHtml(text);
    terms.forEach(function (t) {
      if (t.length < 2) return;
      var re = new RegExp("(" + t.replace(/[.*+?^${}()|[\]\\]/g, "\\$&") + ")", "ig");
      h = h.replace(re, "<mark>$1</mark>");
    });
    return h;
  }
  window.PBISearch = { load: loadIndex, search: search, snippet: snippet, highlight: highlight, escape: escapeHtml };

  function initHeaderSearch() {
    var form = document.querySelector(".search-form");
    if (!form) return;
    var input = form.querySelector("input");
    var box = document.createElement("div");
    box.className = "search-results"; box.id = "search-results"; box.hidden = true;
    box.setAttribute("role", "listbox"); box.setAttribute("aria-label", "Search suggestions");
    form.appendChild(box);
    input.setAttribute("role", "combobox");
    input.setAttribute("aria-controls", "search-results");
    input.setAttribute("aria-expanded", "false");
    input.setAttribute("aria-autocomplete", "list");
    var sel = -1, items = [];
    function close() { box.hidden = true; input.setAttribute("aria-expanded", "false"); input.removeAttribute("aria-activedescendant"); sel = -1; }
    function paint() {
      items.forEach(function (a, i) {
        a.setAttribute("aria-selected", i === sel ? "true" : "false");
      });
      if (sel >= 0 && items[sel]) input.setAttribute("aria-activedescendant", items[sel].id);
      else input.removeAttribute("aria-activedescendant");
    }
    function run() {
      var q = input.value.trim();
      if (q.length < 2) { close(); return; }
      loadIndex().then(function (idx) {
        if (input.value.trim() !== q) return;
        var res = search(idx, q).slice(0, 8);
        if (!res.length) {
          box.innerHTML = '<div class="r-empty">No lessons match “' + escapeHtml(q) + '”. Try a function name like CALCULATE or a topic like “date table”.</div>';
        } else {
          box.innerHTML = res.map(function (d, i) {
            return '<a role="option" id="sr-' + i + '" href="' + ROOT + d.u + '"><span class="r-title">' + highlight(d.t, norm(q).split(/\s+/)) + '</span><span class="r-meta">' + escapeHtml(d.s) + '</span></a>';
          }).join("") + '<a role="option" id="sr-all" href="' + ROOT + 'search.html?q=' + encodeURIComponent(q) + '"><span class="r-title">See all results for “' + escapeHtml(q) + '”</span></a>';
        }
        items = Array.prototype.slice.call(box.querySelectorAll("a"));
        sel = -1; paint();
        box.hidden = false; input.setAttribute("aria-expanded", "true");
      });
    }
    var t;
    input.addEventListener("input", function () { clearTimeout(t); t = setTimeout(run, 120); });
    input.addEventListener("focus", function () { loadIndex(); if (input.value.trim().length >= 2) run(); });
    input.addEventListener("keydown", function (e) {
      if (box.hidden) return;
      if (e.key === "ArrowDown") { e.preventDefault(); sel = Math.min(items.length - 1, sel + 1); paint(); }
      else if (e.key === "ArrowUp") { e.preventDefault(); sel = Math.max(-1, sel - 1); paint(); }
      else if (e.key === "Enter" && sel >= 0 && items[sel]) { e.preventDefault(); window.location.href = items[sel].href; }
      else if (e.key === "Escape") { close(); }
    });
    document.addEventListener("click", function (e) { if (!form.contains(e.target)) close(); });
    document.addEventListener("keydown", function (e) {
      if (e.key === "/" && document.activeElement && !/input|textarea|select/i.test(document.activeElement.tagName)) {
        if (window.getComputedStyle(form).display !== "none") { e.preventDefault(); input.focus(); }
      }
    });
  }

  function initSearchPage() {
    var wrap = document.getElementById("search-page-results");
    if (!wrap) return;
    var input = document.getElementById("search-page-input");
    var status = document.getElementById("search-status");
    var params = new URLSearchParams(window.location.search);
    var q = params.get("q") || "";
    input.value = q;
    function run(qq) {
      if (qq.trim().length < 2) { wrap.innerHTML = ""; status.textContent = "Type at least 2 characters to search all lessons, projects and reference pages."; return; }
      loadIndex().then(function (idx) {
        var res = search(idx, qq);
        status.textContent = res.length + (res.length === 1 ? " result" : " results") + " for “" + qq + "”";
        wrap.innerHTML = res.slice(0, 60).map(function (d) {
          return '<li><a href="' + ROOT + d.u + '">' + highlight(d.t, norm(qq).split(/\s+/)) + '</a><div class="muted">' + escapeHtml(d.s) + '</div><p>' + snippet(d, qq) + '</p></li>';
        }).join("");
      });
    }
    run(q);
    document.getElementById("search-page-form").addEventListener("submit", function (e) {
      e.preventDefault();
      var v = input.value.trim();
      history.replaceState(null, "", "?q=" + encodeURIComponent(v));
      run(v);
    });
  }

  /* ---------------- filters (cheat sheets, glossary, interview questions) */
  function initFilters() {
    document.querySelectorAll("[data-filter]").forEach(function (root) {
      var input = root.querySelector("[data-filter-input]");
      var chips = root.querySelectorAll("[data-filter-cat]");
      var items = document.querySelectorAll(root.getAttribute("data-filter") + " [data-filter-item]");
      var count = root.querySelector("[data-filter-count]");
      var cat = "all";
      function apply() {
        var q = norm(input ? input.value : "").trim();
        var n = 0;
        items.forEach(function (it) {
          var okCat = cat === "all" || it.getAttribute("data-cat") === cat;
          var okQ = !q || norm(it.textContent).indexOf(q) !== -1;
          it.hidden = !(okCat && okQ);
          if (!it.hidden) n++;
        });
        document.querySelectorAll(root.getAttribute("data-filter") + " [data-filter-group]").forEach(function (g) {
          g.hidden = !g.querySelector("[data-filter-item]:not([hidden])");
        });
        if (count) count.textContent = n + " shown";
      }
      if (input) input.addEventListener("input", apply);
      chips.forEach(function (c) {
        c.addEventListener("click", function () {
          cat = c.getAttribute("data-filter-cat");
          chips.forEach(function (x) { x.setAttribute("aria-pressed", x === c ? "true" : "false"); });
          apply();
        });
      });
      apply();
    });
  }

  /* ---------------- dashboards / charts */
  function initCharts() {
    if (!window.PBIChart) return;
    document.querySelectorAll(".chart[data-chart]").forEach(function (el) {
      try { window.PBIChart.render(el, JSON.parse(el.getAttribute("data-chart"))); } catch (e) { /* malformed spec */ }
    });
  }

  function initReset() {
    var b = document.getElementById("reset-progress");
    if (!b) return;
    var confirmBox = document.getElementById("reset-confirm");
    b.addEventListener("click", function () { confirmBox.hidden = false; confirmBox.querySelector("button").focus(); });
    document.getElementById("reset-yes").addEventListener("click", function () {
      Store.reset(); confirmBox.hidden = true;
      var live = document.getElementById("live-region"); if (live) live.textContent = "Progress reset";
      b.focus();
    });
    document.getElementById("reset-no").addEventListener("click", function () { confirmBox.hidden = true; b.focus(); });
  }

  window.PBI = { store: Store, stats: stats, refresh: refreshProgress, root: ROOT, pass: PASS };

  function init() {
    initTheme();
    initMobileNav();
    initCourseDrawer();
    initCopy();
    initLesson();
    initToc();
    initHeaderSearch();
    initSearchPage();
    initFilters();
    initCharts();
    initReset();
    refreshProgress();
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
