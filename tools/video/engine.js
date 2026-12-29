const clamp=x=>x<0?0:x>1?1:x;
const eo=x=>1-Math.pow(1-clamp(x),3);            // ease out cubic
const eio=x=>{x=clamp(x);return x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2;};
function anim(t){
 document.querySelectorAll('[data-in]').forEach(e=>{
  const a=+e.dataset.in,b=+(e.dataset.out||1e9),k=e.dataset.a||'up';
  const i=eo((t-a)/0.7),o=eio((b-t)/0.45);const v=Math.min(i,o);
  e.style.opacity=v;let tr='';
  if(k==='up')tr=`translateY(${(1-i)*46}px)`;
  if(k==='left')tr=`translateX(${(1-i)*-60}px)`;
  if(k==='scale')tr=`scale(${0.9+0.1*i})`;
  if(o<1)tr+=` scale(${0.97+0.03*o})`;
  e.style.transform=tr;e.style.filter=i<1?`blur(${(1-i)*10}px)`:'none';
 });
 document.querySelectorAll('[data-count]').forEach(e=>{
  const v=+e.dataset.count,s=+e.dataset.cs,d=+(e.dataset.cd||1.3),dec=+(e.dataset.dec||0);
  const x=eo((t-s)/d)*v;e.textContent=x.toLocaleString('en-US',{minimumFractionDigits:dec,maximumFractionDigits:dec});
 });
 document.querySelectorAll('[data-draw]').forEach(e=>{
  if(!e._L){e._L=e.getTotalLength();e.style.strokeDasharray=e._L;}
  const s=+e.dataset.draw,d=+(e.dataset.dd||1.6);e.style.strokeDashoffset=e._L*(1-eio((t-s)/d));
 });
 const bg=document.getElementById('bg');bg.style.transform=`translate(${Math.sin(t*.25)*40}px,${Math.cos(t*.2)*30}px) scale(${1.05+Math.sin(t*.15)*.04})`;
 document.getElementById('pbf').style.width=(clamp(t/window.DUR)*100)+'%';
}
window.OFF=0.4;
window.render=T=>{const th=document.getElementById('thumb');if(th)th.style.display=T<window.OFF?'block':'none';const t=T-window.OFF;anim(t);if(window.custom)window.custom(t);};
