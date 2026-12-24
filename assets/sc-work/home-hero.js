// Homepage first screen. Everything is readable without this file.
(() => {
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const seen = (el, fn, threshold) => 'IntersectionObserver' in window
    ? new IntersectionObserver(es => es.forEach(e => fn(e.isIntersecting)), {threshold: threshold || .25}).observe(el) : fn(true);

  // Weekly log: the statuses fill in once, then the finished week stays. No looping, and the text never fades.
  document.querySelectorAll('[data-week]').forEach(card => {
    const rows = [...card.querySelectorAll('.wk-row')], ring = card.querySelector('.wk-ring-fg');
    const pct = card.querySelector('[data-pct]'), sum = card.querySelector('[data-sum]'), replay = card.querySelector('.wk-replay');
    const label = {queued: 'Queued', progress: 'In progress', done: 'Done', ask: 'Needs your OK'};
    const set = (row, st) => { const b = row.querySelector('.wk-status'); b.className = 'wk-status ' + (st === 'queued' ? '' : st); b.querySelector('em').textContent = label[st]; };
    const tally = () => {
      const n = c => rows.filter(r => r.querySelector('.wk-status').classList.contains(c)).length;
      const d = n('done'), v = Math.round(d / rows.length * 100);
      ring.style.strokeDasharray = v + ' 100'; pct.textContent = v + '%';
      sum.textContent = `${d} done · ${n('progress')} in progress · ${n('ask')} needs your decision`;
    };
    const finish = () => { rows.forEach(r => { r.classList.remove('active'); set(r, r.dataset.final); }); tally(); };
    finish();
    if (reduce) return;
    let run = 0;
    const wait = ms => new Promise(r => setTimeout(r, ms));
    const play = async () => {
      const me = ++run; replay.hidden = true;
      rows.forEach(r => { r.classList.remove('active'); set(r, 'queued'); }); tally(); await wait(450);
      for (const r of rows) {
        if (me !== run) return;
        rows.forEach(x => x.classList.remove('active')); r.classList.add('active'); set(r, 'progress'); tally(); await wait(620);
        if (me !== run) return;
        set(r, r.dataset.final); tally(); await wait(260);
      }
      finish(); replay.hidden = false;
    };
    let started = false;
    seen(card, on => { if (on && !started && card.offsetParent) { started = true; play(); } }, .35);
    replay.addEventListener('click', play);
    card.addEventListener('week:play', play);
  });

  // Films: muted, inline, paused off screen, and off by default for reduced motion.
  document.querySelectorAll('[data-film]').forEach(film => {
    const v = film.querySelector('video'), btn = film.querySelector('.hx-toggle'), steps = [...film.querySelectorAll('[data-from]')];
    let wants = !reduce, visible = false;
    const ui = () => { btn.toggleAttribute('data-paused', v.paused); btn.setAttribute('aria-label', v.paused ? 'Play video' : 'Pause video'); };
    const sync = () => { if (wants && visible) { v.muted = true; const p = v.play(); if (p) p.catch(ui); } else v.pause(); };
    v.addEventListener('play', ui); v.addEventListener('pause', ui); ui();
    btn.addEventListener('click', () => { wants = v.paused; visible = true; sync(); });
    seen(film, on => { visible = on; sync(); }, .2);
    if (!steps.length) return;
    const mark = () => steps.forEach(s => {
      const a = +s.dataset.from, b = +s.dataset.to, t = v.currentTime, on = t >= a && t < b;
      s.style.setProperty('--p', t >= b ? 1 : on ? ((t - a) / (b - a)).toFixed(3) : 0);
      on ? s.setAttribute('aria-current', 'true') : s.removeAttribute('aria-current');
    });
    const tick = () => { mark(); if (!v.paused) requestAnimationFrame(tick); };
    v.addEventListener('play', tick); v.addEventListener('seeked', mark); mark();
    steps.forEach(s => s.addEventListener('click', () => { v.currentTime = +s.dataset.from + .05; }));
  });

  // The floating booking bar steps aside while the main booking button is on screen.
  const bar = document.querySelector('.mobile-cta'), main = document.querySelector('.hx .hero-actions .btn');
  if (bar && main) seen(main, on => bar.classList.toggle('is-away', on), .6);
})();
