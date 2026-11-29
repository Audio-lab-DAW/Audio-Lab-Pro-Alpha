/* ===== lane E (task IN-X17): band listen on any spectrum. Alt+drag on a spectrum picture (Alt+click = a third of an octave) plays only that band
   of the master (lane K's MX_HOOKS.bandFilter, Linkwitz-Riley 24 dB/oct) through the monitor; the same band is shaded on every spectrum view.
   Alt+click inside the band, Esc or the Stop button of the tag ends it. Exports and the analysers are not touched (they sit before the filter). */
const INB={on:false,lo:0,hi:0,f:null,ctx:null,reg:new Map(),drag:null};
function inbEdge(f){return Math.max(20,Math.min(20000,f))}
function inbApply(){/* (re)wire outBus -> filter -> monitor, or the plain path */
  if(!ctx||!outBus||!MON)return;try{outBus.disconnect(MON.in)}catch(e){}
  if(INB.f){try{INB.f.out.disconnect()}catch(e){}try{outBus.disconnect(INB.f.in)}catch(e){}INB.f=null}
  if(INB.on&&typeof MX_HOOKS==='object'&&MX_HOOKS.bandFilter){const f=MX_HOOKS.bandFilter(ctx,INB.lo,INB.hi>=19990?0:INB.hi,4);INB.f=f;INB.ctx=ctx;outBus.connect(f.in);f.out.connect(MON.in)}else outBus.connect(MON.in)}
function inbSet(lo,hi){lo=inbEdge(lo);hi=inbEdge(hi);if(hi<lo)[lo,hi]=[hi,lo];if(hi/lo<1.05){const c=Math.sqrt(lo*hi);lo=inbEdge(c/1.1);hi=inbEdge(c*1.1)}
  INB.on=true;INB.lo=lo;INB.hi=hi;inbApply();try{if(!inbSet.t){inbSet.t=1;toast('Listening to one band only. Alt+drag to move it, Esc to hear everything again.')}}catch(e){}}
function inbOff(){if(!INB.on)return;INB.on=false;inbApply()}
function inbFreq(cv,e){const r=INB.reg.get(cv);if(!r)return null;const b=cv.getBoundingClientRect();if(!b.width)return null;const x=(e.clientX-b.left)/b.width*cv.width/r.a;if(x<r.gx-6||x>r.gx+r.gw+6)return null;
  const t=Math.max(0,Math.min(1,(x-r.gx)/r.gw));return r.lo*Math.pow(r.hi/r.lo,t)}
document.addEventListener('pointerdown',e=>{if(!e.altKey||e.button!==0)return;const cv=e.target;if(!cv||!INB.reg.has(cv)||performance.now()-(INB.reg.get(cv).t||0)>1500)return;const f=inbFreq(cv,e);if(f==null)return;
  e.stopPropagation();e.preventDefault();if(INB.on&&f>=INB.lo&&f<=INB.hi){inbOff();return}INB.drag={cv,f0:f,m:false};try{cv.setPointerCapture(e.pointerId)}catch(x){}},true);
document.addEventListener('pointermove',e=>{const d=INB.drag;if(!d)return;const f=inbFreq(d.cv,e);if(f==null)return;if(Math.abs(Math.log(f/d.f0))>.08)d.m=true;if(d.m)inbSet(Math.min(f,d.f0),Math.max(f,d.f0))},true);
document.addEventListener('pointerup',e=>{const d=INB.drag;if(!d)return;INB.drag=null;if(!d.m)inbSet(d.f0/Math.pow(2,1/6),d.f0*Math.pow(2,1/6))},true);
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&INB.on)inbOff()},true);
/* the drawer is wrapped once: it registers its canvas and shades the band */
function inbWrap(){if(typeof INS!=='object'||typeof INS.spec!=='function'||INB.wrapped)return false;const base=INS.spec;
  INS.spec=function(g,x,y,w,h,o){const r=base.apply(this,arguments);try{if(r&&r.gw&&g.canvas){let a=1;try{a=g.getTransform().a||1}catch(e){}const lo=(o&&o.lo)||20,hi=(o&&o.hi)||20000;INB.reg.set(g.canvas,{gx:r.gx,gw:r.gw,gy:r.gy,gh:r.gh,lo,hi,a,t:performance.now()});
    if(INB.on&&INB.ctx===ctx){const K=Math.log(hi/lo),x0=r.gx+r.gw*Math.log(Math.max(lo,INB.lo)/lo)/K,x1=r.gx+r.gw*Math.log(Math.min(hi,INB.hi)/lo)/K;
      if(x1>x0){g.save();g.fillStyle='rgba(62,207,142,.14)';g.fillRect(x0,r.gy,x1-x0,r.gh);g.strokeStyle='rgba(62,207,142,.8)';g.lineWidth=1;g.beginPath();g.moveTo(Math.round(x0)+.5,r.gy);g.lineTo(Math.round(x0)+.5,r.gy+r.gh);g.moveTo(Math.round(x1)+.5,r.gy);g.lineTo(Math.round(x1)+.5,r.gy+r.gh);g.stroke();
        if(r.gw>200){g.font='7px '+INS.look().mono;g.fillStyle='#3ecf8e';g.textAlign='left';g.textBaseline='top';g.fillText('LISTEN '+Math.round(INB.lo)+'-'+Math.round(INB.hi)+' Hz',Math.min(x0+3,r.gx+r.gw-90),r.gy+2)}g.restore()}}else if(INB.on&&INB.ctx!==ctx){INB.on=false}}}catch(e){if(!INB.err){INB.err=1;console.warn('band listen',e)}}return r};INB.wrapped=true;return true}
if(!inbWrap()){const iv=setInterval(()=>{if(inbWrap())clearInterval(iv)},400)}
