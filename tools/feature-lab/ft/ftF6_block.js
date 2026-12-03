/* v0.564 (task FT-F6): crossfades and glue for audio clips. "Crossfade" on a clip (right-click, or the command Crossfade selected clips, clip.xfade) joins it to the next
   clip of its track: when the two touch or leave a small gap (up to one beat) the first clip's tail is lengthened into the gap and the overlap (default 60 ms, never more than a
   third of the shorter clip) is crossfaded; when the first clip has no more sound after its end the second clip's start is pulled earlier instead. Two clips that already overlap just get the
   fade lengths of the overlap. Shape: equal power (default) or linear. "Glue clips into one" (command clip.glue) renders the selected clips of one track (or the clip and the next one)
   with their gain, fades, envelopes and crossfades, effects left out, into one new audio clip; the gaps become silence. One undo step each. Hook FT_HOOKS.crossfade = {make, glue, next}. */
const FTX6={ms:60,shapes:{power:.5,linear:0}};
function ftX6Audio(c){return c&&!c.notes&&BUFS.has(c.buf)}
function ftX6Warp(c){return !!(c.warp&&c.warp.on)}
function ftX6Next(t,c){const e=c.start+c.len;let n=null;for(const k of t.clips){if(k===c||k.notes||k.mute||!ftX6Audio(k))continue;if(k.start+1e-4>=c.start&&k.start<=e+1+1e-4&&k.start+k.len>e+1e-4&&(!n||k.start<n.start))n=k}return n}
function ftX6Make(t,a,b,shape){if(!a||!b||a.notes||b.notes||!ftX6Audio(a)||!ftX6Audio(b)||a===b)return{ok:false,why:'Crossfades need two audio clips on one track.'};
  if(a.start>b.start){const x=a;a=b;b=x}const ae=a.start+a.len;let gap=b.start-ae;if(gap>1+1e-4)return{ok:false,why:'The clips are more than a beat apart.'};
  const k=FTX6.shapes[shape||'power'];let ov=Math.max(.02,FTX6.ms/1000*S.bpm/60);ov=Math.min(ov,Math.min(a.len,b.len)/3);
  pushUndo();
  if(gap>-1e-4){const need=gap+ov;let extA=0,extB=0;
    if(!ftX6Warp(a)){extA=Math.max(0,Math.min(need,fullBeats(a)-(a.off+a.len)))}
    if(extA<need-1e-6&&!ftX6Warp(b)){extB=Math.max(0,Math.min(need-extA,b.off))}
    if(extA+extB<need-1e-6){ov=Math.max(0,extA+extB-gap);if(ov<.02){UNDO.pop();return{ok:false,why:'There is no spare sound after the first clip or before the second to fade over.'}}}
    a.len+=extA;if(extB>0){b.start-=extB;b.off-=extB;b.len+=extB}}
  const nov=+(a.start+a.len-b.start).toFixed(5);if(nov<.0199){UNDO.pop();return{ok:false,why:'Nothing to fade over.'}}
  a.fo=nov;b.fi=nov;a.foc=k;b.fic=k;if(k===.5){a.xo=nov;b.xi=nov}else{delete a.xo;delete b.xi}/* the auto crossfade keeps equal power; another shape is the clip's own fade */changed(false);return{ok:true,beats:nov,a,b}}
function ftX6Sel(){const out=[];for(const t of S.tracks){for(const c of t.clips)if(c.notes?false:(c.id===selC||SELCS.has(c.id)))out.push({t,c})}return out}
function ftX6Cross(shape){const L=ftX6Sel();if(!L.length){toast('Select an audio clip first.');return false}let n=0,why='';
  const by=new Map();for(const x of L){if(!by.has(x.t))by.set(x.t,[]);by.get(x.t).push(x.c)}
  for(const [t,cs] of by){cs.sort((p,q)=>p.start-q.start);if(cs.length>1){for(let i=0;i<cs.length-1;i++){const r=ftX6Make(t,cs[i],cs[i+1],shape);if(r.ok)n++;else why=r.why}}else{const nx=ftX6Next(t,cs[0]);if(nx){const r=ftX6Make(t,cs[0],nx,shape);if(r.ok)n++;else why=r.why}else why='There is no clip after this one to crossfade with.'}}
  toast(n?`Crossfaded ${n} join${n>1?'s':''} (${shape==='linear'?'linear':'equal power'}). Undo goes back in one step.`:why||'Nothing to crossfade.');return n>0}
function ftX6Group(t,c){const L=ftX6Sel().filter(x=>x.t===t&&ftX6Audio(x.c)&&!x.c.mute).map(x=>x.c);if(L.length>1)return L.sort((p,q)=>p.start-q.start);const n=ftX6Next(t,c);return n?[c,n]:[c]}
let FTX6_BUSY=false;
async function ftX6Glue(t,cs){cs=(cs||[]).filter(ftX6Audio).sort((p,q)=>p.start-q.start);if(cs.length<2){toast('Select two or more audio clips on one track to glue.');return false}if(t.frz){toast('Unfreeze the track first.');return false}if(FTX6_BUSY){toast('Another glue is still rendering.');return false}
  FTX6_BUSY=true;let R;const keep=t.clips;try{toast('Gluing '+cs.length+' clips…');t.clips=cs;R=await trackRender(t,'pre')}catch(e){toast('Glue did not work ('+(e&&e.message||e)+'). Nothing was changed.');return false}finally{t.clips=keep;FTX6_BUSY=false}
  if(!R||!R.buf){toast('Nothing to glue.');return false}
  const sr=R.buf.sampleRate,s0=Math.max(0,Math.round(cs[0].start*60/S.bpm*sr)),e=Math.max(...cs.map(c=>c.start+c.len)),s1=Math.min(R.buf.length,Math.round(e*60/S.bpm*sr));if(s1-s0<64){toast('Nothing to glue.');return false}
  const nb=new AudioBuffer({numberOfChannels:R.buf.numberOfChannels,length:s1-s0,sampleRate:sr});for(let k=0;k<nb.numberOfChannels;k++)nb.copyToChannel(R.buf.getChannelData(k).subarray(s0,s1),k);
  const id=addBuf(nb);pushUndo();const first=cs[0],nc=mkClip({start:first.start,len:e-first.start,name:first.name.replace(/ \(glued\)$/,'')+' (glued)',buf:id,dur:nb.duration,gain:0,fi:0,fo:0});
  t.clips=t.clips.filter(c=>!cs.includes(c)).concat([nc]);SELCS.clear();selC=nc.id;changed(true);toast(`${cs.length} clips are one clip now. Undo splits them again.`);return true}
{const _cm=clipMenu;clipMenu=function(x,y,t,c){FTX6.menu=c&&!c.notes?{t,c}:null;try{return _cm.apply(this,arguments)}finally{FTX6.menu=null}}}
{const _om=openMenu;openMenu=function(cx,cy,items){const M=FTX6.menu;if(M&&Array.isArray(items)){FTX6.menu=null;try{const i=items.findIndex(o=>o&&o.label==='Remove fades');if(i>=0){const{t,c}=M,g=ftX6Group(t,c),nx=ftX6Next(t,c);
  items=items.slice(0,i+1).concat([{label:'Crossfade with next clip',sub:nx?'equal power, 60 ms; the first clip is lengthened into the gap':'no clip after this one',dis:!nx&&g.length<2,act:()=>{selC=c.id;ftX6Cross('power')}},
   {label:'Crossfade (linear)',dis:!nx&&g.length<2,act:()=>{selC=c.id;ftX6Cross('linear')}},
   {label:g.length>1?`Glue ${g.length} clips into one`:'Glue clips into one',sub:'renders the clips and their fades into one new clip',dis:g.length<2||!!t.frz,act:()=>ftX6Glue(t,g)}],items.slice(i+1))}}catch(e){console.error('AudioLab F6',e)}}return _om.call(this,cx,cy,items)}}
try{SCA.push({id:'clip.xfade',g:'edit',l:'Crossfade selected clips',d:'',ic:'M3 15C9 15 11 5 17 5M3 5c6 0 8 10 14 10',run:()=>ftX6Cross('power')});SCM.set('clip.xfade',SCA[SCA.length-1]);
  SCA.push({id:'clip.glue',g:'edit',l:'Glue selected clips into one',d:'',ic:'M3 6h6v8H3zM11 6h6v8h-6z',run:()=>{const L=ftX6Sel();if(!L.length){toast('Select audio clips first.');return true}const t=L[0].t;ftX6Glue(t,ftX6Group(t,L[0].c));return true}});SCM.set('clip.glue',SCA[SCA.length-1])}catch(e){}
FT_HOOKS.crossfade={make:(tid,aid,bid,shape)=>{const A=findClip(aid),B=findClip(bid);return A&&B&&A.t===B.t?ftX6Make(A.t,A.c,B.c,shape):{ok:false}},glue:(tid,ids)=>{const t=S.tracks.find(q=>q.id===tid);return t?ftX6Glue(t,t.clips.filter(c=>ids.includes(c.id))):false},next:(tid,cid)=>{const f=findClip(cid);const n=f&&ftX6Next(f.t,f.c);return n?n.id:null}};
