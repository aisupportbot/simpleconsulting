/* Homepage interactions. Everything is readable without this file:
   the finder shows every answer stacked, the log shows every row and the case visual is fully drawn. */
(function(){
  var root=document.documentElement;
  root.classList.add('js-home');
  var reduce=window.matchMedia&&window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* Hero case: draw the line once when it comes into view */
  var cs=document.querySelector('[data-case]');
  if(cs){
    var finish=function(){cs.classList.add('hx-play');setTimeout(function(){cs.classList.add('hx-done');},2700);};
    if(reduce||!('IntersectionObserver' in window)){cs.classList.add('hx-done');}
    else{var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){finish();io.disconnect();}});},{threshold:.35});io.observe(cs);}
  }

  /* Problem finder: vertical tabs with arrow-key support */
  var f=document.querySelector('[data-finder]');
  if(f){
    var tabs=[].slice.call(f.querySelectorAll('[role="tab"]'));
    var select=function(t,focus){
      tabs.forEach(function(x){var on=x===t;x.setAttribute('aria-selected',on);x.tabIndex=on?0:-1;
        var p=document.getElementById(x.getAttribute('aria-controls'));if(p)p.classList.toggle('is-active',on);});
      if(focus)t.focus();
      if(window.gtag)try{window.gtag('event','finder_select',{situation:t.id.replace('hf-tab-','')});}catch(e){}
    };
    tabs.forEach(function(t,i){
      t.addEventListener('click',function(){select(t);
        if(window.innerWidth<980){var p=document.getElementById(t.getAttribute('aria-controls'));if(p)p.scrollIntoView({behavior:reduce?'auto':'smooth',block:'start'});}
      });
      t.addEventListener('keydown',function(e){
        var k=e.key,n=null;
        if(k==='ArrowDown'||k==='ArrowRight')n=tabs[(i+1)%tabs.length];
        else if(k==='ArrowUp'||k==='ArrowLeft')n=tabs[(i-1+tabs.length)%tabs.length];
        else if(k==='Home')n=tabs[0];else if(k==='End')n=tabs[tabs.length-1];
        if(n){e.preventDefault();select(n,true);}
      });
    });
  }

  /* Weekly log filter */
  var w=document.querySelector('[data-week]');
  if(w){
    var btns=[].slice.call(w.querySelectorAll('[data-filter]')),rows=[].slice.call(w.querySelectorAll('.hw-row'));
    btns.forEach(function(b){b.addEventListener('click',function(){
      var v=b.getAttribute('data-filter');
      btns.forEach(function(x){x.setAttribute('aria-pressed',x===b);});
      rows.forEach(function(r){r.hidden=!(v==='all'||r.getAttribute('data-status')===v);});
    });});
  }
})();
