/* v0.576 (task FT-F15): Generators. A Generate button in the piano roll header opens a small window with three tabs. Euclid spreads N hits
   over M steps (Bjorklund) with a rotation; Melody makes a seeded line in a scale (same seed, same notes; the dice picks a new seed); Transform
   reverses, doubles, halves, shifts, swings, thins, inverts or changes the length of the selected notes (all notes when none is selected).
   Euclid and Melody replace the notes of the open clip or add to them; each press is one undo step. Notes are plain notes, nothing new is saved. */
const FTG={tab:'eu',el:null,open:false,
  eu:{steps:16,hits:5,rot:0,res:.25,pitch:36,len:.6,acc:.3,mode:'rep'},
  me:{seed:1,scale:'minor',root:0,lo:48,hi:72,dens:70,res:.25,len:.8,leap:3,mode:'rep'},
  RES:[[.125,'1/32'],[.25,'1/16'],[.5,'1/8'],[1,'1/4']]};
function ftgRng(seed){let a=seed|0||1;return()=>{a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
function ftgEuclid(n,k,rot){n=Math.max(1,n|0);k=Math.max(0,Math.min(n,k|0));const o=[];let b=0;for(let i=0;i<n;i++){o.push((i*k)%n<k?1:0)}
  const r=((rot|0)%n+n)%n;return o.map((_,i)=>o[(i-r+n)%n])}
function ftgNoteName(p){return['C','C#','D','D#','E','F','F#','G','G#','A','A#','B'][((p%12)+12)%12]+(Math.floor(p/12)-1)}
function ftgClip(){const o=typeof prClip==='function'&&PR.open?prClip():null;return o&&!o.c.steps?o:null}
function ftgDrum(o){return!!(o&&o.t.inst&&o.t.inst.preset==='drums')}
function ftgPlace(o,notes,mode){pushUndo();const c=o.c,a=c.off||0,b=a+c.len;
  if(mode==='rep')c.notes=c.notes.filter(n=>n.s+n.l<=a||n.s>=b);
  for(const n of notes)c.notes.push(n);c.notes.sort((x,y)=>x.s-y.s||x.p-y.p);
  changed(false);dirty=true;try{if(PR.open)drawPR()}catch(e){}return notes.length}
function ftgEuMake(P,len,a,drum){const pat=ftgEuclid(P.steps,P.hits,P.rot),d=P.res,out=[],per=P.steps*d;if(!(per>0))return out;
  for(let b=a,j=0;b<a+len-1e-9;b+=d,j++){const i=j%P.steps;if(!pat[i])continue;
    const first=i===(pat.indexOf(1)),v=first?1:Math.max(.2,1-P.acc);out.push({p:P.pitch,s:+b.toFixed(5),l:+Math.min(d*P.len,a+len-b).toFixed(5),v:+Math.min(1,v).toFixed(3)})}
  return out}
function ftgMeMake(P,len,a){const R=ftgRng(P.seed),sc=SCALES[P.scale]||SCALES.minor,pcs=sc.map(x=>(x+P.root)%12),pool=[];
  for(let p=P.lo;p<=P.hi;p++)if(pcs.includes(((p%12)+12)%12))pool.push(p);if(!pool.length)return[];
  let ix=pool.length>>1,out=[];const d=P.res;
  for(let b=a;b<a+len-1e-9;b+=d){if(R()*100>=P.dens)continue;
    const step=Math.round((R()*2-1)*P.leap);ix=Math.max(0,Math.min(pool.length-1,ix+step));
    const strong=Math.abs(b%1)<1e-6,v=strong?.9:.55+R()*.3;
    const gap=1+(R()<.2?1:0),l=Math.min(d*P.len*gap,a+len-b);out.push({p:pool[ix],s:+b.toFixed(5),l:+l.toFixed(5),v:+Math.min(1,v).toFixed(3)})}
  return out}
function ftgTransform(kind,arg){const o=ftgClip();if(!o)return 0;const c=o.c,a=c.off||0,b=a+c.len;let ns=c.notes.filter(n=>n.sel);const all=!ns.length;if(all)ns=c.notes.filter(n=>n.s>=a&&n.s<b);if(!ns.length)return 0;
  const lo=Math.min(...ns.map(n=>n.s)),hi=Math.max(...ns.map(n=>n.s+n.l)),st=Math.max(.0625,PR.snap||.25);pushUndo();let del=null;
  if(kind==='rev')for(const n of ns)n.s=+(lo+hi-n.s-n.l).toFixed(5);
  else if(kind==='dbl'){for(const n of ns){n.s=+(lo+(n.s-lo)/2).toFixed(5);n.l=+Math.max(1/64,n.l/2).toFixed(5)}}
  else if(kind==='half'){for(const n of ns){n.s=+(lo+(n.s-lo)*2).toFixed(5);n.l=+(n.l*2).toFixed(5)}}
  else if(kind==='shift'){for(const n of ns){let s=n.s+arg*st;const sp=b-a;s=a+(((s-a)%sp)+sp)%sp;n.s=+s.toFixed(5);if(n.s+n.l>b)n.l=+Math.max(1/64,b-n.s).toFixed(5)}}
  else if(kind==='swing'){const q=.25,amt=arg/100;for(const n of ns){const k=Math.round((n.s-a)/q);if(Math.abs(n.s-a-k*q)<1e-3&&k%2===1)n.s=+(n.s+q*amt*.5).toFixed(5)}}
  else if(kind==='thin'){del=new Set(ns.filter((n,i)=>i%2===1))}
  else if(kind==='inv'){const pv=ns.map(n=>n.p),mid=(Math.min(...pv)+Math.max(...pv))/2;for(const n of ns)n.p=Math.max(0,Math.min(127,Math.round(2*mid-n.p)))}
  else if(kind==='legato'){const srt=[...ns].sort((x,y)=>x.s-y.s);for(let i=0;i<srt.length;i++){const nx=srt.slice(i+1).find(m=>m.s>srt[i].s+1e-6),e=nx?nx.s:Math.min(b,hi);srt[i].l=+Math.max(1/64,e-srt[i].s).toFixed(5)}}
  else if(kind==='stac'){for(const n of ns)n.l=+Math.max(1/64,Math.min(n.l,PR.snap||.25)*.5).toFixed(5)}
  if(del)c.notes=c.notes.filter(n=>!del.has(n));c.notes.sort((x,y)=>x.s-y.s||x.p-y.p);
  changed(false);dirty=true;try{if(PR.open)drawPR()}catch(e){}return ns.length}
function ftgRun(kind){const o=ftgClip();if(!o){toast('Open a MIDI clip in the piano roll first.');return 0}const c=o.c,a=c.off||0;
  if(kind==='eu'){const P=FTG.eu,n=ftgPlace(o,ftgEuMake(P,c.len,a),P.mode);toast('Euclid: '+n+' notes ('+P.hits+' hits in '+P.steps+' steps).');return n}
  if(kind==='me'){const P=FTG.me,n=ftgPlace(o,ftgMeMake(P,c.len,a),P.mode);toast('Melody from seed '+P.seed+': '+n+' notes.');return n}
  return 0}
function ftgPaint(){const el=FTG.el;if(!el)return;const o=ftgClip(),q=s=>el.querySelector(s);
  el.querySelectorAll('[data-tab]').forEach(b=>b.classList.toggle('on',b.dataset.tab===FTG.tab));el.querySelectorAll('[data-pane]').forEach(p=>p.hidden=p.dataset.pane!==FTG.tab);
  el.classList.toggle('off',!o);q('[data-a="cnt"]').textContent=o?'':'Open a MIDI clip first.';
  const E=FTG.eu,M=FTG.me,v=(a,x)=>{const e=q('[data-a="'+a+'"]');if(e&&e.value!==String(x))e.value=x};
  for(const k of['steps','hits','rot','res','len','acc','mode'])v('eu.'+k,k==='len'||k==='acc'?Math.round(E[k]*100):E[k]);
  for(const k of['seed','scale','root','lo','hi','dens','res','len','leap','mode'])v('me.'+k,k==='len'?Math.round(M[k]*100):M[k]);
  const dr=ftgDrum(o);q('[data-a="eu.pitch"]').innerHTML=(dr?Array.from({length:16},(_,i)=>`<option value="${36+i}">Pad ${i+1}</option>`):Array.from({length:49},(_,i)=>`<option value="${36+i}">${ftgNoteName(36+i)}</option>`)).join('');v('eu.pitch',E.pitch);
  q('[data-a="eu.hv"]').textContent=E.hits+' / '+E.steps;
  const pat=ftgEuclid(E.steps,E.hits,E.rot);q('[data-a="eu.dots"]').innerHTML=pat.map(x=>`<i class="${x?'on':''}"></i>`).join('')}
function ftgBuild(){if(FTG.el)return FTG.el;const st=document.createElement('style');st.textContent=`
.ftg{position:fixed;z-index:45;width:320px;display:flex;flex-direction:column;gap:9px;padding:10px 12px;background:var(--tm-panel,#121216);border:1px solid rgba(255,255,255,.13);border-radius:12px;box-shadow:0 18px 50px rgba(0,0,0,.55);color:var(--tm-ink,#ececf1);font:400 12px Inter,system-ui,sans-serif}
.ftg[hidden],.ftg [hidden]{display:none!important}.ftg.off .ftgb{opacity:.45;pointer-events:none}.ftg b{font-weight:600;font-size:13px}.ftg .ftgh{display:flex;align-items:center;gap:8px}.ftg .ftgh span{flex:1;color:var(--tm-mut,#9f9fab)}
.ftg .ftgb{display:flex;flex-direction:column;gap:8px}.ftg .ftgr{display:flex;align-items:center;gap:8px}.ftg .ftgr>span{width:64px;color:var(--tm-mut,#9f9fab)}.ftg input[type=range]{flex:1;min-width:90px}.ftg input[type=number]{width:70px}.ftg .ftgr small{width:44px;text-align:right}
.ftg .seg{display:flex;gap:2px;flex-wrap:wrap}.ftg button{min-height:24px;padding:0 8px;font-size:12px;border-radius:6px;border:1px solid rgba(255,255,255,.12);background:transparent;color:inherit}
.ftg .seg button.on,.ftg button.pri{background:var(--tm-accentFill,#2f6fe6);border-color:transparent;color:var(--tm-onAccent,#fff)}.ftg select{min-height:24px;font-size:12px;flex:1}.ftg .ftgf{display:flex;gap:6px}.ftg .sp{flex:1}
.ftg .dots{display:flex;gap:2px;flex-wrap:wrap}.ftg .dots i{width:14px;height:14px;border-radius:50%;border:1px solid rgba(255,255,255,.25)}.ftg .dots i.on{background:var(--tm-accentFill,#2f6fe6);border-color:transparent}`;document.head.appendChild(st);
  const el=document.createElement('div');el.className='ftg';el.hidden=true;el.setAttribute('role','dialog');el.setAttribute('aria-label','Generators');
  const rg=(a,mi,ma,stp,t,x)=>`<div class="ftgr"><span>${t}</span><input type="range" min="${mi}" max="${ma}" step="${stp}" data-a="${a}" title="${x||''}"></div>`;
  const sel=(a,t,opts,x)=>`<div class="ftgr"><span>${t}</span><select data-a="${a}" title="${x||''}">${opts}</select></div>`;
  const RES=FTG.RES.map(r=>`<option value="${r[0]}">${r[1]}</option>`).join(''),MODE=`<option value="rep">Replace the clip's notes</option><option value="add">Add to the notes</option>`,
    NN=['C','C#','D','D#','E','F','F#','G','G#','A','A#','B'].map((n,i)=>`<option value="${i}">${n}</option>`).join(''),NO=p=>Array.from({length:61},(_,i)=>`<option value="${24+i}">${ftgNoteName(24+i)}</option>`).join('');
  el.innerHTML=`<div class="ftgh"><b>Generate</b><span data-a="cnt"></span><button data-a="x" title="Close (Esc)" aria-label="Close" style="min-height:22px">✕</button></div>
<div class="seg"><button data-tab="eu" title="Spread hits evenly over steps">Euclid</button><button data-tab="me" title="A seeded melody in a scale">Melody</button><button data-tab="tr" title="Change the selected notes">Transform</button></div><div class="ftgb">
<div data-pane="eu">${rg('eu.steps',2,32,1,'Steps','Number of steps in the pattern')}${rg('eu.hits',0,32,1,'Hits','How many steps get a note')}<div class="ftgr"><span></span><small data-a="eu.hv" style="text-align:left"></small></div>${rg('eu.rot',0,31,1,'Rotate','Turn the pattern: the first hit moves along')}
 <div class="dots" data-a="eu.dots" style="margin:0 0 2px 72px"></div>${sel('eu.res','Step',RES,'Length of one step')}${sel('eu.pitch','Note','','The note, or the pad of a drum kit')}${rg('eu.len',10,100,5,'Length','Note length as a part of a step')}${rg('eu.acc',0,80,5,'Accent','How much softer the other hits are than the first')}${sel('eu.mode','Apply',MODE)}
 <div class="ftgf"><i class="sp"></i><button class="pri" data-a="goeu" title="Make the pattern in the open clip. One undo step.">Generate</button></div></div>
<div data-pane="me">${sel('me.scale','Scale',Object.keys(SCALES).filter(k=>SCALES[k]).map(k=>`<option>${k}</option>`).join(''))}${sel('me.root','Root',NN)}${sel('me.lo','Lowest',NO(),'Lowest note')}${sel('me.hi','Highest',NO(),'Highest note')}${sel('me.res','Step',RES)}${rg('me.dens',10,100,5,'Density','How many steps get a note')}${rg('me.leap',1,7,1,'Leaps','Largest jump between notes, in scale steps')}${rg('me.len',20,120,5,'Length','Note length as a part of a step')}${sel('me.mode','Apply',MODE)}
 <div class="ftgr"><span>Seed</span><input type="number" data-a="me.seed" min="1" max="999999" title="The same seed always gives the same melody"><button data-a="dice" title="New random seed and generate">🎲</button><i class="sp"></i><button class="pri" data-a="gome" title="Make the melody in the open clip. One undo step.">Generate</button></div></div>
<div data-pane="tr"><div class="seg"><button data-t="rev" title="Play the selected notes backwards in time">Reverse</button><button data-t="dbl" title="Twice as fast">Double time</button><button data-t="half" title="Half as fast">Half time</button><button data-t="shiftL" title="Move one snap step earlier, wrapping around the clip">◀ Shift</button><button data-t="shiftR" title="Move one snap step later, wrapping around the clip">Shift ▶</button><button data-t="swing" title="Delay every second 16th a little">Swing</button><button data-t="thin" title="Remove every second note">Thin out</button><button data-t="inv" title="Mirror the pitches around their middle">Invert</button><button data-t="legato" title="Each note lasts until the next one">Legato</button><button data-t="stac" title="Shorter notes">Staccato</button></div>
 <div class="ftgr" style="margin-top:6px"><span data-a="trh" style="width:auto;flex:1">Works on the selected notes, or all notes of the clip when none is selected.</span></div></div></div>`;
  document.body.appendChild(el);FTG.el=el;
  el.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;const d=b.dataset;
    if(d.a==='x'){ftgClose();return}if(d.tab){FTG.tab=d.tab;ftgPaint();return}
    if(d.a==='goeu'){ftgRun('eu');return}if(d.a==='gome'){ftgRun('me');return}
    if(d.a==='dice'){FTG.me.seed=1+Math.floor(Math.random()*999999);ftgPaint();ftgRun('me');return}
    if(d.t){const m={shiftL:['shift',-1],shiftR:['shift',1],swing:['swing',60]}[d.t]||[d.t,0];const n=ftgTransform(m[0],m[1]);if(!n)toast('Open a MIDI clip with notes first.');}});
  el.addEventListener('change',e=>{const a=e.target.dataset.a;if(!a||a.indexOf('.')<0)return;const[g,k]=a.split('.'),P=g==='eu'?FTG.eu:FTG.me;let v=e.target.value;
    if(k==='mode')P[k]=v;else if(k==='scale')P[k]=v;else if(k==='len'||k==='acc')P[k]=+v/100;else P[k]=+v;
    if(g==='eu'&&k==='steps'){P.hits=Math.min(P.hits,P.steps);P.rot=Math.min(P.rot,P.steps-1)}if(g==='eu'&&k==='hits')P.hits=Math.min(P.hits,P.steps);ftgPaint()});
  el.addEventListener('input',e=>{const a=e.target.dataset.a;if(a&&/^eu\.(steps|hits|rot)$/.test(a)){const k=a.slice(3);FTG.eu[k]=+e.target.value;if(k==='steps'){FTG.eu.hits=Math.min(FTG.eu.hits,FTG.eu.steps);FTG.eu.rot=Math.min(FTG.eu.rot,FTG.eu.steps-1)}if(k==='hits')FTG.eu.hits=Math.min(FTG.eu.hits,FTG.eu.steps);ftgPaint()}});
  el.addEventListener('keydown',e=>{if(e.key==='Escape'){ftgClose();e.stopPropagation()}});return el}
function ftgOpen(){const el=ftgBuild(),b=document.getElementById('prGen'),r=b?b.getBoundingClientRect():{left:300,bottom:60},z=ZOOM||1;el.hidden=false;FTG.open=true;el.style.left=Math.max(4,Math.min(r.left/z,innerWidth/z-330))+'px';el.style.top=(r.bottom/z+4)+'px';ftgPaint();if(b)b.setAttribute('aria-expanded','true');return true}
function ftgClose(){if(FTG.el)FTG.el.hidden=true;FTG.open=false;const b=document.getElementById('prGen');if(b)b.setAttribute('aria-expanded','false')}
{const g=document.getElementById('prNp')||document.getElementById('prGhost');if(g&&!document.getElementById('prGen')){const b=document.createElement('button');b.id='prGen';b.className='prsel';b.setAttribute('aria-haspopup','dialog');b.setAttribute('aria-expanded','false');b.setAttribute('aria-label','Generators');
  b.title='Generate: Euclid rhythms, seeded melodies and rhythm transforms for this clip.';
  b.innerHTML='<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="8" cy="8" r="5.5"/><circle cx="8" cy="2.5" r=".8" fill="currentColor"/><circle cx="12.4" cy="11.3" r=".8" fill="currentColor"/><circle cx="3.6" cy="11.3" r=".8" fill="currentColor"/></svg><span>Generate</span>';
  b.onclick=()=>{FTG.open?ftgClose():ftgOpen()};g.insertAdjacentElement('afterend',b)}}
FT_HOOKS.generators={open:ftgOpen,close:ftgClose,euclid:ftgEuclid,euMake:ftgEuMake,meMake:ftgMeMake,transform:ftgTransform,run:ftgRun,state:FTG};
