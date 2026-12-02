/* ===== task LT H15 K2 (lane J): the click on another track, part 2: the device panel's measurements read in one pass =====
   After a click on a clip of another track the device panel is rebuilt. Lane A's side headers (dsDev) and lane I's frame (dvPre, dvFrame) each
   measured one device, wrote its widths, then measured the next one: every measurement after a write forced a new style and layout pass.
   Now dsAll measures all devices first and writes after (the minimum width of the preset row, the slide-in width), dvFrameAll reads the
   widths dvPre and dvFrame need for every device before the first one is written, places the glass rails
   once at the end (all measured, then all written), and the device bar's fade check waits for the next frame.
   Same values as before (the devices' widths do not depend on each other). Switch: UI.ltH15.dk=false. */
window.LTDS={q:null,rq:null};
const LTK2={on(){return!(UI.ltH15&&UI.ltH15.dk===false)},n:{ds:0,dv:0,bar:0}};
{const _da=dsAll;dsAll=function(root){if(!LTK2.on()||LTDS.q)return _da.apply(this,arguments);const q=LTDS.q=[];try{_da.apply(this,arguments)}finally{LTDS.q=null}LTK2.n.ds++;
  const m=q.filter(x=>x.rd).map(x=>[x.S,x.rd()]);for(const[S,n]of m)if(n)S.style.minWidth=n+'px';
  const a=q.filter(x=>x.SA);if(a.length){const w=a.map(x=>x.SA.offsetWidth);a.forEach((x,i)=>x.SA.style.setProperty('--duw',w[i]+'px'));void a[0].SA.offsetWidth;for(const x of a)x.SA.classList.add('duin');setTimeout(()=>{for(const x of a)x.SA.classList.remove('duin')},220)}}}
{const _fa=dvFrameAll;dvFrameAll=function(t,fl){const root=LTK2.on()&&document.getElementById('fxin');
  if(root&&t){LTK2.n.dv++;for(const D of root.querySelectorAll(':scope>.dev.du.ds[data-d=inst],:scope>.dev.du.ds[data-d=fx]')){const Rs=D.querySelector(':scope>.dsr'),cv=new Map();
    for(const el of D.querySelectorAll(':scope>.devb>.dfv>canvas,:scope>.devb>.dfv>.pzc'))cv.set(el,el.offsetWidth);D._ltPre={w:D.offsetWidth,cv};D._ltDsr=Rs?Rs.offsetWidth:0}}
  const rq=root&&t&&!LTDS.rq?(LTDS.rq=new Set()):null;
  try{return _fa.apply(this,arguments)}finally{if(root)for(const D of root.querySelectorAll(':scope>.dev')){D._ltPre=null;D._ltDsr=-1}
    if(rq){LTDS.rq=null;const ms=[...rq].filter(D=>D.isConnected).map(D=>{try{return dvRailM(D)}catch(e){return null}});for(const m of ms)if(m)dvRailW(m)}}}}
function ltBarUpd(f){if(!LTK2.on())return f();LTK2.n.bar++;requestAnimationFrame(f)}
/* ===== end of lane J H15 K2 ===== */
