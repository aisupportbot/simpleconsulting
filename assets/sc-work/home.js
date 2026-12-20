/* Homepage behaviour (December 2026 redesign).
   Menu, one-open service accordion, tool tabs, support finder, margin calculator,
   subtle reveals and the mobile booking bar. No animated figures anywhere. */
(() => {
const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
const track = (n, p) => { try { window.scTrack?.(n, p); } catch (e) {} };

/* Menu */
const menu = document.querySelector('.menu'), nav = document.querySelector('.nav');
if (menu && nav) {
  const close = () => { menu.setAttribute('aria-expanded', 'false'); nav.classList.remove('open'); };
  menu.addEventListener('click', () => { const o = menu.getAttribute('aria-expanded') !== 'true'; menu.setAttribute('aria-expanded', String(o)); nav.classList.toggle('open', o); });
  nav.querySelectorAll('a').forEach(a => a.addEventListener('click', close));
  document.addEventListener('keydown', e => { if (e.key === 'Escape' && menu.getAttribute('aria-expanded') === 'true') { close(); menu.focus(); } });
  document.addEventListener('click', e => { if (!e.target.closest('.site-header')) close(); });
}

/* Accordions: one service open at a time */
const svcs = [...document.querySelectorAll('.svc')];
svcs.forEach(d => d.addEventListener('toggle', () => { if (d.open) svcs.forEach(o => { if (o !== d) o.open = false; }); }));

/* Tool tabs (arrow keys, Home/End, and #store-check / #tools links) */
const tabs = [...document.querySelectorAll('.tool-tab')];
const activate = (tab, focus) => {
  tabs.forEach(t => { const on = t === tab; t.setAttribute('aria-selected', String(on)); t.tabIndex = on ? 0 : -1; document.getElementById(t.getAttribute('aria-controls')).hidden = !on; });
  if (focus) tab.focus();
};
tabs.forEach((tab, i) => {
  tab.addEventListener('click', () => activate(tab));
  tab.addEventListener('keydown', e => {
    let n;
    if (e.key === 'ArrowRight') n = (i + 1) % tabs.length;
    else if (e.key === 'ArrowLeft') n = (i + tabs.length - 1) % tabs.length;
    else if (e.key === 'Home') n = 0; else if (e.key === 'End') n = tabs.length - 1; else return;
    e.preventDefault(); activate(tabs[n], true);
  });
});
const fromHash = () => { if (location.hash === '#store-check') { const t = document.getElementById('store-tab'); if (t) { activate(t); document.getElementById('tools').scrollIntoView(); } } };
fromHash(); addEventListener('hashchange', fromHash);

/* Support finder (copy unchanged from the previous homepage) */
const suggestions={
  ppc: {
    title:'Amazon advertising', path:'amazon-ppc-management-canada.html',
    project:'I compare the cost of each search term with the margin on the orders it generated, then identify bids to adjust.',
    ongoing:'I manage bids and budgets, move converting searches into manual campaigns and check stock before scaling spend.'
  },
  connect: {
    title:'Walmart Connect advertising', path:'walmart-connect-management-canada.html',
    project:'I check item availability, delivery promises and conversion before reviewing spend by campaign and search term.',
    ongoing:'I manage campaigns, compare orders to ad spend and coordinate promotion timing with replenishment.'
  },
  listings: {
    title:'Amazon listing optimization', path:'amazon-listing-optimization-canada.html',
    project:'I compare visits with orders, then check your Featured Offer, delivery time, images, variations and product details.',
    ongoing:'I track conversion by ASIN, correct listing issues and review changes against traffic and orders.'
  },
amazon:{title:'Amazon management',path:'amazon-management.html',project:'I check stock, listing status and the Featured Offer first. Then I compare traffic, conversion and ad spend to see where orders dropped off.',ongoing:'Explore ongoing support for Seller or Vendor Central, with agreed priorities across listings, advertising and operations.'},walmart:{title:'Walmart management',path:'walmart-management.html',project:'I check which items shoppers can buy, review delivery estimates and plan WFS shipments before increasing Walmart Connect spend.',ongoing:'Explore recurring marketplace support across catalogue, Walmart Connect, WFS and day-to-day operations.'},inventory:{title:'Inventory & fulfilment',path:'ecommerce-operations.html',project:'I compare weekly sales with stock on hand, open orders and supplier lead times to set reorder dates.',ongoing:'Explore ongoing coordination across stock planning, shipments, fulfilment providers and your sales channels.'},reimburse:{title:'Reimbursement reviews',path:'reimbursement-recovery.html',project:'I match shipments, returns and fees to settlement records and prior credits, then flag discrepancies that may support a claim.',ongoing:'Explore a recurring reconciliation process with evidence, outstanding discrepancies and follow-up tracked clearly.'},shopify:{title:'Shopify & DTC',path:'shopify-consulting.html',project:'Start with a focused store review, setup project or operational improvement.',ongoing:'Explore ongoing store and operational support aligned with the priorities of your direct-to-consumer business.'},systems:{title:'Systems & reporting',path:'ecommerce-systems-reporting.html',project:'Map a manual process, reporting gap or disconnected data flow and define a practical improvement.',ongoing:'Explore recurring reporting and system coordination to keep order, inventory and performance information usable.'},ads:{title:'Google Ads & Shopping',path:'google-ads-management.html',project:'Start with a focused campaign review and define what needs attention before scoping further work.',ongoing:'Explore scoped ongoing campaign support with agreed priorities and reporting.'},fractional:{title:'Fractional e-commerce support',path:'fractional-ecommerce-manager.html',project:'Start by mapping your channels, priorities and responsibilities to identify the support your team needs.',ongoing:'Explore a senior, hands-on point of coordination across your channels, providers and recurring work.'},retail:{title:'Retail & vendor onboarding',path:'retail-marketplace-vendor-onboarding-canada.html',project:'Start with the retailer requirements, product setup, fulfilment model and integrations needed for launch.',ongoing:'Explore ongoing coordination of retail setup requirements, records, fulfilment and account operations.'},unsure:{title:'A free introduction call',path:'booking.html#booking',project:'Bring the challenge in your own words. We’ll clarify what needs attention and a practical next step.',ongoing:'Talk through your channels, workload and priorities so we can identify what recurring help would be useful.'}};
const priority = document.getElementById('priority'), support = document.getElementById('support-type');
const out = document.querySelector('.finder-result');
const updateFinder = () => {
  const s = suggestions[priority.value];
  document.getElementById('finder-title').textContent = s.title;
  document.getElementById('finder-copy').textContent = s[support.value === 'ongoing' ? 'ongoing' : 'project'];
  const a = document.getElementById('finder-link');
  a.href = '/' + s.path;
  a.firstChild.textContent = priority.value === 'unsure' ? 'Book a free call ' : 'Explore this service ';
};
const swap = () => {
  updateFinder(); track('support_finder_change', {method: 'tool'});
  if (out && !reduce) out.animate([{opacity: .35, transform: 'translateY(6px)'}, {opacity: 1, transform: 'none'}], {duration: 320, easing: 'cubic-bezier(.2,.7,.2,1)'});
};
if (priority && support) { priority.addEventListener('change', swap); support.addEventListener('change', swap); }

/* Margin calculator (same arithmetic as before) */
const ids = ['selling-price', 'product-cost', 'fee-rate', 'fulfilment-cost', 'ads-cost'], inputs = ids.map(id => document.getElementById(id));
const money = new Intl.NumberFormat('en-CA', {style: 'currency', currency: 'CAD'});
const margin = () => {
  const valid = inputs.every(i => i.value.trim() !== '' && i.checkValidity());
  const error = document.getElementById('margin-error');
  if (!valid) {
    error.textContent = 'Enter valid amounts. Selling price must be above $0, costs cannot be negative, and the fee must be 0–100%.';
    document.getElementById('margin-profit').textContent = '—';
    document.getElementById('margin-percent').textContent = 'Check your entries to see an estimate.';
    document.querySelectorAll('.costbar>span').forEach(e => e.style.width = '0%');
    return;
  }
  error.textContent = '';
  const [price, cost, rate, fulfilment, ads] = inputs.map(i => Number(i.value));
  const fees = price * rate / 100 + fulfilment, profit = price - cost - fees - ads;
  document.getElementById('margin-profit').textContent = money.format(profit);
  document.getElementById('margin-percent').textContent = (profit / price * 100).toFixed(1) + '% of your selling price' + (profit < 0 ? ' · costs exceed the price' : '');
  const total = Math.max(price, cost + fees + ads);
  [cost, fees, ads, Math.max(0, profit)].forEach((amount, i) => document.getElementById(['bar-cost', 'bar-fees', 'bar-ads', 'bar-profit'][i]).style.width = (amount / total * 100) + '%');
};
if (inputs.every(Boolean)) { inputs.forEach(i => i.addEventListener('input', margin)); margin(); }

/* Subtle reveal: only for blocks below the first screen, never for figures */
if (!reduce && 'IntersectionObserver' in window) {
  const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }), {threshold: .12, rootMargin: '0px 0px -40px 0px'});
  document.querySelectorAll('.rv').forEach(el => { if (el.getBoundingClientRect().top > innerHeight) { el.classList.add('rv-wait'); io.observe(el); } });
}

/* Mobile booking bar: hidden while the hero booking button is on screen or above it,
   shown once the visitor scrolls past it, hidden again from the closing contact section down. */
const bar = document.querySelector('.mobile-cta'), heroCta = document.getElementById('hero-cta'), contact = document.getElementById('contact');
if (bar && heroCta && contact) {
  let raf = 0, shown = false;
  const set = on => {
    if (on === shown) return; shown = on;
    bar.classList.toggle('is-on', on);
    bar.setAttribute('aria-hidden', on ? 'false' : 'true');
    if (on) bar.removeAttribute('inert'); else bar.setAttribute('inert', '');
  };
  const check = () => {
    raf = 0;
    const pastHero = heroCta.getBoundingClientRect().bottom < 0;
    const atContact = contact.getBoundingClientRect().top < innerHeight;
    set(pastHero && !atContact);
  };
  const queue = () => { if (!raf) raf = requestAnimationFrame(check); };
  if ('IntersectionObserver' in window) {
    const io = new IntersectionObserver(queue, {threshold: [0, 1]});
    io.observe(heroCta); io.observe(contact);
  }
  addEventListener('scroll', queue, {passive: true});
  addEventListener('resize', queue);
  check();
}
})();
