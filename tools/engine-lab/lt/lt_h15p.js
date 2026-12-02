/* ===== lane J, task LT H15 P (lane J): performance round 1, the piano roll's share. docs/backlog-log.md 'task LT H15' =====
   While the song plays, the frame loop called drawPR every frame and the whole piano roll was painted again (rows, grid, every
   note, keys, velocity lane, plus a layout read for the lane menu) only to move the green playhead (44 % of the scripts on the
   user's Mac with a busy clip open). Now the playhead is a thin overlay moved by transform, and the roll is painted again only when
   something it shows changed: its view, clip, notes (a cheap sum over them), a project change, any input, a resize, and at least
   twice a second as a safety net. Same look: same colour, width and place, clipped to the note area as before.
   Switch: UI.ltH15={pr:false} (the old paint every frame). */
var LTPH={ph:0,key:'',sig:0,gen:0,g0:-1,inp:0,t:0,el:null,vis:false,tf:'',w:0,gh:0,ox:0,oy:0,full:0,skip:0};
{const st=document.createElement('style');st.textContent='#ltPrPh{transition:none!important;animation:none!important}';document.head.appendChild(st)}
function ltPrOn(){const o=typeof UI!=='undefined'&&UI.ltH15;return!(o&&o.pr===false)}
for(const ev of['pointerdown','pointerup','keydown','keyup','wheel','resize'])addEventListener(ev,()=>{LTPH.inp=performance.now()},{passive:true,capture:true});
addEventListener('pointermove',e=>{if(e.buttons||(e.target&&e.target.closest&&e.target.closest('#pr')))LTPH.inp=performance.now()},{passive:true,capture:true});
try{new ResizeObserver(()=>{LTPH.inp=performance.now()}).observe(prc)}catch(e){}
{const o=changed;changed=function(){LTPH.gen++;return o.apply(this,arguments)}}
function ltPrSig(c){let a=c.notes.length;for(let i=0;i<c.notes.length;i++){const n=c.notes[i];a+=(i+1)*(n.s*7.31+n.l*13.7+n.p*.377+n.v*101.3+(n.sel?1e3:0)+(n.m?2e3:0))}
  if(PR.lane&&PR.lane!=='vel'){const L=c.cc&&c.cc[PR.lane];if(L){a+=L.length*.5;const q=L[L.length-1];if(q)a+=JSON.stringify(q).length}}return a}
function ltPrKey(c){return[PR.tid,PR.cid,PR.x,PR.y,PR.ppb,PR.rh,PR.scale,PR.root,PR.tool,PR.lane,PR.ghost,PR.ghostOff&&PR.ghostOff.size,PR.scrub,PR.chord,VELH,pd?pd.k:0,prc.width,prc.height,ZOOM,UI.ghostGrey,c.start,c.off,c.len].join('|')}
function ltPrHide(){if(LTPH.el&&LTPH.vis){LTPH.el.style.display='none';LTPH.vis=false}}
function ltPrPh(){if(!LTPH.ph||!PR.open||!play.on){ltPrHide();return}const o=prClip();if(!o){ltPrHide();return}const c=o.c,pb=curDisp()-c.start+c.off;
  if(pb<c.off||pb>c.off+c.len){ltPrHide();return}const x=KEYW+(pb-PR.x)*PR.ppb;if(x+1.5<=KEYW||x>=LTPH.w||LTPH.gh<=PRUL){ltPrHide();return}
  let el=LTPH.el;if(!el||!el.isConnected){el=LTPH.el=document.createElement('div');el.id='ltPrPh';el.style.cssText='position:absolute;left:0;top:0;width:1.5px;background:#3ecf8e;pointer-events:none;will-change:transform;display:none';prc.parentElement.appendChild(el);LTPH.vis=false;LTPH.tf='';LTPH.hh=''}
  /* clipped to the note area like the canvas line */const cl=Math.max(0,KEYW-x),wd=Math.min(1.5,LTPH.w-x)-cl;const hh=(LTPH.gh-PRUL)+'px',ws=wd.toFixed(3)+'px';if(LTPH.hh!==hh){el.style.height=hh;LTPH.hh=hh}if(el._w!==ws){el.style.width=ws;el._w=ws}
  const tf='translate3d('+(LTPH.ox+x+cl).toFixed(3)+'px,'+LTPH.oy+'px,0)';if(tf!==LTPH.tf){el.style.transform=tf;LTPH.tf=tf}if(!LTPH.vis){el.style.display='';LTPH.vis=true}}
{const ORIG=drawPR;drawPR=function(){
  if(!ltPrOn()){LTPH.ph=0;ltPrHide();return ORIG.apply(this,arguments)}LTPH.ph=1;
  if(PR.open&&play.on){const now=performance.now(),o=prClip();
    if(o&&now-LTPH.inp>300&&now-LTPH.t<500&&LTPH.gen===LTPH.g0&&ltPrKey(o.c)===LTPH.key&&ltPrSig(o.c)===LTPH.sig){LTPH.skip++;ltPrPh();return}}
  const r=ORIG.apply(this,arguments);LTPH.full++;
  if(PR.open){const o=prClip();if(o){LTPH.key=ltPrKey(o.c);LTPH.sig=ltPrSig(o.c);LTPH.g0=LTPH.gen;LTPH.t=performance.now();LTPH.ox=prc.offsetLeft;LTPH.oy=prc.offsetTop+PRUL}}
  ltPrPh();return r}}
setInterval(()=>{if(LTPH.vis&&(!play.on||!PR.open))ltPrHide()},100);
/* ===== end of lane J H15 P ===== */
