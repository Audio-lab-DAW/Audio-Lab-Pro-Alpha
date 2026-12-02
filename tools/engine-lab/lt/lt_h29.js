/* ===== task LT H29 (lane J): per-channel timing nudge in the mixer. docs/backlog-log.md 'task LT H29' =====
   Each channel can be nudged a number of milliseconds EARLY or LATE (t.ltNg, ms, negative = early, saved with the song, default 0).
   Late: an extra delay on that channel. Early: every other channel waits by the same amount (the song gets that much extra latency).
   The numbers go into the same per-track delay map as delay compensation (pdcMap), so the live graph (syncGraph, N.pdc), render ahead
   (it follows N.pdcV) and every render (renderMix: export, stems; bounces copy the nudge) use identical samples.
   - Sources (tracks nobody routes into) carry the whole nudge of their path: their own plus that of every group they go through.
   - Groups carry nothing themselves (their nudge is pushed into their members); returns can only be nudged later (their sound comes
     from the sends, which are taken after the nudge).
   - The early shift (the largest early nudge of a path) delays every source by the same amount, except a track you are playing live
     (lane J's played-track rule): it keeps only its own late nudge, so playing stays immediate.
   - Delay compensation off (UI.pdc===false): the nudges still apply, alone.
   - Freeze renders the track without its nudge (the frozen track keeps it); stems are rendered with it. */
const LTN={MAX:200,noBake:0,last:null};
function ltNgMs(t){const v=+((t&&t.ltNg)||0);return isFinite(v)?Math.max(-LTN.MAX,Math.min(LTN.MAX,Math.round(v*100)/100)):0}
function ltNgOwn(t){const v=ltNgMs(t);return t&&t.kind==='return'?Math.max(0,v):v}
/* the plan: {any, sh (samples, the early shift), x: Map id -> samples added to that track's delay} */
function ltNgPlan(sr,live){const TR=S.tracks,P={any:false,sh:0,x:new Map()};if(!TR.some(t=>ltNgMs(t)))return P;P.any=true;
  const recv=new Set();for(const t of TR){let d=null;try{d=mxDestT(t)}catch(e){}if(d)recv.add(d.id)}
  let LV=null;if(live&&UI.ltPdc!==false){try{const L=liveTracks();if(L&&L.length)LV=new Set(L.map(q=>q.id))}catch(e){LV=null}}
  const path=t=>{let s=0,x=t,n=0;const seen=new Set();while(x&&!seen.has(x.id)&&n++<64){seen.add(x.id);s+=x===t?ltNgOwn(x):(x.kind==='return'?0:ltNgMs(x));let d=null;try{d=mxDestT(x)}catch(e){}x=d}return s};
  const smp=ms=>Math.sign(ms)*Math.round(Math.abs(ms)*sr/1000);let sh=0;const src=[];
  for(const t of TR){if(t.kind==='group'||recv.has(t.id))continue;if(t.kind==='return'){P.x.set(t.id,Math.max(0,smp(path(t))));continue}
    const p=smp(path(t)),lv=!!(LV&&LV.has(t.id));src.push([t,p,lv]);if(!lv&&-p>sh)sh=-p}
  for(const[t,p,lv] of src)P.x.set(t.id,lv?Math.max(0,p):sh+p);
  P.sh=sh;return P}
/* the same map for every render: the live graph and full renders through pdcMap; one-track renders (stems, analysis) through ltNgOnly */
{const _pm=pdcMap;pdcMap=function(sr,live){const M=_pm.apply(this,arguments);try{const P=ltNgPlan(sr,live);if(live)LTN.last=P;if(P.any){
  for(const[id,x] of P.x)if(x>0)M.set(id,Math.min(Math.floor(sr*.99),(M.get(id)||0)+x));M.target=(M.target||0)+P.sh;M.ltNg=P}}catch(e){console.error('AudioLab timing nudge',e)}return M}}
function ltNgOnly(sr,only,fast){const M=new Map();M.target=0;if(fast||!only||LTN.noBake)return M;try{const P=ltNgPlan(sr,false);if(P.any){for(const[id,x] of P.x)if(x>0)M.set(id,Math.min(Math.floor(sr*.99),x));M.target=P.sh}}catch(e){}return M}
/* freeze keeps the nudge on the track: the frozen recording must not carry it too */
{const _tr=trackRender;trackRender=async function(){LTN.noBake++;try{return await _tr.apply(this,arguments)}finally{LTN.noBake--}}}

/* ---- setting it ---- */
function ltNgFmt(v){v=Math.round(v*100)/100;const a=Math.abs(v),s=a>=10||Number.isInteger(a)?String(Math.round(a*10)/10):a.toFixed(1);return v===0?'0':(v<0?'−':'+')+s}
function ltNgSet(t,v){if(!t)return;v=+v;if(!isFinite(v))return;v=Math.max(-LTN.MAX,Math.min(LTN.MAX,Math.round(v*100)/100));if(t.kind==='return'&&v<0)v=0;
  if(v===ltNgMs(t))return;pushUndo();if(v)t.ltNg=v;else delete t.ltNg;changed(false);try{if(typeof ltNgPaint==='function')ltNgPaint();mxLatPaint()}catch(e){}}
function ltNgStep(t,dir,big){if(!t)return;if(t.kind==='return'&&dir<0&&ltNgMs(t)<=0){toast('A return can only be nudged later: its sound comes from the sends.');return}ltNgSet(t,ltNgMs(t)+dir*(big?10:1))}
/* commands */
setTimeout(()=>{try{if(typeof SCA==='undefined'||typeof SCM==='undefined'||SCM.has('lt.nudgeLate'))return;const sel=()=>trkById(selT);
  const C=[['lt.nudgeEarly','Timing nudge: selected channel 1 ms earlier','the other channels wait; Shift in the mixer: 10 ms',()=>ltNgStep(sel(),-1)],
    ['lt.nudgeLate','Timing nudge: selected channel 1 ms later','an extra delay on this channel only',()=>ltNgStep(sel(),1)],
    ['lt.nudgeReset','Timing nudge: reset the selected channel','back in time (0 ms)',()=>ltNgSet(sel(),0)]];
  for(const[id,l,d,run] of C){SCA.push({id,g:'edit',l,d,ic:'M3 10h14M7 6l-4 4 4 4M13 6l4 4-4 4',run:()=>{const t=sel();if(!t){toast('Select a track first.');return}run();toast(t.name+': timing nudge '+(ltNgMs(t)?Math.abs(ltNgMs(t))+' ms '+(ltNgMs(t)<0?'early':'late'):'0 ms'))}});SCM.set(id,SCA[SCA.length-1])}}catch(e){}},0);
LT_HOOKS.nudge=function(t){t=typeof t==='string'?trkById(t):t;return{ms:ltNgMs(t),plan:LTN.last}};
/* ===== end of lane J H29 ===== */
