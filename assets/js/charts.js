/* PBIChart: a tiny SVG chart renderer (bar, column, line, donut, waterfall).
   Self-contained, theme-aware through CSS variables, no dependencies. */
(function () {
  "use strict";
  var NS = "http://www.w3.org/2000/svg";
  var PALETTE = ["var(--c1)", "var(--c2)", "var(--c3)", "var(--c4)", "var(--c5)", "var(--c6)"];

  function fmt(v, f) {
    if (v == null || isNaN(v)) return "";
    var a = Math.abs(v);
    switch (f) {
      case "pct": return (v * 100).toFixed(1) + "%";
      case "pct0": return Math.round(v) + "%";
      case "pct1": return Number(v).toFixed(1) + "%";
      case "dec": return Number(v).toFixed(1);
      case "x": return Number(v).toFixed(1) + "×";
      case "inr": return new Intl.NumberFormat("en-IN", { style: "currency", currency: "INR", notation: "compact", maximumFractionDigits: 1 }).format(v);
      case "usd": return new Intl.NumberFormat("en-US", { style: "currency", currency: "USD", notation: "compact", maximumFractionDigits: 1 }).format(v);
      case "usd2": return new Intl.NumberFormat("en-US", { style: "currency", currency: "USD", maximumFractionDigits: 2 }).format(v);
      case "int": return new Intl.NumberFormat("en-US").format(Math.round(v));
      default:
        return a >= 1000 ? new Intl.NumberFormat("en-US", { notation: "compact", maximumFractionDigits: 1 }).format(v) : String(Math.round(v * 10) / 10);
    }
  }

  function el(name, attrs, parent) {
    var n = document.createElementNS(NS, name);
    for (var k in attrs) n.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(n);
    return n;
  }
  function text(parent, x, y, str, attrs) {
    var t = el("text", Object.assign({ x: x, y: y }, attrs || {}), parent);
    t.textContent = str;
    return t;
  }
  function tip(node, str) { var t = el("title", {}, node); t.textContent = str; }
  function short(label, n) { label = String(label); return label.length > n ? label.slice(0, n - 1) + "…" : label; }

  function niceMax(v) {
    if (v <= 0) return 1;
    var p = Math.pow(10, Math.floor(Math.log10(v)));
    var m = v / p;
    var n = m <= 1 ? 1 : m <= 2 ? 2 : m <= 2.5 ? 2.5 : m <= 5 ? 5 : 10;
    return n * p;
  }

  function render(container, spec) {
    container._spec = spec;
    container.setAttribute("data-rendered", "1");
    var W = Math.max(240, Math.round(container.clientWidth || 320));
    var type = spec.type || "bar";
    var labels = spec.labels || [], values = (spec.values || []).map(Number);
    var svg;
    var summary = (spec.title ? spec.title + ". " : "") + labels.slice(0, 8).map(function (l, i) { return l + ": " + fmt(values[i], spec.fmt); }).join("; ") + (labels.length > 8 ? "; and " + (labels.length - 8) + " more." : ".");

    if (type === "bar") {
      var rowH = 24, gap = 6, padL = Math.min(170, Math.round(W * 0.38)), padR = 56;
      var H = labels.length * (rowH + gap) + 4;
      svg = el("svg", { viewBox: "0 0 " + W + " " + H, width: W, height: H });
      var max = spec.max || Math.max.apply(null, values.concat([0])) || 1;
      var charW = Math.max(6, Math.floor(padL / 7));
      labels.forEach(function (l, i) {
        var y = i * (rowH + gap) + 2;
        var w = Math.max(0, (W - padL - padR) * Math.max(0, values[i]) / max);
        text(svg, padL - 8, y + rowH / 2 + 4, short(l, charW), { "text-anchor": "end" });
        el("rect", { x: padL, y: y, width: W - padL - padR, height: rowH, fill: "var(--line)", opacity: "0.45", rx: 2 }, svg);
        var r = el("rect", { x: padL, y: y, width: w, height: rowH, fill: spec.color || PALETTE[0], rx: 2 }, svg);
        tip(r, l + ": " + fmt(values[i], spec.fmt));
        text(svg, padL + w + 6, y + rowH / 2 + 4, fmt(values[i], spec.fmt), { "class": "ch-val" });
      });
    } else if (type === "column" || type === "waterfall") {
      var Hc = spec.height || 200, padB = 34, padT = 18, padL2 = 8;
      svg = el("svg", { viewBox: "0 0 " + W + " " + Hc, width: W, height: Hc });
      var n = labels.length || 1;
      var slot = (W - padL2 * 2) / n, bw = Math.min(56, slot * 0.66);
      var tops = [], bottoms = [], run = 0;
      values.forEach(function (v, i) {
        if (type === "waterfall") {
          if (i === values.length - 1) { tops.push(Math.max(0, v)); bottoms.push(Math.min(0, v)); }
          else { var a = run, b = run + v; tops.push(Math.max(a, b)); bottoms.push(Math.min(a, b)); run = b; }
        } else { tops.push(Math.max(0, v)); bottoms.push(Math.min(0, v)); }
      });
      var hi = Math.max.apply(null, tops.concat([0])), lo = Math.min.apply(null, bottoms.concat([0]));
      var span = (hi - lo) || 1;
      var sy = function (v) { return padT + (hi - v) / span * (Hc - padT - padB); };
      el("line", { x1: padL2, x2: W - padL2, y1: sy(0), y2: sy(0), "class": "ch-axis" }, svg);
      var every = Math.ceil(n / Math.max(1, Math.floor(W / 60)));
      values.forEach(function (v, i) {
        var x = padL2 + i * slot + (slot - bw) / 2;
        var y1 = sy(tops[i]), y2 = sy(bottoms[i]);
        var col = type === "waterfall" ? (i === 0 || i === values.length - 1 ? PALETTE[1] : (v < 0 ? "var(--bad)" : PALETTE[2])) : (v < 0 ? "var(--bad)" : (spec.color || PALETTE[0]));
        var r = el("rect", { x: x, y: y1, width: bw, height: Math.max(1, y2 - y1), fill: col, rx: 2 }, svg);
        tip(r, labels[i] + ": " + fmt(v, spec.fmt));
        if (n <= 12) text(svg, x + bw / 2, y1 - 5, fmt(v, spec.fmt), { "text-anchor": "middle", "class": "ch-val" });
        if (i % every === 0) text(svg, x + bw / 2, Hc - 12, short(labels[i], Math.max(4, Math.floor(slot * every / 7))), { "text-anchor": "middle" });
      });
    } else if (type === "line") {
      var Hl = spec.height || 200, pb = 30, pt = 14, pl = 46, pr = 10;
      svg = el("svg", { viewBox: "0 0 " + W + " " + Hl, width: W, height: Hl });
      var mx = niceMax(Math.max.apply(null, values.concat([0])));
      var sx = function (i) { return pl + (values.length < 2 ? 0 : i / (values.length - 1) * (W - pl - pr)); };
      var syl = function (v) { return pt + (1 - v / mx) * (Hl - pt - pb); };
      [0, 0.5, 1].forEach(function (f) {
        var yy = syl(mx * f);
        el("line", { x1: pl, x2: W - pr, y1: yy, y2: yy, "class": f === 0 ? "ch-axis" : "ch-grid" }, svg);
        text(svg, pl - 6, yy + 4, fmt(mx * f, spec.fmt), { "text-anchor": "end" });
      });
      var d = values.map(function (v, i) { return (i ? "L" : "M") + sx(i).toFixed(1) + " " + syl(v).toFixed(1); }).join(" ");
      if (values.length) {
        el("path", { d: d + " L" + sx(values.length - 1).toFixed(1) + " " + syl(0) + " L" + sx(0) + " " + syl(0) + " Z", fill: spec.color || PALETTE[0], opacity: "0.14" }, svg);
        el("path", { d: d, fill: "none", stroke: spec.color || PALETTE[0], "stroke-width": 2.25, "stroke-linejoin": "round" }, svg);
      }
      var step = Math.ceil(values.length / Math.max(2, Math.floor((W - pl - pr) / 64)));
      values.forEach(function (v, i) {
        var c = el("circle", { cx: sx(i), cy: syl(v), r: values.length > 40 ? 1.6 : 3, fill: spec.color || PALETTE[0] }, svg);
        tip(c, labels[i] + ": " + fmt(v, spec.fmt));
        if (i % step === 0) text(svg, sx(i), Hl - 10, short(labels[i], 8), { "text-anchor": "middle" });
      });
    } else if (type === "donut") {
      var size = Math.min(W, 180), Hd = Math.max(size, labels.length * 22 + 8);
      var legendX = size + 16;
      var stacked = W - size < 140;
      var Htot = stacked ? size + labels.length * 22 + 12 : Hd;
      svg = el("svg", { viewBox: "0 0 " + W + " " + Htot, width: W, height: Htot });
      var cx = stacked ? W / 2 : size / 2, cy = size / 2, R = size / 2 - 4, r0 = R * 0.6;
      var total = values.reduce(function (a, b) { return a + Math.max(0, b); }, 0) || 1;
      var ang = -Math.PI / 2;
      values.forEach(function (v, i) {
        var frac = Math.max(0, v) / total;
        var a2 = ang + frac * Math.PI * 2;
        var large = frac > 0.5 ? 1 : 0;
        var p = function (rr, a) { return (cx + rr * Math.cos(a)).toFixed(2) + " " + (cy + rr * Math.sin(a)).toFixed(2); };
        var path = frac >= 0.9999
          ? "M" + p(R, 0) + " A" + R + " " + R + " 0 1 1 " + p(R, Math.PI) + " A" + R + " " + R + " 0 1 1 " + p(R, 0) + " M" + p(r0, 0) + " A" + r0 + " " + r0 + " 0 1 0 " + p(r0, Math.PI) + " A" + r0 + " " + r0 + " 0 1 0 " + p(r0, 0) + " Z"
          : "M" + p(R, ang) + " A" + R + " " + R + " 0 " + large + " 1 " + p(R, a2) + " L" + p(r0, a2) + " A" + r0 + " " + r0 + " 0 " + large + " 0 " + p(r0, ang) + " Z";
        var s = el("path", { d: path, fill: PALETTE[i % PALETTE.length], stroke: "var(--surface)", "stroke-width": 1.5, "fill-rule": "evenodd" }, svg);
        tip(s, labels[i] + ": " + fmt(v, spec.fmt) + " (" + (frac * 100).toFixed(1) + "%)");
        ang = a2;
      });
      labels.forEach(function (l, i) {
        var lx = stacked ? 8 : legendX, ly = stacked ? size + 16 + i * 22 : 14 + i * 22;
        el("rect", { x: lx, y: ly - 10, width: 12, height: 12, rx: 2, fill: PALETTE[i % PALETTE.length] }, svg);
        var maxChars = Math.max(8, Math.floor((W - lx - 70) / 7));
        text(svg, lx + 18, ly, short(l, maxChars));
        text(svg, W - 4, ly, (Math.max(0, values[i]) / total * 100).toFixed(1) + "%", { "text-anchor": "end", "class": "ch-val" });
      });
    }
    if (!svg) return;
    svg.setAttribute("role", "img");
    svg.setAttribute("aria-label", summary);
    svg.setAttribute("focusable", "false");
    container.innerHTML = "";
    container.appendChild(svg);
  }

  var timer;
  window.addEventListener("resize", function () {
    clearTimeout(timer);
    timer = setTimeout(function () {
      document.querySelectorAll(".chart[data-rendered]").forEach(function (c) { if (c._spec) render(c, c._spec); });
    }, 150);
  });

  window.PBIChart = { render: render, rerender: function (c) { if (c._spec) render(c, c._spec); }, fmt: fmt };
})();
