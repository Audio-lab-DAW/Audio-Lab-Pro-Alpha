"""Task LT-5a (lane J): render ahead, the window renderer and playback as buffers (L9). docs/latency-build.md
Tracks nobody plays are rendered by OfflineAudioContexts a few bars ahead of the playhead, with the exporter's own per-track build
(instrument, clip lines, devices, width, phase, trim, bass mono) and a pre-roll for the devices' state, and are played back as buffers
into the track's fader. The fader, pan, sends after the fader, meters and the master stay live; the played (selected, armed, monitored)
track stays live. The hand-over is sample exact: the live path is muted at the first rendered sample and then sleeps (the sleeping
tracks of v0.137 unplug it). Any change to a rendered track (notes, devices, tempo, width) gives it back to live from the next beat
the scheduler has not reached, and the renderer refills it. Off by default (UI.ltRa); the switch acts when Play starts; not while the
loop is on (LT-5b). Exports are not touched.
Edit script with unique, asserted anchors; safe to re-run. Needs LT-4.
Run from the repository root: python3 tools/engine-lab/lt/lt_5a.py"""
import os,sys
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../../..'))
def load(p):return open(os.path.join(ROOT,p),encoding='utf-8').read()
def save(p,s):open(os.path.join(ROOT,p),'w',encoding='utf-8').write(s)
def rep(s,a,b):
    n=s.count(a);assert n==1,(n,a[:90]);return s.replace(a,b)

s=load('index.html')
if 'task LT-5a (lane J)' in s:
    print('LT-5a already in index.html');sys.exit(0)
assert 'task LT-4 (lane J)' in s,'LT-4 first'
JS=r"""/* ===== lane J, task LT-5a (lane J): render ahead, the window renderer and playback as buffers (L9). docs/latency-build.md =====
   Tracks nobody plays are rendered offline a few bars ahead of the playhead (the exporter's per-track build with a pre-roll) and played
   back as buffers into their fader; fader, pan, sends after the fader, meters and the master stay live, the played track stays live.
   Hand-over at one sample: the live path is muted there, then sleeps (v0.137). A change to a rendered track gives it back to live from
   the first beat the scheduler has not reached yet, then it is refilled. UI.ltRa (off by default) is read when Play starts; not in a loop. */
const LTRA={on:false,ses:0,T:new Map(),busy:false,chk:0,WIN:32,st:{win:0,late:0,rel:0,err:0,ms:0}};
/* instruments whose windows join without a seam (tools/ui-tests/taskLT_5a.py): the same sound from the same block phase (BGFOK), sound ends
   with the notes (LTS_OK); Plant needs 64 beats of pre-roll. Kit, percussion, SFX and sampler hits are random: a hit across a seam would click. */
const LTRA_OK=new Set(['plant','acid','wtab','sbass','kick','vfm','saw','square','sub','bass','reese','pad','strings','pluck','keys']),LTRA_LONG=new Set(['plant']);
/* devices measured to give the same samples across a seam (the 46 device types on the Acid line, 28 Nov): the rest (reverbs with a random
   space, LFO devices such as Phaser, Chorus, Auto filter, Sidechain pump) leave the track live; Delay and Tape delay need 64 beats of pre-roll */
const LTRA_FX=new Set(['eq','comp','drive','filter','filter2','ott','spec','loud','limit','crush','gate','ftrot','mutil','tuner','imager','mband','trans','deess','conv','bdelay','measure','voice','delay','tdelay']),LTRA_FXL=new Set(['delay','tdelay']);
function ltRaOk(t){try{if(t.kind!=='inst'||!t.inst||!LTRA_OK.has(t.inst.preset))return false;
 if(t.id===selT||t.arm||t.rec||t.mon||t.fxByp||t.aw||(t.mods&&t.mods.length))return false;
 if(t.sendPre)for(const k in t.sendPre)if(t.sendPre[k]&&(t.sends||{})[k]>0)return false;
 const N=NODES.get(t.id);if(!N||N.mxh||mxDplSig(t))return false;if(!trkAudible(t,S.tracks.some(x=>x.solo)))return false;
 const ids=new Set(S.tracks.map(x=>x.id));for(const f of t.fx){if(!f.on)continue;if(!LTRA_FX.has(f.type)||f.type==='duck'||f.type==='chord'||f.type==='arp'||MIDIFX.has(f.type)||mxScOk(f))return false;const p=f.p||{};for(const k in p){const v=p[k];if(typeof v==='string'&&v!==t.id&&ids.has(v))return false}if(typeof f.sc==='string'||(p.sc&&p.sc.src))return false}
 if(ltSlpKeyed().has(t.id))return false;for(const c of t.clips)if(!c.mute&&!c.notes)return false;
 const A=S.pauto;if(A)for(const id in A){if(!A[id]||!A[id].length||/^t:[^:]+:(vol|pan)$/.test(id))continue;let o=null;try{o=paOwner(id)}catch(e){}if(o===t||(!o&&id.indexOf(t.id)>=0))return false}
 return true}catch(e){return false}}
const ltRaSig=t=>{try{return JSON.stringify([t.clips,t.fx,t.inst,t.width,t.phase,t.trim,t.bmono,S.bpm,tmapKey()])}catch(e){return Math.random()+''}};
const ltRaUt=t=>Math.pow(10,(t.trim||0)/20);
/* one window [s,e) of one track, exactly as the exporter builds it (renderMix with only=track), without fader, pan and master */
async function ltRaRender(t,s,e,sr){sr=sr||ctx.sampleRate;const long=LTRA_LONG.has(t.inst.preset)||t.fx.some(f=>f.on&&LTRA_FXL.has(f.type)),pre=s>0?Math.min(s,64,Math.max(long?64:10,mapPre(s))):0,bs=s>0?beatOf(Math.floor(secOf(s-pre)*sr/128)*128/sr):s,len=secSpan(bs,e)+.05;/* the pre-roll starts on the song's 128-sample block grid: every window places its notes on the same sub-sample and block phase */
 const oc=quietMeters(new OfflineAudioContext(2,Math.ceil(len*sr),sr));await wlLoad(oc);SIDE_B0=bs;
 const tin=oc.createGain();let prev=tin;for(const f of t.fx){if(!f.on)continue;const x=mkFxNode(oc,f.type);x.set(f.p);prev.connect(x.in);prev=x.out}
 prev=mxBmOff(oc,t,mxUtilOff(oc,t,prev));prev.connect(oc.destination);
 for(const c of t.clips){if(c.mute||!c.notes)continue;const cs=c.start,ce=cs+c.len;if(ce<=bs||cs>=e)continue;
  const bFrom=Math.max(0,bs-cs),t0=secSpan(bs,cs+bFrom),ch=clipChain(oc,c,bFrom,t0,tin,60/bpmAt(cs+bFrom),t.read!==false);
  if(t.inst&&!(BGF.tst&&BGF.tst(oc,t,c,tin,bs)))for(const n of ccSus(c,mfxNotes(t,c.notes))){if(n.m||n.s<c.off||n.s>=c.off+c.len)continue;const nb=cs+n.s-c.off;if(nb<bs||nb>=e)continue;PVCH=ch;try{synthB(oc,t.inst,ch.in,n.p,secSpan(bs,nb),secSpan(nb,nb+Math.min(n.l,c.off+c.len-n.s)),n.v,c,n.s,60/bpmAt(nb))}finally{PVCH=null}}}
 const buf=await oc.startRendering();return{buf,skip:ltRaFr(s,sr)-Math.round(secOf(bs)*sr)}}
const ltRaFr=(b,sr)=>Math.round(secOf(b)*sr);
/* give a track back to live from beat r (r is never before what the scheduler has reached) */
function ltRaRel(t,r){const st=LTRA.T.get(t.id);if(!st||st.end!=null)return;LTRA.st.rel++;const N=NODES.get(t.id);
 if(st.hb==null||r<=st.hb+1e-9){st.end=st.hb==null?-1:st.hb;for(const q of st.q){try{q.src.stop()}catch(e){}}st.q=[];if(N&&st.hb!=null){const g=N.ut.out.gain;g.cancelScheduledValues(ctx.currentTime);g.setValueAtTime(ltRaUt(t),ctx.currentTime)}}
 else{st.end=r;const T=st.F(r)/ctx.sampleRate;for(const q of st.q){try{if(q.s>=r-1e-9)q.src.stop();else if(q.e>r+1e-9)q.src.stop(T)}catch(e){}}st.q=st.q.filter(q=>q.s<r-1e-9);
  if(N){const g=N.ut.out.gain,now=ctx.currentTime,H=st.F(st.hb)/ctx.sampleRate;g.cancelScheduledValues(now);if(H>now){g.setValueAtTime(ltRaUt(t),now);g.setValueAtTime(0,H)}else g.setValueAtTime(0,now);g.setValueAtTime(ltRaUt(t),T)}}
 st.done=true;try{slpTick(true)}catch(e){}}
function ltRaDrop(){for(const[id,st] of LTRA.T){for(const q of st.q){try{q.src.stop()}catch(e){}}const N=NODES.get(id),t=trkById(id);if(N&&t&&st.hb!=null&&ctx){const g=N.ut.out.gain;g.cancelScheduledValues(0);g.setValueAtTime(ltRaUt(t),ctx.currentTime)}}LTRA.T.clear()}
/* the renderer: one window at a time (Chromium renders every offline context on one thread), the track furthest behind first */
async function ltRaPump(){if(LTRA.busy||!LTRA.on||!play.on||!ctx)return;const ses=LTRA.ses,sr=ctx.sampleRate;
 for(const[id,st] of LTRA.T)if(st.end!=null&&play.sched>st.end+1e-6&&!st.q.length)LTRA.T.delete(id);
 const b=curBeat(),spb=60/S.bpm,ahead=b+Math.max(LTRA.WIN*1.5,8/spb);
 if(LTRA.chk||++LTRA.tk%4===0){LTRA.chk=0;for(const[id,st] of LTRA.T){if(st.end!=null)continue;const t=trkById(id),N=NODES.get(id);if(!t||!N||!ltRaOk(t)||ltRaSig(t)!==st.sig||N.pdcV!==st.pdcV||N.sig!==st.nsig)t?ltRaRel(t,play.sched):LTRA.T.delete(id)}}
 let pick=null,s=0;for(const t of S.tracks){const st=LTRA.T.get(t.id);if(st){if(st.end!=null||st.next>=ahead)continue;if(!pick||st.next-b<s-b){pick=t;s=st.next}continue}
  if((LTRA.give.get(t.id)||0)>=5||!ltRaOk(t))continue;const s0=Math.ceil((beatOf(secOf(b)+2.5+laSec()+2*LTRA.st.ms/1000)+1e-6)/4)*4;if(!pick||s0<s){pick=t;s=s0}}
 if(!pick)return;const t=pick,e=s+LTRA.WIN;let st=LTRA.T.get(t.id);LTRA.busy=true;const t0=performance.now();let r;
 try{r=await ltRaRender(t,s,e,sr)}catch(err){LTRA.st.err++;LTRA.give.set(t.id,9);console.warn('AudioLab render ahead',t.name,err);return}finally{LTRA.busy=false;LTRA.st.ms=performance.now()-t0}
 if(ses!==LTRA.ses||!play.on||!ctx||ctx.sampleRate!==sr)return;const N=NODES.get(t.id);if(!N)return;st=LTRA.T.get(t.id);
 const o0=Math.round((play.t0-secOf(play.b0)+N.pdcV)*sr),F=(st&&st.F)||(b=>o0+ltRaFr(b,sr)),f0=F(s),f1=F(e);
 if(!st){if(s<play.sched+1e-6||f0/sr<ctx.currentTime+laSec()+.08||!ltRaOk(t)){LTRA.st.late++;LTRA.give.set(t.id,(LTRA.give.get(t.id)||0)+1);return}
  st={id:t.id,hb:s,next:s,end:null,q:[],F,sig:ltRaSig(t),pdcV:N.pdcV,nsig:N.sig,done:false};LTRA.T.set(t.id,st);N.ltSt=st;
  const g=N.ut.out.gain;g.cancelScheduledValues(ctx.currentTime);g.setValueAtTime(ltRaUt(t),ctx.currentTime);g.setValueAtTime(0,f0/sr)}
 else if(st.end!=null||st.next!==s||st.sig!==ltRaSig(t))return;
 else if(f0/sr<ctx.currentTime+.02){LTRA.st.late++;ltRaRel(t,Math.max(play.sched,s));return}
 if(!N.ltRa){N.ltRa=ctx.createGain();N.ltRa.connect(N.vol)}
 const src=ctx.createBufferSource();src.buffer=r.buf;src.connect(N.ltRa);src.start(f0/sr,r.skip/sr,(f1-f0)/sr);const q={s,e,src};st.q.push(q);
 src.onended=()=>{const k=st.q.indexOf(q);if(k>=0)st.q.splice(k,1);try{src.disconnect()}catch(x){}};st.next=e;LTRA.st.win++;setTimeout(()=>{try{ltRaPump()}catch(x){}},0)}
LTRA.tk=0;LTRA.give=new Map();
setInterval(()=>{try{ltRaPump()}catch(e){}},250);
/* the scheduler skips a rendered track's notes between its hand-over and the beat it is given back */
{const _s=schedule;schedule=function(from,to,first){if(!LTRA.T.size)return _s.apply(this,arguments);
  if(play.only){const st=LTRA.T.get(play.only.id);if(st&&st.end==null)ltRaRel(play.only,from)}
  for(const[id,st] of LTRA.T)if(st.end==null&&st.hb!=null&&to>st.next-1e-9){const t=trkById(id);if(t)ltRaRel(t,Math.max(from,st.next))}
  const cut=new Set();for(const st of LTRA.T.values()){if(st.hb==null)continue;for(const x of[st.hb,st.end])if(x!=null&&x>from+1e-9&&x<to-1e-9)cut.add(x)}
  const P=[from,...[...cut].sort((a,b)=>a-b),to];let res;
  for(let i=0;i<P.length-1;i++){const a=P[i],z=P[i+1],hid=[];
   for(const[id,st] of LTRA.T){if(st.hb==null||a<st.hb-1e-9)continue;const en=st.end!=null?st.end:Infinity;if(a>=en-1e-9)continue;const t=trkById(id);if(t){hid.push([t,t.clips]);t.clips=[]}}
   try{res=_s.call(this,a,z,i===0?first:false)}finally{for(const[t,c] of hid)t.clips=c}}
  return res}}
/* a rendered track sleeps after its hand-over (its live path is muted from that sample on) */
{const _n=slpNeed;slpNeed=function(t,b){const st=LTRA.T.get(t.id);if(st&&!st.done&&st.hb!=null&&b>=st.hb+.5)return false;return _n.apply(this,arguments)}}
/* the ring check of v0.201 reads the track's output, where the rendered sound now plays: a handed-over track counts as quiet */
{const _p=slzPeak;slzPeak=function(N){const st=N&&N.ltSt;if(st&&!st.done&&st.hb!=null&&play.on&&LTRA.T.get(st.id)===st&&curBeat()>=st.hb+.5)return 0;return _p.apply(this,arguments)}}
{const _st=start;start=function(){ltRaDrop();LTRA.ses++;LTRA.give.clear();LTRA.on=UI.ltRa===true&&!S.loop&&typeof OfflineAudioContext==='function';return _st.apply(this,arguments)}}
{const _sp=stop;stop=function(){const r=_sp.apply(this,arguments);LTRA.ses++;LTRA.on=false;ltRaDrop();return r}}
{const _c=changed;changed=function(){LTRA.chk=1;return _c.apply(this,arguments)}}
LT_HOOKS.renderAhead=on=>{if(on!=null){UI.ltRa=!!on;try{saveUI()}catch(e){}}return{on:UI.ltRa===true,active:LTRA.on,tracks:[...LTRA.T].filter(([,s])=>s.end==null&&s.hb!=null).map(([id])=>id),...LTRA.st}};
/* ===== end of lane J LT-5a ===== */
"""
s=rep(s,"/* ===== end of lane J LT-4 ===== */\n","/* ===== end of lane J LT-4 ===== */\n"+JS)
save('index.html',s)
print('LT-5a applied')
