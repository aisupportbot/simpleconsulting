/* Hero video: fade in when playback starts, a discreet pause/play button,
   no motion for reduced-motion users, and pause while scrolled out of view. */
(function(){
  var f=document.querySelector('[data-hero-film]');
  if(!f)return;
  var v=f.querySelector('video'),b=f.querySelector('.hero-film-toggle');
  if(!v||!b)return;
  var reduce=false;try{reduce=window.matchMedia('(prefers-reduced-motion: reduce)').matches;}catch(e){}
  var userPaused=reduce,inView=true;

  function sync(){
    var p=v.paused;
    f.classList.toggle('is-paused',p);
    b.setAttribute('aria-pressed',p?'true':'false');
    b.setAttribute('aria-label',p?'Play background video':'Pause background video');
  }
  function ready(){f.setAttribute('data-state','ready');}
  function tryPlay(){
    if(userPaused||!inView)return;
    var r=v.play();
    if(r&&r.catch)r.catch(function(){sync();});
  }

  if(reduce){v.removeAttribute('autoplay');v.pause();ready();}
  else if(v.readyState>=3&&!v.paused){ready();}
  else{
    f.setAttribute('data-state','loading');
    v.addEventListener('playing',ready,{once:true});
    v.addEventListener('error',ready,{once:true});
    setTimeout(ready,4000); // never leave the poster hidden behind a stalled video
    tryPlay();
  }

  v.addEventListener('play',sync);
  v.addEventListener('pause',sync);
  b.addEventListener('click',function(){
    if(v.paused){userPaused=false;ready();tryPlay();}
    else{userPaused=true;v.pause();}
    if(window.gtag){try{window.gtag('event','hero_video_toggle',{state:userPaused?'paused':'playing'});}catch(e){}}
  });

  if('IntersectionObserver' in window){
    new IntersectionObserver(function(es){
      inView=es[0].isIntersecting;
      if(inView)tryPlay();else if(!v.paused)v.pause();
    },{threshold:.1}).observe(f);
  }
  sync();
})();
