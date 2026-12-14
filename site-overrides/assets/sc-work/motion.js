/* Simple Consulting · result motion. Adds growth bars, count-ups and trend lines to result cards.
   The page HTML keeps the final figures, so search engines and screen readers always get the real text. */
(function () {
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var canObserve = 'IntersectionObserver' in window;

  function toNum(s) {
    var m = String(s).replace(/,/g, '').match(/([\d.]+)\s*([KkMm]?)/);
    if (!m) return null;
    var v = parseFloat(m[1]);
    if (/k/i.test(m[2])) v *= 1e3;
    if (/m/i.test(m[2])) v *= 1e6;
    return v;
  }
  function fmtMoney(v, like) {
    var unit = /M/.test(like) ? 'M' : /K/.test(like) ? 'K' : '';
    var d = unit === 'M' ? v / 1e6 : unit === 'K' ? v / 1e3 : v;
    var dec = (/\.\d/.test(like) || (unit && d < 10)) ? 1 : 0;
    return '$' + d.toFixed(dec) + unit;
  }

  // Count a text node from 0 (or a start value) up to its final value.
  function countUp(el, finalText, from, dur) {
    var target = toNum(finalText);
    if (target === null) return;
    var plus = /\+/.test(finalText) ? '+' : '';
    var pct = /%/.test(finalText);
    var money = /\$/.test(finalText);
    var unitLike = finalText.replace(/[^KMkm.\d]/g, '');
    var start = performance.now();
    function frame(t) {
      var p = Math.min(1, (t - start) / dur);
      var e = 1 - Math.pow(1 - p, 3);
      var v = from + (target - from) * e;
      var txt;
      if (pct) txt = v.toFixed(1) + '%';
      else if (money) txt = fmtMoney(v, unitLike);
      else {
        var unit = /M/i.test(unitLike) ? 'M' : /K/i.test(unitLike) ? 'K' : '';
        txt = Math.round(unit === 'M' ? v / 1e6 : unit === 'K' ? v / 1e3 : v) + unit;
      }
      el.textContent = (p < 1 ? txt + plus : finalText);
      if (p < 1) requestAnimationFrame(frame);
    }
    requestAnimationFrame(frame);
  }

  // Wrap visible text so it can animate, while a hidden copy keeps the final value for assistive tech.
  function animatable(el, text) {
    var sr = document.createElement('span');
    sr.className = 'scm-sr';
    sr.textContent = text;
    var vis = document.createElement('span');
    vis.setAttribute('aria-hidden', 'true');
    vis.textContent = text;
    el.textContent = '';
    el.appendChild(sr);
    el.appendChild(vis);
    return vis;
  }

  var jobs = [];

  // 1. "$A → $B" result cards: growth bar + count-up of the end figure
  document.querySelectorAll('.result-card .result-num').forEach(function (num) {
    var text = num.textContent.trim();
    var parts = text.split('→');
    if (parts.length !== 2) return;
    var a = toNum(parts[0]), b = toNum(parts[1]);
    if (a === null || b === null || b <= 0) return;
    var card = num.closest('.result-card');
    var ratio = Math.max(0, Math.min(1, a / b));
    var multiple = a > 0 ? Math.round(b / a) + '× growth' : 'From launch';
    var bar = document.createElement('div');
    bar.className = 'scm-grow';
    bar.setAttribute('aria-hidden', 'true');
    bar.innerHTML = '<div class="scm-grow-track"><span class="scm-grow-start" style="width:' + Math.max(ratio * 100, 1.5).toFixed(2) + '%"></span><span class="scm-grow-fill"></span></div>' +
      '<div class="scm-grow-meta"><span>' + parts[0].trim() + '</span><b>' + multiple + '</b><span>' + parts[1].trim() + '</span></div>';
    bar.style.setProperty('--scm-from', ratio.toFixed(4));
    var txt = num.nextElementSibling && num.nextElementSibling.classList.contains('result-txt') ? num.nextElementSibling : num;
    txt.insertAdjacentElement('afterend', bar);
    var endFinal = parts[1].trim();
    var vis = animatable(num, text);
    jobs.push({ el: card, run: function () {
      var startTxt = parts[0].trim() + ' → ';
      var span = document.createElement('span');
      vis.textContent = startTxt;
      vis.appendChild(span);
      countUp(span, endFinal, a, 1500);
    } });
  });

  // 2. eBay stats: count up each figure
  document.querySelectorAll('.result-stats strong').forEach(function (s) {
    var final = s.textContent.trim();
    if (toNum(final) === null) return;
    var vis = animatable(s, final);
    jobs.push({ el: s.closest('.result-card') || s, run: function () { countUp(vis, final, 0, 1400); } });
  });

  // 3. Headline cards ("$20M+ per year", "$1M in seven months"): trend line + count-up
  var trendPath = 'M2 42 C 20 40, 30 36, 44 30 S 70 22, 84 14 S 108 5, 118 4';
  document.querySelectorAll('.growth-results .work-invite').forEach(function (card) {
    var fig = card.querySelector('.work-figure');
    if (!fig) return;
    var svgNS = 'http://www.w3.org/2000/svg';
    var svg = document.createElementNS(svgNS, 'svg');
    svg.setAttribute('class', 'scm-trend');
    svg.setAttribute('viewBox', '0 0 120 46');
    svg.setAttribute('aria-hidden', 'true');
    svg.innerHTML = '<defs><linearGradient id="scmTrendFade" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#2f6bff"/><stop offset="1" stop-color="#2f6bff" stop-opacity="0"/></linearGradient></defs>' +
      '<path class="area" d="' + trendPath + ' L118 46 L2 46 Z"/><path class="line" d="' + trendPath + '"/>' +
      '<circle cx="118" cy="4" r="3.5"/><circle class="pulse" cx="118" cy="4" r="3.5"/>';
    card.appendChild(svg);
    var line = svg.querySelector('path.line');
    try { svg.style.setProperty('--len', Math.ceil(line.getTotalLength())); } catch (e) { svg.style.setProperty('--len', 140); }
    var text = fig.textContent.trim();
    var m = text.match(/^\$[\d.,]+[KM]?\+?/);
    if (!m) { jobs.push({ el: card, run: function () {} }); return; }
    var rest = text.slice(m[0].length);
    var vis = animatable(fig, text);
    jobs.push({ el: card, run: function () {
      var span = document.createElement('span');
      vis.textContent = '';
      vis.appendChild(span);
      vis.appendChild(document.createTextNode(rest));
      countUp(span, m[0], 0, 1500);
    } });
  });

  if (reduce || !canObserve) return; // final state is already shown

  var groups = new Map();
  jobs.forEach(function (j) {
    var g = j.el;
    if (!groups.has(g)) groups.set(g, []);
    groups.get(g).push(j);
  });
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (en) {
      if (!en.isIntersecting) return;
      var el = en.target;
      io.unobserve(el);
      el.classList.add('scm-in');
      (groups.get(el) || []).forEach(function (j) { j.run(); });
    });
  }, { threshold: 0.35 });
  groups.forEach(function (_, el) {
    el.classList.add('scm-anim');
    io.observe(el);
  });
})();
