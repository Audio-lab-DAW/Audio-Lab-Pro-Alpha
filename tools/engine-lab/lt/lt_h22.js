/* ===== lane J, task LT H22 part 2: audio recording done right (the user, 30 Nov 2026 17:56) =====
   Audio takes are recorded in the audio thread (worklet al-lt-rec) instead of MediaRecorder: every sample carries its audio-clock
   frame, so a take is placed at the beat that was heard (output and input latency and delay compensation taken off, or Settings'
   recording latency offset), it goes on until Stop (loop passes included: one take, the clip plays the last full pass and keeps the
   others in its audio), and it survives an engine restart (a new piece on the new engine, joined into the same take).
   The take is drawn while it records: its waveform is appended column by column into small tiles (no redraw of what is drawn), and
   the arrangement repaints only when the take grew a pixel. An automatic engine restart while recording waits until Stop. */
const LTR_WL="registerProcessor('al-lt-rec',class extends AudioWorkletProcessor{constructor(){super();this.on=false;this.N=2048;this.mk();this.k=0;this.f=0;this.nx=-1;"+
 "this.port.onmessage=e=>{const m=e.data;if(m==='go')this.on=true;else if(m==='end'){this.flush();this.on=false;this.port.postMessage({end:1})}}}"+
 "mk(){this.a=[new Float32Array(this.N),new Float32Array(this.N)]}"+
 "flush(){if(!this.k)return;const d=[this.a[0].slice(0,this.k),this.a[1].slice(0,this.k)];this.port.postMessage({f:this.f,d},[d[0].buffer,d[1].buffer]);this.k=0}"+
 "process(I){if(!this.on)return true;const x=I[0];if(!x||!x.length)return true;const A=x[0],B=x[1]||x[0],L=A.length;if(this.k&&currentFrame!==this.nx)this.flush();"+
 "for(let i=0;i<L;i++){if(!this.k)this.f=currentFrame+i;this.a[0][this.k]=A[i];this.a[1][this.k]=B[i];if(++this.k===this.N){const d=this.a;this.port.postMessage({f:this.f,d},[d[0].buffer,d[1].buffer]);this.mk();this.k=0}}"+
 "this.nx=currentFrame+L;return true}})";
const LTR={on:false,takes:[],k:null,kNow:null,cur:0,bins:0,wd:0,defer:0,log:[],full:0,frames:0,url:null,msg:''};
function ltRecMod(c){if(!c||!c.audioWorklet)return null;if(!LTR.url)LTR.url=URL.createObjectURL(new Blob([LTR_WL],{type:'application/javascript'}));if(!c._ltr)c._ltr=c.audioWorklet.addModule(LTR.url);return c._ltr}
/* the time from a beat leaving the engine to the player's sound arriving back in the engine */
function ltRecLat(t){let s=0;if(UI.recOff)s=UI.recOff/1000;else{try{s=(ctx.outputLatency||0)+(ctx.baseLatency||0)}catch(e){}
  try{const tr=t._mic&&t._mic.getAudioTracks()[0],st=tr&&tr.getSettings?tr.getSettings():null;if(st&&st.latency>0&&st.latency<.5)s+=st.latency}catch(e){}}
 try{if(UI.pdc!==false)s+=CPU.pdc||0}catch(e){}return s}
function ltRecWrap(s){if(!LTR.lp||s<LTR.sB)return s;return LTR.sA+((s-LTR.sA)%LTR.L)}
/* recStart: the armed audio tracks that have an input get a take; false = no worklet here (the old recorder is used) */
function ltRecPrep(armed){LTR.takes=[];LTR.on=false;LTR.log=[];LTR.defer=0;LTR.msg='';LTR.bins=0;LTR.lastB=0;LTR.cur=0;LTR.k=null;LTR.full=0;LTR.frames=0;
 const A=armed.filter(t=>t.kind==='audio'&&t._mic);if(!A.length)return true;try{ensureCtx()}catch(e){}if(!ctx||!ctx.audioWorklet||typeof AudioWorkletNode==='undefined')return false;
 ltRecMod(ctx);LTR.takes=A.map(t=>({t,segs:[],passes:new Map(),sr:ctx.sampleRate}));return true}
/* called right after Play started (or at once when it was playing): the take starts where the song was or is heard */
function ltRecGo(fromStop){if(!LTR.takes.length)return;const Bs=fromStop?play.b0:curDisp();LTR.on=true;LTR.Bs=Bs;LTR.sBs=secOf(Bs);REC.b0=Bs;
 LTR.sA=secOf(loopA());LTR.sB=secOf(loopB());LTR.L=LTR.sB-LTR.sA;LTR.lp=!!(S.loop&&!play.past&&LTR.L>0.05&&Bs<loopB()-1e-6);
 for(const k of LTR.takes)ltRecSeg(k,false)}
async function ltRecSeg(k,cont){const c=ctx,t=k.t;if(!c||!t._mic)return;let off=0,sMin=LTR.sBs;
 if(cont){const p=k.segs[k.segs.length-1];if(p){const P=p.S0+(p.endT-p.T0);off=P-ltRecWrap(P)}sMin=secOf(play.b0)+off}
 const seg={c,sr:c.sampleRate,T0:play.t0,S0:secOf(play.b0)+off,sMin,lat:ltRecLat(t),ch:[],n:0,live:true,endT:null};k.segs.push(seg);
 try{await ltRecMod(c);if(!seg.live||c!==ctx||c.state==='closed')return;
  const src=c.createMediaStreamSource(t._mic),nd=new AudioWorkletNode(c,'al-lt-rec',{numberOfInputs:1,numberOfOutputs:1,outputChannelCount:[1],channelCount:2,channelCountMode:'explicit',channelInterpretation:'speakers'}),z=c.createGain();
  z.gain.value=0;src.connect(nd);nd.connect(z);z.connect(c.destination);seg.src=src;seg.nd=nd;seg.z=z;
  nd.port.onmessage=e=>ltRecIn(k,seg,e.data);nd.port.postMessage('go')}
 catch(e){seg.err=String(e&&e.message||e);LTR.log.push('the input could not be recorded ('+seg.err+')')}}
/* a piece of audio from the audio thread: kept, and its waveform appended to the live take */
function ltRecIn(k,seg,m){if(m.end){if(seg.done)seg.done();return}const d=m.d,n=d[0].length;seg.ch.push({f:m.f,d});seg.n+=n;
 const sr=seg.sr,B=256;let p0=-1;
 for(let i=0;i<n;i+=B){const e=Math.min(n,i+B);let pk=0;for(let j=i;j<e;j++){const a=Math.abs(d[0][j]),b=Math.abs(d[1][j]);if(a>pk)pk=a;if(b>pk)pk=b}
  const s=seg.S0+((m.f+i)/sr-seg.T0)-seg.lat;if(s<seg.sMin)continue;let p=0,rel=s-LTR.sBs;if(LTR.lp&&s>=LTR.sB){p=1+Math.floor((s-LTR.sB)/LTR.L);rel=s-LTR.sB-(p-1)*LTR.L}
  let P=k.passes.get(p);if(!P){P={org:p?loopA():LTR.Bs,tiles:[]};k.passes.set(p,P)}
  const col=Math.floor(rel*k.sr/B),ti=col>>10,x=col&1023;let T=P.tiles[ti];if(!T){T=document.createElement('canvas');T.width=1024;T.height=40;T._g=T.getContext('2d');T._g.fillStyle='rgba(255,236,236,.92)';P.tiles[ti]=T}
  const a=Math.min(1,pk),h=Math.max(1,a*38);T._g.fillRect(x,20-h/2,1,h);p0=p;LTR.bins++;LTR.lastB=P.org+(col+1)*B/k.sr*S.bpm/60}
 if(p0>=0)LTR.cur=Math.max(LTR.cur,p0)}
/* drawn inside the red recording box of an armed audio track (lane A's arrangement, one call) */
function ltRecDraw(g,t,y){const k=LTR.takes.find(q=>q.t===t);if(!k)return;const P=k.passes.get(LTR.cur);if(!P||!P.tiles.length)return;
 const pxc=256/k.sr*S.bpm/60*V.ppb,x0=X0+(P.org-V.x)*V.ppb,b=curDisp(),a=LTR.cur?loopA():LTR.Bs;
 g.save();g.beginPath();g.rect(X0+(a-V.x)*V.ppb,y+2,Math.max(0,(b-a)*V.ppb),V.th-5);g.clip();g.imageSmoothingEnabled=true;
 for(let i=0;i<P.tiles.length;i++){const T=P.tiles[i];if(!T)continue;const x=x0+i*1024*pxc,w=1024*pxc;if(x>X0+arrW||x+w<X0)continue;g.drawImage(T,x,y+5,w,V.th-11)}g.restore()}
function ltRecKey(){let n=0;try{for(const a of REC.notes.values())n+=a.length}catch(e){}const d=V.ppb*(DPX||1);return Math.round(curDisp()*d)+'|'+Math.round((LTR.lastB||0)*d)+'|'+n+'|'+LTR.cur}
/* lane A's and lane O's playhead-only paths ask this instead of skipping every frame while recording */
function ltRecFull(){return!!REC.on&&LTR.kNow!==LTR.k}
{const _d=drawArr;drawArr=function(ph){const on=!!REC.on;const k=on?(play.on&&!play.counting?ltRecKey():'c'):null;LTR.kNow=k;const full=!ph||(on&&k!==LTR.k);if(on)LTR.frames++;
  const r=_d.apply(this,arguments);if(on&&full){LTR.k=k;LTR.full++}return r}}
function ltRecPause(){for(const k of LTR.takes){const s=k.segs[k.segs.length-1];if(!s||!s.live)continue;s.live=false;try{s.endT=s.c.currentTime}catch(e){s.endT=s.T0}
  try{if(s.nd)s.nd.port.postMessage('end')}catch(e){}try{if(s.src)s.src.disconnect()}catch(e){}}}
/* recStop: the takes become clips; returns how many */
async function ltRecEnd(){if(!LTR.takes.length)return 0;LTR.on=false;
 await Promise.all(LTR.takes.map(k=>{const s=k.segs[k.segs.length-1];if(!s||!s.live||!s.nd)return null;s.live=false;try{s.endT=s.c.currentTime}catch(e){}
  return new Promise(res=>{s.done=res;try{s.nd.port.postMessage('end')}catch(e){res()}setTimeout(res,400)})}));
 let made=0,passes=1;for(const k of LTR.takes){for(const s of k.segs){try{s.src&&s.src.disconnect();s.nd&&s.nd.disconnect();s.z&&s.z.disconnect()}catch(e){}}
  try{const r=ltRecBuild(k);if(!r)continue;const id=addBuf(r.buf);k.t.clips.push(mkClip({start:r.start,len:r.len,off:r.off,name:k.t.name+' take',buf:id,dur:r.buf.duration,gain:0,fi:0,fo:0,ltPass:r.pass}));made++;passes=Math.max(passes,r.passes)}
  catch(e){LTR.log.push('a take could not be kept ('+(e&&e.message||e)+')')}}
 LTR.msg=(passes>1?` ${passes} loop passes are in one take: the clip plays the last full pass, the earlier ones are kept in its audio.`:'')+(LTR.defer?' An automatic engine restart waited for Stop.':'')+(LTR.log.length?' '+LTR.log[LTR.log.length-1]+'.':'');
 for(const k of LTR.takes)k.passes.clear();LTR.takes=[];return made}
function ltRecNote(){const m=LTR.msg;LTR.msg='';return m}
/* one take from its pieces, placed by song time: the first sample sits at the beat that was heard */
function ltRecBuild(k){const segs=k.segs.filter(s=>s.ch.length);if(!segs.length)return null;const sr=segs[0].sr,s0=LTR.sBs;let e=s0;
 for(const s of segs){const q=s.ch[s.ch.length-1],sl=s.S0+((q.f+q.d[0].length)/s.sr-s.T0)-s.lat;if(sl>e)e=sl}
 const N=Math.floor((e-s0)*sr);if(N<sr*.05)return null;const L=new Float32Array(N),R=new Float32Array(N);
 for(const s of segs){for(const q of s.ch){const sl=s.S0+(q.f/s.sr-s.T0)-s.lat,n=q.d[0].length,A=q.d[0],B=q.d[1];
   if(s.sr===sr){const i0=Math.round((sl-s0)*sr),iMin=Math.max(0,Math.ceil((s.sMin-sl)*sr));for(let i=iMin;i<n;i++){const j=i0+i;if(j<0)continue;if(j>=N)break;L[j]=A[i];R[j]=B[i]}}
   else{const j0=Math.max(0,Math.ceil((Math.max(sl,s.sMin)-s0)*sr)),j1=Math.min(N,Math.floor((sl+n/s.sr-s0)*sr));for(let j=j0;j<j1;j++){const x=((j/sr+s0)-sl)*s.sr,i=Math.floor(x),f=x-i;if(i<0||i+1>=n)continue;L[j]=A[i]+(A[i+1]-A[i])*f;R[j]=B[i]+(B[i+1]-B[i])*f}}}}
 let mono=true;for(let i=0;i<N;i++)if(L[i]!==R[i]){mono=false;break}
 const buf=ctx.createBuffer(mono?1:2,N,sr);buf.copyToChannel(L,0);if(!mono)buf.copyToChannel(R,1);
 const bpm=S.bpm,eL=s0+N/sr;let start=LTR.Bs,len=beatOf(eL)-LTR.Bs,off=0,pass=0,passes=1;
 if(LTR.lp&&eL>LTR.sB+.01){passes=1+Math.ceil((eL-LTR.sB)/LTR.L-1e-9);const K=Math.floor((eL-LTR.sB)/LTR.L+1e-6);
  if(K>=1){start=loopA();len=loopB()-loopA();off=(LTR.sB+(K-1)*LTR.L-s0)*bpm/60;pass=K}else len=loopB()-LTR.Bs}
 return{buf,start,len:Math.max(1/16,len),off,pass,passes}}
/* an engine restart while recording: automatic ones wait for Stop; a frozen engine or a change by hand restarts and the take goes on */
function ltRecWho(){try{const l=String(new Error().stack).split('\n').slice(3,6).map(x=>(x.match(/at (\S+)/)||[])[1]).filter(Boolean);return l.join(' < ')||'?'}catch(e){return'?'}}
{const _r=restartAudio;restartAudio=function(quiet){if(!(REC.on&&LTR.on&&play.on))return _r.apply(this,arguments);
  if(quiet&&!LTR.wd){LTR.defer++;LTR.log.push('an automatic engine restart waited for Stop ('+ltRecWho()+')');return}
  LTR.log.push('the audio engine restarted during the take ('+(LTR.wd?'it had frozen':'a setting changed')+'); the take went on');
  ltRecPause();REC.on=false;let r;try{r=_r.apply(this,arguments)}finally{REC.on=true}if(play.on)for(const k of LTR.takes)ltRecSeg(k,true);return r}}
{const _w=wdRecover;wdRecover=function(){LTR.wd++;try{return _w.apply(this,arguments)}finally{LTR.wd--}}}
{const _a=armTrack;armTrack=async function(t){const r=await _a.apply(this,arguments);try{if(t&&t.arm&&t.kind==='audio'){ensureCtx();ltRecMod(ctx)}}catch(e){}return r}}
/* ===== end of lane J H22 ===== */
