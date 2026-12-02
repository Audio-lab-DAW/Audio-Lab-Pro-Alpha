/* ===== lane J, task LT H15 B2 (lane J): performance round 1, finding B part 2 and finding E. docs/backlog-log.md 'task LT H15' =====
   Forced style and layout in the middle of a frame (each one makes the browser work out the whole page's styles or boxes right then,
   after the meters and clocks wrote to it):
   - Canvas text: setting ctx.font makes Chromium bring the page's styles up to date first, even when the font is the one already set.
     A set of the same font string (px or pt sizes only) on the same context is skipped while the context still has it (LTB2.fs counts).
   - ltOP(canvas): visibility of a canvas from an IntersectionObserver (no layout); other elements keep the 250 ms offsetParent read.
   - Floating glass (lane O's glfTick): each window's box is read again only while something may move it (pointer held or just released,
     a key, a resize, a scroll of a box that holds it, a change of its own or its parents' style, class or hidden, a size change, a transition
     or animation on it) and at least every 250 ms; otherwise the last box is used (ltGlfBox).
   - Finding E: the report's 'other' is split by name (the animation-frame callbacks and the frame loop's own pieces), and the floating
     glass's per-frame bookkeeping (glfTick) is counted under glass.
   Switches: UI.ltH15={fs:false} (fonts), {io:false} (observer), {gb:false} (glass boxes and radius), {pf:false} (T+ fade after the frame). */
const LTB2={fs:0,io:0,gbRead:0,gbHit:0,until:0,fn:-1,fresh:true};
function ltB2Off(k){const o=typeof UI!=='undefined'&&UI.ltH15;return!!(o&&o[k]===false)}
/* canvas fonts */
(()=>{try{const P=CanvasRenderingContext2D.prototype,d=Object.getOwnPropertyDescriptor(P,'font');if(!d||!d.set||!d.get||P.__ltFs)return;P.__ltFs=1;
  const K=new WeakMap(),REL=/em\b|%|larger|smaller|inherit|initial|unset|var\(/i;let gen=0;try{document.fonts.addEventListener('loadingdone',()=>{gen++})}catch(e){}
  Object.defineProperty(P,'font',{configurable:true,enumerable:d.enumerable,get:d.get,set(v){const k=K.get(this);
    if(k&&k[0]===v&&k[2]===gen&&d.get.call(this)===k[1]&&!ltB2Off('fs')){LTB2.fs++;return}
    d.set.call(this,v);if(typeof v==='string'&&!REL.test(v))K.set(this,[v,d.get.call(this),gen]);else K.delete(this)}})}catch(e){}})();
/* canvas visibility without a layout */
const LTIO=new WeakMap();let LTIOO=null;
{const _op=ltOP;ltOP=function(el){if(el&&el.tagName==='CANVAS'&&typeof IntersectionObserver==='function'&&!ltB2Off('io')){const v=LTIO.get(el);
    if(v===undefined){LTIO.set(el,null);try{(LTIOO||(LTIOO=new IntersectionObserver(es=>{for(const e of es)LTIO.set(e.target,e.isIntersecting)}))).observe(el)}catch(e){}}
    else if(v!==null){LTB2.io++;return v?(el.parentElement||el):null}}
  return _op(el)}}
/* floating glass boxes */
const LTGB={t:new WeakMap(),seen:new WeakSet(),ro:null,mo:null,held:false};
function ltGlfDirty(ms){const u=performance.now()+(ms==null?300:ms);if(u>LTB2.until)LTB2.until=u}
function ltGlfWatch(el){if(LTGB.seen.has(el))return;LTGB.seen.add(el);ltGlfDirty();
  try{(LTGB.ro||(LTGB.ro=new ResizeObserver(()=>ltGlfDirty()))).observe(el)}catch(e){}
  try{const mo=LTGB.mo||(LTGB.mo=new MutationObserver(()=>ltGlfDirty())),o={attributes:true,attributeFilter:['style','class','hidden']};mo.observe(el,o);
    for(let t=el.parentElement;t&&t!==document.body&&t!==document.documentElement;t=t.parentElement)if(!LTGB.seen.has(t)){LTGB.seen.add(t);mo.observe(t,o)}}catch(e){}}
/* one decision a frame: read every box again (pointer held, something moved, or the 250 ms read that glfSlow does in the same frame), or keep them all */
function ltGlfFresh(now){if(LTB2.fn!==now){LTB2.fn=now;LTB2.fresh=LTGB.held||performance.now()<=LTB2.until||now-GLF.slowT>250||!GLF.dock}return LTB2.fresh}
function ltGlfBox(el,now){if(ltB2Off('gb'))return glfShown(el)?el.getBoundingClientRect():null;
  ltGlfWatch(el);const c=LTGB.t.get(el);if(c&&!ltGlfFresh(now)){LTB2.gbHit++;return c.r}
  const r=glfShown(el)?el.getBoundingClientRect():null;LTB2.gbRead++;LTGB.t.set(el,{r});return r}
/* lane O's glfInfo keeps live computed styles, and glfTick reads their opacity and visibility each frame (a forced style update):
   between fresh frames a copy of those values is handed out instead */
{const _gi=glfInfo;glfInfo=function(el,n){if(ltB2Off('gb'))return _gi.apply(this,arguments);let q=el._ltI;
  if(!q||LTB2.fresh){const c=_gi.apply(this,arguments);q=el._ltI=Object.assign({},c,{cs:{visibility:c.cs.visibility,opacity:c.cs.opacity},tcs:c.tcs?{opacity:c.tcs.opacity}:null})}return q}}
/* the docked panels' corner radius (lane O's gs4Rad, a computed style read each frame by glfFlats): kept between fresh frames, at most 1 s */
{const _gr=gs4Rad,M=new Map();gs4Rad=function(id){if(ltB2Off('gb'))return _gr.apply(this,arguments);const n=performance.now(),c=M.get(id);if(c&&!LTB2.fresh&&n-c.t<1000)return c.v;const v=_gr.apply(this,arguments);M.set(id,{t:n,v});return v}}
/* the live fix's T+ box fade (lfT1Fade, run in an animation frame after the frame loop wrote to the page: a forced layout) now runs just after
   the frame is drawn, when the page's boxes are known; one frame later, and several calls in one frame become one */
{const _ft=lfT1Fade;let q=0;lfT1Fade=function(){if(ltB2Off('pf'))return _ft.apply(this,arguments);if(q)return;q=1;setTimeout(()=>{q=0;try{_ft()}catch(e){}},0)}}
{const D=()=>ltGlfDirty(),O={capture:true,passive:true};
  addEventListener('pointerdown',()=>{LTGB.held=true;D()},O);addEventListener('pointerup',()=>{LTGB.held=false;D()},O);addEventListener('pointercancel',()=>{LTGB.held=false;D()},O);
  addEventListener('keydown',D,O);addEventListener('keyup',D,O);addEventListener('resize',D);
  document.addEventListener('scroll',e=>{const t=e.target;if(t===document||t===document.documentElement||t===document.body||(t&&t.querySelector&&t.querySelector('.fwin,.pop,.sheet,#mixWin,.spov,.abxw,.pinw,#ctxm,#w9m,#lufsPop')))D()},O);
  for(const k of ['transitionrun','animationstart'])document.addEventListener(k,e=>{if(LTGB.seen.has(e.target))ltGlfDirty(1500)},O);
  for(const k of ['transitionend','transitioncancel','animationend','animationcancel'])document.addEventListener(k,e=>{if(LTGB.seen.has(e.target))ltGlfDirty(120)},O)}
/* finding E: 'other' by name. A name stack beside LTP's part stack; time in part 8 is summed per name in one-second buckets. */
LTP.ns=new Array(40).fill(null);LTP.o8=[];LTP.o8c=null;
function ltpO8(nm,dt){const n=performance.now();let b=LTP.o8c;if(!b||n-b.t>=1000){b=LTP.o8c={t:n,m:new Map()};LTP.o8.push(b);while(LTP.o8.length>40)LTP.o8.shift()}b.m.set(nm,(b.m.get(nm)||0)+dt)}
ltpIn=function(c){const n=performance.now();if(LTP.sp>0){const i=Math.min(LTP.sp-1,39),d=n-LTP.ts,t=LTP.st[i];LTP.acc[t]+=d;if(t===8)ltpO8(LTP.ns[i]||'untimed',d)}else if(!LTP.inR)LTP.o0=n;
  if(LTP.sp<39){LTP.st[LTP.sp]=c;LTP.ns[LTP.sp]=LTP.sp===0&&!LTP.inR?'from events and timers':null}LTP.sp++;LTP.ts=n;LTP.calls++}
ltpOut=function(){const n=performance.now();if(LTP.sp>0){LTP.sp--;const i=Math.min(LTP.sp,39),d=n-LTP.ts,t=LTP.st[i];LTP.acc[t]+=d;if(t===8)ltpO8(LTP.ns[i]||'untimed',d);if(LTP.sp===0&&!LTP.inR)LTP.outT+=n-LTP.o0}LTP.ts=n;LTP.calls++};
function ltpNm(nm){if(LTP.sp>0&&LTP.sp<=39)LTP.ns[LTP.sp-1]=nm}
/* names of the animation-frame callbacks (the H14 wrapper inside times them; this one only names them) */
{const r1=window.requestAnimationFrame;window.requestAnimationFrame=function(cb){if(typeof cb!=='function')return r1.call(window,cb);
  const nm=cb.name==='frame'?'frame loop (rest)':(cb.name||'unnamed')+' (own animation frame)';const f=function(t){ltpNm(nm);return cb(t)};try{Object.defineProperty(f,'name',{value:cb.name})}catch(e){}return r1.call(window,f)}}
/* the frame loop's own pieces, each under its name (part 8), and glfTick under glass (part 3) */
function ltpWN(f,cat,nm){if(typeof f!=='function'||f.__ltpN)return f;const g=function(){ltpIn(cat);ltpNm(nm);try{return f.apply(this,arguments)}finally{ltpOut()}};g.__ltpN=f;g.__ltp=f.__ltp||f;LTP.wrapped.push(nm);return g}
setTimeout(()=>{
  try{glfTick=ltpWN(glfTick,3,'glfTick')}catch(e){}
  try{if(drawAtom.__ltp&&!drawAtom.__ltpN)drawAtom=ltpWN(drawAtom.__ltp,8,'drawAtom')}catch(e){}
  try{if(hxTick.__ltp&&!hxTick.__ltpN)hxTick=ltpWN(hxTick.__ltp,8,'hxTick')}catch(e){}
  try{if(typeof lfMvTick==='function')lfMvTick=ltpWN(lfMvTick,8,'lfMvTick')}catch(e){}
  try{if(typeof uvPRun==='function')uvPRun=ltpWN(uvPRun,8,'uvPRun')}catch(e){}
  try{if(typeof ovReach==='function')ovReach=ltpWN(ovReach,8,'ovReach')}catch(e){}
  try{if(typeof tmFlag==='function')tmFlag=ltpWN(tmFlag,8,'tmFlag')}catch(e){}
  try{if(typeof dsT1Tick==='function')dsT1Tick=ltpWN(dsT1Tick,8,'dsT1Tick')}catch(e){}
  try{if(typeof paTick==='function')paTick=ltpWN(paTick,8,'paTick')}catch(e){}
  try{if(typeof modTick==='function')modTick=ltpWN(modTick,8,'modTick')}catch(e){}
  try{if(typeof refSync==='function')refSync=ltpWN(refSync,8,'refSync')}catch(e){}
  try{if(typeof lmPaint==='function')lmPaint=ltpWN(lmPaint,8,'lmPaint')}catch(e){}
  try{if(typeof fpsTrack==='function')fpsTrack=ltpWN(fpsTrack,8,'fpsTrack')}catch(e){}
  try{if(typeof szStep==='function')szStep=ltpWN(szStep,8,'szStep')}catch(e){}
  try{if(typeof cs2Tick==='function')cs2Tick=ltpWN(cs2Tick,8,'cs2Tick')}catch(e){}
  try{if(typeof s1MixTick==='function')s1MixTick=ltpWN(s1MixTick,8,'s1MixTick')}catch(e){}
  try{if(typeof w9PanTick==='function')w9PanTick=ltpWN(w9PanTick,8,'w9PanTick')}catch(e){}
  try{if(typeof lfTk==='function')lfTk=ltpWN(lfTk,8,'lfTk')}catch(e){}
  try{if(typeof NI_hrAfter==='function')NI_hrAfter=ltpWN(NI_hrAfter,8,'NI_hrAfter')}catch(e){}
  try{if(typeof fpsHint==='function')fpsHint=ltpWN(fpsHint,8,'fpsHint')}catch(e){}
},50);
/* the report: one line after 'other' with its biggest names */
{const _sc=ltpScreen;ltpScreen=function(t0,t1,hz){const o=_sc.apply(this,arguments);try{const K=o.K;if(K&&K.length>=5){const m=new Map();
    for(const b of LTP.o8)if(b.t>=t0-1000&&b.t<=t1)for(const[k,v] of b.m)m.set(k,(m.get(k)||0)+v);
    const top=[...m].sort((a,b)=>b[1]-a[1]).filter(x=>x[1]/K.length>=.005).slice(0,8);
    const i=o.L.findIndex(l=>/^  other\s/.test(l));if(top.length&&i>=0)o.L.splice(i+1,0,'    other, by name: '+top.map(([k,v])=>k+' '+ltpF(v/K.length,2)).join(' · '))}}catch(e){}return o}}
/* ===== end of lane J H15 B2 ===== */
