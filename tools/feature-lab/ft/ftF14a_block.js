/* v0.582 (task FT-F14a): per-note slides and pressure. A note may carry nex = {ps, pp, sk, sa, pk, pd}: ps = pitch path [[t, semitones], ...]
   and pp = pressure path [[t, 0..1], ...] (t = 0..1 along the note), sk/sa and pk/pd = the preset and amount they came from. Playback, export,
   bounce and freeze all take notes from ccSus, so ftxApply (the last link of that chain) remembers the notes that have a path and synthB
   (wrapped below) plays them: the pitch path moves the note's oscillators and samples (detune, like the clip's pitch bend lane), the pressure
   path is a loudness swell (squared, like CC11). A clip with its own pitch bend or mod wheel lane keeps playing that lane and ignores the note's
   slide. Worklet instruments that play outside the oscillator path follow the pressure but not the slide. MPE input comes in F14b. */
const FTX={el:null,open:false,reg:new Map(),
  SK:[['','No slide'],['up','Slide up'],['down','Slide down'],['scoop','Scoop up into the note'],['drop','Drop into the note'],['fall','Fall off at the end'],['lift','Lift at the end']],
  PK:[['','Flat (no pressure)'],['in','Swell in'],['out','Swell out'],['hump','Hump'],['dip','Dip']]};
const ftxR=x=>Math.round(x*1000)/1000;
function ftxSlide(k,a){a=Math.max(.25,Math.min(24,+a||2));switch(k){case'up':return[[0,0],[1,a]];case'down':return[[0,0],[1,-a]];case'scoop':return[[0,-a],[.25,0],[1,0]];case'drop':return[[0,a],[.25,0],[1,0]];case'fall':return[[0,0],[.6,0],[1,-a]];case'lift':return[[0,0],[.6,0],[1,a]]}return null}
function ftxPress(k,d){d=Math.max(0,Math.min(1,+d==null||isNaN(+d)?.7:+d));const lo=ftxR(1-d);switch(k){case'in':return[[0,lo],[1,1]];case'out':return[[0,1],[1,lo]];case'hump':return[[0,lo],[.5,1],[1,lo]];case'dip':return[[0,1],[.5,lo],[1,1]]}return null}
function ftxAt(pts,t,def){if(!pts||!pts.length)return def;if(t<=pts[0][0])return pts[0][1];for(let i=1;i<pts.length;i++)if(t<pts[i][0]){const a=pts[i-1],z=pts[i];return a[1]+(z[1]-a[1])*((t-a[0])/Math.max(1e-6,z[0]-a[0]))}return pts[pts.length-1][1]}
function ftxHas(n){return !!(n&&n.nex&&((n.nex.ps&&n.nex.ps.length)||(n.nex.pp&&n.nex.pp.length)))}
/* the last link of ccSus: remember the notes that carry a path, keyed by clip, start and pitch (what synthB is given) */
function ftxApply(c,notes){if(!c||!Array.isArray(notes))return notes;for(const n of notes)if(n&&!n.m&&ftxHas(n)){if(FTX.reg.size>6000)FTX.reg.clear();FTX.reg.set(c.id+'|'+n.s+'|'+n.p,n.nex)}return notes}
{const _cs=ccSus;ccSus=function(c,notes){return ftxApply(c,_cs.apply(this,arguments))}}
function ftxSched(par,pts,w,dur,map){const P=pts.slice();if(P[0][0]>0)P.unshift([0,P[0][1]]);par.setValueAtTime(map(P[0][1]),w);for(let i=1;i<P.length;i++)par.linearRampToValueAtTime(map(P[i][1]),w+Math.max(0,Math.min(1,P[i][0]))*dur)}
{const _sb=synthB;synthB=function(c,I,dest,p,w,dur,v,clip,ns,spb){const x=clip&&FTX.reg.get(clip.id+'|'+ns+'|'+p);if(!x)return _sb.apply(this,arguments);
  let d=dest;if(x.pp&&x.pp.length){const g=c.createGain();g.connect(dest);d=g;try{ftxSched(g.gain,x.pp,w,dur,q=>q*q)}catch(e){}}
  const C=clip.cc,ownLane=C&&((C.pb&&C.pb.length)||(C['1']&&C['1'].length)||(C['77']&&C['77'].length)||(C['73']&&C['73'].length)||(C['72']&&C['72'].length));
  if(!(x.ps&&x.ps.length)||ownLane)return _sb.call(this,c,I,d,p,w,dur,v,clip,ns,spb);
  const keep=CAPTS;CAPTS=[];let L=null;try{synth(c,I,d,p,w,dur,v)}finally{L=CAPTS;CAPTS=keep}
  try{for(const s of L||[]){if(!s.detune)continue;const base=s.detune.value;ftxSched(s.detune,x.ps,w,dur,q=>base+q*100)}}catch(e){}}}
/* the notes picked in the open piano roll */
function ftxSel(){const o=typeof prClip==='function'?prClip():null;return o?o.c.notes.filter(n=>n.sel):[]}
function ftxSet(o){const ns=ftxSel();if(!ns.length)return 0;pushUndo();
  for(const n of ns){const e=n.nex?{...n.nex}:{};
    if('sl' in o){if(o.sl&&o.sl.k){const pts=ftxSlide(o.sl.k,o.sl.a);e.ps=pts.map(q=>[ftxR(q[0]),ftxR(q[1])]);e.sk=o.sl.k;e.sa=Math.max(.25,Math.min(24,+o.sl.a||2))}else{delete e.ps;delete e.sk;delete e.sa}}
    if('pr' in o){if(o.pr&&o.pr.k){const d=o.pr.d==null?.7:o.pr.d,pts=ftxPress(o.pr.k,d);e.pp=pts;e.pk=o.pr.k;e.pd=d}else{delete e.pp;delete e.pk;delete e.pd}}
    if(e.ps||e.pp)n.nex=e;else delete n.nex}
  changed(false);dirty=true;return ns.length}
function ftxPaint(){const el=FTX.el;if(!el)return;const ns=ftxSel(),q=s=>el.querySelector(s),e=(ns[0]&&ns[0].nex)||{};
  q('[data-a="cnt"]').textContent=ns.length?ns.length+' note'+(ns.length===1?'':'s')+' selected':'Select notes in the piano roll first.';
  q('[data-a="sk"]').value=e.sk||'';q('[data-a="sa"]').value=e.sa||2;q('[data-a="sav"]').textContent=(e.sa||2)+' st';
  q('[data-a="pk"]').value=e.pk||'';q('[data-a="pd"]').value=Math.round((e.pd==null?.7:e.pd)*100);q('[data-a="pdv"]').textContent=Math.round((e.pd==null?.7:e.pd)*100)+'%';
  el.classList.toggle('off',!ns.length)}
function ftxBuild(){if(FTX.el)return FTX.el;const st=document.createElement('style');st.textContent=`
.ftx{position:fixed;z-index:45;width:300px;display:flex;flex-direction:column;gap:9px;padding:10px 12px;background:var(--tm-panel,#121216);border:1px solid rgba(255,255,255,.13);border-radius:12px;box-shadow:0 18px 50px rgba(0,0,0,.55);color:var(--tm-ink,#ececf1);font:400 12px Inter,system-ui,sans-serif}
.ftx[hidden]{display:none}.ftx.off .ftxb{opacity:.45;pointer-events:none}.ftx b{font-weight:600;font-size:13px}.ftx .ftxh{display:flex;align-items:center;gap:8px}.ftx .ftxh span{flex:1;color:var(--tm-mut,#9f9fab)}
.ftx .ftxb{display:flex;flex-direction:column;gap:9px}.ftx .ftxr{display:flex;align-items:center;gap:8px}.ftx .ftxr>span{width:56px;color:var(--tm-mut,#9f9fab)}.ftx input[type=range]{flex:1;min-width:70px}.ftx .ftxr small{width:38px;text-align:right}
.ftx select{min-height:24px;font-size:12px;flex:1.4}.ftx .ftxf{display:flex;gap:6px}.ftx .ftxf button,.ftx .ftxh button{min-height:24px;padding:0 8px;font-size:12px;border-radius:6px;border:1px solid rgba(255,255,255,.12);background:transparent;color:inherit}`;document.head.appendChild(st);
  const el=document.createElement('div');el.className='ftx';el.hidden=true;el.setAttribute('role','dialog');el.setAttribute('aria-label','Note slide and pressure');
  const so=a=>a.map(q=>`<option value="${q[0]}">${q[1]}</option>`).join('');
  el.innerHTML=`<div class="ftxh"><b>Slide and pressure</b><span data-a="cnt"></span><button data-a="x" title="Close (Esc)" aria-label="Close">✕</button></div><div class="ftxb">
<div class="ftxr"><span>Slide</span><select data-a="sk" title="The pitch glides while the note plays. Drawn on the note as a line.">${so(FTX.SK)}</select></div>
<div class="ftxr"><span>Range</span><input type="range" min="1" max="24" step="1" data-a="sa" title="How far the slide goes, in semitones (12 = one octave)"><small data-a="sav"></small></div>
<div class="ftxr"><span>Pressure</span><select data-a="pk" title="How hard the note is pressed over its length. It shapes the loudness: a swell, a hump or a dip.">${so(FTX.PK)}</select></div>
<div class="ftxr"><span>Depth</span><input type="range" min="0" max="100" step="5" data-a="pd" title="How strong the pressure shape is: 100 % goes down to silence at its low point"><small data-a="pdv"></small></div>
<div class="ftxf"><button data-a="reset" title="Remove slide and pressure from the selected notes">Reset notes</button></div></div>`;
  document.body.appendChild(el);FTX.el=el;
  const sl=()=>{const k=el.querySelector('[data-a="sk"]').value;return k?{k,a:+el.querySelector('[data-a="sa"]').value}:null},pr=()=>{const k=el.querySelector('[data-a="pk"]').value;return k?{k,d:+el.querySelector('[data-a="pd"]').value/100}:null};
  el.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;if(b.dataset.a==='x'){ftxClose();return}if(b.dataset.a==='reset'){ftxSet({sl:null,pr:null});ftxPaint()}});
  el.addEventListener('input',e=>{const a=e.target.dataset.a;if(a==='sa')el.querySelector('[data-a="sav"]').textContent=e.target.value+' st';if(a==='pd')el.querySelector('[data-a="pdv"]').textContent=e.target.value+'%'});
  el.addEventListener('change',e=>{const a=e.target.dataset.a;if(a==='sk'||a==='sa')ftxSet({sl:sl()});else if(a==='pk'||a==='pd')ftxSet({pr:pr()});ftxPaint()});
  el.addEventListener('keydown',e=>{if(e.key==='Escape'){ftxClose();e.stopPropagation()}});return el}
function ftxOpen(){const el=ftxBuild(),b=document.getElementById('prNx'),r=b?b.getBoundingClientRect():{left:300,bottom:60},z=ZOOM||1;el.hidden=false;FTX.open=true;el.style.left=Math.max(4,Math.min(r.left/z,innerWidth/z-310))+'px';el.style.top=(r.bottom/z+4)+'px';ftxPaint();if(b)b.setAttribute('aria-expanded','true');return true}
function ftxClose(){if(FTX.el)FTX.el.hidden=true;FTX.open=false;const b=document.getElementById('prNx');if(b)b.setAttribute('aria-expanded','false')}
{const g=document.getElementById('prGen')||document.getElementById('prNp')||document.getElementById('prGhost');if(g&&!document.getElementById('prNx')){const b=document.createElement('button');b.id='prNx';b.className='prsel';b.setAttribute('aria-haspopup','dialog');b.setAttribute('aria-expanded','false');b.setAttribute('aria-label','Note slide and pressure');
  b.title='Slide and pressure: glide the pitch and shape the loudness of the selected notes.';
  b.innerHTML='<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2.5 12.5C6 12.5 8 3.5 13.5 3.5"/></svg><span>Slide</span>';
  b.onclick=()=>{FTX.open?ftxClose():ftxOpen()};g.insertAdjacentElement('afterend',b)}}
/* the note shows its pitch path as a line (1 row = 1 semitone) and its pressure as a bar along the bottom edge */
{const _d=drawPR;drawPR=function(){const sk=typeof LTPH==='object'?LTPH.skip:0,r=_d.apply(this,arguments);try{if(PR.open&&(typeof LTPH!=='object'||LTPH.skip===sk)){const o=prClip();
  if(o&&o.c.notes.some(ftxHas)){const{g,w,h}=fit(prc),gh=h-VELH;g.save();g.beginPath();g.rect(KEYW,PRUL,w-KEYW,gh-PRUL);g.clip();g.lineWidth=1.5;
    for(const n of o.c.notes){if(!ftxHas(n))continue;const x=KEYW+(n.s-PR.x)*PR.ppb,y=py(n.p),nw=Math.max(3,n.l*PR.ppb-1);if(x>w||x+nw<KEYW||y>gh+200||y+PR.rh<PRUL-200)continue;
      if(n.nex.ps&&n.nex.ps.length){g.strokeStyle='rgba(0,0,0,.7)';g.beginPath();for(let i=0;i<=24;i++){const t=i/24,yy=y+PR.rh/2-ftxAt(n.nex.ps,t,0)*PR.rh;i?g.lineTo(x+t*nw,yy):g.moveTo(x+t*nw,yy)}g.stroke()}
      if(n.nex.pp&&n.nex.pp.length){g.fillStyle='rgba(0,0,0,.45)';for(let i=0;i<Math.max(1,Math.floor(nw/3));i++){const t=(i+.5)/Math.max(1,Math.floor(nw/3)),hh=ftxAt(n.nex.pp,t,1)*(PR.rh-3);g.fillRect(x+i*3,y+PR.rh-1-hh,2,hh)}}}
    g.restore()}}}catch(e){}return r}}
FT_HOOKS.noteExpr={open:ftxOpen,close:ftxClose,set:ftxSet,slide:ftxSlide,pressure:ftxPress,at:ftxAt,has:ftxHas,apply:ftxApply};
