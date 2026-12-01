/* ===== lane J, task LT H26 (lane J): two buffers, switched by what you do (the user's yes, 1 Dec). docs/latency-build.md =====
   The played, armed and monitored tracks are the LIVE path at the Playing buffer; every other track plays from render-ahead windows (the
   PLAYBACK path, rendered seconds ahead on the offline thread). In the browser a buffer is fixed when the audio engine starts, so: while
   stopped, as soon as something can be played (a track armed, the computer keyboard on, a MIDI input connected) the engine runs at the
   Playing buffer and stays there through Play (no restart while playing, ever); the arrangement is rendered ahead automatically (not in
   a loop yet). A track goes live at once when a key or MIDI note reaches it (no restart: its rendered window fades out over 12 ms where
   the scheduler takes over) and back to the playback path after 4 s without notes (sample-exact hand-over). Nobody can play: the
   Playback buffer (the Buffer size setting) runs everything. Auto: 128, after dropouts 256, after more the next Play uses the Playback
   buffer; a clean minute of playing steps back down, applied at Stop. Exports untouched. LT_HOOKS.twoBuf() reports the state. */
const LT2={v:'H26',runs:0,runsLast:0,late0:0,lateLast:0,pbA:128,heavyA:false,up:false,down:false,clean:0,last:new Map(),QUIET:4000,FADE:.012,forced:false,back:0,fades:0};
const ltPbAuto=()=>UI.ltPlayBuf==null||+UI.ltPlayBuf===-1;
ltPB=function(){if(!UI.lat4)return 0;if(ltPbAuto())return LT2.pbA;const v=+UI.ltPlayBuf;return v===128||v===256?v:0};
function ltMidiIn(){try{for(const d of CTL.devs.values())if(d&&d.inp)return true}catch(e){}return false}
function ltCanPlay(){let n=0;try{n=liveTracks().length}catch(e){}return n>0||ltMidiIn()}
ltWant=function(){if(LT.forceMix)return'mix';if(play.on||LT.rsPlay)return LT.heavy?'mix':LT.cur;const pb=ltPB();if(!pb)return'mix';if(LT.heavy){let n=0;try{n=liveTracks().length}catch(e){}return n?'play':'mix'}return ltCanPlay()?'play':'mix'};
/* a track is on the live path while a key of it is held, or for 4 s after its last note */
function ltLiveNow(t){const now=performance.now(),l=LT2.last.get(t.id);if(l!=null&&now-l<LT2.QUIET)return true;try{for(const L of LIVE.values())for(const x of L.hs||[])if(x.t===t)return true}catch(e){}return false}
{const _ok=ltRaOk;ltRaOk=function(t){if(!LT2.forced||t.id!==selT)return _ok.call(this,t);if(ltLiveNow(t))return false;const s=selT;try{selT=null;return _ok.call(this,t)}finally{selT=s}}}
/* give a rendered track back: the window fades out over 12 ms where the live path takes over (no click); now=true also opens the live path at once (a key) */
{const _rel=ltRaRel;ltRaRel=function(t,r,now){const st=LTRA.T.get(t.id),N=NODES.get(t.id),qs=st?st.q.slice():[],cross=!!(st&&st.end==null&&st.hb!=null&&r>st.hb+1e-9&&ctx);const T=cross?st.F(r)/ctx.sampleRate:0;
  const res=_rel.apply(this,arguments);
  try{if(cross&&N&&N.ltRa){const F=LT2.FADE;for(const q of qs)if(q.s<r-1e-9&&q.e>r+1e-9){try{const w=ctx.createGain();w.gain.setValueAtTime(1,T);w.gain.linearRampToValueAtTime(0,T+F);
      q.src.disconnect();q.src.connect(w);w.connect(N.ltRa);q.src.stop(T+F);q.src.addEventListener('ended',()=>{try{w.disconnect()}catch(e){}});LT2.fades++}catch(e){}}}
   if(now&&N&&ctx){const g=N.ut.out.gain,c=ctx.currentTime;g.cancelScheduledValues(c);g.setValueAtTime(ltRaUt(t),c);LT2.back++}}catch(e){}
  return res}}
{const _n=noteOn;noteOn=function(p,v,key){try{if(!LIVE.has(key)){const now=performance.now();for(const t of liveTracks()){LT2.last.set(t.id,now);const st=LTRA.T.get(t.id);if(st&&st.end==null&&play.on)ltRaRel(t,Math.max(play.sched,st.hb!=null?st.hb:play.sched),true)}}}catch(e){}return _n.apply(this,arguments)}}
/* render ahead runs by itself while the engine is at the Playing buffer (the arrangement is the playback path) */
{const _st=start;start=function(){const r=_st.apply(this,arguments);LT2.forced=false;LT2.runs=0;LT2.late0=LTRA.st.late;
  if(!LTRA.on&&ltPB()&&LT.cur==='play'&&!S.loop&&typeof OfflineAudioContext==='function'){LTRA.on=true;LT2.forced=true}return r}}
{const _sp=stop;stop=function(){const was=play.on;if(was){LT2.runsLast=LT2.runs;LT2.lateLast=LTRA.st.late-LT2.late0}const r=_sp.apply(this,arguments);LT2.forced=false;if(was)setTimeout(ltTwoStep,300);return r}}
/* while playing: dropouts at the Playing buffer are counted and never restart the engine; Auto moves at Stop */
ltTick=function(){if(!play.on||!ctx)return;const now=performance.now(),tot=URS.total,dt=CPU.dropT,drop=tot!==LT.tot||dt!==LT.dropT;LT.tot=tot;LT.dropT=dt;
 const ab=UI.abuf||256;if(ab!==LT.abuf){if(ab>LT.abuf&&LT.abuf){LT.stepT=now;LT.down=false;LT.clean=0;if(now-LT.downT<120000)LT.need=Math.min(480000,LT.need*2)}LT.abuf=ab}
 if(LT.cur==='play'){if(drop){LT2.runs++;LT2.clean=0;LT2.down=false;if(ltPbAuto())LT2.up=true;else LT.heavy=true;try{URS.n=0}catch(e){}return}
  LT2.clean+=1000;if(ltPbAuto()&&LT2.pbA>128&&LT2.clean>=60000)LT2.down=true;return}
 if(drop){LT.clean=0;LT2.clean=0;return}LT.clean+=1000;if(ltPbAuto()&&LT2.heavyA){LT2.clean+=1000;if(LT2.clean>=60000)LT2.down=true}if(UI.buf===-1&&ab>256&&LT.clean>=LT.need&&now-LT.stepT>=60000)LT.down=true};
function ltTwoStep(){if(play.on||!ltPbAuto())return;let msg='';
 if(LT2.up){LT2.up=false;LT2.down=false;LT2.clean=0;if(LT2.pbA<256){LT2.pbA=256;msg='The live path ran out while the song played, so the automatic Playing buffer went up to 256 samples. It comes back down after a clean minute.'}
  else if(!LT2.heavyA){LT2.heavyA=true;LT.heavy=true;msg='The live path ran out at 256 samples too, so the next Play uses the Playback buffer; your notes use 256 samples while the song is stopped.'}}
 else if(LT2.down){LT2.down=false;LT2.clean=0;if(LT2.heavyA){LT2.heavyA=false;LT.heavy=false;msg='A clean minute of playing: the Playing buffer is used during Play again.'}else if(LT2.pbA>128){LT2.pbA=128;msg='A clean minute of playing, so the automatic Playing buffer came back down to 128 samples.'}}
 if(msg){try{toast(msg)}catch(e){}try{ltTwoPaint()}catch(e){}ltSoon(500)}}
/* the numbers: real latencies now */
function ltMs(n){return n/(ctx?ctx.sampleRate:(UI.sr||48000))*1000}
LT_HOOKS.twoBuf=()=>{const out=ctx?(ctx.outputLatency||0)*1000:0,real=ctx?((ctx.baseLatency||0)+(ctx.outputLatency||0))*1000:null,pb=ltPB(),pbk=UI.buf===-1?(UI.abuf||256):(UI.buf||256);
 const ra=LTRA.T?[...LTRA.T.values()].filter(s=>s.end==null&&s.hb!=null).length:0;
 return{cur:LT.cur,playing:!!play.on,playBuf:pb,playbackBuf:pbk,auto:ltPbAuto(),autoStep:LT2.heavyA?'playback':LT2.pbA,live_ms:pb?(LT.cur==='play'&&real!=null?real:ltMs(pb)+out):(LT.cur==='mix'&&real!=null?real:ltMs(pbk)+out),
  playback_ms:LT.cur==='mix'&&real!=null?real:ltMs(pbk)+out,rendered:ra,forced:LT2.forced,liveRuns:play.on?LT2.runs:LT2.runsLast,late:play.on?LTRA.st.late-LT2.late0:LT2.lateLast,back:LT2.back,canPlay:ltCanPlay(),loop:!!S.loop}};
function ltTwoLine(){const s=LT_HOOKS.twoBuf(),f=x=>Math.round(x)+' ms';let a;
 if(!s.playBuf)a='One buffer: '+f(s.playback_ms)+' for everything (Playing buffer is off)';
 else if(s.cur==='play')a='Live '+f(s.live_ms)+' · Playback '+(s.playing?(s.loop?'live too (render ahead skips loops)':s.rendered+' tracks rendered ahead'):f(s.playback_ms)+' when nobody plays');
 else a='Playback '+f(s.playback_ms)+' · Live '+f(s.live_ms)+' once a track is armed, the keyboard is on or a MIDI input is connected';
 const n=[];if(s.liveRuns)n.push('the live path ran out '+s.liveRuns+(s.liveRuns===1?' time':' times')+(s.playing?'':' in the last Play'));if(s.late)n.push(s.late+' rendered '+(s.late===1?'window was':'windows were')+' late (played live)');
 return a+(n.length?' — '+n.join(', '):'')}
function ltTwoPaint(){const e=document.getElementById('ltTwoLine');if(e&&e.offsetParent){const t=ltTwoLine();if(e.textContent!==t)e.textContent=t}
 const m=document.getElementById('ltPbMs');if(m){const pb=ltPB();m.textContent=pb?Math.round(ltMs(pb)*10)/10+' ms':'off'}
 const k=document.getElementById('ltPkMs');if(k){const v=UI.buf===-1?(UI.abuf||256):(UI.buf||0);k.textContent=v?Math.round(ltMs(v)*10)/10+' ms':'browser'}}
/* Settings, Audio: two rows plus the line (lane B places them for good through LT_HOOKS.audioRows) */
{const W='Buffer size and Playback buffer are one setting: the buffer the arrangement uses when nobody plays. While you play (a track armed, the keyboard on, a MIDI input connected) the Playing buffer wins for your notes and the arrangement is rendered ahead.';
 const r0=LT_ROWS.find(r=>r.id==='playBuf');if(r0){r0.l='Playing buffer (keyboard and MIDI)';r0.d='-1';r0.h='The small buffer for the notes you play. Auto: 128 samples, 256 after dropouts, back after a clean minute. While the song plays, the other tracks are rendered ahead so the small buffer holds.'}
 const R={"id":"playbackBuf","l":"Playback buffer (arrangement)","pg":"audio","b":"Audio driver","sc":"app","k":"UI.buf","c":"#ltPkSel","t":"select","d":"-1","h":W,"w":"playback buffer arrangement mixing buffer two buffers dual latency"};
 try{LT_ROWS.push(R);for(const x of[r0,R])if(x){if(STX.has(x.id)){Object.assign(STX.get(x.id),x)}else{STT.push(x);STX.set(x.id,x)}}}catch(e){}
 const ps=document.getElementById('ltPbSel'),bs=document.getElementById('bufSel');
 if(ps&&!ps.querySelector('option[value="-1"]')){const o=document.createElement('option');o.value='-1';o.textContent='Auto (recommended): 128, more after dropouts';ps.prepend(o);ps.value=ltPbAuto()?'-1':String(ltPB()||0);
  const row=ps.closest('.cprow'),sp=row&&row.querySelector('span');if(sp)sp.textContent='Playing buffer (keyboard and MIDI)';if(row)row.title=r0?r0.h:'';
  const _oc=ps.onchange;ps.onchange=()=>{UI.ltPlayBuf=+ps.value;LT2.pbA=128;LT2.heavyA=false;LT.heavy=false;try{saveUI()}catch(e){}ltTwoPaint();if(ctx&&!play.on)ltSoon(50)};
  const ms=document.createElement('small');ms.id='ltPbMs';ms.style.cssText='opacity:.7;margin-left:6px;white-space:nowrap';ps.after(ms);
  if(bs&&row){const b=document.createElement('div');b.className='cprow';b.title=W;b.innerHTML='<span>Playback buffer (arrangement)</span><select id="ltPkSel"></select><small id="ltPkMs" style="opacity:.7;margin-left:6px;white-space:nowrap"></small>';
   const k=b.querySelector('select');k.innerHTML=bs.innerHTML;k.value=bs.value;k.onchange=()=>{bs.value=k.value;bs.dispatchEvent(new Event('change'));ltTwoPaint()};bs.addEventListener('change',()=>{k.value=bs.value;ltTwoPaint()});
   const brow=bs.closest('.cprow');if(brow)brow.title=W;
   const ln=document.createElement('div');ln.id='ltTwoLine';ln.className='cprow';ln.style.cssText='opacity:.8;font-size:.92em';row.after(b,ln)}}
 setInterval(()=>{try{ltTwoPaint()}catch(e){}},1000);try{ltTwoPaint()}catch(e){}}
/* a MIDI input appearing or leaving counts as something that can be played: re-check the buffer while stopped */
{let mi=null;setInterval(()=>{const m=ltMidiIn();if(mi!==null&&m!==mi&&ctx&&!play.on)ltSoon(600);mi=m},2000)}
/* ===== end of lane J H26 ===== */
