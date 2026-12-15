(() => {
  const reduce = window.matchMedia('(prefers-reduced-motion: reduce)');
  const cards = [...document.querySelectorAll('[data-site-motion]')];
  if (!cards.length || reduce.matches) return;
  const stop = card => {
    if (card.smTimer) clearInterval(card.smTimer);
    card.smTimer = null;
    delete card.dataset.smActive;
  };
  const run = card => {
    if (card.smTimer || card.dataset.smActive === 'true') return;
    card.dataset.smActive = 'true';
    const mode = card.dataset.siteMotion;
    if (mode === 'sku') return;
    if (mode === 'sequence') {
      const steps = [...card.querySelectorAll('[data-sm-step]')];
      let i=0;
      const highlight = () => {steps.forEach((step,n)=>step.classList.toggle('sm-highlight',n===Math.min(i,steps.length-1)));i=(i+1)%(steps.length+2);};
      highlight(); card.smTimer=setInterval(highlight, 1150);
    }
    if (mode === 'cost') {
      const options=[40,45,50];
      const buckets=[[13,10,5],[13,8,6]];
      let i=0;
      const sync=()=> {
        const price=options[i];
        card.querySelector('[data-sm-scenario]').textContent='Example at $'+price+' per unit';
        card.querySelectorAll('[data-sm-channel]').forEach((row,n)=>{
          const amounts=buckets[n];
          const contribution=price-amounts.reduce((a,b)=>a+b,0);
          row.querySelector('[data-sm-cost]').textContent='$'+contribution+' contribution';
          row.querySelectorAll('.sm-track span').forEach((part,k)=>{part.style.width=((k===3?contribution:amounts[k])/price*100)+'%';});
        });
        i=(i+1)%options.length;
      };
      sync();card.smTimer=setInterval(sync, 2800);
    }
    if (mode === 'inventory') {
      let i=0;
      const sync=()=> {
        const sale=i>=1;
        card.querySelectorAll('[data-sm-stock]').forEach(n=>n.textContent=sale?'9':'10');
        card.querySelector('[data-sm-status]').textContent=sale?'One Amazon order. Both marketplaces now show nine available.':'Both marketplaces draw from the same stock pool.';
        card.querySelector('[data-sm-pool]').classList.toggle('sm-highlight',sale);
        i=(i+1)%3;
      };
      sync();card.smTimer=setInterval(sync, 2100);
    }
  };
  if ('IntersectionObserver' in window) {
    const observer = new IntersectionObserver(entries => {
      for (const entry of entries) entry.isIntersecting ? run(entry.target) : stop(entry.target);
    },{threshold:.22});
    cards.forEach(card=>observer.observe(card));
  } else {
    cards.forEach(run);
  }
  reduce.addEventListener('change',e=>{if(e.matches) cards.forEach(stop);});
})();
