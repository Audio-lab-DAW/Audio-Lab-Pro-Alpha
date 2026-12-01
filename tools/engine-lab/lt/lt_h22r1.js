/* ===== lane J, task LT H22 R1: takes written to disk while they record (the user's pick, 30 Nov 2026 21:35) =====
   In the desktop app (window.audiolabLtRec, desktop/lt-rec.js) every web-engine take is also appended, about once a second, to a
   32-bit float stereo WAV at the project's rate in the settings folder's Recordings (the native engine's folder and files). Sample 0
   is the take's first beat (the same placement ltRecBuild uses: song time, latency taken off; a gap after an engine restart is
   written as silence). At Stop the file is closed; after a crash the next start offers it (task NB's card, Put back; where the native
   engine's API is missing, the same card reads this module's list). A disk that falls behind or a write that fails adds to the red
   count (R7, 'disk') and never stops the take. In a browser nothing changes. */
const LTD={api:null,iv:0,sent:0,bytes:0,fail:0,slow:0,log:[]};
function ltDiskApi(){return window.audiolabLtRec&&typeof window.audiolabLtRec.open==='function'?window.audiolabLtRec:null}
function ltDiskOpen(){const A=ltDiskApi();LTD.api=A;if(!A||!LTR.takes.length)return;
 for(const k of LTR.takes)k.dk={key:null,w:0,q:[],qn:0,busy:false,sr:k.sr,p:null,off:false};
 const ks=LTR.takes.slice();
 const p=A.open({project:String(S.name||'').slice(0,120),rate:ks[0].sr,takes:ks.map(k=>({id:String(k.t.id),name:k.t.name,beat:LTR.Bs}))}).then(r=>{
   if(!r||!r.ok){for(const k of ks)k.dk.off=true;ltDiskErr('the takes could not be written to disk ('+((r&&r.error)||'no answer')+')');return}
   ks.forEach((k,i)=>{k.dk.key=r.keys[i]||null;if(!k.dk.key){k.dk.off=true;ltDiskErr('a take could not be written to disk')}})}).catch(e=>{for(const k of ks)k.dk.off=true;ltDiskErr('the takes could not be written to disk ('+(e&&e.message||e)+')')});
 for(const k of ks)k.dk.p=p;
 clearInterval(LTD.iv);LTD.iv=setInterval(()=>{for(const k of ks)ltDiskSend(k)},1000)}
function ltDiskErr(txt){LTD.fail++;LTD.log.push(txt);try{if(LT_HOOKS.recErr)LT_HOOKS.recErr('disk',txt)}catch(e){}}
/* one piece from the audio thread, in song order: what was already written is skipped, a gap is filled with silence */
function ltDiskIn(k,seg,m){const D=k.dk;if(!D||D.off||!m||!m.d)return;const sr=seg.sr;if(sr!==D.sr)return;
 const A=m.d[0],B=m.d[1],n=A.length,sl=seg.S0+(m.f/sr-seg.T0)-seg.lat,j0=Math.round((sl-LTR.sBs)*sr);
 let i=Math.max(0,-j0,Math.ceil((seg.sMin-sl)*sr),D.w-j0);if(i>=n)return;
 const gap=j0+i-D.w;if(gap>0){const g=Math.min(gap,sr*60);D.q.push(new Float32Array(g*2));D.qn+=g;D.w+=g}
 const c=n-i,f=new Float32Array(c*2);for(let x=0;x<c;x++){f[2*x]=A[i+x];f[2*x+1]=B[i+x]}D.q.push(f);D.qn+=c;D.w+=c}
async function ltDiskSend(k,last){const D=k.dk,A=LTD.api;if(!D||D.off||!A)return;if(D.busy){if(!last)LTD.slow++;return}
 if(D.p)await D.p;if(!D.key||!D.qn)return;D.busy=true;
 try{while(D.qn){const n=D.qn,f=new Float32Array(n*2);let o=0;for(const q of D.q){f.set(q,o);o+=q.length}D.q=[];D.qn=0;
   const r=await A.write(D.key,f);LTD.sent++;LTD.bytes+=f.byteLength;if(!r||!r.ok){D.off=true;ltDiskErr('the disk stopped taking the take ('+((r&&r.error)||'no answer')+'); it is kept in memory');break}
   if(!last)break}}
 catch(e){D.off=true;ltDiskErr('the disk stopped taking the take ('+(e&&e.message||e)+'); it is kept in memory')}finally{D.busy=false}
 if(LTD.slow>=3){LTD.slow=0;ltDiskErr('the disk was slow; the take went on')}}
async function ltDiskClose(ks){clearInterval(LTD.iv);LTD.iv=0;const A=LTD.api;if(!A)return;
 await Promise.all(ks.map(async k=>{const D=k.dk;if(!D)return;let t=0;while(D.busy&&t++<100)await new Promise(r=>setTimeout(r,20));
  if(D.p)await D.p;if(!D.off)await ltDiskSend(k,true);if(D.key)try{const r=await A.close(D.key);D.file=r&&r.wav;D.frames=r&&r.frames}catch(e){}}))}
{const _g=ltRecGo;ltRecGo=function(fromStop){const r=_g.apply(this,arguments);try{if(LTR.on)ltDiskOpen()}catch(e){}return r}}
{const _i=ltRecIn;ltRecIn=function(k,seg,m){const r=_i.apply(this,arguments);try{ltDiskIn(k,seg,m)}catch(e){}return r}}
{const _e=ltRecEnd;ltRecEnd=async function(){const ks=LTR.takes.slice();const r=await _e.apply(this,arguments);try{if(ks.some(k=>k.dk))await ltDiskClose(ks)}catch(e){}LTD.last=ks.map(k=>k.dk&&{file:k.dk.file,frames:k.dk.frames,w:k.dk.w});return r}}
/* recovery where the native engine's own list is missing (Windows, Linux): task NB's card, reading this module's list */
setTimeout(async()=>{try{const A=ltDiskApi();if(!A||typeof nbRecRecover!=='function')return;const N=nbApi();if(N&&N.recList)return;
  const _n=nbApi;nbApi=()=>A;try{await nbRecRecover()}finally{nbApi=_n}}catch(e){}},6000);
window.LT_HOOKS=window.LT_HOOKS||{};LT_HOOKS.disk=()=>({api:!!ltDiskApi(),sent:LTD.sent,bytes:LTD.bytes,fail:LTD.fail,last:LTD.last||null,log:LTD.log.slice(-5)});
/* ===== end of lane J H22 R1 ===== */
