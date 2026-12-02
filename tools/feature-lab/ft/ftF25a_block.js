/* v0.500 (task FT-F25a): Reference A/B, part 1 (starred card F25). Up to eight reference songs in one panel. Each is measured once for integrated
   loudness (ITU-R BS.1770: K-weighting, 400 ms blocks, absolute gate -70 LUFS, relative gate -10 LU, counted as it is played: a mono file sounds on both sides)
   and plays with a gain that brings it to the target: the mix as the loudness map measured it, or -14 or -9 LUFS. One key (Shift+X, command ref.flip) flips
   between the mix and the reference at the same song position, or at the reference's own cue; the flip is a 12 ms cross-fade (setTargetAtTime), so it makes no click.
   The mix keeps running underneath: meters and the loudness map still read it. Not saved in the project (decoded audio is large): the list is kept for the session.
   Wiring, made when the first reference is added: MON.out -> mixG -> destination, reference sources -> own gain -> refG -> destination (gain 1 and 0: the mix is unchanged until a flip).
   The old single reference (REF, Map menu, dropping a file on the Map or the Mixer) now fills this list: refLoad, refToggle, refRemove, refSync call it.
   Hook FT_HOOKS.reference = {open, close, flip, select(i), add(file), addBuf(buf,name), slots, lufs(buf), target, gainDb(i), mixLufs}. Command ref.flip, ref.panel.
   Part 2 (F25b) adds spectra overlaid and the listening modes on top of this list. No settings rows. */
const FTR={slots:[],act:-1,last:-1,target:'mix',el:null,ctx:null,mixG:null,refG:null,src:null,sg:null,si:-1,pass:-1,t0:0,off:0,drag:null,msg:'',n:0};
const FTR_MAX=8,FTR_TG={mix:'The mix',a:-14,b:-9};
/* integrated loudness of an AudioBuffer in LUFS, as played; async in two slices (one per channel) so the page stays awake. Returns null for silence. */
async function ftrLufs(buf){const sr=buf.sampleRate,n=buf.length,seg=Math.max(1,Math.round(sr*.1)),ns=Math.floor(n/seg);if(ns<4)return null;
  const P=[];for(let c=0;c<2;c++){const x=buf.getChannelData(Math.min(c,buf.numberOfChannels-1)),y=kFilter(x,sr),p=new Float64Array(ns);for(let s=0;s<ns;s++){let a=0;for(let i=s*seg,e=i+seg;i<e;i++)a+=y[i]*y[i];p[s]=a/seg}P.push(p);await new Promise(r=>setTimeout(r,0))}
  const B=[];for(let s=0;s+4<=ns;s++){const z=(P[0][s]+P[0][s+1]+P[0][s+2]+P[0][s+3]+P[1][s]+P[1][s+1]+P[1][s+2]+P[1][s+3])/4;B.push(z)}
  const L=z=>-.691+10*Math.log10(z),a=B.filter(z=>z>0&&L(z)>-70);if(!a.length)return null;const m1=a.reduce((p,z)=>p+z,0)/a.length,g=L(m1)-10,b=a.filter(z=>L(z)>g);if(!b.length)return null;return L(b.reduce((p,z)=>p+z,0)/b.length)}
/* the mix's integrated loudness from the loudness map's measured cells (the map reads at a low sample rate: good to about a dB for very bright music), null when not measured */
function ftrMixLufs(){const D=typeof MAP==='object'&&MAP.d;if(!D||!D.lu||!D.st)return null;const v=[];for(let i=0;i<D.N;i++)if(D.st[i]===2&&D.lu[i]>-70)v.push(Math.pow(10,(D.lu[i]+.691)/10));if(v.length<8)return null;
  const m=v.reduce((a,b)=>a+b,0)/v.length,g=-.691+10*Math.log10(m)-10,w=v.filter(z=>-.691+10*Math.log10(z)>g);if(!w.length)return null;return -.691+10*Math.log10(w.reduce((a,b)=>a+b,0)/w.length)}
function ftrTarget(){const t=FTR.target;if(t==='a')return{v:-14,src:'-14 LUFS'};if(t==='b')return{v:-9,src:'-9 LUFS'};const m=ftrMixLufs();return m!=null?{v:m,src:'the mix, '+m.toFixed(1)+' LUFS'}:{v:-14,src:'-14 LUFS (the mix is not measured yet)',unmeasured:1}}
const ftrDb=g=>20*Math.log10(Math.max(1e-6,g));
function ftrGainDb(i){const s=FTR.slots[i];if(!s||s.lufs==null)return 0;return clamp(ftrTarget().v-s.lufs+(s.trim||0),-30,24)}
function ftrPeakDb(s){if(s.pk==null){let m=0;for(let c=0;c<s.buf.numberOfChannels;c++){const x=s.buf.getChannelData(c);for(let i=0;i<x.length;i+=1)if(Math.abs(x[i])>m)m=Math.abs(x[i])}s.pk=m}return ftrDb(s.pk)}
function ftrWire(){if(!ctx||!MON)return false;if(FTR.ctx===ctx&&FTR.mixG)return true;const m=ctx.createGain(),r=ctx.createGain();r.gain.value=FTR.act>=0?1:0;m.gain.value=FTR.act>=0?0:1;
  try{MON.out.disconnect(ctx.destination)}catch(e){try{MON.out.disconnect()}catch(e2){}}MON.out.connect(m);m.connect(ctx.destination);r.connect(ctx.destination);FTR.ctx=ctx;FTR.mixG=m;FTR.refG=r;FTR.src=null;FTR.sg=null;return true}
function ftrFade(){if(!FTR.mixG)return;const t=ctx.currentTime,a=FTR.act>=0;FTR.mixG.gain.setTargetAtTime(a?0:1,t,.004);FTR.refG.gain.setTargetAtTime(a?1:0,t,.004)}
function ftrKill(){const x=FTR.src,g=FTR.sg;FTR.src=null;FTR.sg=null;FTR.si=-1;if(!x)return;try{const t=ctx.currentTime;g.gain.setTargetAtTime(0,t,.004);x.onended=()=>{try{x.disconnect();g.disconnect()}catch(e){}};x.stop(t+.06)}catch(e){}}
function ftrMirror(){const s=FTR.slots[FTR.act>=0?FTR.act:FTR.last>=0?FTR.last:FTR.slots.length-1];REF.buf=s?s.buf:null;REF.name=s?s.name:'';REF.on=FTR.act>=0}
/* called by refSync (every frame, and 30 times a second in the background): starts the active reference at the song position or its cue, stops it when the song stops */
function ftrSync(force){if(FTR.act<0||!play.on||!ctx||!FTR.slots[FTR.act]){if(FTR.src)ftrKill();return}const s=FTR.slots[FTR.act];
  if(FTR.src&&!force&&FTR.si===FTR.act&&FTR.pass===play.pass)return;if(!ftrWire())return;ftrKill();
  const off=s.at==='cue'&&s.cue!=null?s.cue:Math.max(0,curDisp()*60/S.bpm);if(off>=s.buf.duration)return;
  const x=ctx.createBufferSource(),g=ctx.createGain(),t=ctx.currentTime+.02;x.buffer=s.buf;g.gain.value=0;g.gain.setTargetAtTime(Math.pow(10,ftrGainDb(FTR.act)/20),t,.004);x.connect(g);g.connect(FTR.refG);x.start(t,off);
  FTR.src=x;FTR.sg=g;FTR.si=FTR.act;FTR.pass=play.pass;FTR.t0=t;FTR.off=off}
function ftrLevel(){if(FTR.sg&&FTR.si>=0)FTR.sg.gain.setTargetAtTime(Math.pow(10,ftrGainDb(FTR.si)/20),ctx.currentTime,.01)}
function ftrSel(i){i=+i;if(i>=0&&!FTR.slots[i])return false;if(i>=0&&!ensureCtxRef())return false;if(i>=0)FTR.last=i;FTR.act=i<0?-1:i;ftrMirror();if(ctx&&ftrWire()){ftrFade();ftrSync(true)}ftrPaint();return true}
function ensureCtxRef(){try{ensureCtx();ctx.resume()}catch(e){return false}return !!ctx}
function ftrFlip(){if(FTR.act>=0){ftrSel(-1);toast('The mix');return true}if(!FTR.slots.length){ftrOpen();toast('Load a reference song first (Add reference), then Shift+X flips');return false}
  const i=FTR.last>=0&&FTR.slots[FTR.last]?FTR.last:0;ftrSel(i);toast('Reference: '+FTR.slots[i].name);return true}
function ftrAddBuf(buf,name){if(FTR.slots.length>=FTR_MAX){toast('Eight references is the most. Remove one first.');return null}ensureCtxRef();const s={id:'r'+(++FTR.n),name:String(name||'Reference').slice(0,60),buf,lufs:null,pk:null,trim:0,cue:null,at:'pos'};FTR.slots.push(s);ftrMirror();ftrPaint();
  s.p=ftrLufs(buf).then(v=>{s.lufs=v;const i=FTR.slots.indexOf(s);if(i>=0){FTR.msg='';if(FTR.act===i)ftrLevel();ftrPaint()}return v});return s}
function ftrAdd(file){ensureCtxRef();return file.arrayBuffer().then(ab=>ctx.decodeAudioData(ab)).then(buf=>{const s=ftrAddBuf(buf,file.name.replace(/\.[^.]+$/,''));if(!s)return null;return s.p.then(()=>{const i=FTR.slots.indexOf(s);if(i>=0){ftrSel(i);toast('Reference "'+s.name+'" is on, matched to '+ftrTarget().src+'. Shift+X flips back to the mix.')}return s})}).catch(()=>{toast('Could not read that audio file')})}
function ftrRemove(i){const s=FTR.slots[i];if(!s)return;if(FTR.act===i)ftrSel(-1);FTR.slots.splice(i,1);if(FTR.act>i)FTR.act--;if(FTR.last===i)FTR.last=-1;else if(FTR.last>i)FTR.last--;ftrMirror();ftrPaint()}
const ftrFmt=t=>t==null?'':Math.floor(t/60)+':'+String(Math.floor(t%60)).padStart(2,'0')+'.'+String(Math.floor(t%1*10));
const ftrParse=v=>{v=String(v).trim();if(!v)return null;const m=v.match(/^(\d+):(\d{1,2}(?:\.\d+)?)$/);if(m)return +m[1]*60+ +m[2];return /^\d+(\.\d+)?$/.test(v)?+v:NaN};
function ftrPick(){const inp=document.createElement('input');inp.type='file';inp.accept='audio/*,.wav,.aif,.aiff,.flac,.mp3,.m4a';inp.multiple=true;inp.onchange=()=>{for(const f of[...(inp.files||[])].slice(0,FTR_MAX))ftrAdd(f)};inp.click()}
function ftrOpen(){ftrBuild().hidden=false;ftrPaint();return true}
function ftrClose(){if(FTR.el)FTR.el.hidden=true}
function ftrBuild(){if(FTR.el)return FTR.el;const st=document.createElement('style');st.textContent=`
.ftr{position:fixed;z-index:45;left:50%;top:12vh;transform:translateX(-50%);width:560px;max-width:96vw;display:flex;flex-direction:column;background:var(--tm-panel,#121216);border:1px solid rgba(255,255,255,.13);border-radius:12px;box-shadow:0 24px 70px rgba(0,0,0,.6);color:var(--tm-ink,#ececf1);font:400 12px Inter,system-ui,sans-serif}
.ftr[hidden]{display:none}.ftrh{display:flex;align-items:center;gap:8px;padding:8px 12px;border-bottom:1px solid rgba(255,255,255,.08);cursor:move;touch-action:none}.ftrh b{font-size:13px;font-weight:600;flex:1}.ftrh button{min-height:22px;min-width:26px}
.ftrb{padding:10px 12px;display:flex;flex-direction:column;gap:6px}.ftrt{display:flex;align-items:center;gap:8px;flex-wrap:wrap}.ftrt>span{color:var(--tm-mut,#9f9fab)}.ftrt select,.ftrr input{background:var(--tm-panel2,#18181d);color:var(--tm-ink,#ececf1);border:1px solid var(--tm-line,#25252c);border-radius:6px}.ftrt select{min-height:24px;font-size:12px}
.ftrr{display:grid;grid-template-columns:30px minmax(0,1fr) 62px 74px 82px 24px;gap:6px;align-items:center;padding:4px 6px;border-radius:7px;border:1px solid transparent}.ftrr.on{border-color:var(--tm-sel,#f5c84c);background:rgba(255,255,255,.04)}
.ftrr .ftrk{min-height:26px;padding:0;font-weight:600;border-radius:6px;border:1px solid rgba(255,255,255,.14);background:transparent;color:inherit}.ftrr.on .ftrk{background:var(--tm-accentFill,#2f6fe6);color:var(--tm-onAccent,#fff);border-color:transparent}
.ftrr .ftrn{color:var(--tm-ink,#ececf1);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.ftrr .ftrn small{display:block;color:var(--tm-mut,#9f9fab);font-size:10.5px}.ftrr input{min-height:24px;width:100%;box-sizing:border-box;font-size:11.5px}.ftrr .ftrl{font-variant-numeric:tabular-nums;text-align:right}
.ftrr .ftrx{min-height:22px;padding:0}.ftrh2{display:grid;grid-template-columns:30px minmax(0,1fr) 62px 74px 82px 24px;gap:6px;padding:0 6px;color:var(--tm-mut,#9f9fab);font-size:10.5px}
.ftrm{color:var(--tm-mut,#9f9fab);min-height:16px}.ftrf{display:flex;align-items:center;gap:8px;padding:8px 12px;border-top:1px solid rgba(255,255,255,.08)}.ftrf .sp{flex:1}.ftrf button{min-height:26px;padding:0 12px}
.ftrf .go{background:var(--tm-accentFill,#2f6fe6);color:var(--tm-onAccent,#fff);border:0;border-radius:7px;font-weight:600}`;document.head.appendChild(st);
  const el=document.createElement('div');el.className='ftr';el.hidden=true;el.setAttribute('role','dialog');el.setAttribute('aria-label','Reference tracks');
  el.innerHTML=`<div class="ftrh"><b>Reference tracks</b><button data-a="x" title="Close (Esc)" aria-label="Close">✕</button></div><div class="ftrb">
<div class="ftrt"><span>Match loudness to</span><select data-a="tg" title="Every reference is turned up or down to this loudness, so you judge the sound and not the volume"><option value="mix">The mix (measured)</option><option value="a">-14 LUFS (streaming)</option><option value="b">-9 LUFS (loud master)</option></select><small class="ftrm" data-a="tgv"></small></div>
<div class="ftrr" data-mixrow><button class="ftrk" data-pick="-1" title="Listen to your mix (Shift+X flips)">Mix</button><div class="ftrn">Your mix<small>always keeps playing underneath</small></div><i></i><i></i><i></i><i></i></div>
<div class="ftrh2"><i></i><span>Reference</span><span style="text-align:right">Loudness</span><span>Trim dB</span><span>Start at</span><i></i></div><div data-a="rows" style="display:flex;flex-direction:column;gap:3px"></div><div class="ftrm" data-a="msg"></div></div>
<div class="ftrf"><span class="ftrm">Up to eight. Shift+X flips between the mix and the last reference, at the same place in the song.</span><i class="sp"></i><button class="go" data-a="add" title="Choose one or more audio files">Add reference…</button></div>`;
  document.body.appendChild(el);FTR.el=el;
  el.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;if(b.dataset.a==='x'){ftrClose();return}if(b.dataset.a==='add'){ftrPick();return}if(b.dataset.pick!=null){ftrSel(+b.dataset.pick);return}
    if(b.dataset.rm!=null){ftrRemove(+b.dataset.rm);return}if(b.dataset.now!=null){const i=+b.dataset.now,s=FTR.slots[i];if(!s)return;if(FTR.si===i&&FTR.src){s.cue=Math.max(0,FTR.off+(ctx.currentTime-FTR.t0));s.at='cue';ftrPaint()}else{FTR.msg='Play the song and flip to this reference, then press Cue = now at the moment you want.';ftrPaint()}}
    if(b.dataset.at!=null){const s=FTR.slots[+b.dataset.at];if(s){s.at=s.at==='cue'?'pos':'cue';if(s.at==='cue'&&s.cue==null)s.cue=0;if(FTR.act===+b.dataset.at)ftrSync(true);ftrPaint()}}});
  el.addEventListener('change',e=>{const t=e.target;if(t.blur)t.blur();if(t.dataset.a==='tg'){FTR.target=t.value;ftrLevel();ftrPaint();return}const i=t.dataset.trim!=null?+t.dataset.trim:t.dataset.cue!=null?+t.dataset.cue:-1,s=FTR.slots[i];if(!s)return;
    if(t.dataset.trim!=null){const v=+t.value;s.trim=Number.isFinite(v)?clamp(v,-12,12):0;if(FTR.act===i)ftrLevel();ftrPaint()}else{const v=ftrParse(t.value);if(Number.isNaN(v)){FTR.msg='Type a time like 1:32 or 92.5';}else{s.cue=v;FTR.msg='';if(v!=null)s.at='cue';if(FTR.act===i)ftrSync(true)}ftrPaint()}});
  const h=el.querySelector('.ftrh');h.addEventListener('pointerdown',e=>{if(e.target.closest('button'))return;const r=el.getBoundingClientRect(),z=ZOOM||1;el.style.transform='none';el.style.left=r.left/z+'px';el.style.top=r.top/z+'px';FTR.drag={x:e.clientX/z-r.left/z,y:e.clientY/z-r.top/z};h.setPointerCapture(e.pointerId)});
  h.addEventListener('pointermove',e=>{if(!FTR.drag)return;const z=ZOOM||1;el.style.left=Math.max(0,e.clientX/z-FTR.drag.x)+'px';el.style.top=Math.max(0,e.clientY/z-FTR.drag.y)+'px'});h.addEventListener('pointerup',()=>{FTR.drag=null});
  el.addEventListener('keydown',e=>{if(e.key==='Escape'){ftrClose();e.stopPropagation()}});return el}
function ftrPaint(){const el=FTR.el;if(!el||el.hidden)return;const q=a=>el.querySelector(`[data-a="${a}"]`),T=ftrTarget();q('tg').value=FTR.target;q('tgv').textContent=FTR.target==='mix'?(T.unmeasured?'not measured yet, using -14 LUFS':T.v.toFixed(1)+' LUFS'):'';
  el.querySelector('[data-mixrow]').classList.toggle('on',FTR.act<0);
  const rows=q('rows');if(rows.contains(document.activeElement)&&document.activeElement.tagName==='INPUT'){}else rows.innerHTML=FTR.slots.map((s,i)=>{const g=ftrGainDb(i),pk=s.lufs==null?0:ftrPeakDb(s)+g;
    return`<div class="ftrr${FTR.act===i?' on':''}"><button class="ftrk" data-pick="${i}" title="Listen to this reference (Shift+X flips)">${i+1}</button><div class="ftrn" title="${esc(s.name)}">${esc(s.name)}<small>${s.lufs==null?'measuring…':(g>=0?'+':'')+g.toFixed(1)+' dB to match'+(pk>-.1?', would clip':'')}</small></div>
<div class="ftrl" title="Integrated loudness of the file">${s.lufs==null?'…':s.lufs.toFixed(1)+' LUFS'}</div><input type="number" step="0.5" min="-12" max="12" value="${s.trim||0}" data-trim="${i}" title="Fine trim on top of the match, for taste (reset to 0 to stay matched)">
<div style="display:flex;gap:3px"><button data-at="${i}" title="Where the reference starts when you flip to it: the same place as the song, or its own cue (a drop, say)" style="min-height:24px;padding:0 5px;font-size:11px">${s.at==='cue'?'Cue':'Same place'}</button></div><button class="ftrx" data-rm="${i}" title="Remove this reference" aria-label="Remove">✕</button>
${s.at==='cue'?`<div style="grid-column:2/7;display:flex;gap:6px;align-items:center"><span class="ftrm">Cue</span><input data-cue="${i}" value="${ftrFmt(s.cue)}" style="width:80px" title="Time in the reference where it starts, like 1:32"><button data-now="${i}" title="While this reference plays, press to take the place it is at now" style="min-height:22px;padding:0 8px">Cue = now</button></div>`:''}</div>`}).join('')||'<div class="ftrm" style="padding:6px">No references yet. Add one, or drop an audio file on the Map or the Mixer.</div>';
  q('msg').textContent=FTR.msg}
FT_HOOKS.reference={open:ftrOpen,close:ftrClose,flip:ftrFlip,select:ftrSel,add:ftrAdd,addBuf:ftrAddBuf,slots:()=>FTR.slots,lufs:ftrLufs,target:ftrTarget,gainDb:ftrGainDb,mixLufs:ftrMixLufs,state:()=>FTR};
