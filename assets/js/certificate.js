/* Certificate of completion: unlocks when every module is complete (all lessons + quiz >= 70%)
   and the mock exam is passed (>= 70%). Drawn on a canvas, downloadable as PNG or printable. */
(function () {
  "use strict";
  function $(s) { return document.querySelector(s); }

  function hash(str) {
    var h = 2166136261 >>> 0;
    for (var i = 0; i < str.length; i++) { h ^= str.charCodeAt(i); h = Math.imul(h, 16777619) >>> 0; }
    return ("00000000" + h.toString(16)).slice(-8).toUpperCase();
  }

  function draw(canvas, name, st) {
    var W = 1600, H = 1130;
    canvas.width = W; canvas.height = H;
    var c = canvas.getContext("2d");
    c.fillStyle = "#fffdf8"; c.fillRect(0, 0, W, H);
    c.fillStyle = "#172029"; c.fillRect(0, 0, W, 150);
    c.fillStyle = "#0b5d57"; c.fillRect(0, 150, W, 8);
    // brand mark: three rising bars
    var bx = 90, by = 112;
    [[0, 34], [26, 54], [52, 78]].forEach(function (b, i) { c.fillStyle = i === 2 ? "#f2c811" : "#e8e3d7"; c.fillRect(bx + b[0], by - b[1], 18, b[1]); });
    c.fillStyle = "#e8e3d7"; c.font = "700 40px Fraunces, Georgia, serif"; c.textBaseline = "alphabetic";
    c.fillText("Power BI Analyst Course", 190, 92);
    c.font = "400 22px 'Source Sans 3', system-ui, sans-serif"; c.fillStyle = "#95a1ad";
    c.fillText("aicodedecode.github.io/powerbi-analyst-course", 190, 124);

    c.textAlign = "center";
    c.fillStyle = "#9c4510"; c.font = "600 28px 'Source Sans 3', system-ui, sans-serif";
    c.fillText("Certificate of completion", W / 2, 290);
    c.fillStyle = "#1d232b"; c.font = "700 92px Fraunces, Georgia, serif";
    var nm = name;
    while (c.measureText(nm).width > W - 240 && nm.length > 3) { nm = nm.slice(0, -1); }
    if (nm !== name) nm = nm.slice(0, -1) + "…";
    c.fillText(nm, W / 2, 420);
    c.fillStyle = "#0b5d57"; c.fillRect(W / 2 - 220, 452, 440, 4);
    c.fillStyle = "#1d232b"; c.font = "400 32px 'Source Sans 3', system-ui, sans-serif";
    c.fillText("completed all " + st.modules + " modules and " + st.total + " lessons of the", W / 2, 540);
    c.fillText("Power BI Data Analyst course, and passed the PL-300 style mock exam", W / 2, 586);
    c.font = "700 34px 'Source Sans 3', system-ui, sans-serif";
    c.fillText("with a score of " + st.examBest + "%", W / 2, 640);

    // skills row
    var skills = ["Power Query (M)", "Data modeling", "DAX", "Visualization", "Power BI Service & Fabric", "SQL for analysts"];
    c.font = "600 22px 'Source Sans 3', system-ui, sans-serif";
    var widths = skills.map(function (s) { return c.measureText(s).width + 40; });
    var total = widths.reduce(function (a, b) { return a + b; }, 0) + (skills.length - 1) * 14;
    var x = (W - total) / 2, y = 720;
    c.textAlign = "left";
    skills.forEach(function (s, i) {
      c.strokeStyle = "#b9ae98"; c.lineWidth = 2;
      roundRect(c, x, y, widths[i], 46, 23); c.stroke();
      c.fillStyle = "#1d232b"; c.fillText(s, x + 20, y + 31);
      x += widths[i] + 14;
    });

    var date = new Intl.DateTimeFormat(undefined, { year: "numeric", month: "long", day: "numeric" }).format(new Date());
    var id = "PBI-" + hash(name + "|" + st.examBest + "|" + new Date().toISOString().slice(0, 10));
    c.textAlign = "left"; c.fillStyle = "#535c67"; c.font = "400 24px 'Source Sans 3', system-ui, sans-serif";
    c.fillText("Date issued", 140, 930); c.fillText("Certificate ID", W - 520, 930);
    c.fillStyle = "#1d232b"; c.font = "700 30px 'Source Sans 3', system-ui, sans-serif";
    c.fillText(date, 140, 972); c.fillText(id, W - 520, 972);
    c.fillStyle = "#d8d0bf"; c.fillRect(140, 1010, W - 280, 2);
    c.fillStyle = "#535c67"; c.font = "400 20px 'Source Sans 3', system-ui, sans-serif"; c.textAlign = "center";
    c.fillText("Self-paced course certificate, issued in the learner's browser. Not a Microsoft certification.", W / 2, 1052);
    return id;
  }
  function roundRect(c, x, y, w, h, r) {
    c.beginPath(); c.moveTo(x + r, y); c.arcTo(x + w, y, x + w, y + h, r); c.arcTo(x + w, y + h, x, y + h, r); c.arcTo(x, y + h, x, y, r); c.arcTo(x, y, x + w, y, r); c.closePath();
  }

  function init() {
    var host = document.getElementById("certificate");
    if (!host || !window.PBI) return;
    var st = window.PBI.stats();
    var list = $("#cert-checklist");
    list.innerHTML = st.perModule.map(function (m) {
      return '<li class="' + (m.complete ? "is-done" : "") + '"><span class="tick" aria-hidden="true"></span><span><strong>Module ' + m.num + ": " + m.title + "</strong><br><span class=\"muted\">" + m.done + " of " + m.total + " lessons · quiz " + (m.quiz == null ? "not taken" : m.quiz + "%") + "</span></span><span class=\"sr-only\">" + (m.complete ? "Complete" : "Not complete") + "</span></li>";
    }).join("") + '<li class="' + (st.examBest != null && st.examBest >= 70 ? "is-done" : "") + '"><span class="tick" aria-hidden="true"></span><span><strong>Mock exam passed (70% or more)</strong><br><span class="muted">Best score: ' + (st.examBest == null ? "not taken" : st.examBest + "%") + "</span></span></li>";
    var locked = $("#cert-locked"), open = $("#cert-open");
    if (!st.eligible) { locked.hidden = false; open.hidden = true; return; }
    locked.hidden = true; open.hidden = false;
    var input = $("#cert-name"), canvas = $("#cert-canvas"), dl = $("#cert-download"), pr = $("#cert-print"), err = $("#cert-error");
    var saved = window.PBI.store.get().name || "";
    input.value = saved;
    function gen() {
      var nm = input.value.trim().replace(/\s+/g, " ");
      if (nm.length < 2) {
        err.textContent = "Enter your full name (at least 2 characters) as it should appear on the certificate.";
        input.setAttribute("aria-invalid", "true"); input.focus(); return false;
      }
      err.textContent = ""; input.removeAttribute("aria-invalid");
      var s = window.PBI.store.get(); s.name = nm; window.PBI.store.save(s);
      var id = draw(canvas, nm, st);
      canvas.setAttribute("aria-label", "Certificate of completion for " + nm + ", exam score " + st.examBest + "%, ID " + id);
      $("#cert-preview").hidden = false;
      return true;
    }
    $("#cert-form").addEventListener("submit", function (e) { e.preventDefault(); if (gen()) { var l = document.getElementById("live-region"); if (l) l.textContent = "Certificate created."; } });
    dl.addEventListener("click", function () {
      if (!gen()) return;
      var a = document.createElement("a");
      a.href = canvas.toDataURL("image/png");
      a.download = "powerbi-analyst-certificate.png";
      document.body.appendChild(a); a.click(); a.remove();
    });
    pr.addEventListener("click", function () {
      if (!gen()) return;
      document.body.classList.add("cert-print");
      window.print();
      setTimeout(function () { document.body.classList.remove("cert-print"); }, 500);
    });
    if (saved) {
      if (document.fonts && document.fonts.ready) document.fonts.ready.then(gen); else gen();
    }
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
