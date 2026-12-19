/* Header behaviour: one open dropdown at a time, outside click and Escape close it,
   and the mobile sheet locks page scroll while open. Works without this file too. */
(function(){
  var drops=[].slice.call(document.querySelectorAll('.sc-drop'));
  function closeAll(except){drops.forEach(function(d){if(d!==except)d.open=false;});}
  drops.forEach(function(d){
    d.addEventListener('toggle',function(){if(d.open)closeAll(d);});
    d.addEventListener('mouseleave',function(){if(window.matchMedia('(hover:hover)').matches)d.open=false;});
  });
  document.addEventListener('click',function(e){drops.forEach(function(d){if(d.open&&!d.contains(e.target))d.open=false;});});
  document.addEventListener('keydown',function(e){
    if(e.key!=='Escape')return;
    drops.forEach(function(d){if(d.open){d.open=false;d.querySelector('summary').focus();}});
  });
  var m=document.querySelector('.sc-header .mobile-menu');
  if(m){
    var sync=function(){document.documentElement.classList.toggle('sc-menu-open',m.open);};
    m.addEventListener('toggle',sync);
    m.querySelectorAll('.mobile-links a').forEach(function(a){a.addEventListener('click',function(){m.open=false;});});
    window.addEventListener('resize',function(){if(window.innerWidth>=900&&m.open)m.open=false;});
  }
})();
