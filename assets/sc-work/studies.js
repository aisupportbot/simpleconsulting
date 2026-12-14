
(()=>{
const menu=document.querySelector('.menu'),nav=document.querySelector('.nav');function closeMenu(){menu.setAttribute('aria-expanded','false');nav.classList.remove('open')}menu.addEventListener('click',()=>{const open=menu.getAttribute('aria-expanded')!=='true';menu.setAttribute('aria-expanded',String(open));nav.classList.toggle('open',open)});nav.querySelectorAll('a').forEach(a=>a.addEventListener('click',closeMenu));document.addEventListener('keydown',e=>{if(e.key==='Escape'&&menu.getAttribute('aria-expanded')==='true'){closeMenu();menu.focus()}});document.addEventListener('click',e=>{if(!e.target.closest('.site-header'))closeMenu()});
})();

 document.querySelectorAll('[data-dest]').forEach(btn=>btn.addEventListener('click',()=>{
   const target=document.getElementById(btn.dataset.dest);
   const menuDetails=btn.closest('details');if(menuDetails)menuDetails.open=false;
   target.focus({preventScroll:true});target.scrollIntoView({block:'start',behavior:'instant'});
 }));
 document.querySelectorAll('.cw-toc').forEach(t=>t.addEventListener('toggle',()=>{if(t.open&&matchMedia('(min-width:861px)').matches)t.closest('.cw-side').scrollTop=t.offsetTop}));

(()=>{
 const money=v=>new Intl.NumberFormat('en-CA',{style:'currency',currency:'CAD'}).format(Math.abs(v)<.005?0:v);
 const pct=v=>(v*100).toFixed(1)+'%';
 for(const form of document.querySelectorAll('.cw-tools')){
   const els=[...form.querySelectorAll('input')], fields=[...form.querySelectorAll('strong')], result=form.querySelector('.cw-explain');
   function paint(a,b,note){fields[0].textContent=a;fields[1].textContent=b;result.textContent=note}
   function calculate(){
     if(fields.length>2){fields[2].textContent='—';fields[3].textContent='—';}
     if(els.some(e=>!e.validity.valid||e.value.trim()===''))return paint('—','—','Check each field. Prices and session counts must be above zero. Costs and units may be zero.');
     const nums=els.map(e=>Number(e.value));
     if(form.dataset.tool==='traffic'){
       const [s,u,t,v]=nums,rate1=u/s,rate2=v/t,atOldRate=t*rate1;
       let delta=(v-u),diff=Math.abs(atOldRate-v),why='Units per session held steady. Check what changed in visits and days in stock.';
       if(rate2<rate1-1e-9)why='The lower rate accounts for about '+Number(diff.toFixed(1))+' fewer units at current traffic. Check the price, stock, featured offer and delivery promise.';
       if(rate2>rate1+1e-9)why='The stronger rate adds about '+Number(diff.toFixed(1))+' units at current traffic. Check whether the product mix or a promotion changed.';
       paint(pct(rate1),pct(rate2),(delta===0?'Unit volume was unchanged.':Math.abs(delta)+(delta>0?' more':' fewer')+(Math.abs(delta)===1?' unit.':' units.'))+' At the earlier rate, current visits would yield about '+Number(atOldRate.toFixed(1))+' units. '+why);
     } else {
       const [price,cost,fees,fba,other,returns,ad,goal]=nums;
       const room=price-cost-fees-fba-other-returns,keep=room-ad,cap=room-goal;
       const rounded=Math.round((cap+Number.EPSILON)*100)/100;
       if(rounded>0){fields[2].textContent=pct(rounded/price);fields[3].textContent=Number((price/rounded).toFixed(2))+'×';}
       else if(rounded===0){fields[2].textContent='0%';fields[3].textContent='No room';}
       const note=(room<-.0049?'This order is below break-even before ads. ':'Break-even ad cost is '+money(room)+' per order. ')+(cap<-.0049?'Even with no advertising, contribution falls '+money(-cap)+' short of the target.':(ad>cap+.0049?'Ad cost exceeds your target allowance by '+money(ad-cap)+'.':'You have '+money(cap-ad)+' of headroom against your target.'))+' Contribution is '+pct(keep/price)+' of the selling price.';
       paint(money(keep),cap<-.0049?'No room':money(cap),note)
     }
   }
   form.addEventListener('input',calculate);
   form.querySelector('button').addEventListener('click',()=>{els.forEach(e=>e.value=e.defaultValue);calculate()});calculate();
 }
 const filters=[...document.querySelectorAll('.cw-browse button')],groups=[...document.querySelectorAll('.cw-group')];
 filters.forEach(b=>b.addEventListener('click',()=>{
   filters.forEach(x=>x.setAttribute('aria-pressed',String(b===x)));
   groups.forEach(s=>s.hidden=(b.dataset.group!=='all'&&b.dataset.group!==s.dataset.for));
   const status=document.getElementById('cw-how-many');
   if(status)status.textContent=groups.filter(s=>!s.hidden).reduce((n,s)=>n+s.querySelectorAll('.cw-list-link').length,0)+' examples shown.';
 }));
 window.addEventListener('hashchange',()=>{if(location.hash==='#client-work'&&filters[0])filters[0].click()});
})();

(()=>{function openSection(){
  const t=document.getElementById(location.hash.slice(1));
  if(t?.matches('.sc-legacy details')){t.open=true;requestAnimationFrame(()=>t.scrollIntoView({behavior:'instant',block:'start'}));}
}window.addEventListener('hashchange',openSection);openSection();})();
;(()=>{const el=document.querySelector('.sc-bid');if(!el)return;
 const inputs=[...el.querySelectorAll('input')],outputs=el.querySelectorAll('.sc-out b'),note=el.querySelector('.sc-sum')
 const cad=n=>n.toLocaleString('en-CA',{currency:'CAD',style:'currency',minimumFractionDigits:0,maximumFractionDigits:2})
 function compute(){
 if(inputs.some(v=>!v.validity.valid||v.value==='')){outputs.forEach(b=>b.textContent='—');note.textContent='Use non-negative amounts and a margin between 0 and 100%.';return}
 const [spend,sales,margin]=inputs.map(x=>Number(x.value)),con=sales*margin/100;
 outputs[0].textContent=cad(Math.round((con-spend)*100)/100);
 outputs[1].textContent=spend===0?cad(0):margin===0?'No margin':cad(100*spend/margin)
 note.textContent='At '+margin+'%, '+cad(sales)+' in extra sales contributes '+cad(con)+' before the '+cad(spend)+' in advertising.'}
 el.addEventListener('input',compute);el.querySelector('button').onclick=()=>{inputs.forEach(i=>i.value=i.defaultValue);compute()};compute()
})();
