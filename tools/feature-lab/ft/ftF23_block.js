/* v0.606 (task FT-F23) Slice audio to pads or the Sampler. Right-click an audio clip > Slice..., or the command smp.slice. Slice points from hits, the beat grid or equal parts; click a slice to hear it, double-click adds a point, drag moves one, Alt-click or right-click removes it.
   To pads: a new Drum kit with a 'smp' pad per slice (first 16). To Sampler: a Sampler in slice mode (I.slices = [[from,to]] as fractions, notes C2 and up play slice 1, 2, 3...). Both can add a MIDI clip that plays the slices in the original order. Hook FT_HOOKS.slicer = {open, close, points, make}. Command smp.slice. No settings rows. */
const FTSL={el:null,t:null,c:null,B:null,pts:[],r0:0,r1:0,mode:'hits',grid:.5,n:8,sel:-1,drag:-1,src:null,msg:'',inO:true};
const ftSlNote0=36;
function ftSlSec(c,b){/* beat on the clip's own timeline to seconds in the buffer */if(c.warp&&c.warp.on&&c.warp.pts&&c.warp.pts.length>1){const P=c.warp.pts;let i=1;while(i<P.length-1&&P[i].b<b)i++;const a=P[i-1],z=P[i];return a.s+(z.s-a.s)*(b-a.b)/Math.max(1e-9,z.b-a.b)}return b*60/S.bpm}
function ftSlBeat(c,s){return(c.warp&&c.warp.on&&c.warp.pts&&c.warp.pts.length>1?warpMap(c.warp.pts,s):s*S.bpm/60)-c.off}
function ftSlPoints(){/* the slice starts, in seconds of the buffer, inside the clip's part of it; the first is always the start of the part */
  const F=FTSL,B=F.B,c=F.c;if(!B)return;const r0=F.r0,r1=F.r1;let p=[];
  if(F.mode==='hits'){p=audioOnsets(B.buf).filter(s=>s>r0+.02&&s<r1-.02)}
  else if(F.mode==='grid'){const a=c.off,b=c.off+c.len;for(let x=Math.ceil(a/F.grid-1e-9)*F.grid;x<b-1e-6;x+=F.grid){const s=ftSlSec(c,x);if(s>r0+.005&&s<r1-.005)p.push(s)}}
  else{const n=Math.max(2,Math.min(64,F.n|0));for(let i=1;i<n;i++)p.push(r0+(r1-r0)*i/n)}
  F.pts=[r0,...p.filter(s=>s>r0+.005)];F.sel=-1;
  if(F.pts.length>64)F.pts.length=64}
function ftSlSlices(){const F=FTSL,P=F.pts.slice().sort((a,b)=>a-b),o=[];for(let i=0;i<P.length;i++)o.push([P[i],i+1<P.length?P[i+1]:F.r1]);return o.filter(x=>x[1]-x[0]>.004)}
function ftSlOpen(t,c){if(!t||!c){const sel=typeof selC!=='undefined'&&selC?findClip(selC):null;if(sel){t=sel.t;c=sel.c}}
  if(!c||c.notes||!BUFS.has(c.buf)){toast('Select an audio clip first, then Slice.');return false}
  const F=FTSL;F.t=t;F.c=c;F.B=BUFS.get(c.buf);F.msg='';const D=F.B.buf.duration;
  F.r0=Math.max(0,Math.min(D,ftSlSec(c,c.off)));F.r1=Math.max(F.r0+.01,Math.min(D,ftSlSec(c,c.off+c.len)));
  ftSlBuild().hidden=false;ftSlPoints();ftSlPaint();return true}
function ftSlClose(){ftSlStop();if(FTSL.el)FTSL.el.hidden=true}
function ftSlStop(){if(FTSL.src){try{FTSL.src.stop()}catch(e){}FTSL.src=null}}
function ftSlPlay(i){const F=FTSL,L=ftSlSlices()[i];if(!L||!F.B)return;ftSlStop();ensureCtx();if(ctx.state!=='running')ctx.resume();const s=ctx.createBufferSource(),g=ctx.createGain(),w=ctx.currentTime+.005;s.buffer=F.B.buf;g.gain.setValueAtTime(.85,w);g.gain.setValueAtTime(.85,w+L[1]-L[0]-.004);g.gain.linearRampToValueAtTime(0,w+L[1]-L[0]);s.connect(g);g.connect(typeof prevIn!=='undefined'?prevIn:ctx.destination);s.start(w,L[0],L[1]-L[0]+.01);F.src=s;s.onended=()=>{if(F.src===s)F.src=null}}
function ftSlSliceAt(sec){const L=ftSlSlices();for(let i=0;i<L.length;i++)if(sec>=L[i][0]&&sec<L[i][1])return i;return -1}
/* the two results */
function ftSlNotes(c,L,first){const N=[];for(let i=0;i<L.length;i++){const a=ftSlBeat(c,L[i][0]),b=ftSlBeat(c,L[i][1]);if(a<-1e-6||a>=c.len-1e-6)continue;N.push({p:first+i,s:Math.max(0,a),l:Math.max(.03,Math.min(b,c.len)-Math.max(0,a)),v:.85})}return N}
function ftSlClip(t,c,L,first,name){const N=ftSlNotes(c,L,first);if(!N.length)return null;const k=mkClip({start:c.start,len:c.len,name:name||'Slices',notes:N});t.clips.push(k);return k}
function ftSlMake(kind,o){o=o||{};const F=FTSL,c=F.c,L=ftSlSlices();if(!c||!F.B||!L.length){toast('Nothing to slice.');return null}
  pushUndo();const D=F.B.buf.duration,bid=c.buf,nm=String(c.name||'Audio').replace(/\.[a-z0-9]+$/i,'').slice(0,24);let t,k=null,first=ftSlNote0;
  if(kind==='pads'){t=mkTrack('inst','drums',nm+' slices',F.t&&F.t.color);const I=t.inst,pads=defaultPads();I.pads=pads;I.psel=0;
    for(let i=0;i<16;i++){const q=L[i];if(!q){pads[i]={...pads[i],type:'off',name:'Empty',mute:false};continue}pads[i]={type:'smp',name:'Slice '+(i+1),tune:0,dec:1,tone:.5,lvl:.8,pan:0,mute:false,buf:bid,s:q[0],e:q[1]}}
    S.tracks.push(t);if(L.length>16)F.msg='The first 16 slices went to the pads; use the Sampler for more.'}
  else{t=mkTrack('inst','sampler',nm+' slices',F.t&&F.t.color);Object.assign(t.inst,{buf:bid,mode:'oneshot',tune:0,start:0,end:1,slices:L.map(q=>[+(q[0]/D).toFixed(6),+(q[1]/D).toFixed(6)])});S.tracks.push(t)}
  if(o.clip!==false)k=ftSlClip(t,c,L.slice(0,kind==='pads'?16:64),first,nm+' slices');
  if(typeof selectTrack==='function')try{selectTrack(t.id)}catch(e){}changed(true);toast((kind==='pads'?'Drum kit':'Sampler')+' made with '+Math.min(L.length,kind==='pads'?16:64)+' slices'+(k?' and a clip that plays them in order':'')+'. Undo takes it back.');return{track:t,clip:k,n:L.length}}
/* playing: a pad of type smp and a Sampler with slices (called from padPlay and sampPlay) */
function ftSlHit(c,dest,B,s0,s1,w,gain,rate){if(!B||!(s1>s0))return;const src=c.createBufferSource(),g=c.createGain(),len=(s1-s0)/rate;src.buffer=B;src.playbackRate.value=rate;g.gain.setValueAtTime(0,w);g.gain.linearRampToValueAtTime(gain,w+.002);g.gain.setValueAtTime(gain,w+Math.max(.003,len-.006));g.gain.linearRampToValueAtTime(0,w+len);src.connect(g);g.connect(dest);src.start(w,s0,s1-s0+.01);src.stop(w+len+.02);reg(c,src)}
function ftSlPad(c,I,dest,i,w,v){const pd=I.pads[i],B=pd.buf?sampleBuf(pd.buf):null;if(!B)return;const out=c.createGain(),pn=c.createStereoPanner();out.gain.value=pd.lvl*v;pn.pan.value=pd.pan;out.connect(pn);pn.connect(dest);
  const rate=Math.pow(2,(pd.tune||0)/12),s0=pd.s||0,s1=Math.min(B.duration,pd.e||B.duration);ftSlHit(c,out,B,s0,Math.min(s1,s0+(s1-s0)*Math.max(.05,pd.dec||1)),w,1,rate)}
function ftSlSamp(c,I,dest,p,w,dur,v){const n=I.slices.length,i=((p-ftSlNote0)%n+n)%n;let B=sampleBuf(I.buf);if(!B)return true;const q=I.slices[i],D=B.duration,out=c.createGain();out.gain.value=v*(I.gain||.8);out.connect(dest);
  ftSlHit(c,out,B,q[0]*D,q[1]*D,w,1,Math.pow(2,(I.tune||0)/12));return true}
/* window */
function ftSlBuild(){if(FTSL.el)return FTSL.el;const st=document.createElement('style');st.textContent=`
.ftsl{position:fixed;z-index:45;left:50%;top:12vh;transform:translateX(-50%);width:720px;max-width:96vw;display:flex;flex-direction:column;background:var(--tm-panel,#121216);border:1px solid rgba(255,255,255,.13);border-radius:12px;box-shadow:0 24px 70px rgba(0,0,0,.5);color:var(--tm-ink,#ececf1);font-size:12px}
.ftsl[hidden]{display:none}.ftslh{display:flex;align-items:center;gap:8px;padding:8px 12px;border-bottom:1px solid rgba(255,255,255,.08);cursor:move;touch-action:none}.ftslh b{font-size:13px;font-weight:600;flex:1}.ftslh button{min-height:22px;min-width:26px}
.ftslb{padding:10px 12px;display:flex;flex-direction:column;gap:8px}.ftslt{display:flex;align-items:center;gap:8px;flex-wrap:wrap}.ftslt select,.ftslt input{background:var(--tm-panel2,#18181d);color:var(--tm-ink,#ececf1);border:1px solid rgba(255,255,255,.14);border-radius:6px;min-height:26px;padding:0 8px;font-size:12px;box-sizing:border-box}.ftslt input{width:64px}
.ftslc{width:100%;height:150px;display:block;border:1px solid rgba(255,255,255,.1);border-radius:8px;background:var(--tm-panel2,#18181d);cursor:pointer;touch-action:none}.ftslm{color:var(--tm-mut,#9f9fab);min-height:16px}
.ftslf{display:flex;align-items:center;gap:8px;padding:8px 12px;border-top:1px solid rgba(255,255,255,.08);flex-wrap:wrap}.ftslf .sp{flex:1}.ftslf button{min-height:26px;padding:0 12px}.ftslf .go{background:var(--tm-accentFill,#2f6fe6);color:var(--tm-onAccent,#fff);border:0;border-radius:7px;font-weight:600}`;document.head.appendChild(st);
  const el=document.createElement('div');el.className='ftsl';el.hidden=true;el.setAttribute('role','dialog');el.setAttribute('aria-label','Slice audio');
  el.innerHTML=`<div class="ftslh"><b>Slice audio</b><button data-a="x" title="Close (Esc)" aria-label="Close">✕</button></div><div class="ftslb">
<div class="ftslt"><label>Cut at <select data-a="mode" title="Where the slices start"><option value="hits">Hits</option><option value="grid">The beat grid</option><option value="equal">Equal parts</option></select></label>
<label data-a="gl">Every <select data-a="grid" title="Grid size in beats"><option value=".25">1/16</option><option value=".5">1/8</option><option value="1">1/4</option><option value="2">1/2</option><option value="4">1 bar</option></select></label>
<label data-a="nl">Parts <input type="number" data-a="n" min="2" max="64" value="8" title="How many equal parts"></label><button data-a="redo" title="Find the points again (your edits are replaced)">Find again</button><span class="ftslm" data-a="cnt"></span></div>
<canvas class="ftslc" data-a="cv" aria-label="Slices" title="Click a slice to hear it. Double-click adds a point, drag moves one, Alt-click or right-click removes it."></canvas><div class="ftslm" data-a="msg"></div></div>
<div class="ftslf"><label title="Also write a MIDI clip that plays the slices in the original order"><input type="checkbox" data-a="clip" checked> Add a clip that plays them in order</label><i class="sp"></i><button data-a="pads" title="A new Drum kit, one pad per slice (first 16)">To pads</button><button class="go" data-a="samp" title="A new Sampler in slice mode: notes from C2 play slice 1, 2, 3...">To Sampler</button></div>`;
  document.body.appendChild(el);FTSL.el=el;const q=a=>el.querySelector(`[data-a="${a}"]`),cv=q('cv');
  const xs=e=>{const r=cv.getBoundingClientRect(),z=ZOOM||1;return Math.max(0,Math.min(1,(e.clientX-r.left)/Math.max(1,r.width)))},sx=f=>FTSL.r0+f*(FTSL.r1-FTSL.r0),near=e=>{const r=cv.getBoundingClientRect();let b=-1,d=7;FTSL.pts.forEach((s,i)=>{if(i===0)return;const x=(s-FTSL.r0)/(FTSL.r1-FTSL.r0)*r.width,dd=Math.abs(x-(e.clientX-r.left));if(dd<d){d=dd;b=i}});return b};
  cv.addEventListener('pointerdown',e=>{if(e.button===2)return;const i=near(e);if(e.altKey&&i>0){FTSL.pts.splice(i,1);ftSlPaint();return}if(i>0){FTSL.drag=i;cv.setPointerCapture(e.pointerId);return}const k=ftSlSliceAt(sx(xs(e)));FTSL.sel=k;ftSlPaint();if(k>=0)ftSlPlay(k)});
  cv.addEventListener('pointermove',e=>{if(FTSL.drag<0)return;const s=Math.max(FTSL.r0+.005,Math.min(FTSL.r1-.005,sx(xs(e))));FTSL.pts[FTSL.drag]=s;ftSlPaint(true)});
  cv.addEventListener('pointerup',()=>{if(FTSL.drag>=0){FTSL.drag=-1;ftSlPaint()}});
  cv.addEventListener('dblclick',e=>{if(near(e)>0)return;const s=sx(xs(e));if(FTSL.pts.length<64){FTSL.pts.push(s);FTSL.pts.sort((a,b)=>a-b);ftSlPaint()}});
  cv.addEventListener('contextmenu',e=>{e.preventDefault();const i=near(e);if(i>0){FTSL.pts.splice(i,1);ftSlPaint()}});
  el.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;const a=b.dataset.a;if(a==='x')ftSlClose();else if(a==='redo'){ftSlPoints();ftSlPaint()}else if(a==='pads'||a==='samp'){const r=ftSlMake(a==='pads'?'pads':'samp',{clip:q('clip').checked});if(r){FTSL.msg=FTSL.msg||'';ftSlPaint()}}});
  el.addEventListener('change',e=>{const a=e.target.dataset.a;if(a==='mode'){FTSL.mode=e.target.value;ftSlPoints();ftSlPaint()}else if(a==='grid'){FTSL.grid=+e.target.value;ftSlPoints();ftSlPaint()}else if(a==='n'){FTSL.n=+e.target.value||8;ftSlPoints();ftSlPaint()}});
  const h=el.querySelector('.ftslh');let dr=null;h.addEventListener('pointerdown',e=>{if(e.target.closest('button'))return;const r=el.getBoundingClientRect(),z=ZOOM||1;el.style.transform='none';el.style.left=r.left/z+'px';el.style.top=r.top/z+'px';dr={x:e.clientX/z-r.left/z,y:e.clientY/z-r.top/z};h.setPointerCapture(e.pointerId)});
  h.addEventListener('pointermove',e=>{if(!dr)return;const z=ZOOM||1;el.style.left=Math.max(0,e.clientX/z-dr.x)+'px';el.style.top=Math.max(0,e.clientY/z-dr.y)+'px'});h.addEventListener('pointerup',()=>{dr=null});
  el.addEventListener('keydown',e=>{if(e.key==='Escape'){ftSlClose();e.stopPropagation()}e.stopPropagation()});return el}
function ftSlPaint(){const F=FTSL,el=F.el;if(!el||el.hidden||!F.B)return;const q=a=>el.querySelector(`[data-a="${a}"]`),cv=q('cv'),{g,w,h}=fit(cv),P=F.B.peaks,N=P.length/2,D=F.B.buf.duration,mid=h/2,col=getComputedStyle(el).getPropertyValue('--tm-ink').trim()||'#ececf1';
  g.clearRect(0,0,w,h);const L=ftSlSlices();
  L.forEach((s,i)=>{const x0=(s[0]-F.r0)/(F.r1-F.r0)*w,x1=(s[1]-F.r0)/(F.r1-F.r0)*w;g.fillStyle=i===F.sel?'rgba(245,200,76,.22)':(i%2?'rgba(255,255,255,.03)':'rgba(255,255,255,.07)');g.fillRect(x0,0,x1-x0,h);g.fillStyle='rgba(255,255,255,.45)';g.font='10px Inter,sans-serif';if(x1-x0>14)g.fillText(String(i+1),x0+4,12)});
  g.fillStyle=col;g.globalAlpha=.85;const pw=Math.max(1,Math.floor(w));for(let x=0;x<pw;x++){const t=F.r0+x/pw*(F.r1-F.r0),k=Math.min(N-1,Math.floor(t/D*N)),a=Math.max(.5,P[2*k+1]*mid*.92),b=Math.max(.5,-P[2*k]*mid*.92);g.fillRect(x,mid-a,1,a+b)}g.globalAlpha=1;
  g.fillStyle='#f5c84c';F.pts.forEach((s,i)=>{if(i===0)return;const x=Math.round((s-F.r0)/(F.r1-F.r0)*w);g.fillRect(x-.5,0,1.5,h);g.fillRect(x-3,0,7,5)});
  q('cnt').textContent=L.length+' slices';q('msg').textContent=F.msg||'';q('gl').hidden=F.mode!=='grid';q('nl').hidden=F.mode!=='equal';q('mode').value=F.mode}
FT_HOOKS.slicer={open:ftSlOpen,close:ftSlClose,points:()=>FTSL.pts.slice(),slices:ftSlSlices,make:ftSlMake,state:FTSL};
