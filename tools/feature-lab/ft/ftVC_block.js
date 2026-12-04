/* v0.587 (task FT-F41): Sing to notes. Hum or sing a melody, a chord or a beatbox pattern into the piano roll.
   Research (docs/voice-to-notes-research.md): YIN pitch every 5 ms in a worklet (the Voice editor's own YIN, vxCore), a note starts after steady pitch (onset check), changes after a shorter
   hold, ends after a release hold (Essentia Pitch2Midi's guard times), notes are back-dated by the analysis delay so they land on the beat, optional snap to a key (as Dubler 2),
   chords from the sung root (diatonic), beatbox hits sorted by three features at the onset (zero crossings, high-frequency share, low-pass share) with a quick "train my sounds" step (as Dubler 2).
   The track's own instrument plays back live (headphones advised). Recording writes straight into the open clip while the transport runs. */
function ftvcWLF(){
 const V=vxCore();
 registerProcessor('al-vc',class extends AudioWorkletProcessor{
  constructor(){super();this.c={fmin:80,fmax:700,thr:.15};this.px=0;this.port.onmessage=e=>{Object.assign(this.c,e.data);this.setup()};this.setup()}
  setup(){const sr=sampleRate,D=V.mkDec(sr);this.D=D;this.q=D.q;this.sd=D.sd;this.maxL=Math.ceil(this.sd/this.c.fmin);this.minL=Math.max(2,Math.floor(this.sd/this.c.fmax));this.W=this.maxL;this.y=new Float32Array(4096);this.e=0;this.dc=0;this.k=0;
   this.d=new Float64Array(this.maxL+3);this.r=new Float64Array(this.maxL+3);this.o=[0,0];this.hop=Math.max(8,Math.round(this.sd*.005));this.ss=0;this.sdf=0;this.sl=0;this.zc=0;this.n=0;this.gd=V.lpDelay(sr,D)/sr}
  process(ins){const x=ins[0]&&ins[0][0];if(!x)return true;const D=this.D,q=this.q,M=4095;
   for(let i=0;i<x.length;i++){const s=x[i],z=V.decStep(D,s);this.ss+=s*s;const df=s-this.px;this.sdf+=df*df;this.sl+=z*z;if((s>=0)!==(this.px>=0))this.zc++;this.px=s;this.n++;
    if(this.k++%q===0){this.y[this.e&M]=z;this.e++;this.dc++;
     if(this.dc>=this.hop&&this.e>this.W+this.maxL+4){this.dc=0;V.yin(this.y,M,this.e,this.W,this.minL,this.maxL,this.d,this.r,this.c.thr,this.o);const lag=this.o[0],ap=this.o[1],f=lag>0?this.sd/lag:0,n=this.n||1,en=this.ss+1e-12;
      this.port.postMessage({t:currentTime+(i+1)/sampleRate,dl:this.gd+(this.W+this.maxL-(this.W+lag)/2)/this.sd,m:f>0?V.midiOf(f):0,ap:ap,db:10*Math.log10(this.ss/n+1e-12),zc:this.zc/n*sampleRate/48000,hf:this.sdf/en*Math.pow(sampleRate/48000,2),lf:this.sl/en});
      this.ss=0;this.sdf=0;this.sl=0;this.zc=0;this.n=0}}}
   return true}})}
const FTVCWL='(()=>{const vxCore='+vxCore.toString()+';('+ftvcWLF.toString()+')()})();';
const FTVC={el:null,open:false,on:false,rec:false,st:null,src:null,node:null,mute:null,held:new Map(),cand:null,cur:null,unv:0,trace:[],db:-90,raf:0,o:null,prevB:null,drum:{last:-1e9,pend:null,hist:[]},train:null,cal:null,msg:'',
 DEF:{mode:'notes',key:'free',root:9,scale:'minor',voice:'mid',resp:'balanced',gate:-48,minMs:60,relMs:80,quant:.25,oct:0,vel:true,chord:'auto',bass:false,takes:'add',tr:{}},
 VOICE:{low:[60,330],mid:[80,700],high:[130,1100]},RESP:{fast:[20,20,60],balanced:[40,30,80],steady:[70,50,120]},
 CH:{auto:null,maj:[0,4,7],min:[0,3,7],'7':[0,4,7,10],m7:[0,3,7,10],maj7:[0,4,7,11],sus2:[0,2,7],sus4:[0,5,7],power:[0,7,12],dim:[0,3,6]},
 DD:{kick:{zc:.04,hf:.02,lf:.98},snare:{zc:.33,hf:1.5,lf:.33},hat:{zc:.55,hf:2.7,lf:.02}}};
function ftvcCfg(){const u=UI.ftvc=UI.ftvc&&typeof UI.ftvc==='object'?UI.ftvc:{};for(const k in FTVC.DEF)if(u[k]==null)u[k]=Array.isArray(FTVC.DEF[k])?FTVC.DEF[k].slice():(typeof FTVC.DEF[k]==='object'?{}:FTVC.DEF[k]);return u}
function ftvcSave(){try{saveUI()}catch(e){}}
function ftvcKey(){const c=ftvcCfg();let k=null;if(c.key==='project'){try{k=FT_HOOKS.projectKey()}catch(e){}}else if(c.key==='custom')k={root:c.root,scale:c.scale};
 const sc=k&&SCALES[k.scale];return sc?{root:k.root|0,scale:k.scale,sc}:null}
function ftvcTrackDrum(o){return!!(o&&o.t.inst&&o.t.inst.preset==='drums')}
function ftvcPad(o,cls){const P=ensurePads(o.t.inst),ty={kick:['kick'],snare:['snare','clap','rim'],hat:['chat','ohat']}[cls];for(const t of ty){const i=P.findIndex(p=>p.type===t&&!p.mute);if(i>=0)return 36+i}return{kick:36,snare:38,hat:42}[cls]}
function ftvcChord(root,type,key){const c=FTVC.CH[type];if(c)return c.map(i=>root+i);
 let r=root;if(key){const rl=(((r-key.root)%12)+12)%12;if(key.sc.indexOf(rl)<0)r=VXC.snap(r,key.root,key.sc,0,0)}const sc=key?key.sc:[0,2,4,5,7,9,11],kr=key?key.root:r%12;
 const a=VXC.sstep(r,kr,sc,0),b=VXC.sstep(r,kr,sc,2),d=VXC.sstep(r,kr,sc,4);return[a,b,d]}
/* the clip being written and the beat of a frame */
function ftvcBeat(ago){return curDisp()-ago*S.bpm/60}
function ftvcLocal(o,b){return b-o.c.start+(o.c.off||0)}
function ftvcQ(x,q){return q>0?Math.round(x/q)*q:x}
function ftvcSound(p,v,key){const o=FTVC.o;if(!o||LIVE.has(key))return;try{const h=voiceOn(o.t,p,v);LIVE.set(key,{p,v,hs:[{t:o.t,h}],b:null})}catch(e){}}
function ftvcSilent(key){const L=LIVE.get(key);if(!L)return;LIVE.delete(key);for(const x of L.hs)try{x.h&&x.h.off()}catch(e){}}
function ftvcWrite(p,v,tf,key){if(!FTVC.rec||!play.on||play.counting)return;const o=FTVC.o,ago=Math.max(0,ctx.currentTime-tf),ab=ftvcBeat(ago),q=ftvcCfg().quant,s=ftvcQ(ftvcLocal(o,ab),q);
 if(s<(o.c.off||0)-1e-6||s>=(o.c.off||0)+o.c.len)return;const n={id:rid(),p,s:+s.toFixed(5),l:1/16,v:+v.toFixed(3)};o.c.notes.push(n);FTVC.held.set(key,{n,ab});}
function ftvcGrow(tf){const o=FTVC.o;if(!o||!FTVC.held.size)return;const ago=Math.max(0,ctx.currentTime-tf),e=ftvcLocal(o,ftvcBeat(ago));for(const h of FTVC.held.values())h.n.l=Math.max(1/16,e-h.n.s);dirty=true}
function ftvcClose(key,tf,drop){const h=FTVC.held.get(key);if(!h)return;FTVC.held.delete(key);const o=FTVC.o,ago=Math.max(0,ctx.currentTime-tf),e=ftvcLocal(o,ftvcBeat(ago)),q=ftvcCfg().quant,min=ftvcCfg().minMs/1000*S.bpm/60;
 let l=e-h.n.s;if(!drop&&l<min){o.c.notes=o.c.notes.filter(x=>x!==h.n);dirty=true;return}l=Math.max(1/16,ftvcQ(l,q>0?q:0));l=Math.min(l,(o.c.off||0)+o.c.len-h.n.s);h.n.l=+l.toFixed(5);dirty=true}
/* ---- notes and chords ---- */
function ftvcNoteOn(p,db,tf){const c=ftvcCfg(),v=c.vel?Math.max(.3,Math.min(1,(db+50)/40)):.85,shift=12*(c.oct|0);FTVC.cur={p,root:p,keys:[],tf};
 const ps=c.mode==='chords'?ftvcChord(p,c.chord,ftvcKey()):[p];if(c.mode==='chords'&&c.bass)ps.unshift(ps[0]-12);
 ps.forEach((x,i)=>{const key='vc:'+i;FTVC.cur.keys.push(key);ftvcSound(x+shift,v,key);ftvcWrite(x+shift,v,tf,key)})}
function ftvcNoteOff(tf){const C=FTVC.cur;if(!C)return;for(const k of C.keys){ftvcSilent(k);ftvcClose(k,tf)}FTVC.cur=null}
function ftvcTarget(m,prev){const c=ftvcCfg(),k=ftvcKey();let t=k?VXC.snap(m,k.root,k.sc,prev==null?0:prev,.2):Math.round(m);
 if(!k&&prev!=null&&Math.abs(m-prev)<.72)t=prev;return t}
function ftvcFrame(f){FTVC.db=f.db;const c=ftvcCfg(),tf=f.t-f.dl;FTVC.trace.push([tf,f.m>0&&f.ap<.25&&f.db>c.gate?f.m:0,f.db]);if(FTVC.trace.length>900)FTVC.trace.shift();
 if(FTVC.cal){FTVC.cal.push(f.db);if(FTVC.cal.length>=240){const a=FTVC.cal,m=a.reduce((x,y)=>x+y,0)/a.length;c.gate=Math.round(Math.max(-70,Math.min(-22,m+14)));FTVC.cal=null;ftvcSave();ftvcPaint();toast('Room noise measured. The gate is now at '+c.gate+' dB.')}}
 if(c.mode==='drums'){ftvcDrum(f,tf);return}
 const R=FTVC.RESP[c.resp]||FTVC.RESP.balanced,on=R[0]/5,ch=R[1]/5,rel=Math.max(R[2],c.relMs)/5,vo=f.m>0&&f.ap<.25&&f.db>c.gate;
 if(play.on&&FTVC.rec&&FTVC.prevB!=null){const b=ftvcBeat(Math.max(0,ctx.currentTime-tf));if(b<FTVC.prevB-.5){if(FTVC.cur){const C=FTVC.cur;ftvcNoteOff(FTVC.last||tf);FTVC.cand=null}}FTVC.prevB=b}else if(play.on)FTVC.prevB=ftvcBeat(Math.max(0,ctx.currentTime-tf));
 if(vo){FTVC.unv=0;FTVC.last=tf;const t=ftvcTarget(f.m,FTVC.cur?FTVC.cur.p:FTVC.cand&&FTVC.cand.p);
  if(!FTVC.cur){if(FTVC.cand&&FTVC.cand.p===t){FTVC.cand.n++;FTVC.cand.db=Math.max(FTVC.cand.db,f.db)}else FTVC.cand={p:t,n:1,tf,db:f.db};if(FTVC.cand.n>=on){ftvcNoteOn(t,FTVC.cand.db,FTVC.cand.tf);FTVC.cand=null;FTVC.peak=f.db;FTVC.dip=f.db}}
  else{FTVC.peak=Math.max(FTVC.peak==null?-90:FTVC.peak-.15,f.db);FTVC.dip=Math.min(FTVC.dip==null?f.db:FTVC.dip,f.db);
   if(t===FTVC.cur.p){FTVC.cand=null;if(FTVC.dip<FTVC.peak-8&&f.db>FTVC.dip+7&&(tf-FTVC.cur.tf)>.12){const p=FTVC.cur.p,db=f.db;ftvcNoteOff(tf);ftvcNoteOn(p,db,tf);FTVC.peak=f.db;FTVC.dip=f.db}}
   else{const need=Math.abs(t-FTVC.cur.p)%12===0?ch*2:ch;if(FTVC.cand&&FTVC.cand.p===t)FTVC.cand.n++;else FTVC.cand={p:t,n:1,tf,db:f.db};
    if(FTVC.cand.n>=need){const x=FTVC.cand;ftvcNoteOff(x.tf);ftvcNoteOn(x.p,f.db,x.tf);FTVC.cand=null;FTVC.peak=f.db;FTVC.dip=f.db}}}}
 else{FTVC.cand=null;if(FTVC.cur){FTVC.unv++;if(FTVC.unv>=rel){ftvcNoteOff(FTVC.last||tf);FTVC.peak=null;FTVC.dip=null}}}
 if(FTVC.cur&&FTVC.rec)ftvcGrow(FTVC.unv?FTVC.last:tf)}
/* ---- beatbox ---- */
function ftvcCls(F){const c=ftvcCfg(),T=c.tr||{},o=[];for(const k of['kick','snare','hat']){const r=T[k]||FTVC.DD[k],d=Math.pow((F.zc-r.zc)/.3,2)+Math.pow((F.hf-r.hf)/1.5,2)+Math.pow((F.lf-r.lf)/.9,2);o.push([d,k])}o.sort((a,b)=>a[0]-b[0]);return o[0][1]}
function ftvcDrum(f,tf){const c=ftvcCfg(),D=FTVC.drum,H=D.hist;H.push(f.db);if(H.length>6)H.shift();
 if(D.pend){const P=D.pend;P.f.push(f);if(P.f.length>=3){D.pend=null;const av=k=>P.f.reduce((s,x)=>s+x[k],0)/P.f.length,F={zc:av('zc'),hf:av('hf'),lf:av('lf')},pk=Math.max(...P.f.map(x=>x.db));ftvcHit(F,pk,P.tf)}return}
 if(f.db>c.gate&&H.length>=4&&f.db-H[H.length-4]>=9&&tf-D.last>.09){D.last=tf;D.pend={f:[f],tf}}}
function ftvcHit(F,pk,tf){const c=ftvcCfg(),o=FTVC.o;if(FTVC.train){const T=FTVC.train;T.s.push(F);if(T.s.length>=4){const av=k=>T.s.reduce((s,x)=>s+x[k],0)/T.s.length;c.tr[T.k]={zc:av('zc'),hf:av('hf'),lf:av('lf')};FTVC.train=null;ftvcSave();toast('Learned your '+T.k+'.')}ftvcPaint();return}
 const cls=ftvcCls(F),p=o?ftvcPad(o,cls):36,v=Math.max(.35,Math.min(1,(pk+45)/35)),key='vd:'+(FTVC.n=(FTVC.n||0)+1);FTVC.lastHit={cls,F,p};ftvcSound(p,v,key);setTimeout(()=>ftvcSilent(key),90);
 ftvcWrite(p,v,tf,key);const h=FTVC.held.get(key);if(h){FTVC.held.delete(key);h.n.l=.25;dirty=true}ftvcFlash(cls)}
function ftvcFlash(cls){FTVC.fl=cls;FTVC.flT=performance.now();ftvcPaint()}
/* ---- microphone and transport ---- */
async function ftvcStart(){if(FTVC.on)return true;const o=typeof prClip==='function'&&PR.open?prClip():null;if(!o){toast('Open a MIDI clip in the piano roll first.');return false}FTVC.o=o;
 try{ensureCtx();if(ctx.state!=='running')await ctx.resume();if(!ctx.audioWorklet)throw new Error('worklet');if(!ctx._ftvc){const u=URL.createObjectURL(new Blob([FTVCWL],{type:'application/javascript'}));ctx._ftvc=ctx.audioWorklet.addModule(u)}await ctx._ftvc;
  const st=await navigator.mediaDevices.getUserMedia(inCons());FTVC.st=st;const src=ctx.createMediaStreamSource(st),nd=new AudioWorkletNode(ctx,'al-vc',{numberOfInputs:1,numberOfOutputs:1,outputChannelCount:[1],channelCount:1,channelCountMode:'explicit'}),mu=ctx.createGain();mu.gain.value=0;src.connect(nd);nd.connect(mu);mu.connect(ctx.destination);
  FTVC.src=src;FTVC.node=nd;FTVC.mute=mu;nd.port.onmessage=e=>{try{ftvcFrame(e.data)}catch(err){}};ftvcCfgSend();FTVC.on=true}
 catch(e){FTVC.on=false;toast('The microphone could not be opened. Allow audio input for Fortuan 4:2:1 first.');ftvcPaint();return false}
 const c=ftvcCfg();if(ftvcTrackDrum(o)&&c.mode!=='drums'){c.mode='drums'}else if(!ftvcTrackDrum(o)&&c.mode==='drums'){c.mode='notes'}ftvcPaint();ftvcLoop();return true}
function ftvcCfgSend(){if(!FTVC.node)return;const c=ftvcCfg(),v=FTVC.VOICE[c.voice]||FTVC.VOICE.mid;FTVC.node.port.postMessage({fmin:v[0],fmax:v[1],thr:.15})}
function ftvcStop(){ftvcRecStop(true);if(FTVC.cur)ftvcNoteOff(FTVC.last||ctx.currentTime);for(const k of[...LIVE.keys()])if(/^v[cd]:/.test(k))ftvcSilent(k);
 try{FTVC.node&&FTVC.node.disconnect();FTVC.src&&FTVC.src.disconnect();FTVC.mute&&FTVC.mute.disconnect()}catch(e){}try{FTVC.st&&FTVC.st.getTracks().forEach(t=>t.stop())}catch(e){}
 FTVC.node=FTVC.src=FTVC.mute=FTVC.st=null;FTVC.on=false;FTVC.cand=null;FTVC.cur=null;FTVC.prevB=null;FTVC.trace=[];ftvcPaint()}
async function ftvcRec(){if(FTVC.rec){ftvcRecStop();return}const ok=await ftvcStart();if(!ok)return;const o=FTVC.o=prClip()||FTVC.o,c=ftvcCfg();if(!o)return;
 if(c.takes==='rep'){const a=o.c.off||0,b=a+o.c.len;pushUndo();o.c.notes=o.c.notes.filter(n=>n.s+n.l<=a||n.s>=b)}else pushUndo();
 FTVC.rec=true;FTVC.prevB=null;if(!play.on){pos=Math.max(0,o.c.start);toggle()}ftvcPaint()}
function ftvcRecStop(quiet){if(!FTVC.rec)return;const tf=FTVC.last||ctx.currentTime;if(FTVC.cur)ftvcNoteOff(tf);for(const k of[...FTVC.held.keys()])ftvcClose(k,tf);FTVC.rec=false;const o=FTVC.o;
 if(o){o.c.notes.sort((a,b)=>a.s-b.s||a.p-b.p);try{changed(false)}catch(e){}dirty=true;try{if(PR.open)drawPR()}catch(e){}}if(play.on&&!quiet)toggle();ftvcPaint()}
/* auto stop at the end of the clip */
function ftvcWatch(){if(FTVC.rec&&FTVC.o&&play.on&&!play.counting&&!S.loop){const e=FTVC.o.c.start+FTVC.o.c.len;if(curDisp()>=e)ftvcRecStop()}if(FTVC.rec&&!play.on&&!play.counting)ftvcRecStop(true)}
/* ---- the panel ---- */
function ftvcBuild(){if(FTVC.el)return FTVC.el;const st=document.createElement('style');st.textContent=`
.ftvc{position:fixed;z-index:46;width:340px;max-height:86vh;overflow:auto;display:flex;flex-direction:column;gap:9px;padding:10px 12px;background:var(--tm-panel,#121216);border:1px solid rgba(255,255,255,.13);border-radius:12px;box-shadow:0 18px 50px rgba(0,0,0,.55);color:var(--tm-ink,#ececf1);font:400 12px Inter,system-ui,sans-serif}
.ftvc[hidden]{display:none}.ftvc b{font-weight:600;font-size:13px}.ftvc .vh{display:flex;align-items:center;gap:8px}.ftvc .vh span{flex:0}.ftvc svg{width:16px;height:16px}
.ftvc .vr{display:flex;align-items:center;gap:8px}.ftvc .vr>span{width:74px;color:var(--tm-mut,#9f9fab)}.ftvc input[type=range]{flex:1;min-width:70px}.ftvc .vr small{width:44px;text-align:right}.ftvc select{min-height:24px;font-size:12px;flex:1.4}
.ftvc button{min-height:26px;padding:0 9px;font-size:12px;border-radius:6px;border:1px solid rgba(255,255,255,.12);background:transparent;color:inherit}.ftvc button.on{background:var(--tm-acc,#3ecf8e);color:#06140d;border-color:transparent}.ftvc button.rec.on{background:#ff5d5d;color:#fff}
.ftvc .seg{display:flex;gap:4px}.ftvc .seg button{flex:1}.ftvc .big{display:flex;gap:6px}.ftvc .big button{flex:1;min-height:30px;font-weight:600}.ftvc canvas{width:100%;height:84px;border-radius:8px;background:rgba(255,255,255,.04);display:block}
.ftvc .lv{height:5px;border-radius:3px;background:rgba(255,255,255,.08);overflow:hidden;flex:1}.ftvc .lv i{display:block;height:100%;width:0;background:var(--tm-acc,#3ecf8e)}.ftvc .hint{color:var(--tm-mut,#9f9fab);line-height:1.35}.ftvc details summary{cursor:pointer;color:var(--tm-mut,#9f9fab)}.ftvc details{display:flex;flex-direction:column;gap:8px}.ftvc .tr button.fl{outline:2px solid var(--tm-acc,#3ecf8e)}`;document.head.appendChild(st);
 const el=document.createElement('div');el.className='ftvc';el.hidden=true;el.setAttribute('role','dialog');el.setAttribute('aria-label','Sing to notes');
 const so=(a,cur)=>a.map(q=>`<option value="${q[0]}">${q[1]}</option>`).join('');
 el.innerHTML=`<div class="vh">${FTVC.ICON}<b>Sing to notes</b><span></span><div class="lv" title="How loud the microphone is. The line in the picture below is the pitch it hears."><i data-a="lv"></i></div><button data-a="x" title="Close (Esc)" aria-label="Close">✕</button></div>
<div class="seg" data-a="mode"><button data-v="notes" title="Hum or sing one note at a time. The synth of this track plays it live.">Notes</button><button data-v="chords" title="Sing the root note: the track plays and writes a whole chord on it.">Chords</button><button data-v="drums" title="Beatbox: kick, snare and hi-hat sounds play the drum pads of this track.">Drums</button></div>
<div class="big"><button data-a="listen" title="Turn the microphone on and hear the track's instrument follow your voice, without recording. Use headphones.">Listen</button><button data-a="rec" class="rec" title="Start the song (with the count-in and metronome you set) and write what you sing into this clip. Click again to stop.">● Record</button></div>
<canvas data-a="cv" width="640" height="168" aria-label="What the microphone hears"></canvas>
<div class="hint" data-a="hint"></div>
<details open><summary>Settings</summary>
<div class="vr"><span>Stay in key</span><select data-a="key" title="Free: every semitone. Project key: notes snap to the key of the project. Choose key: pick root and scale below."><option value="free">Free (any note)</option><option value="project">Project key</option><option value="custom">Choose key</option></select></div>
<div class="vr" data-r="keyc"><span>Key</span><select data-a="root" style="flex:1"><option value="0">C</option><option value="1">C#</option><option value="2">D</option><option value="3">D#</option><option value="4">E</option><option value="5">F</option><option value="6">F#</option><option value="7">G</option><option value="8">G#</option><option value="9">A</option><option value="10">A#</option><option value="11">B</option></select><select data-a="scale"><option value="major">major</option><option value="minor">minor</option><option value="harmonic minor">harmonic minor</option><option value="dorian">dorian</option><option value="minor pentatonic">minor pentatonic</option><option value="major pentatonic">major pentatonic</option></select></div>
<div class="vr" data-r="n"><span>Voice</span><select data-a="voice" title="Where your voice lives. A narrower range avoids octave mistakes."><option value="low">Low (bass, baritone)</option><option value="mid">Middle</option><option value="high">High (soprano, whistle)</option></select></div>
<div class="vr" data-r="n"><span>Response</span><select data-a="resp" title="Fast reacts sooner but may flicker. Steady ignores wobbles and short slips."><option value="fast">Fast</option><option value="balanced">Balanced</option><option value="steady">Steady</option></select></div>
<div class="vr" data-r="n"><span>Chord</span><select data-a="chord" title="Auto builds the triad that belongs to the key on the note you sing."><option value="auto">Auto (in the key)</option><option value="maj">Major</option><option value="min">Minor</option><option value="7">Seventh</option><option value="m7">Minor seventh</option><option value="maj7">Major seventh</option><option value="sus2">Sus2</option><option value="sus4">Sus4</option><option value="power">Power</option><option value="dim">Diminished</option></select></div>
<div class="vr"><span>Gate</span><input type="range" min="-70" max="-20" step="1" data-a="gate" title="Sounds quieter than this are ignored"><small data-a="gatev"></small><button data-a="cal" title="Stay quiet for two seconds: the gate is set just above the noise of your room">Measure</button></div>
<div class="vr"><span>Quantize</span><select data-a="quant" title="Where notes start and how long they are"><option value="0">Off</option><option value="0.125">1/32</option><option value="0.25">1/16</option><option value="0.5">1/8</option><option value="1">1/4</option></select></div>
<div class="vr" data-r="n"><span>Octave</span><select data-a="oct" title="Play and write the notes higher or lower than you sing"><option value="-2">2 lower</option><option value="-1">1 lower</option><option value="0">As sung</option><option value="1">1 higher</option><option value="2">2 higher</option></select></div>
<div class="vr" data-r="n"><span>Min length</span><input type="range" min="20" max="250" step="10" data-a="minMs" title="Shorter blips are thrown away"><small data-a="minv"></small></div>
<div class="vr" data-r="n"><span>Release</span><input type="range" min="30" max="300" step="10" data-a="relMs" title="How long a pause must last before the note ends"><small data-a="relv"></small></div>
<div class="vr"><span>Loudness</span><select data-a="vel" title="Louder singing writes harder notes"><option value="1">sets the velocity</option><option value="0">fixed velocity</option></select></div>
<div class="vr"><span>Takes</span><select data-a="takes" title="Add: new notes go beside the old ones. Replace: the clip's notes are cleared when you start."><option value="add">Add to the clip</option><option value="rep">Replace the clip's notes</option></select></div>
<div class="vr" data-r="n"><span>Chord bass</span><select data-a="bass" title="Adds the root one octave lower"><option value="0">off</option><option value="1">root an octave lower</option></select></div>
</details>
<div class="tr" data-r="d"><div class="hint">Make each sound four times to teach it (otherwise a standard guess is used):</div><div class="seg" style="margin-top:6px"><button data-a="tk" data-v="kick" title="Beatbox a kick four times">Teach kick</button><button data-a="tk" data-v="snare" title="Beatbox a snare four times">Teach snare</button><button data-a="tk" data-v="hat" title="Beatbox a hi-hat four times">Teach hat</button><button data-a="tr0" title="Back to the standard sounds">Reset</button></div></div>`;
 document.body.appendChild(el);FTVC.el=el;
 el.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;const a=b.dataset.a,c=ftvcCfg();
  if(a==='x'){ftvcClose2();return}if(a==='listen'){FTVC.on?ftvcStop():ftvcStart();return}if(a==='rec'){ftvcRec();return}
  if(a==='cal'){FTVC.cal=[];ftvcStart().then(ok=>{if(!ok)FTVC.cal=null;ftvcPaint()});return}
  if(a==='tk'){FTVC.train={k:b.dataset.v,s:[]};ftvcStart().then(ok=>{if(!ok)FTVC.train=null;ftvcPaint()});ftvcPaint();return}if(a==='tr0'){c.tr={};ftvcSave();ftvcPaint();return}
  if(b.parentElement.dataset.a==='mode'){c.mode=b.dataset.v;ftvcSave();ftvcPaint()}});
 el.addEventListener('input',e=>{const a=e.target.dataset.a,c=ftvcCfg();if(a==='gate'||a==='minMs'||a==='relMs'){c[a]=+e.target.value;ftvcSave();ftvcPaint()}});
 el.addEventListener('change',e=>{const a=e.target.dataset.a,c=ftvcCfg();if(!a)return;if(['key','scale','voice','resp','chord','takes'].includes(a))c[a]=e.target.value;else if(['root','oct'].includes(a))c[a]=+e.target.value;else if(a==='quant')c.quant=+e.target.value;else if(a==='vel')c.vel=e.target.value==='1';else if(a==='bass')c.bass=e.target.value==='1';else return;ftvcSave();if(a==='voice')ftvcCfgSend();ftvcPaint()});
 el.addEventListener('keydown',e=>{if(e.key==='Escape'){ftvcClose2();e.stopPropagation()}});return el}
FTVC.ICON='<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="5.7" y="1.5" width="4.6" height="8" rx="2.3"/><path d="M3.2 7.6a4.8 4.8 0 0 0 9.6 0M8 12.4v2.1M5.6 14.5h4.8"/></svg>';
const FTVCN=['C','C#','D','D#','E','F','F#','G','G#','A','A#','B'];
function ftvcPaint(){const el=FTVC.el;if(!el||el.hidden)return;const c=ftvcCfg(),q=s=>el.querySelector(s);
 for(const b of el.querySelectorAll('[data-a=mode] button'))b.classList.toggle('on',b.dataset.v===c.mode);
 q('[data-a=listen]').classList.toggle('on',FTVC.on);q('[data-a=listen]').textContent=FTVC.on?'Listening':'Listen';q('[data-a=rec]').classList.toggle('on',FTVC.rec);q('[data-a=rec]').textContent=FTVC.rec?'■ Stop':'● Record';
 const set=(a,v)=>{const x=q('[data-a='+a+']');if(x&&x.value!==String(v))x.value=v};set('key',c.key);set('root',c.root);set('scale',c.scale);set('voice',c.voice);set('resp',c.resp);set('chord',c.chord);set('gate',c.gate);set('quant',c.quant);set('oct',c.oct);set('minMs',c.minMs);set('relMs',c.relMs);set('vel',c.vel?'1':'0');set('takes',c.takes);set('bass',c.bass?'1':'0');
 q('[data-a=gatev]').textContent=c.gate+' dB';q('[data-a=minv]').textContent=c.minMs+' ms';q('[data-a=relv]').textContent=c.relMs+' ms';
 const d=c.mode==='drums',ch=c.mode==='chords';for(const r of el.querySelectorAll('[data-r]')){const k=r.dataset.r;let show=true;if(k==='n')show=!d&&(!r.querySelector('[data-a=chord],[data-a=bass]')||ch);if(k==='d')show=d;if(k==='keyc')show=c.key==='custom';r.style.display=show?'':'none'}
 q('[data-a=cal]').textContent=FTVC.cal?'Quiet…':'Measure';for(const b of el.querySelectorAll('[data-a=tk]')){const T=FTVC.train&&FTVC.train.k===b.dataset.v;b.classList.toggle('on',!!T);b.textContent=T?(FTVC.train.s.length+'/4'):'Teach '+b.dataset.v+(c.tr[b.dataset.v]?' ✓':'')}
 const o=FTVC.o||(typeof prClip==='function'&&PR.open?prClip():null);q('[data-a=hint]').textContent=FTVC.msg||(!FTVC.on?(d?'Press Listen, then beatbox: kick, snare and hi-hat sounds play the pads of this track.':'Press Listen, then hum or sing. Use headphones so the speakers do not feed back into the microphone.'):FTVC.rec?'Recording into '+(o?o.c.name||'the clip':'the clip')+'. Sing on the beat; notes are written as you go.':'Listening. Nothing is written until you press Record.')}
function ftvcDraw(){const el=FTVC.el;if(!el||el.hidden||!FTVC.on){FTVC.raf=0;return}FTVC.raf=requestAnimationFrame(ftvcDraw);const cv=el.querySelector('[data-a=cv]'),g=cv.getContext('2d'),w=cv.width,h=cv.height,c=ftvcCfg();g.clearRect(0,0,w,h);
 const now=ctx.currentTime,tr=FTVC.trace.filter(x=>x[0]>now-4);const ms=tr.map(x=>x[1]).filter(x=>x>0);let lo=45,hi=84;if(ms.length){lo=Math.min(lo,Math.floor(Math.min(...ms))-2);hi=Math.max(hi,Math.ceil(Math.max(...ms))+2)}if(hi-lo>40){const mid=(ms.length?ms[ms.length-1]:60);lo=Math.round(mid-20);hi=lo+40}
 const Y=m=>h-(m-lo)/(hi-lo)*h,k=ftvcKey();for(let m=lo;m<=hi;m++){const pc=(((m)%12)+12)%12,inK=!k||k.sc.indexOf((((m-k.root)%12)+12)%12)>=0;g.fillStyle=inK?(pc===0?'rgba(255,255,255,.10)':'rgba(255,255,255,.035)'):'rgba(0,0,0,.18)';g.fillRect(0,Y(m+.5),w,Math.max(1,Y(m-.5)-Y(m+.5)-1))}
 g.strokeStyle='#3ecf8e';g.lineWidth=3;g.lineJoin='round';let open=false;g.beginPath();for(const [t,m] of tr){const x=(t-(now-4))/4*w;if(m>0){const y=Y(m);open?g.lineTo(x,y):g.moveTo(x,y);open=true}else open=false}g.stroke();
 if(FTVC.cur){g.fillStyle='#fff';g.font='600 12px Inter,system-ui';const p=FTVC.cur.p;g.fillText(FTVCN[((p%12)+12)%12]+Math.floor(p/12-1),w-44,14)}
 if(c.mode==='drums'&&FTVC.fl&&performance.now()-FTVC.flT<260){g.fillStyle='#fff';g.font='700 18px Inter,system-ui';g.fillText(FTVC.fl.toUpperCase(),10,24)}
 const lv=el.querySelector('[data-a=lv]');lv.style.width=Math.max(0,Math.min(100,(FTVC.db+70)/60*100))+'%';ftvcWatch()}
function ftvcLoop(){if(!FTVC.raf&&FTVC.on&&FTVC.el&&!FTVC.el.hidden)FTVC.raf=requestAnimationFrame(ftvcDraw)}
function ftvcOpen(){const el=ftvcBuild(),b=document.getElementById('prVc'),r=b?b.getBoundingClientRect():{left:300,bottom:60},z=ZOOM||1;el.hidden=false;FTVC.open=true;el.style.left=Math.max(4,Math.min(r.left/z,innerWidth/z-350))+'px';el.style.top=(r.bottom/z+4)+'px';
 const o=typeof prClip==='function'&&PR.open?prClip():null;const c=ftvcCfg();if(o){FTVC.o=o;if(ftvcTrackDrum(o)&&c.mode!=='drums')c.mode='drums';else if(!ftvcTrackDrum(o)&&c.mode==='drums')c.mode='notes'}ftvcPaint();ftvcLoop();if(b)b.setAttribute('aria-expanded','true');return true}
function ftvcClose2(){if(FTVC.on)ftvcStop();if(FTVC.el)FTVC.el.hidden=true;FTVC.open=false;const b=document.getElementById('prVc');if(b)b.setAttribute('aria-expanded','false')}
{const g=document.getElementById('prNx')||document.getElementById('prGen')||document.getElementById('prNp')||document.getElementById('prGhost');if(g&&!document.getElementById('prVc')){const b=document.createElement('button');b.id='prVc';b.className='prsel';b.setAttribute('aria-haspopup','dialog');b.setAttribute('aria-expanded','false');b.setAttribute('aria-label','Sing to notes');
  b.title='Sing to notes: hum a melody or chord, or beatbox a rhythm, and it is written into this clip.';b.innerHTML=FTVC.ICON+'<span>Sing</span>';b.onclick=()=>{FTVC.open?ftvcClose2():ftvcOpen()};g.insertAdjacentElement('afterend',b)}}
FT_HOOKS.singToNotes={open:ftvcOpen,close:ftvcClose2,start:ftvcStart,stop:ftvcStop,record:ftvcRec,frame:ftvcFrame,state:FTVC,classify:ftvcCls,chord:ftvcChord};
