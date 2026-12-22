// Cinematic homepage: slow parallax on the hero film and sections that rise in on scroll.
// Nothing here is needed to read or use the page; without JavaScript everything simply shows.
(() => {
  const reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (reduce) return;

  // Parallax: the film drifts slower than the page and the headline eases away (tablet and desktop only).
  const cinema = document.querySelector('.cinema');
  const film = cinema && cinema.querySelector('.hero-film');
  const copy = cinema && cinema.querySelector('.hero-copy');
  const wide = matchMedia('(min-width: 760px)');
  if (cinema && film && copy) {
    let ticking = false, settleTimer = 0;
    const frame = () => {
      ticking = false;
      if (!wide.matches) { film.style.removeProperty('--cine-y'); copy.style.opacity = ''; copy.style.transform = ''; return; }
      const h = cinema.offsetHeight || 1;
      const y = Math.min(Math.max(window.scrollY, 0), h);
      film.style.setProperty('--cine-y', (y * 0.32).toFixed(1) + 'px');
      const p = y / h;
      copy.style.opacity = String(Math.max(0, 1 - p * 1.5).toFixed(3));
      copy.style.transform = p > 0 ? 'translate3d(0,' + (-y * 0.12).toFixed(1) + 'px,0)' : '';
    };
    const onScroll = () => {
      film.classList.add('is-scrolling');
      clearTimeout(settleTimer);
      settleTimer = setTimeout(() => film.classList.remove('is-scrolling'), 160);
      if (!ticking) { ticking = true; requestAnimationFrame(frame); }
    };
    addEventListener('scroll', onScroll, { passive: true });
    if (wide.addEventListener) wide.addEventListener('change', frame);
    frame();
  }

  // Sections below the fold rise in as they arrive, a few at a time.
  if (!('IntersectionObserver' in window)) return;
  const picks = document.querySelectorAll('.hero-cinema .salesHighlights, .hero-cinema .featureRow, .hero-cinema .channels, main > section:not(.hero) > .wrap > *, main > section:not(.hero) > :not(.wrap):not(script)');
  const io = new IntersectionObserver(entries => {
    let i = 0;
    entries.forEach(e => {
      if (!e.isIntersecting) return;
      e.target.style.transitionDelay = (i++ * 90) + 'ms';
      e.target.classList.add('cine-in');
      io.unobserve(e.target);
      setTimeout(() => { e.target.style.transitionDelay = ''; }, 1400 + i * 90);
    });
  }, { threshold: 0.12, rootMargin: '0px 0px -60px 0px' });
  picks.forEach(el => {
    if (el.getBoundingClientRect().top > innerHeight * 0.92) { el.classList.add('cine-r'); io.observe(el); }
  });
})();
