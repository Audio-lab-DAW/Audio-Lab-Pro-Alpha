/* v0.524 (task FT-F31b): Sample browser, part 2 (starred card F31). One-time analysis per file (length, tempo, key, kind) in the background, cached in the index (IndexedDB), and a preview in the song's tempo and key.
   Tempo: from the name ("120 bpm"), else the loop length checked against the beat finder (guessBpm). Key: pitch classes of the first 30 s (Goertzel on 11 kHz audio), one clear note = that note, else the Krumhansl profiles. Kind: one-shot, loop, sound or long.
   Preview: the decoded file is kept (8 files), so a second play starts in the same call (FTP.ms reads the time). Tempo match plays a loop at the song's tempo by speed (tape style: its pitch moves with it); Key match moves a file that is not a loop to the chosen key by speed.
   Entry.a = {v:1,d:seconds,b:bpm|0,bs:'name'|'length'|'beat',k:{r,m,c}|null,t:kind}. Hook FT_HOOKS.sampleBrowser gets analyse, anRun, play, stop, state. */
const FTA={run:false,stop:false,oc:null,n:0,tot:0,skip:new Set(),msg:''},FTP={src:null,g:null,cache:new Map(),pend:new Map(),on:null,auto:true,tempo:true,loop:true,key:-1,ms:0,info:''};
const FTA_NOTE=['C','C#','D','D#','E','F','F#','G','G#','A','A#','B'],FTA_MAJ=[6.35,2.23,3.48,2.33,4.38,4.09,2.52,5.19,2.39,3.66,2.29,2.88],FTA_MIN=[6.33,2.68,3.52,5.38,2.60,3.53,2.54,4.75,3.98,2.69,3.34,3.17];
try{const o=JSON.parse(localStorage.getItem('ftsbPv')||'{}');if(o.auto!=null)FTP.auto=!!o.auto;if(o.tempo!=null)FTP.tempo=!!o.tempo;if(o.loop!=null)FTP.loop=!!o.loop;if(o.key>=-1&&o.key<12)FTP.key=o.key|0}catch(e){}
const ftaSave=()=>{try{localStorage.setItem('ftsbPv',JSON.stringify({auto:FTP.auto,tempo:FTP.tempo,loop:FTP.loop,key:FTP.key}))}catch(e){}};
const ftaKeyName=k=>k?FTA_NOTE[k.r]+(k.m===1?'m':''):'';
function ftsbHay(e){const a=e.a;return a?' '+a.t+(a.b?' '+Math.round(a.b)+'bpm':'')+(a.k?' '+ftaKeyName(a.k):''):''}
function ftsbInfo(e){const a=e.a;if(!a)return'<span class="x"></span><span class="x"></span>';
  const bt=a.b?({name:'from the file name',length:'from the length of the loop',beat:'from the beats'}[a.bs]||''):'',kt=a.k?(a.k.m===2?'one clear note':a.k.m===1?'minor key':'major key')+', sure '+Math.round(a.k.c*100)+' %':'';
  return`<span class="x" title="${a.b?'Tempo '+Math.round(a.b*10)/10+' BPM '+bt:'No tempo found'} (${a.t}, ${a.d>=10?a.d.toFixed(0):a.d.toFixed(2)} s)">${a.b?Math.round(a.b):''}</span><span class="x" title="${esc(kt||'No key found')}" style="text-transform:none">${ftaKeyName(a.k)}</span>`}
/* the key: pitch classes with Goertzel on 11 kHz audio, 40 frames of 4096 at most */
function ftsbChroma(buf){const sr=buf.sampleRate,x=buf.getChannelData(0),C=buf.numberOfChannels>1?buf.getChannelData(1):null,f=Math.max(1,Math.round(sr/11025)),sr2=sr/f,maxS=Math.min(buf.length,Math.floor(sr*30)),n=Math.floor(maxS/f);if(n<1024)return null;
  const y=new Float32Array(n);for(let i=0;i<n;i++){let s=0;for(let j=0;j<f;j++){const k=i*f+j;s+=x[k]+(C?C[k]:x[k])}y[i]=s/(2*f)}
  const N=Math.min(4096,n),co=[];for(let m=36;m<=96;m++){const fr=440*Math.pow(2,(m-69)/12);co.push([m%12,2*Math.cos(2*Math.PI*fr/sr2)])}
  const win=new Float32Array(N);for(let i=0;i<N;i++)win[i]=.5-.5*Math.cos(2*Math.PI*i/(N-1));const ch=new Float64Array(12),z=new Float32Array(N);let fl=0;
  for(let o=0;o+N<=n&&fl<40;o+=N){let e=0;for(let i=0;i<N;i++){const v=y[o+i];e+=v*v;z[i]=v*win[i]}if(e/N<1e-8)continue;fl++;
    for(const[pc,c]of co){let s1=0,s2=0;for(let i=0;i<N;i++){const s0=z[i]+c*s1-s2;s2=s1;s1=s0}ch[pc]+=Math.sqrt(Math.max(0,s1*s1+s2*s2-c*s1*s2))/N}}
  if(!fl)return null;let sum=0,mx=0,mi=0;for(let i=0;i<12;i++){sum+=ch[i];if(ch[i]>mx){mx=ch[i];mi=i}}if(!(sum>0))return null;
  if(mx/sum>=.5)return{r:mi,m:2,c:Math.round(mx/sum*100)/100};
  const cor=(p,r)=>{let a=0,b=0,c=0,mp=0,mc=0;for(let i=0;i<12;i++){mp+=p[i];mc+=ch[(i+r)%12]}mp/=12;mc/=12;for(let i=0;i<12;i++){const u=p[i]-mp,v=ch[(i+r)%12]-mc;a+=u*v;b+=u*u;c+=v*v}return a/Math.sqrt(b*c||1)};
  let best=null;for(let r=0;r<12;r++)for(const[p,m]of[[FTA_MAJ,0],[FTA_MIN,1]]){const c=cor(p,r);if(!best||c>best.c)best={r,m,c}}
  return best&&best.c>=.6?{r:best.r,m:best.m,c:Math.round(best.c*100)/100}:null}
/* the tempo: a bpm in the name, else a loop length that fits the beat finder (also half or double), else the beat finder alone */
function ftsbTempo(buf,name){const m=String(name).match(/(\d{2,3}(?:\.\d+)?)\s*-?\s*bpm/i);if(m){const v=+m[1];if(v>=50&&v<=220)return{b:v,bs:'name'}}
  const d=buf.duration;if(d<1.2)return null;let g=null;try{g=guessBpm(buf)}catch(e){}
  if(g){for(const n of[1,2,3,4,6,8,12,16,24,32,48,64]){const c=60*n/d;if(c<70||c>190)continue;for(const r of[1,2,.5])if(Math.abs(c*r-g)/g<.04)return{b:Math.round(c*100)/100,bs:'length'}}return{b:g,bs:'beat'}}return null}
function ftsbKind(name,d,tempo){if(d>45)return'long';if(/loop/i.test(name))return'loop';if(d<4&&/(kick|snare|clap|hat|hihat|tom|perc|rim|shot|stab|hit)/i.test(name))return'one-shot';if(d<2)return'one-shot';return tempo&&tempo.bs!=='beat'||tempo&&d>=3?'loop':'sound'}
async function ftsbFileQ(e){try{const dir=FTSB.dirs.find(d=>d.id===e.d);if(!dir)return null;if(!dir.handle){const L=FTSB.mem.get(dir.id)||[];return L.find(f=>((f.webkitRelativePath||f.name).split('/').slice(1).join('/')||f.name)===e.p)||null}
  let p='denied';try{p=await dir.handle.queryPermission({mode:'read'})}catch(x){}if(p!=='granted')return undefined;const parts=e.p.split('/');let h=dir.handle;for(let i=0;i<parts.length-1;i++)h=await h.getDirectoryHandle(parts[i]);return await(await h.getFileHandle(parts[parts.length-1])).getFile()}catch(x){return null}}
async function ftsbAnalyse(e,f){if(!f)f=await ftsbFileQ(e);if(f===undefined)return undefined;if(!f)return{v:1,d:0,b:0,k:null,t:'?'};if(f.size>24e6)return{v:1,d:0,b:0,k:null,t:'long'};
  let buf;try{const oc=FTA.oc||(FTA.oc=new OfflineAudioContext(1,1,44100));buf=await oc.decodeAudioData(await f.arrayBuffer())}catch(x){return{v:1,d:0,b:0,k:null,t:'?'}}
  const d=buf.duration;let k=null,t=null;try{k=ftsbChroma(buf)}catch(x){}try{t=ftsbTempo(buf,e.n)}catch(x){}const kind=ftsbKind(e.n,d,t);
  return{v:1,d:Math.round(d*100)/100,b:t&&kind!=='one-shot'?t.b:0,bs:t&&kind!=='one-shot'?t.bs:'',k,t:kind}}
async function ftsbAnRun(){if(FTA.run||!FTSB.el||FTSB.el.hidden||FTSB.busy)return;FTA.run=true;FTA.stop=false;FTA.msg='';const L=FTSB.files.filter(e=>!e.a&&!FTA.skip.has(e.k));FTA.tot=FTSB.files.length;FTA.n=FTA.tot-L.length;let batch=[];
  const flush=()=>{if(batch.length){ftsbPut('files',batch);batch=[]}};
  try{for(const e of L){if(FTA.stop||FTSB.el.hidden||FTSB.busy||!FTSB.files.includes(e))break;const a=await ftsbAnalyse(e);if(a===undefined){FTA.skip.add(e.k);FTA.msg='Allow reading “'+((FTSB.dirs.find(d=>d.id===e.d)||{}).name||'the folder')+'” to analyse it.';break}
      e.a=a;batch.push(e);FTA.n++;if(batch.length>=20)flush();if(FTA.n%4===0){ftsbPaint(true);ftsbAnPaint();await ftsbTick()}}}catch(x){}
  flush();FTA.run=false;ftsbRun();ftsbPaint();ftsbPvPaint()}
function ftsbAnTxt(){const left=FTSB.files.length-FTSB.files.reduce((n,e)=>n+(e.a?1:0),0);return FTA.msg?' · '+FTA.msg:FTA.run?' · analysing, '+left+' to go':left?' · '+left+' not analysed':FTSB.files.length?' · analysed':''}
function ftsbAnPaint(){const c=FTSB.el&&FTSB.el.querySelector('[data-a="cnt"]');if(c)c.textContent=(FTSB.res.length===FTSB.files.length?ftsbSize()+' files':FTSB.res.length+' of '+ftsbSize()+' files')+ftsbAnTxt()}
/* the preview */
function ftsbPvDec(e){let p=FTP.pend.get(e.k);if(p)return p;p=(async()=>{const f=await ftsbFile(e);if(!f)return null;ensureCtx();try{const b=await ctx.decodeAudioData(await f.arrayBuffer());if(b.length<b.sampleRate*90){FTP.cache.set(e.k,b);while(FTP.cache.size>8)FTP.cache.delete(FTP.cache.keys().next().value)}return b}catch(x){toast('Could not read that file. Try WAV or MP3.');return null}finally{FTP.pend.delete(e.k)}})();FTP.pend.set(e.k,p);return p}
function ftsbPvRate(e){const a=e.a||{};let r=1,s='';
  if(FTP.tempo&&a.b&&S.bpm){let t=S.bpm/a.b;while(t>1.5)t/=2;while(t<.7)t*=2;r=t;s='plays at '+Math.round(t*100)+' % speed, matched to '+Math.round(S.bpm*10)/10+' BPM';if(a.k){const st=Math.round(12*Math.log2(r));if(st)s+=', its key moves '+(st>0?'+':'')+st+' st to '+FTA_NOTE[((a.k.r+st)%12+12)%12]+(a.k.m===1?'m':'')}}
  else if(FTP.key>=0&&a.k&&!(a.t==='loop'&&a.b)){let d=(FTP.key-a.k.r)%12;if(d>6)d-=12;if(d<-6)d+=12;r=Math.pow(2,d/12);s=d?'moved '+(d>0?'+':'')+d+' st to '+FTA_NOTE[FTP.key]:'already in '+FTA_NOTE[FTP.key]}
  return{r,s}}
function ftsbPvStart(e,b,t0){ftsbPvStop(true);ensureCtx();const g=ctx.createGain();g.gain.value=.8;const s=ctx.createBufferSource();s.buffer=b;const R=ftsbPvRate(e);s.playbackRate.value=R.r;s.loop=!!(FTP.loop&&e.a&&e.a.t==='loop');s.connect(g);g.connect(prevIn);s.start();
  FTP.src=s;FTP.g=g;FTP.on=e.k;FTP.ms=Math.round((performance.now()-t0)*10)/10;FTP.info=R.s;s.onended=()=>{if(FTP.src===s){FTP.src=null;FTP.on=null;ftsbPvPaint()}};ftsbPvPaint()}
function ftsbPvPlay(e){if(!e)return false;const t0=performance.now();ensureCtx();if(ctx.state!=='running')ctx.resume();const b=FTP.cache.get(e.k);if(b){FTP.cache.delete(e.k);FTP.cache.set(e.k,b);ftsbPvStart(e,b,t0);return true}
  ftsbPvStop(true);FTP.on=e.k;ftsbPvDec(e).then(b=>{if(b&&FTP.on===e.k&&!FTP.src)ftsbPvStart(e,b,t0)});ftsbPvPaint();return true}
function ftsbPvStop(quiet){const s=FTP.src,g=FTP.g;FTP.src=null;FTP.g=null;if(!quiet)FTP.on=null;if(s){try{const t=ctx.currentTime;g.gain.setTargetAtTime(0,t,.008);s.stop(t+.05);s.onended=()=>{try{g.disconnect()}catch(x){}}}catch(x){}}if(!quiet)ftsbPvPaint()}
function ftsbPvToggle(){if(FTP.src||FTP.on)ftsbPvStop();else ftsbPvPlay(FTSB.sel)}
function ftsbPvPaint(){const el=FTSB.el;if(!el||el.hidden)return;const q=a=>el.querySelector(`[data-a="${a}"]`),pp=q('pp');if(!pp)return;const on=!!(FTP.src||FTP.on);pp.textContent=on?'■ Stop':'▶ Preview';pp.disabled=!FTSB.sel&&!on;
  q('pa').checked=FTP.auto;q('pt').checked=FTP.tempo;q('pl').checked=FTP.loop;q('pk').value=String(FTP.key);const an=q('an');if(an)an.textContent=FTA.run?'Pause analysis':'Analyse';
  const s=FTSB.sel,e=s&&s.a?s.a:null;let t='';if(s&&!s.a)t='Not analysed yet.';else if(e){t=e.t+(e.d?', '+(e.d>=10?e.d.toFixed(0):e.d.toFixed(2))+' s':'')+(e.b?', '+Math.round(e.b*10)/10+' BPM':'')+(e.k?', key '+ftaKeyName(e.k):'');if(FTP.info&&FTP.on===s.k)t+=' · '+FTP.info;else{const R=ftsbPvRate(s);if(R.s)t+=' · '+R.s}}q('pi').textContent=t}
function ftsbPvInit(el){const pv=el.querySelector('[data-a="pv"]');if(!pv)return;const st=document.createElement('style');st.textContent='.ftsbp label{display:inline-flex;align-items:center;gap:4px;white-space:nowrap}.ftsbp input[type=checkbox]{width:14px;height:14px;min-height:0;min-width:0;margin:0;padding:0}.ftsbp button{min-height:26px;padding:0 10px}';document.head.appendChild(st);
  pv.innerHTML=`<button data-a="pp" title="Play or stop the selected file (Space)">▶ Preview</button><label class="ftsbm" title="Play a file as soon as you select it"><input type="checkbox" data-a="pa"> On select</label><label class="ftsbm" title="Play a file with a tempo at the song's tempo, by speed (its pitch moves with it)"><input type="checkbox" data-a="pt"> Song tempo</label><label class="ftsbm" title="Repeat loops"><input type="checkbox" data-a="pl"> Loop</label><label class="ftsbm" title="Move a file that is not a loop to this key, by speed">Key <select data-a="pk"><option value="-1">Off</option>${FTA_NOTE.map((n,i)=>`<option value="${i}">${n}</option>`).join('')}</select></label><span class="ftsbm" data-a="pi" style="flex:1;min-width:120px"></span>`;
  el.addEventListener('change',e=>{const a=e.target.dataset&&e.target.dataset.a;if(a==='pa')FTP.auto=e.target.checked;else if(a==='pt')FTP.tempo=e.target.checked;else if(a==='pl')FTP.loop=e.target.checked;else if(a==='pk')FTP.key=+e.target.value;else return;ftaSave();if((a==='pt'||a==='pk')&&FTP.src&&FTSB.sel)ftsbPvPlay(FTSB.sel);else ftsbPvPaint()});
  el.addEventListener('click',e=>{const b=e.target.closest('button');if(b){const a=b.dataset.a;if(a==='pp')ftsbPvToggle();else if(a==='an'){if(FTA.run){FTA.stop=true}else{FTA.msg='';ftsbAnRun()}}else if(a==='x')ftsbPvStop();return}
    const r=e.target.closest('.ftsbr');if(r){ftsbPvPaint();if(FTP.auto&&FTSB.sel){ftsbPvPlay(FTSB.sel);const i=FTSB.res.indexOf(FTSB.sel);setTimeout(()=>{for(const n of[FTSB.res[i+1],FTSB.res[i-1]])if(n&&!FTP.cache.has(n.k)&&FTSB.sel&&!FTP.pend.size)ftsbPvDec(n)},250)}}});
  el.addEventListener('keydown',e=>{const t=e.target;if(t.closest&&t.closest('input,select,textarea'))return;if(e.key===' '){e.preventDefault();ftsbPvToggle()}
    else if(e.key==='ArrowDown'||e.key==='ArrowUp'){e.preventDefault();const R=FTSB.res;if(!R.length)return;let i=FTSB.sel?R.indexOf(FTSB.sel):-1;i=Math.max(0,Math.min(R.length-1,i+(e.key==='ArrowDown'?1:-1)));FTSB.sel=R[i];const L=el.querySelector('[data-a="list"]'),y=i*FTSB_RH;if(y<L.scrollTop)L.scrollTop=y;else if(y+FTSB_RH>L.scrollTop+L.clientHeight)L.scrollTop=y+FTSB_RH-L.clientHeight;ftsbPaint();if(FTP.auto)ftsbPvPlay(FTSB.sel)}});
  ftsbPvPaint()}
Object.assign(FT_HOOKS.sampleBrowser,{analyse:ftsbAnalyse,anRun:ftsbAnRun,play:ftsbPvPlay,stop:ftsbPvStop,state:()=>({an:FTA,pv:FTP}),chroma:ftsbChroma,tempo:ftsbTempo});
