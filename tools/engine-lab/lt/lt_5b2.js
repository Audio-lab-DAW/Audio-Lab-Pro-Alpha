/* ===== lane J, task LT H26 (LT-5b part 2): render ahead with Loop on, so the two buffers also work while looping. docs/latency-build.md =====
   With Loop on, render ahead works on the played time unrolled: pass 0 is the song up to the loop end, then the loop [A,B) again and again
   (ltSecU / ltBeatU: unrolled beats <-> seconds since song 0 on pass 0). Windows, hand-over and give-back beats (st.hb, st.next, st.end, q.s, q.e)
   are unrolled beats; the scheduler's song beats are turned into them by its own mapping (ltU: play.t0, play.b0), and back (ltSongS).
   A window is rendered as the sound would play: the notes of each pass at their unrolled time, so the tail of a pass rings into the next
   (notes, delays, compressors), exactly as live. Placed on one frame grid from Play (LTRA.lp.R0), so pass joins have no sample gap.
   A track stays live while looping when a note crosses the loop start (live picks it up at every round) or a device of it is automated.
   Moving or switching the loop while playing gives every rendered track back to live at the scheduler's beat (ltLpOff) for the rest of that play.
   Without Loop, every function here is the old path (identity). Exports never use render ahead: they are unchanged. */
function ltSecU(u){const p=LTRA.lp;if(!p||u<p.B)return secOf(u);const k=Math.floor((u-p.B)/p.L),r=u-p.B-k*p.L;return p.sB+k*p.Ls+secOf(p.A+r)-p.sA}
function ltBeatU(x){const p=LTRA.lp;if(!p||x<p.sB)return beatOf(x);const k=Math.floor((x-p.sB)/p.Ls),r=x-p.sB-k*p.Ls;return p.B+k*p.L+beatOf(p.sA+r)-p.A}
/* song beat of the scheduler's current mapping -> unrolled beat, and back */
function ltU(b){const p=LTRA.lp;if(!p)return b;return ltBeatU(play.t0-secOf(play.b0)+secOf(b)-p.R0)}
function ltSongS(u){const p=LTRA.lp;if(!p)return u;return beatOf(ltSecU(u)+p.R0-play.t0+secOf(play.b0))}
function ltUNow(){const p=LTRA.lp;return p&&ctx?ltBeatU(ctx.currentTime-p.R0):curBeat()}
/* null: not looping (the old path); false: a loop render ahead cannot follow (shorter than a beat, Play at or past the loop end) */
function ltLpMake(){if(!S.loop||play.past)return null;const A=loopA(),B=loopB(),L=B-A;if(!(L>=1-1e-9)||play.b0>=B-1e-6)return false;const sA=secOf(A),sB=secOf(B);return{A,B,L,sA,sB,Ls:sB-sA,R0:play.t0-secOf(play.b0)}}
function ltLpTrkOk(t){const P=ltRaPa(t);if(P&&P.length)return false;const A=LTRA.lp.A;
 for(const c of t.clips){if(c.mute||!c.notes||c.start>=A||c.start+c.len<=A)continue;for(const n of c.notes){if(n.m||n.s<c.off||n.s>=c.off+c.len)continue;const nb=c.start+n.s-c.off,ne=nb+Math.min(n.l,c.off+c.len-n.s);if(nb<A-1e-6&&ne>A+1e-6)return false}}
 return true}
/* the unrolled range [bs,e) as pieces of song: {u: unrolled start, a..z: song beats} */
function ltLpSegs(bs,e){const p=LTRA.lp,G=[];let u=bs;if(u<p.B){const z=Math.min(e,p.B);if(z>u)G.push({u,a:u,z});u=p.B}
 while(u<e-1e-9){const k=Math.floor((u-p.B)/p.L+1e-9),ps=p.B+k*p.L,pe=ps+p.L,z=Math.min(e,pe);if(z>u+1e-9)G.push({u,a:p.A+(u-ps),z:p.A+(z-ps)});u=pe}return G}
/* one window [s,e) of unrolled beats, built as ltRaRender builds it (same chain, same 128-sample grid of the unrolled time) */
async function ltLpRender(t,s,e,sr){const p=LTRA.lp,long=LTRA_LONG.has(t.inst.preset)||t.fx.some(f=>f.on&&LTRA_FXL.has(f.type)),sg=u=>u<p.B?u:p.A+(u-p.B)-Math.floor((u-p.B)/p.L)*p.L,
  pre=s>0?Math.min(s,64,Math.max(long?64:10,mapPre(sg(s)))):0,bs=s>0?ltBeatU(Math.floor(ltSecU(s-pre)*sr/128)*128/sr):s,S0=ltSecU(bs),len=ltSecU(e)-S0+.05;
 const oc=quietMeters(new OfflineAudioContext(2,Math.ceil(len*sr),sr));await wlLoad(oc);SIDE_B0=sg(bs);
 const tin=oc.createGain();let prev=tin;for(const f of t.fx){if(!f.on)continue;const x=mkFxNode(oc,f.type);x.set(f.p);prev.connect(x.in);prev=x.out}
 prev=mxBmOff(oc,t,mxUtilOff(oc,t,prev));prev.connect(oc.destination);
 for(const g of ltLpSegs(bs,e)){const off=ltSecU(g.u)-S0-secOf(g.a);/* render time of song beat x in this piece: off + secOf(x) */
  for(const c of t.clips){if(c.mute||!c.notes)continue;const cs=c.start,ce=cs+c.len;if(ce<=g.a||cs>=g.z)continue;
   const bFrom=Math.max(0,g.a-cs),ch=clipChain(oc,c,bFrom,off+secOf(cs+bFrom),tin,60/bpmAt(cs+bFrom),t.read!==false);
   for(const n of ccSus(c,mfxNotes(t,c.notes))){if(n.m||n.s<c.off||n.s>=c.off+c.len)continue;const nb=cs+n.s-c.off;if(nb<g.a-1e-9||nb>=g.z-1e-9)continue;PVCH=ch;try{synthB(oc,t.inst,ch.in,n.p,off+secOf(nb),secSpan(nb,nb+Math.min(n.l,c.off+c.len-n.s)),n.v,c,n.s,60/bpmAt(nb))}finally{PVCH=null}}}}
 const buf=await oc.startRendering();return{buf,skip:Math.round(ltSecU(s)*sr)-Math.round(S0*sr)}}
/* the loop moved or was switched while playing: every rendered track back to live at the scheduler's beat, render ahead off until the next Play */
function ltLpOff(){const r=ltU(play.sched);for(const[id,st] of[...LTRA.T]){const t=trkById(id);if(t&&st.end==null)try{ltRaRel(t,r)}catch(e){}}LTRA.T.clear();LTRA.ses++;LTRA.on=false;LTRA.lp=null;LTRA.st.lpOff=(LTRA.st.lpOff||0)+1}
{const _ls=loopSync;loopSync=function(){try{if(play.on&&ctx&&play.la!=null&&(LTRA.on||LTRA.T.size)&&(loopA()!==play.la||loopB()!==play.lb||!!S.loop!==play.lo))ltLpOff()}catch(e){}return _ls.apply(this,arguments)}}
{const _st=start;start=function(){const r=_st.apply(this,arguments);try{const lp=ltLpMake();LTRA.lp=lp||null;if(lp===false){LTRA.on=false;LT2.forced=false}}catch(e){LTRA.lp=null;LTRA.on=false}return r}}
LT_HOOKS.renderAheadLoop=()=>({loop:!!LTRA.lp,lp:LTRA.lp?{A:LTRA.lp.A,B:LTRA.lp.B}:null,now:play.on?ltUNow():null,off:LTRA.st.lpOff||0});
/* ===== end of lane J LT-5b part 2 ===== */
