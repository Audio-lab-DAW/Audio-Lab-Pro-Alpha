/* v0.593 (task FT-F7a, lane I2): take lanes for notes. Loop recording on an instrument track keeps every pass as its own take lane,
   in lane J's take lanes (v0.434, t.tk, rows 'tk:<k>'): drag across a lane to comp that part, click a lane or its header to use all of it,
   Flatten, Hide/Show; Undo and saving as for audio takes. Recording again over the same loop adds the new passes as more lanes (the
   earlier takes stay). The comp is ordinary MIDI clips, so playback, export, freeze and 421Brain play it with no change.
   Data: t.tk = {id, midi:1, a, L, name, P:[{k, x0, x1, n:[{p,s,l,v,nex?}], cc:{key:[{b,v}]}}], comp:[{x0,x1,k}]}; s, b, x0, x1 in beats
   from the loop start a. Pass detection follows the heard position (a wrap is the playhead going back), so notes held over the wrap stay
   in the pass they started in. Only while recording with the loop on (a 20 ms timer, nothing while idle). UI.ftF7ov = true keeps the old
   way (every pass overdubbed into one take); command rec.midiTakes switches it, and the take lane menu shows it. */
const FTF7={on:false,pass:0,last:null,iv:0,a:0,L:0,k0:1,b0:0,key:new Map(),sup:false};
function ftF7Tick(){if(!FTF7.on||!play.on||play.counting)return;const b=curDisp();if(FTF7.last!=null&&b<FTF7.last-FTF7.L*.5)FTF7.pass++;FTF7.last=b}
function ftF7Begin(){FTF7.on=false;clearInterval(FTF7.iv);FTF7.key.clear();if(!REC.on||!S.loop||UI.ftF7ov)return;const a=loopA(),L=loopB()-a;if(!(L>1/16))return;
 const b0=(typeof LTPR==='object'&&LTPR.at!=null)?LTPR.at:REC.b0;FTF7.a=a;FTF7.L=L;FTF7.b0=b0;FTF7.k0=b0>a+1/64&&b0<a+L?0:1;FTF7.pass=FTF7.k0;FTF7.last=null;FTF7.on=true;FTF7.iv=setInterval(ftF7Tick,20)}
{const _rs=recStart;recStart=function(){const r=_rs.apply(this,arguments);try{ftF7Begin()}catch(e){console.warn('FT-F7a',e)}return r}}
{const _no=noteOn;noteOn=function(p,v,key){try{ftF7Tick()}catch(e){}const had=LIVE.has(key),r=_no.apply(this,arguments);try{if(FTF7.on&&!had&&LIVE.has(key)&&LIVE.get(key).b!=null)FTF7.key.set(key,FTF7.pass)}catch(e){}return r}}
{const _nf=noteOff;noteOff=function(key){let pk=null,len=null;try{if(FTF7.on&&REC.on){ftF7Tick();pk=FTF7.key.get(key);len=new Map();for(const[id,a]of REC.notes)len.set(id,a.length)}}catch(e){}
  const r=_nf.apply(this,arguments);
  try{if(len){for(const[id,a]of REC.notes){const n0=len.get(id)||0;for(let i=n0;i<a.length;i++)if(a[i].ftP==null&&pk!=null)a[i].ftP=pk}if(!LIVE.has(key))FTF7.key.delete(key)}}catch(e){}return r}}
{const _cc=ccLive;ccLive=function(k,v){try{ftF7Tick()}catch(e){}const r=_cc.apply(this,arguments);try{if(FTF7.on&&REC.on&&REC.cc&&REC.cc.length){const q=REC.cc[REC.cc.length-1];if(q.ftP==null)q.ftP=FTF7.pass}}catch(e){}return r}}
{const _t=toast;toast=function(m){if(FTF7.sup&&/^Nothing was recorded/.test(String(m)))return;return _t.apply(this,arguments)}}
/* the takes of one track from the recorded notes (pass-tagged), or null when fewer than two passes have notes */
function ftF7Lanes(t,ns,cc,endB,endP){const a=FTF7.a,L=FTF7.L,off=((UI.recOff||0)/1000+ltRecSec(t))*S.bpm/60,by=new Map();
 for(const n of ns){const k=n.ftP;if(!by.has(k))by.set(k,{n:[],cc:{}});by.get(k).n.push({p:n.p,s:Math.max(0,n.s-a-off),l:n.l,v:n.v,...(n.nex?{nex:n.nex}:{})})}
 for(const q of cc||[]){const B=by.get(q.ftP);if(!B)continue;(B.cc[q.k]=B.cc[q.k]||[]).push({b:Math.max(0,q.b-a),v:q.v})}
 const P=[];for(const k of[...by.keys()].sort((x,y)=>x-y)){const x0=k===0?Math.max(0,FTF7.b0-a):0,x1=k===endP?Math.min(L,Math.max(0,endB-a)):L;if(x1-x0<1/64)continue;
  const B=by.get(k);B.n=B.n.filter(n=>n.s>=x0-1e-9&&n.s<x1);if(B.n.length)P.push({k,x0,x1,n:B.n,cc:B.cc})}
 return P.length>=2?P:null}
/* put the lanes on the track: a new take set, or more lanes on the track's note takes over the same loop */
function ftF7Put(t,P){const a=FTF7.a,L=FTF7.L,T0=t.tk;let T;
 if(T0&&T0.midi&&Math.abs(T0.a-a)<1e-6&&Math.abs(T0.L-L)<1e-6){T=T0;let mk=Math.max(...T.P.map(p=>p.k));for(const p of P)p.k=++mk;T.P.push(...P)}
 else{if(T0){const old=T0.id;for(const c of t.clips)if(c.ltTk===old)delete c.ltTk}T={id:rid(),midi:1,a,L,name:t.name+' take',P,comp:[]};t.tk=T}
 const use=P.slice().reverse().find(p=>p.x0<=1e-9&&p.x1>=L-1e-9)||P[P.length-1];T.comp=[{x0:use.x0,x1:use.x1,k:use.k}];
 t.lanes=[...T.P.slice().reverse().map(p=>'tk:'+p.k),...(t.lanes||[]).filter(k=>!/^tk:/.test(k))];ltTkApply(t)}
{const _rp=recStop;recStop=async function(){if(!REC.on||!FTF7.on)return _rp.apply(this,arguments);
  let out=[];try{ftF7Tick();clearInterval(FTF7.iv);FTF7.on=false;const endB=play.on?curDisp():FTF7.last,endP=FTF7.pass,a=FTF7.a,b=a+FTF7.L,ids=[...REC.notes.keys()];let all=true;
   for(const id of ids){const t=S.tracks.find(x=>x.id===id),ns=REC.notes.get(id);if(!t||t.kind!=='inst'){all=false;continue}
    const tg=ns.filter(n=>n.ftP!=null&&n.s>=a-1e-9&&n.s<b-1e-9&&!(n.ftP===0&&n.s<FTF7.b0-1e-6)),P=tg.length?ftF7Lanes(t,tg,REC.cc,endB,endP):null;if(!P){all=false;continue}
    const rest=ns.filter(n=>!tg.includes(n));if(rest.length)REC.notes.set(id,rest);else REC.notes.delete(id);out.push({t,P})}
   if(out.length&&all&&REC.cc)REC.cc=REC.cc.filter(q=>q.ftP==null||q.b<a-1e-9||q.b>=b-1e-9)}catch(e){console.warn('FT-F7a',e);out=[]}
  FTF7.sup=out.length>0;let r;try{r=await _rp.apply(this,arguments)}finally{FTF7.sup=false}
  if(out.length){try{for(const o of out)ftF7Put(o.t,o.P);renderHeaders();changed(true);ltTkBump();const n=out.reduce((s,o)=>s+o.P.length,0);
   toast(`Recorded ${n} note takes${out.length>1?' on '+out.length+' tracks':''}: drag across a take lane to use that part, click a lane to use all of it.`,{track:out[0].t.id})}catch(e){console.warn('FT-F7a',e)}}
  return r}}
/* the comp of a note take: one MIDI clip per piece, notes cut at the piece's end */
{const _ap=ltTkApply;ltTkApply=function(t){const T=t&&t.tk;if(!T||!T.midi)return _ap.apply(this,arguments);
  const old=t.clips.filter(c=>c.ltTk===T.id),tp=old[0]||{},sel=old.some(c=>c.id===selC);t.clips=t.clips.filter(c=>c.ltTk!==T.id);let first=null;
  for(const s of T.comp){const ln=T.P.find(p=>p.k===s.k);if(!ln)continue;const notes=ln.n.filter(n=>n.s>=s.x0-1e-9&&n.s<s.x1-1e-9).map(n=>({id:rid(),p:n.p,s:n.s-s.x0,l:Math.max(1/64,Math.min(n.l,s.x1-n.s)),v:n.v,...(n.nex?{nex:JSON.parse(JSON.stringify(n.nex))}:{})}));
   const C=mkClip({start:T.a+s.x0,len:s.x1-s.x0,name:T.name.replace(/ take$/,'')+' · take '+ltTkNum(t,s.k),notes,ltTk:T.id,ltPass:s.k});
   const cc={};for(const k in ln.cc||{}){const v=ln.cc[k].filter(q=>q.b>=s.x0-1e-9&&q.b<s.x1).map(q=>({b:q.b-s.x0,v:q.v}));if(v.length)cc[k]=v}if(Object.keys(cc).length)C.cc=cc;
   if(tp.mute)C.mute=true;if(tp.color)C.color=tp.color;t.clips.push(C);if(!first)first=C}
  if(sel&&first)selC=first.id;changed(true);ltTkBump()}}
/* the notes of each note take in its lane row (drawn with the arrangement, nothing per frame) */
function ftF7Draw(g,w,h){for(let i=0;i<S.tracks.length;i++){const t=S.tracks[i],T=t.tk;if(!T||!T.midi||!t.lanes||HIDT.has(t))continue;let lo=127,hi=0;for(const p of T.P)for(const n of p.n){if(n.p<lo)lo=n.p;if(n.p>hi)hi=n.p}const rg=Math.max(6,hi-lo);
 t.lanes.forEach((key,j)=>{if(!/^tk:/.test(key))return;const top=AY+TRY[i]+V.th+j*LH-V.y;if(top>h||top+LH<AY)return;const ln=ltTkLane(t,key);if(!ln)return;const used=T.comp.filter(s=>s.k===ln.k);
  for(const pass of[0,1]){g.fillStyle=pass?'rgba(255,240,240,.92)':'rgba(200,200,210,.4)';for(const n of ln.n){const u=used.some(s=>n.s>=s.x0-1e-9&&n.s<s.x1-1e-9);if(u!==!!pass)continue;const x=X0+(T.a+n.s-V.x)*V.ppb;if(x>w)continue;const ww=Math.max(2,n.l*V.ppb);if(x+ww<X0)continue;
   const y=top+LH-5-((n.p-lo)/rg)*(LH-19);g.fillRect(Math.max(X0,x),Math.round(y),ww-Math.max(0,X0-x),2)}}})}}
{const _td=ltTkDraw;ltTkDraw=function(g,w,h){const r=_td.apply(this,arguments);try{ftF7Draw(g,w,h)}catch(e){}return r}}
function ftF7Mode(on){UI.ftF7ov=on==null?!UI.ftF7ov:!on;saveUI();toast(UI.ftF7ov?'Loop recording of notes: every pass goes into one take (overdub).':'Loop recording of notes: every pass becomes its own take lane.')}
/* the take lane menu of a note take shows the mode */
{const _om=openMenu;openMenu=function(cx,cy,items){try{if(Array.isArray(items)&&items[0]&&items[0].head&&/^Take \d+$/.test(items[0].head)&&items.some(x=>x&&x.label==='Use this whole take')&&!items.some(x=>x&&x.ftF7))
  items.push('-',{label:(UI.ftF7ov?'':'✓ ')+'Loop recording of notes: one take lane per pass',ftF7:1,act:()=>ftF7Mode()})}catch(e){}return _om.apply(this,arguments)}}
FT_HOOKS.takes={midi:t=>!!(t&&t.tk&&t.tk.midi),mode:()=>UI.ftF7ov?'overdub':'lanes',setMode:m=>ftF7Mode(m!=='overdub'),state:FTF7};
