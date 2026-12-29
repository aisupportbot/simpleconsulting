// Homepage film. The video file is only requested once the page has finished loading and the section is near the screen;
// until then, and without JavaScript, visitors see the still image and the text.
(() => {
  const io = (el, fn, opt) => 'IntersectionObserver' in window ? new IntersectionObserver(es => es.forEach(e => fn(e.isIntersecting)), opt).observe(el) : fn(true);
  const film = document.querySelector('[data-film]');
  if (film) {
    const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches || (navigator.connection && navigator.connection.saveData);
    const v = film.querySelector('video'), btn = film.querySelector('.film-toggle'), steps = [...film.querySelectorAll('[data-from]')];
    let wants = !reduce, near = false, ready = document.readyState === 'complete';
    const load = () => { if (!v.src) { v.src = matchMedia('(max-width: 840px)').matches && v.dataset.srcSmall || v.dataset.src; v.load(); } };
    const ui = () => { btn.toggleAttribute('data-paused', v.paused); btn.setAttribute('aria-label', v.paused ? 'Play video' : 'Pause video'); };
    const sync = () => { if (wants && near && ready) { load(); v.muted = true; const p = v.play(); if (p) p.catch(ui); } else v.pause(); };
    const mark = () => steps.forEach(s => { const a = +s.dataset.from, b = +s.dataset.to, t = v.currentTime; s.style.setProperty('--p', t >= b ? 1 : t > a ? ((t - a) / (b - a)).toFixed(3) : 0); });
    const tick = () => { mark(); if (!v.paused) requestAnimationFrame(tick); };
    v.addEventListener('play', () => { ui(); tick(); }); v.addEventListener('pause', ui); ui(); btn.hidden = false;
    btn.addEventListener('click', () => { wants = v.paused; near = ready = true; sync(); });
    if (!ready) addEventListener('load', () => setTimeout(() => { ready = true; sync(); }, 200), { once: true });
    io(film, on => { near = on; sync(); }, { rootMargin: '120px 0px', threshold: 0 });
  }
  // The floating booking bar steps aside while the main booking button is on screen.
  const bar = document.querySelector('.mobile-cta'), main = document.querySelector('.hero .hero-actions .btn');
  if (bar && main) io(main, on => bar.classList.toggle('is-away', on), { threshold: .6 });
})();
// Homepage enquiry form: its script and spam check load only when the form is close to the screen.
(() => {
  const form = document.getElementById('leadform');
  if (!form) return;
  let done = false;
  const load = () => { if (done) return; done = true; const s = document.createElement('script'); s.src = '/assets/contact.js'; document.body.append(s); };
  form.addEventListener('focusin', load, { once: true });
  if (!('IntersectionObserver' in window)) return load();
  const io = new IntersectionObserver(es => { if (es.some(e => e.isIntersecting)) { load(); io.disconnect(); } }, { rootMargin: '900px 0px' });
  io.observe(form);
})();
