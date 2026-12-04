/* v0.6xx (task FT-F28a, lane I2): Mastering page, part 1: the album sequence. The command album.page (or FT_HOOKS.album.open()) opens a
   window with the album: songs in order on one timeline, each with its gain, the pause before it (a negative pause overlaps the song before:
   a crossfade), fade in and fade out with a curve (smooth = equal power, straight, slow), its loudness and peak. A song comes from an open tab
   (its mix is rendered, master chain included; 421Brain renders it when it plays) or from audio files (WAV, FLAC, AIFF, MP3); Render again
   updates a song made from a tab. Match loudness sets every gain to one target. Play runs the whole album (or from a click on the timeline)
   on the web engine's output; the song transport stops it and it stops the song. Saved in this song's .421 file: S.alb = {v:1, it:[{id, n,
   buf (a song recording, so the Save keeps its audio), g dB, gap s, fi s, fo s, fc 'eq'|'lin'|'slow', len s, lu LUFS, pk dB peak, src}]}.
   Nothing draws while idle (the play head runs only while the album plays). Hook FT_HOOKS.album = {open, close, items, layout, env, addBuf,
   addFile, addTab, play, stop, playing, pos}; part 2 (F28b, the export) renders with the same layout and env. */
const FT28={el:null,cv:null,sel:-1,pl:null,raf:0,cur:0,msg:'',busy:false,drag:null,mv:null,tg:-14,MAX:99,FC:{eq:'Smooth',lin:'Straight',slow:'Slow'}};
function ftF28Alb(mk){if(!S.alb||!Array.isArray(S.alb.it)){if(!mk)return null;S.alb={v:1,it:[]}}return S.alb}
function ftF28Items(){const A=ftF28Alb(false);return A?A.it:[]}
function ftF28Buf(it){const e=it&&BUFS.get(it.buf);return e&&e.buf&&!e.pfMissing?e.buf:null}
function ftF28Len(it){const b=ftF28Buf(it);return b?b.duration:Math.max(0,+it.len||0)}
/* where every song sits: [{it, t0, len, t1}], total seconds. The first song's pause is the lead-in before it. */
function ftF28Layout(items){items=items||ftF28Items();const L=[];let t=0,end=0;
  items.forEach((it,i)=>{const len=ftF28Len(it),gap=i?+it.gap||0:Math.max(0,+it.gap||0);let t0=i?L[i-1].t1+gap:gap;if(i)t0=Math.max(L[i-1].t0,t0);L.push({it,t0,len,t1:t0+len});end=Math.max(end,t0+len);t=t0+len});
  return{L,total:end}}
function ftF28Shape(k,c){k=clamp(k,0,1);return c==='lin'?k:c==='slow'?k*k:Math.sin(k*Math.PI/2)}
/* the gain of a song at x seconds into it (its gain times its fades) */
function ftF28Env(it,len,x){let g=Math.pow(10,(+it.g||0)/20);const fi=+it.fi||0,fo=+it.fo||0;if(fi>0&&x<fi)g*=ftF28Shape(x/fi,it.fc);if(fo>0&&x>len-fo)g*=ftF28Shape((len-x)/fo,it.fc);return g}
function ftF28Fix(it,len){len=len==null?ftF28Len(it):len;it.fi=clamp(+it.fi||0,0,len);it.fo=clamp(+it.fo||0,0,len);if(it.fi+it.fo>len*.999){const k=len*.999/(it.fi+it.fo);it.fi*=k;it.fo*=k}it.g=clamp(+it.g||0,-30,12);it.gap=clamp(+it.gap||0,-600,600)}
const ftF28Tm=s=>{s=Math.max(0,s||0);return Math.floor(s/60)+':'+String(Math.floor(s%60)).padStart(2,'0')+'.'+Math.floor(s%1*10)};
const ftF28Cd=s=>{const f=Math.round(Math.max(0,s)*75);return String(Math.floor(f/4500)).padStart(2,'0')+':'+String(Math.floor(f/75)%60).padStart(2,'0')+':'+String(f%75).padStart(2,'0')};
/* loudness and peak, measured once per recording and kept in the song */
async function ftF28Measure(it){const b=ftF28Buf(it);if(!b)return;let pk=0;for(let c=0;c<b.numberOfChannels;c++){const x=b.getChannelData(c);for(let i=0;i<x.length;i++){const v=x[i]<0?-x[i]:x[i];if(v>pk)pk=v}}
  it.pk=pk>0?+(20*Math.log10(pk)).toFixed(2):-120;try{const v=typeof ftrLufs==='function'?await ftrLufs(b):null;it.lu=v==null?null:+v.toFixed(2)}catch(e){it.lu=null}ftF28Paint()}
function ftF28Add(id,name,src){const A=ftF28Alb(true);if(A.it.length>=FT28.MAX){toast('An album holds 99 songs at most.');return null}const b=BUFS.get(id)&&BUFS.get(id).buf;
  pushUndo();const it={id:'al'+rid(),n:String(name||'Song').slice(0,80),buf:id,g:0,gap:A.it.length?2:0,fi:0,fo:0,fc:'eq',len:b?+b.duration.toFixed(3):0,lu:null,pk:null,src:src||{k:'file'}};
  A.it.push(it);FT28.sel=A.it.length-1;changed(false);ftF28Paint();ftF28Measure(it);return it}
function ftF28AddBuf(buf,name,src){const F=[];for(let c=0;c<buf.numberOfChannels;c++)F.push(buf.getChannelData(c).slice());const id=PF_HOOKS.addAudio(F,buf.sampleRate,name);return ftF28Add(id,name,src)}
async function ftF28AddFile(file){try{const D=await PF_HOOKS.decodeAudio(new Uint8Array(await file.arrayBuffer()),file.name),nm=file.name.replace(/\.[^.]+$/,'');
    const id=PF_HOOKS.addAudio(D.F,D.sr,nm);return ftF28Add(id,nm,{k:'file',name:file.name})}catch(e){toast('Could not read '+file.name+' as audio.');return null}}
function ftF28Pick(){const inp=document.createElement('input');inp.type='file';inp.accept='audio/*,.wav,.aif,.aiff,.flac,.mp3,.m4a';inp.multiple=true;
  inp.onchange=async()=>{for(const f of[...(inp.files||[])])await ftF28AddFile(f)};inp.click()}
/* a song open in a tab: its mix, rendered from bar 1 to its end plus 3 s, trailing silence cut (with 421Brain on, 421Brain renders it) */
function ftF28Tabs(){return typeof PJ==='object'&&PJ?PJ.list.map(p=>({id:p.id,name:p.name||'Song',cur:p.id===PJ.cur})):[]}
async function ftF28Render(prog){const end=songEnd();if(!end)return null;ensureCtx();const sr=ctx.sampleRate;EXCANCEL=false;
  let buf=null;if(typeof nbBounceOk==='function'&&nbBounceOk(0,end)){try{buf=await nbBounce(sr,0,end,3,prog)}catch(e){buf=null}}
  if(!buf)buf=await renderMixChunked(sr,0,end,3,false,null,prog,true);
  let n=buf.length;const C=[];for(let c=0;c<buf.numberOfChannels;c++)C.push(buf.getChannelData(c));const keep=Math.round(sr*.25);
  while(n>keep&&C.every(x=>Math.abs(x[n-1])<1e-5))n--;n=Math.min(buf.length,n+keep);return{F:C.map(x=>x.slice(0,n)),sr}}
async function ftF28AddTab(pid,redo){if(FT28.busy){toast('The album is still rendering a song.');return null}const home=PJ.cur,tab=PJ.list.find(p=>p.id===pid);if(!tab){toast('That song is no longer open.');return null}
  ftF28Stop();FT28.busy=true;const nm=tab.name||'Song';FT28.msg='Rendering '+nm+'…';ftF28Paint();let R=null,err=null;
  try{if(pid!==home)switchProject(pid);R=await ftF28Render(q=>{FT28.msg='Rendering '+nm+'… '+Math.round(q*100)+' %';ftF28PaintMsg()})}
  catch(e){err=e}finally{if(PJ.cur!==home)switchProject(home);FT28.busy=false;FT28.msg='';ftF28Paint()}
  if(err){toast('Could not render '+nm+(err.message?' ('+err.message+')':''));return null}
  if(!R){toast(nm+' is empty, so there is nothing to render.');return null}
  const id=PF_HOOKS.addAudio(R.F,R.sr,nm),src={k:'tab',pid,name:nm};
  if(redo){const it=ftF28Items().find(x=>x.id===redo);if(it){pushUndo();it.buf=id;it.len=+(R.F[0].length/R.sr).toFixed(3);it.lu=null;it.pk=null;it.src=src;ftF28Fix(it);changed(false);ftF28Paint();ftF28Measure(it);toast(nm+' rendered again.');return it}}
  return ftF28Add(id,nm,src)}
function ftF28TabMenu(x,y){const T=ftF28Tabs();openMenu(x,y,T.map(t=>({label:(t.cur?'This song: ':'')+t.name,sub:t.cur?'its mix, rendered':'open in a tab; its mix is rendered',act:()=>ftF28AddTab(t.id)})).concat(['-',{label:'Audio files…',sub:'WAV, FLAC, AIFF, MP3',act:ftF28Pick}]))}
/* playing: one buffer source per song, its fades as gain curves; album time = ctx.currentTime - pl.t0 */
function ftF28Sched(g,it,len,at,off){const P=g.gain,fi=+it.fi||0,fo=+it.fo||0,N=48;P.setValueAtTime(ftF28Env(it,len,off),at);
  try{if(fi>0&&off<fi){const c=new Float32Array(N);for(let i=0;i<N;i++)c[i]=ftF28Env(it,len,off+(fi-off)*i/(N-1));P.setValueCurveAtTime(c,at,fi-off)}
    const s0=Math.max(off,len-fo,fi);if(fo>0&&s0<len){const c=new Float32Array(N);for(let i=0;i<N;i++)c[i]=ftF28Env(it,len,s0+(len-s0)*i/(N-1));P.setValueCurveAtTime(c,at+(s0-off)+1e-4,len-s0-1e-4)}}catch(e){}}
function ftF28Play(T){ftF28Stop();const{L,total}=ftF28Layout();if(!L.length)return false;T=clamp(T==null?FT28.cur:T,0,total);if(T>=total-.05)T=0;
  try{ensureCtx();ctx.resume()}catch(e){return false}if(play.on)stop();const out=ctx.createGain();out.connect(ctx.destination);const now=ctx.currentTime+.06,S0=S,src=[];
  for(const l of L){const b=ftF28Buf(l.it);if(!b||l.t1<=T)continue;const off=Math.max(0,T-l.t0),at=now+Math.max(0,l.t0-T),x=ctx.createBufferSource(),g=ctx.createGain();
    x.buffer=b;ftF28Sched(g,l.it,l.len,at,off);x.connect(g);g.connect(out);x.start(at,off);src.push(x)}
  FT28.pl={out,src,t0:now-T,total,S:S0};ftF28Loop();ftF28Paint();return true}
function ftF28Stop(){const p=FT28.pl;if(!p)return;FT28.pl=null;FT28.cur=clamp(ctx.currentTime-p.t0,0,p.total);try{const t=ctx.currentTime;p.out.gain.setTargetAtTime(0,t,.006);for(const x of p.src)try{x.stop(t+.05)}catch(e){}setTimeout(()=>{try{p.out.disconnect()}catch(e){}},200)}catch(e){}
  if(FT28.raf){cancelAnimationFrame(FT28.raf);FT28.raf=0}ftF28Paint()}
function ftF28Pos(){const p=FT28.pl;return p?clamp(ctx.currentTime-p.t0,0,p.total):FT28.cur}
function ftF28Loop(){FT28.raf=0;const p=FT28.pl;if(!p)return;if(ctx.currentTime-p.t0>=p.total){ftF28Stop();FT28.cur=0;ftF28Paint();return}if(play.on||S!==p.S){ftF28Stop();return}
  ftF28Draw();ftF28PaintMsg();FT28.raf=requestAnimationFrame(ftF28Loop)}
/* the window */
function ftF28Css(){const st=document.createElement('style');st.textContent=`
.ft28{position:fixed;z-index:45;left:50%;top:9vh;transform:translateX(-50%);width:980px;max-width:96vw;max-height:84vh;display:flex;flex-direction:column;background:var(--tm-panel,#121216);border:1px solid var(--tm-line,rgba(255,255,255,.13));border-radius:12px;box-shadow:0 24px 70px rgba(0,0,0,.6);color:var(--tm-ink,#ececf1);font:400 12px Inter,system-ui,sans-serif}
.ft28[hidden]{display:none}.ft28h{display:flex;align-items:center;gap:8px;padding:8px 12px;border-bottom:1px solid var(--tm-line,rgba(255,255,255,.08));cursor:move;touch-action:none}.ft28h b{font-size:13px;font-weight:600}.ft28h small{color:var(--tm-mut,#9f9fab);flex:1}
.ft28 button{min-height:24px;padding:0 10px;border-radius:6px;border:1px solid var(--tm-line,rgba(255,255,255,.14));background:transparent;color:inherit;font:inherit;cursor:pointer}.ft28 button:disabled{opacity:.45;cursor:default}
.ft28 .go{background:var(--tm-accentFill,#2f6fe6);color:var(--tm-onAccent,#fff);border-color:transparent;font-weight:600}
.ft28t{display:flex;align-items:center;gap:8px;padding:8px 12px;flex-wrap:wrap}.ft28t .sp{flex:1}.ft28t .tm{font:500 12px 'JetBrains Mono',ui-monospace,monospace;font-variant-numeric:tabular-nums;min-width:150px}
.ft28 select,.ft28 input{background:var(--tm-panel2,#18181d);color:var(--tm-ink,#ececf1);border:1px solid var(--tm-line,#25252c);border-radius:6px;font:inherit;font-size:11.5px;min-height:24px;box-sizing:border-box}
.ft28 canvas{display:block;width:calc(100% - 24px);height:116px;margin:0 12px;border-radius:7px;cursor:pointer;touch-action:none}
.ft28l{overflow:auto;padding:6px 12px 4px;display:flex;flex-direction:column;gap:2px;min-height:60px}
.ft28r,.ft28hd{display:grid;grid-template-columns:22px minmax(120px,1fr) 70px 58px 66px 60px 62px 58px 58px 78px 76px;gap:5px;align-items:center}
.ft28hd{color:var(--tm-mut,#9f9fab);font-size:10.5px;padding:0 4px}.ft28r{padding:3px 4px;border-radius:7px;border:1px solid transparent}.ft28r.on{border-color:var(--tm-sel,#f5c84c);background:color-mix(in srgb,currentColor 5%,transparent)}
.ft28r .n{min-width:0}.ft28r .n input{width:100%}.ft28r .n small{display:block;color:var(--tm-mut,#9f9fab);font-size:10.5px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.ft28r input[type=number]{width:100%}.ft28r .v{font-variant-numeric:tabular-nums;text-align:right;white-space:nowrap}.ft28r .w{color:var(--tm-bad,#ff7b72)}.ft28r .k{display:flex;gap:2px}.ft28r .k button{min-width:22px;padding:0}
.ft28m{color:var(--tm-mut,#9f9fab);min-height:16px;padding:4px 12px 8px}`;document.head.appendChild(st)}
function ftF28Build(){if(FT28.el)return FT28.el;ftF28Css();const el=document.createElement('div');el.className='ft28';el.hidden=true;el.setAttribute('role','dialog');el.setAttribute('aria-label','Mastering page');el.tabIndex=-1;
  el.innerHTML=`<div class="ft28h"><b>Mastering page</b><small data-a="sub">the album, song after song</small><button data-a="x" title="Close (Esc)" aria-label="Close">✕</button></div>
<div class="ft28t"><button class="go" data-a="add" title="Add a song: the mix of a song open in a tab (rendered), or audio files">Add a song…</button><button data-a="play" title="Play the album from the play head (Space). Click the timeline to move the play head.">Play</button><span class="tm" data-a="tm"></span><i class="sp"></i>
<span title="Every song's gain is set so its integrated loudness meets this target">Match loudness to</span><select data-a="tg" title="Loudness target for Match"><option value="-14">-14 LUFS (streaming)</option><option value="-12">-12 LUFS</option><option value="-10">-10 LUFS</option><option value="-9">-9 LUFS (loud master)</option><option value="q">the quietest song</option></select><button data-a="match" title="Set every song's gain to the target loudness (one undo step)">Match</button></div>
<canvas data-a="cv" title="The album. Click: move the play head. Drag a song: its pause before. Drag a top corner: its fade. Double-click: play from there."></canvas>
<div class="ft28l"><div class="ft28hd"><i></i><span>Song</span><span>Starts</span><span>Length</span><span title="Integrated loudness of the song as rendered, before its gain">Loudness</span><span title="Gain of the song in dB">Gain dB</span><span title="Seconds of silence before the song; below 0 it overlaps the song before (a crossfade)">Pause s</span><span>Fade in s</span><span>Fade out s</span><span>Fade curve</span><i></i></div><div data-a="rows"></div></div>
<div class="ft28m" data-a="msg"></div>`;
  document.body.appendChild(el);FT28.el=el;FT28.cv=el.querySelector('canvas');const q=a=>el.querySelector(`[data-a="${a}"]`);
  el.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;const a=b.dataset.a,its=ftF28Items();
    if(a==='x'){ftF28Close();return}if(a==='add'){const r=b.getBoundingClientRect(),z=ZOOM||1;ftF28TabMenu(r.left/z,r.bottom/z+2);return}if(a==='play'){FT28.pl?ftF28Stop():ftF28Play();return}if(a==='match'){ftF28Match();return}
    const i=+b.dataset.i,it=its[i];if(!it)return;FT28.sel=i;
    if(a==='up'||a==='dn'){const j=a==='up'?i-1:i+1;if(j<0||j>=its.length)return;pushUndo();ftF28Stop();[its[i],its[j]]=[its[j],its[i]];FT28.sel=j;changed(false);ftF28Paint();return}
    if(a==='rm'){pushUndo();ftF28Stop();its.splice(i,1);FT28.sel=Math.min(i,its.length-1);changed(false);ftF28Paint();return}
    if(a==='re'){ftF28AddTab(it.src&&it.src.pid,it.id);return}if(a==='pl'){ftF28Play(ftF28Layout().L[i].t0);return}});
  el.addEventListener('change',e=>{const t=e.target;if(t.dataset.a==='tg'){FT28.tg=t.value==='q'?'q':+t.value;return}const i=+t.dataset.i,k=t.dataset.k,it=ftF28Items()[i];if(!it||!k)return;
    pushUndo();if(k==='n')it.n=String(t.value).trim().slice(0,80)||it.n;else if(k==='fc')it.fc=FT28.FC[t.value]?t.value:'eq';else{const v=parseFloat(t.value);if(Number.isFinite(v))it[k]=v}
    ftF28Fix(it);if(FT28.pl)ftF28Play(ftF28Pos());changed(false);t.blur();ftF28Paint()});
  el.addEventListener('keydown',e=>{if(e.key==='Escape'){ftF28Close();e.stopPropagation();return}const inp=/INPUT|SELECT|TEXTAREA/.test(e.target.tagName);
    if(e.key===' '&&!inp){e.preventDefault();e.stopPropagation();FT28.pl?ftF28Stop():ftF28Play()}});
  el.addEventListener('dragover',e=>{if(e.dataTransfer&&[...e.dataTransfer.types].includes('Files')){e.preventDefault();e.stopPropagation()}});
  el.addEventListener('drop',async e=>{const fs=[...((e.dataTransfer&&e.dataTransfer.files)||[])];if(!fs.length)return;e.preventDefault();e.stopPropagation();for(const f of fs)await ftF28AddFile(f)});
  const h=el.querySelector('.ft28h');h.addEventListener('pointerdown',e=>{if(e.target.closest('button'))return;const r=el.getBoundingClientRect(),z=ZOOM||1;el.style.transform='none';el.style.left=r.left/z+'px';el.style.top=r.top/z+'px';FT28.mv={x:e.clientX/z-r.left/z,y:e.clientY/z-r.top/z};h.setPointerCapture(e.pointerId)});
  h.addEventListener('pointermove',e=>{if(!FT28.mv)return;const z=ZOOM||1;el.style.left=Math.max(0,e.clientX/z-FT28.mv.x)+'px';el.style.top=Math.max(0,e.clientY/z-FT28.mv.y)+'px'});h.addEventListener('pointerup',()=>{FT28.mv=null});
  const cv=FT28.cv;cv.addEventListener('pointerdown',ftF28Down);cv.addEventListener('pointermove',ftF28Move);cv.addEventListener('pointerup',ftF28Up);cv.addEventListener('pointercancel',ftF28Up);
  cv.addEventListener('dblclick',e=>{const H=ftF28Hit(e);if(H)ftF28Play(H.k==='body'?H.l.t0:H.t)});
  new ResizeObserver(()=>{if(!el.hidden)ftF28Draw()}).observe(cv);return el}
function ftF28Open(){ftF28Build().hidden=false;ftF28Paint();try{FT28.el.focus({preventScroll:true})}catch(e){}return true}
function ftF28Close(){if(FT28.el)FT28.el.hidden=true;ftF28Stop()}
function ftF28Toggle(){if(FT28.el&&!FT28.el.hidden)ftF28Close();else ftF28Open()}
/* the timeline: x <-> seconds, hits */
function ftF28Geo(){const cv=FT28.cv,r=cv.getBoundingClientRect(),z=ZOOM||1,w=r.width/z,h=r.height/z,{L,total}=ftF28Layout(),span=Math.max(10,total*1.03),pad=8,k=(w-2*pad)/span;return{r,z,w,h,L,total,pad,k,X:t=>pad+t*k,T:x=>(x-pad)/k}}
function ftF28Hit(e){const G=ftF28Geo(),x=(e.clientX-G.r.left)/G.z,y=(e.clientY-G.r.top)/G.z,t=G.T(x),top=22,bot=G.h-6;
  for(let i=G.L.length-1;i>=0;i--){const l=G.L[i],x0=G.X(l.t0),x1=G.X(l.t1);if(x<x0-4||x>x1+4||y<top-6||y>bot)continue;const fi=G.X(l.t0+(+l.it.fi||0)),fo=G.X(l.t1-(+l.it.fo||0));
    if(y<top+12&&Math.abs(x-fi)<7)return{k:'fi',i,l,t,G};if(y<top+12&&Math.abs(x-fo)<7)return{k:'fo',i,l,t,G};if(x>=x0&&x<=x1)return{k:'body',i,l,t,G}}
  return{k:'empty',t,G}}
function ftF28Down(e){if(e.button)return;const H=ftF28Hit(e);FT28.cv.setPointerCapture(e.pointerId);if(H.k==='empty'||(H.k==='body'&&e.altKey)){FT28.cur=clamp(H.t,0,H.G.total);if(FT28.pl)ftF28Play(FT28.cur);else ftF28Draw();ftF28PaintMsg();return}
  FT28.sel=H.i;const it=H.l.it;FT28.drag={k:H.k,i:H.i,x:e.clientX,v:H.k==='body'?+it.gap||0:H.k==='fi'?+it.fi||0:+it.fo||0,k1:H.G.k*H.G.z,u:false,cur:H.t};ftF28Paint()}
function ftF28Move(e){const d=FT28.drag;if(!d){const H=ftF28Hit(e);FT28.cv.style.cursor=H.k==='fi'||H.k==='fo'?'ew-resize':H.k==='body'?(H.i?'grab':'pointer'):'pointer';return}
  const it=ftF28Items()[d.i];if(!it)return;const dt=(e.clientX-d.x)/d.k1;if(!d.u&&Math.abs(e.clientX-d.x)<3)return;if(!d.u){pushUndo();ftF28Stop();d.u=true}
  const sn=v=>e.shiftKey?v:Math.round(v*10)/10;if(d.k==='body')it.gap=d.i?sn(d.v+dt):Math.max(0,sn(d.v+dt));else if(d.k==='fi')it.fi=Math.max(0,sn(d.v+dt));else it.fo=Math.max(0,sn(d.v-dt));ftF28Fix(it);ftF28Draw();ftF28PaintMsg()}
function ftF28Up(){const d=FT28.drag;FT28.drag=null;if(!d)return;if(d.u){changed(false);ftF28Paint()}else{FT28.cur=clamp(d.cur,0,ftF28Layout().total);if(FT28.pl)ftF28Play(FT28.cur);else ftF28Draw();ftF28PaintMsg()}}
function ftF28Col(n,d){try{const v=getComputedStyle(FT28.el).getPropertyValue(n).trim();return v||d}catch(e){return d}}
function ftF28Draw(){const cv=FT28.cv;if(!cv||FT28.el.hidden)return;const G=ftF28Geo(),dpr=(window.devicePixelRatio||1),W=Math.max(1,Math.round(G.r.width*dpr)),Hh=Math.max(1,Math.round(G.r.height*dpr));
  if(cv.width!==W||cv.height!==Hh){cv.width=W;cv.height=Hh}const g=cv.getContext('2d'),s=W/G.w,hr=(typeof LOOK==='object'&&typeof LOOK.hair==='function')?LOOK.hair(s):1/s;g.setTransform(s,0,0,s,0,0);
  const ink=ftF28Col('--tm-ink','#ececf1'),mut=ftF28Col('--tm-mut','#9f9fab'),acc=ftF28Col('--tm-accent','#8fb7ff'),sel=ftF28Col('--tm-sel','#f5c84c'),bg=ftF28Col('--tm-panel2','#18181d'),ln=ftF28Col('--tm-line','#2a2a33');
  g.fillStyle=bg;g.fillRect(0,0,G.w,G.h);const top=22,bot=G.h-6,mid=(top+bot)/2,amp=(bot-top)/2;g.lineWidth=hr;
  /* minute ticks */
  g.font='10px Inter,system-ui,sans-serif';g.textBaseline='top';const step=G.total>1200?300:G.total>300?60:G.total>60?15:5;
  for(let t=0;t<=G.total*1.03+step;t+=step){const x=Math.round(G.X(t)*s)/s;if(x>G.w)break;g.fillStyle=ln;g.fillRect(x,0,hr,G.h);g.fillStyle=mut;if(x+34<G.w)g.fillText(ftF28Tm(t).replace(/\.\d$/,''),x+3,3)}
  G.L.forEach((l,i)=>{const x0=G.X(l.t0),x1=G.X(l.t1),it=l.it,b=BUFS.get(it.buf),P=b&&b.peaks,on=i===FT28.sel;
    g.fillStyle=`color-mix(in srgb,${acc} ${on?22:12}%,transparent)`;g.fillRect(x0,top,x1-x0,bot-top);
    if(P&&x1-x0>1){g.fillStyle=`color-mix(in srgb,${acc} 80%,transparent)`;const N=P.length/2;g.beginPath();for(let x=Math.floor(x0);x<x1;x++){const a=Math.floor((x-x0)/(x1-x0)*N),c=Math.max(a+1,Math.floor((x+1-x0)/(x1-x0)*N));let mn=0,mx=0;for(let j=a;j<c&&j<N;j++){if(P[2*j]<mn)mn=P[2*j];if(P[2*j+1]>mx)mx=P[2*j+1]}
        const e=ftF28Env(it,l.len,(x+.5-x0)/G.k),hi=Math.min(1,mx*e),lo=Math.max(-1,mn*e);g.rect(x,mid-hi*amp,1,Math.max(hr,(hi-lo)*amp))}g.fill()}
    /* the envelope line and the fade handles */
    g.strokeStyle=ink;g.lineWidth=hr;g.beginPath();const g0=Math.pow(10,(+it.g||0)/20),n=Math.max(2,Math.min(200,Math.round(x1-x0)));
    for(let j=0;j<=n;j++){const x=x0+(x1-x0)*j/n,e=ftF28Env(it,l.len,l.len*j/n)/g0;const y=bot-(bot-top)*clamp(e,0,1);j?g.lineTo(x,y):g.moveTo(x,y)}g.stroke();
    g.fillStyle=on?sel:ink;for(const xh of[G.X(l.t0+(+it.fi||0)),G.X(l.t1-(+it.fo||0))]){g.beginPath();g.arc(xh,top+1,3,0,Math.PI*2);g.fill()}
    g.strokeStyle=on?sel:`color-mix(in srgb,${ink} 35%,transparent)`;g.lineWidth=on?2*hr:hr;g.strokeRect(x0,top,x1-x0,bot-top);
    /* the CD track mark and the name */
    g.fillStyle=on?sel:ink;g.beginPath();g.moveTo(x0,top-1);g.lineTo(x0+5,top-6);g.lineTo(x0-5,top-6);g.closePath();g.fill();
    g.save();g.beginPath();g.rect(x0,top,Math.max(0,x1-x0),bot-top);g.clip();g.fillStyle=ink;g.font='600 11px Inter,system-ui,sans-serif';g.fillText((i+1)+'  '+it.n,x0+5,top+4);g.restore();
    if(i){const p=G.L[i-1],gap=l.t0-p.t1;if(Math.abs(gap)>.01){g.fillStyle=gap<0?sel:mut;g.font='10px Inter,system-ui,sans-serif';const tx=(gap<0?'× ':'')+Math.abs(gap).toFixed(1)+' s',xm=(G.X(p.t1)+x0)/2-g.measureText(tx).width/2;g.fillText(tx,gap<0?x0+2:xm,bot-12)}}});
  if(!G.L.length){g.fillStyle=mut;g.font='12px Inter,system-ui,sans-serif';g.textAlign='center';g.fillText('No songs yet. Add a song, or drop audio files here.',G.w/2,mid-6);g.textAlign='left'}
  const ph=G.X(ftF28Pos());g.fillStyle=FT28.pl?sel:ink;g.fillRect(ph-hr/2,0,Math.max(hr,1/s*1.5),G.h)}
function ftF28PaintMsg(){const el=FT28.el;if(!el||el.hidden)return;const{total}=ftF28Layout(),q=a=>el.querySelector(`[data-a="${a}"]`);q('tm').textContent=ftF28Tm(ftF28Pos())+' / '+ftF28Tm(total);q('msg').textContent=FT28.msg||
  'Fortuan 4:2:1 keeps the album in this song\'s file. Space plays it from the play head; playing the song stops it.'}
function ftF28Paint(){const el=FT28.el;if(!el||el.hidden)return;const q=a=>el.querySelector(`[data-a="${a}"]`),its=ftF28Items(),{L,total}=ftF28Layout(its);
  q('play').textContent=FT28.pl?'Stop':'Play';q('play').disabled=!L.length;q('match').disabled=!its.length||FT28.busy;q('add').disabled=FT28.busy;q('tg').value=String(FT28.tg);
  q('sub').textContent=its.length?its.length+' song'+(its.length>1?'s':'')+', '+ftF28Tm(total).replace(/\.\d$/,''):'the album, song after song';
  const rows=q('rows');if(!(rows.contains(document.activeElement)&&/INPUT|SELECT/.test(document.activeElement.tagName))){
    rows.innerHTML=its.map((it,i)=>{const l=L[i],b=ftF28Buf(it),pk=it.pk==null?null:it.pk+(+it.g||0),src=it.src&&it.src.k==='tab'?'from the song "'+(it.src.name||'')+'"':it.src&&it.src.name?'file '+it.src.name:'audio file',
      tabOpen=it.src&&it.src.k==='tab'&&PJ.list.some(p=>p.id===it.src.pid);
      return`<div class="ft28r${i===FT28.sel?' on':''}"><button data-a="pl" data-i="${i}" title="Play from the start of this song" style="padding:0;min-width:22px">${i+1}</button>
<div class="n"><input data-i="${i}" data-k="n" value="${esc(it.n)}" title="The song's name on the album" aria-label="Song name"><small>${b?esc(src):'<span class="w">its audio is missing</span>'}</small></div>
<span class="v" title="Where the song starts on the album; CD time (minutes:seconds:frames) ${ftF28Cd(l.t0)}">${ftF28Tm(l.t0)}</span><span class="v">${ftF28Tm(l.len)}</span>
<span class="v${pk!=null&&pk>-1?' w':''}" title="${pk==null?'measuring…':'Peak after gain: '+pk.toFixed(1)+' dBFS'+(pk>-1?' (over -1 dB: part 2\'s export limiter will catch it, or lower the gain)':'')}">${it.lu==null?(b?'…':''):it.lu.toFixed(1)+' LU'}</span>
<input type="number" step="0.1" min="-30" max="12" data-i="${i}" data-k="g" value="${(+it.g||0).toFixed(1)}" title="Gain of this song in dB">
<input type="number" step="0.1" data-i="${i}" data-k="gap" value="${(+it.gap||0).toFixed(1)}" title="${i?'Seconds of silence before this song; below 0 it overlaps the song before (a crossfade)':'Lead-in: seconds of silence before the first song'}">
<input type="number" step="0.1" min="0" data-i="${i}" data-k="fi" value="${(+it.fi||0).toFixed(1)}" title="Fade in, seconds">
<input type="number" step="0.1" min="0" data-i="${i}" data-k="fo" value="${(+it.fo||0).toFixed(1)}" title="Fade out, seconds">
<select data-i="${i}" data-k="fc" title="Shape of both fades: Smooth keeps the loudness even in a crossfade (equal power), Straight is linear, Slow drops late">${Object.keys(FT28.FC).map(k=>`<option value="${k}"${(it.fc||'eq')===k?' selected':''}>${FT28.FC[k]}</option>`).join('')}</select>
<span class="k"><button data-a="up" data-i="${i}" title="Move up" aria-label="Move up"${i?'':' disabled'}>↑</button><button data-a="dn" data-i="${i}" title="Move down" aria-label="Move down"${i<its.length-1?'':' disabled'}>↓</button>${tabOpen?`<button data-a="re" data-i="${i}" title="Render this song again from its tab (after a mix change)" aria-label="Render again">⟳</button>`:''}<button data-a="rm" data-i="${i}" title="Remove from the album" aria-label="Remove">✕</button></span></div>`}).join('')||'<div class="ft28m" style="padding:6px 4px">Add the songs of the album: a song open in a tab (its mix is rendered) or audio files.</div>'}
  ftF28Draw();ftF28PaintMsg()}
function ftF28Match(){const its=ftF28Items().filter(it=>it.lu!=null);if(!its.length){toast('The songs are still being measured.');return}const tg=FT28.tg==='q'?Math.min(...its.map(it=>it.lu)):+FT28.tg;
  pushUndo();let hot=0;for(const it of its){it.g=+clamp(tg-it.lu,-30,12).toFixed(1);if(it.pk!=null&&it.pk+it.g>-1)hot++}changed(false);if(FT28.pl)ftF28Play(ftF28Pos());ftF28Paint();
  toast('Every song now meets '+tg.toFixed(1)+' LUFS'+(hot?'; '+hot+' would peak over -1 dB (part 2\'s export limiter, or a limiter in the master chain, catches that)':'')+'.')}
/* undo, a song switch or another tab: show what the song now holds */
{const _c=changed;changed=function(){const r=_c.apply(this,arguments);try{if(FT28.el&&!FT28.el.hidden&&!FT28.drag&&!FT28.raf)requestAnimationFrame(ftF28Paint)}catch(e){}return r}}
FT_HOOKS.album={open:ftF28Open,close:ftF28Close,toggle:ftF28Toggle,items:ftF28Items,layout:ftF28Layout,env:ftF28Env,shape:ftF28Shape,addBuf:ftF28AddBuf,addFile:ftF28AddFile,addTab:ftF28AddTab,
  play:ftF28Play,stop:ftF28Stop,playing:()=>!!FT28.pl,pos:ftF28Pos,measure:ftF28Measure,state:()=>FT28};
