/* ===== v0.410 (task SC-C1, lane G): the science look's empty states W2 and W11 (docs/science-look-round-2.md, step SC-C) =====
   W2 (faint): the empty devices panel (no instrument, no effect) gets dipole field lines behind it, from the input side to the output side,
   all passing through Add effect; slow moving charges; gone with the first device, and while the panel is hidden nothing is drawn.
   W11 (faint, still): an empty lane gets a baseline with beat ticks (longer at the bar); an audio clip whose audio is not loaded gets a dashed
   zero line with a +1 / 0 / -1 scale. Both are a few lines inside the existing arrangement drawing: no timer, nothing when the lane has a clip. */
let scDevV=null;
function scDevField(){try{if(scDevV){scDevV.stop();scDevV=null}const fx=document.getElementById('fxin');if(!fx)return;const o=fx.querySelector(':scope>canvas.scDevCv');if(o)o.remove();fx.classList.remove('scDevE');
  const t=typeof curT==='function'?curT():null;if(!t||t.inst||(t.fx&&t.fx.length)||fx.classList.contains('wrap')||!fx.querySelector(':scope>.dev.add'))return;
  const cv=document.createElement('canvas');cv.className='sciv scDevCv';fx.classList.add('scDevE');fx.prepend(cv);
  scDevV=SCI.view({cv,place:'W2',move:true,paint:(g,w,h,tm,k)=>{const A=fx.querySelector(':scope>.dev.add');if(!A)return;const cx=A.offsetLeft+A.offsetWidth/2,R=Math.min(h*.5,200);
    SCI.D.field(g,cx,h/2,R,Math.PI/2,tm,k,{L:[.22,.36,.55,.82,1.2,1.8],a:.34})}})}catch(e){console.error('AudioLab science W2',e)}}
{const _rf=renderFx;renderFx=function(){const r=_rf.apply(this,arguments);scDevField();return r};
 const _dh=devHide;devHide=function(){const r=_dh.apply(this,arguments);if(scDevV)setTimeout(()=>{if(scDevV)scDevV.wake()},60);return r}}
/* W11: baseline with beat ticks in an empty lane (y = top of the lane, w = width of the view) */
function scLane(g,y,w){const k=SCI.level('W11');if(!(k>0)||!(V.ppb>0))return;const by=Math.round(y+V.th-8)+.5,a=.5*k;g.save();g.lineWidth=1;g.strokeStyle='rgba('+SCI.C.LB+','+(.34*k).toFixed(3)+')';
  g.beginPath();g.moveTo(X0,by);g.lineTo(w,by);let step=1;while(step*V.ppb<7)step*=2;const b0=Math.floor(V.x/step)*step,b1=V.x+(w-X0)/V.ppb;
  for(let b=b0;b<=b1;b+=step){const x=Math.round(X0+(b-V.x)*V.ppb)+.5;if(x<X0)continue;const bar=b%4===0;g.moveTo(x,by);g.lineTo(x,by-(bar?6:3))}g.stroke();g.restore()}
/* W11: an audio clip whose audio is not loaded: a dashed zero line with +1 / 0 / -1 ticks at the left edge */
function scClip(g,G){const k=SCI.level('W11');if(!(k>0)||G.bh<24||G.w<40)return;const y0=G.by+G.bh/2,hh=G.bh/2-3;g.save();g.lineWidth=1;g.strokeStyle='rgba(255,255,255,'+(.3*k).toFixed(3)+')';g.setLineDash([3,4]);g.beginPath();g.moveTo(G.x+14,Math.round(y0)+.5);g.lineTo(G.x+G.w-4,Math.round(y0)+.5);g.stroke();g.setLineDash([]);
  g.beginPath();for(const s of[-1,0,1]){const yy=Math.round(y0-s*hh)+.5;g.moveTo(G.x+4,yy);g.lineTo(G.x+10,yy)}g.stroke();g.restore()}
