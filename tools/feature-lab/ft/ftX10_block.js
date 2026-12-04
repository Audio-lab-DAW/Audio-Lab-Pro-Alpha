/* v0.628 (task FT-X10): group stems with their share of the returns. One checkbox in the Export page, under the safety limiter (Stems by group, off by default, kept out of the way).
   With it on, "Export stems" makes one file for each group (a group, the tracks inside it and the tracks that send their output into it) and one for each track outside any group,
   instead of one file per track. Each stem is the real mix with every other track silenced and every return left on, so a return carries only the sends of that stem's tracks:
   the reverb and delay of the drums sit in the drums stem. With linear returns the stems add up to the mix; a compressor on a return or the master reacts to what it hears, so the
   sum can differ a little (export-info.txt says so). Done with a temporary solo during the render (your own solos are put back afterwards). Names ftx10*, FTX10, hook FT_HOOKS.groupStems. UI.ftX10 = on or off. */
const FTX10={};
function ftx10Top(t){let c=t,n=0;while(n++<12){const p=typeof mxDestT==='function'?mxDestT(c):grpOf(c);if(!p||p===c||p.kind==='return')break;c=p}return c}
function ftx10Units(){const U=new Map();
  for(const t of S.tracks){if(t.kind==='return')continue;const top=ftx10Top(t);let u=U.get(top.id);if(!u){u={top,ids:new Set(),label:top.name,aud:false};U.set(top.id,u)}u.ids.add(t.id);if(trkAudible(t,false)&&t.clips.some(c=>!c.mute))u.aud=true}
  return[...U.values()].filter(u=>u.aud)}
function ftx10Jobs(){return ftx10Units().map(u=>({t:null,g:u,label:u.label}))}
function ftx10On(){const e=document.getElementById('exStG');return!!(e&&e.checked)}
/* runs fn with the stem's tracks soloed; every solo flag is put back at the end, also after an error */
async function ftx10With(J,fn){if(!J||!J.g)return fn();const old=S.tracks.map(t=>[t,t.solo]);try{for(const t of S.tracks)t.solo=J.g.ids.has(t.id);return await fn()}finally{for(const[t,v]of old)t.solo=v}}
{const e=document.getElementById('exStG');if(e){e.checked=UI.ftX10===true;e.addEventListener('change',()=>{UI.ftX10=e.checked;saveUI()})}}
try{SCA.push({id:'export.groupStems',g:'project',l:'Export stems by group…',d:'one stem file for each group, with its tracks and their share of the returns',ic:'M3 5h6v4H3zM11 5h6v4h-6zM3 12h14v4H3z',run:()=>{try{if(typeof openSettings==='function')openSettings('export')}catch(e){}}});SCM.set('export.groupStems',SCA[SCA.length-1])}catch(e){}
FT_HOOKS.groupStems={units:ftx10Units,jobs:ftx10Jobs,on:ftx10On,run:ftx10With};
