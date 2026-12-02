/* v0.500 (task FT-F20): Build designer (starred card F20). One window writes the curves of a build-up as normal automation lanes (S.pauto,
   the lanes under a track) so they can be edited afterwards: high-pass up, reverb up, a noise riser track, a snare roll that gets denser
   every bar, a pitch rise and the bass filter closing. The build ends at the drop (a bar line) and lasts 8, 16 or 32 bars. Four shapes:
   linear, exponential, late and stepped (one step per bar for 8 bars, one per 2 for 16, one per 4 for 32; eight steps always). Every
   lane has a point on every bar line, and the value on the bar line is the shape's value, so the lane can be checked bar by bar.
   Writing again replaces the earlier build in the same range (one undo step); nothing outside the range is touched except a flat
   hold point before it when the lane had another value there. The one Build control (0 to 100 %) scales how far every curve goes.
   Hook FT_HOOKS.buildDesigner = {open(o), write(o), shape(k,u,n), lines(dropBeat,bars)}. Commands arr.build; menu entries on the section
   menu (Build up to this section) and the empty strip (Build up to this bar). No settings rows. */
const FTB={el:null,o:{bars:16,shape:'lin',amt:100,drop:null,on:{hp:1,rev:1,noise:1,roll:1,pitch:1,bass:1},trk:{}},msg:'',drag:null};
const FTB_ROWS=[['hp','High-pass up','The high-pass filter rises, so the low end thins out before the drop'],['rev','Reverb up','The reverb mix rises, so the mix gets bigger'],
  ['noise','Noise riser','A new track "Build riser" plays a riser over the whole build, its fader rises'],['roll','Snare roll','A clip of snare hits that doubles its density every bar of the last four'],
  ['pitch','Pitch rise','A pitch shifter lifts the track by up to 12 semitones'],['bass','Bass filter closes','The low-pass filter on the bass closes from open to 260 Hz']];
const FTB_SH=[['lin','Linear'],['exp','Exponential'],['late','Late'],['step','Stepped']];
function ftbShape(k,u,n){u=Math.max(0,Math.min(1,u));if(k==='exp')return(Math.exp(4*u)-1)/(Math.exp(4)-1);if(k==='late'){const x=Math.max(0,(u-.75)/.25);return x*x*(3-2*x)}
  if(k==='step'){const m=n||8;return Math.min(1,Math.floor(u*m+1e-9)/(m-1))}return u}
/* the bar lines of a build that ends at the drop: bars+1 beats, or null when the build would start before bar 1 */
function ftbLines(drop,bars){const p=barPos(Math.max(0,drop)),d=p.inBar>1e-6&&p.inBar>p.len/2?p.bar+1:p.bar,s=d-bars;if(!(s>=0)||!(bars>=1))return null;const L=[];for(let i=0;i<=bars;i++)L.push(barStart(s+i));return L}
/* the points of one curve (normalised 0..1 values): a point on every beat (every step edge when stepped), the value at the drop, then back to rest */
function ftbCurve(L,shape,rest,tgt,amt){const nb=L.length-1,val=u=>rest+(tgt-rest)*amt*ftbShape(shape,u,8),pts=[];
  for(let i=0;i<nb;i++){const a=L[i],z=L[i+1];if(shape==='step'){pts.push({b:a,v:val(i/nb)});pts.push({b:z-1e-4,v:val(i/nb)})}
    else{const m=Math.max(1,Math.round(z-a));for(let k=0;k<m;k++)pts.push({b:a+(z-a)*k/m,v:val((i+k/m)/nb)})}}
  pts.push({b:L[nb],v:val(1)});pts.push({b:L[nb]+1e-3,v:rest});return pts}
function ftbPut(t,id,label,pts,b0,b1,rest){S.pauto=S.pauto||{};S.pautoL=S.pautoL||{};S.pautoL[id]=label;const old=S.pauto[id]||[],bef=old.filter(q=>q.b<b0-1e-3),aft=old.filter(q=>q.b>b1+.05);
  const hold=bef.length&&Math.abs(bef[bef.length-1].v-rest)>1e-6?[{b:b0-1e-3,v:rest}]:[];S.pauto[id]=[...bef,...hold,...pts,...aft];t.lanes=t.lanes||[];if(!t.lanes.includes('p:'+id))t.lanes.push('p:'+id)}
const ftbTrk=id=>S.tracks.find(t=>t.id===id)||null;
const ftbDrums=()=>S.tracks.filter(t=>t.inst&&t.inst.preset==='drums');
/* the track each row writes to when the user has not picked one */
function ftbDefault(k){const sel=S.tracks.find(t=>t.id===selT)||S.tracks[0]||null,mix=S.tracks.find(t=>t.kind==='group')||sel;
  if(k==='roll')return(ftbDrums()[0]||{}).id||'';if(k==='bass')return(S.tracks.find(t=>/bass/i.test(t.name)||(t.inst&&/bass/i.test(t.inst.preset||'')))||{}).id||'';
  if(k==='pitch')return'@riser';return(mix||{}).id||''}
function ftbPick(k){const v=FTB.o.trk[k];if(v==='@riser'||(v&&ftbTrk(v)))return v;return ftbDefault(k)}
function ftbWrite(o){o=Object.assign({},FTB.o,o||{});const on=Object.assign({},FTB.o.on,(o||{}).on||{}),trk=Object.assign({},FTB.o.trk,(o||{}).trk||{});
  const drop=o.drop!=null?o.drop:ftbDropDefault(),L=ftbLines(drop,o.bars);if(!L)return{err:'A '+o.bars+'-bar build needs '+o.bars+' bars before the drop. Pick a later drop or a shorter build.'};
  const b0=L[0],b1=L[L.length-1],amt=Math.max(0,Math.min(1,o.amt/100)),sh=o.shape,out=[];pushUndo();
  const pick=k=>{const v=trk[k]!=null&&trk[k]!==''?trk[k]:ftbDefault(k);return v};
  const par=(t,type,k,match,init,tgtRaw,label)=>{let f=t.fx.find(match);if(!f){f=mkFx(type);if(init)init(f.p);t.fx.push(f)}
    const spec=specD(FXDEF[type].p[k]),id='f:'+t.id+':'+f.id+':'+k,ex=S.pauto&&S.pauto[id],cur=spec.n(f.p[k]),rest=ex&&ex.length?envAt(ex,b0-1e-3,cur):cur,tgt=spec.n(tgtRaw),pts=ftbCurve(L,sh,rest,tgt,amt);
    ftbPut(t,id,label,pts,b0,b1,rest);out.push({id,track:t.id,what:label,rest,tgt,pts});return f};
  let riser=null;
  if(on.noise){riser=S.tracks.find(t=>t.name==='Build riser')||null;if(!riser){riser=mkTrack('inst','sfx','Build riser','#cfd3db');Object.assign(riser.inst,{kind:'multi',tone:60,space:45,gain:.5});riser.vol=.62;S.tracks.push(riser)}
    riser.clips=riser.clips.filter(c=>!(c.name==='Build riser'&&c.start<b1&&c.start+c.len>b0));riser.clips.push(mkClip({start:b0,len:b1-b0,name:'Build riser',notes:[{p:60,s:0,l:b1-b0,v:.85}]}));
    const id='t:'+riser.id+':vol';ftbPut(riser,id,riser.name+' · Volume',ftbCurve(L,sh,.3,.72,amt),b0,b1,.3);out.push({id,track:riser.id,what:'Noise riser level',rest:.3,tgt:.72,pts:S.pauto[id]})}
  const T=k=>{const v=pick(k);if(v==='@riser')return riser||ftbTrk(ftbDefault('hp'));return ftbTrk(v)};
  if(on.hp){const t=T('hp');if(t)par(t,'filter2','freq',f=>f.type==='filter2'&&f.p.mode==='hp',p=>{Object.assign(p,sndF2p('svf24','hp',20,0));delete p.pre},1500,t.name+' · High-pass')}
  if(on.rev){const t=T('rev');if(t)par(t,'reverb','mix',f=>f.type==='reverb',p=>{p.mix=0},70,t.name+' · Reverb mix')}
  if(on.pitch){const t=T('pitch');if(t)par(t,'pshift','pitch',f=>f.type==='pshift',null,12,t.name+' · Pitch rise')}
  if(on.bass){const t=T('bass');if(t){const ex=t.fx.find(f=>f.type==='filter2'&&f.p.mode!=='hp'&&f.p.mode!=='bp'&&f.p.mode!=='notch');
    if(ex)par(t,'filter2','freq',f=>f===ex,null,260,t.name+' · Filter cutoff');else par(t,'filter2','freq',f=>false,p=>{Object.assign(p,sndF2p('svf24','lp',20000,0));delete p.pre},260,t.name+' · Filter cutoff')}}
  if(on.roll){const t=T('roll');if(t&&t.inst&&t.inst.preset==='drums'){const n=Math.min(4,L.length-1),r0=L[L.length-1-n],notes=[],P=n*2;
    for(let j=0;j<P;j++){const pb=L[L.length-1-n+Math.floor(j/2)],pe=L[L.length-1-n+Math.floor(j/2)+1],mid=pb+(pe-pb)*(j%2?.5:0),end=j%2?pe:pb+(pe-pb)*.5,g=ftbShape(sh,j/(P-1),P),step=1/Math.pow(2,Math.min(3,Math.floor(g*3.999))),v=+(.4+.55*g).toFixed(3);
      for(let x=mid;x<end-1e-6;x+=step)notes.push({p:38,s:+(x-r0).toFixed(4),l:+(step*.8).toFixed(4),v})}
    t.clips=t.clips.filter(c=>!(c.name==='Build snare roll'&&c.start<b1&&c.start+c.len>r0));t.clips.push(mkClip({start:r0,len:b1-r0,name:'Build snare roll',notes}));out.push({id:'clip:'+t.id,track:t.id,what:'Snare roll',notes:notes.length})}}
  changed(true);return{lanes:out,start:b0,end:b1,bars:o.bars,shape:sh}}
function ftbDropDefault(){const b=play.on?curDisp():pos,ss=(S.sections||[]).filter(s=>s.start>b+1e-6).sort((a,z)=>a.start-z.start);return ss.length?ss[0].start:barPos(b).start+(barPos(b).inBar>1e-6?barPos(b).len:0)}
function ftbOpen(o){o=o||{};FTB.o.drop=o.drop!=null?barPos(o.drop).start+(barPos(o.drop).inBar>barPos(o.drop).len/2?barPos(o.drop).len:0):ftbDropDefault();if(o.bars)FTB.o.bars=o.bars;ftbBuild().hidden=false;FTB.msg='';ftbPaint();return true}
function ftbClose(){if(FTB.el)FTB.el.hidden=true}
function ftbBuild(){if(FTB.el)return FTB.el;const st=document.createElement('style');st.textContent=`
.ftb{position:fixed;z-index:45;left:50%;top:14vh;transform:translateX(-50%);width:430px;max-width:94vw;display:flex;flex-direction:column;background:var(--tm-panel,#121216);border:1px solid rgba(255,255,255,.13);border-radius:12px;box-shadow:0 24px 70px rgba(0,0,0,.6);color:var(--tm-ink,#ececf1);font:400 12px Inter,system-ui,sans-serif}
.ftb[hidden]{display:none}.ftbh{display:flex;align-items:center;gap:8px;padding:8px 12px;border-bottom:1px solid rgba(255,255,255,.08);cursor:move;touch-action:none}.ftbh b{font-size:13px;font-weight:600;flex:1}
.ftbh button{min-height:22px;min-width:26px}.ftbb{padding:10px 12px;display:flex;flex-direction:column;gap:9px}.ftbr{display:flex;align-items:center;gap:8px;flex-wrap:wrap}.ftbr>span{width:92px;color:var(--tm-mut,#9f9fab)}
.ftbr .seg{display:flex;gap:2px}.ftbr .seg button{min-height:24px;padding:0 9px;font-size:12px;border-radius:6px;border:1px solid rgba(255,255,255,.12);background:transparent;color:inherit}
.ftbr .seg button.on{background:var(--tm-accentFill,#2f6fe6);border-color:transparent;color:var(--tm-onAccent,#fff)}.ftbr input[type=number]{width:64px;min-height:24px}.ftbr select{min-height:24px;font-size:12px;max-width:170px}
.ftbr input[type=range]{flex:1;min-width:120px}.ftbl{display:flex;flex-direction:column;gap:2px;border-top:1px solid rgba(255,255,255,.07);padding-top:6px}.ftbl .ftbr{padding:3px 0}.ftbl label{display:flex;align-items:center;gap:6px;width:150px}
.ftbm{color:var(--tm-mut,#9f9fab);min-height:16px}.ftbf{display:flex;align-items:center;gap:8px;padding:8px 12px;border-top:1px solid rgba(255,255,255,.08)}.ftbf .sp{flex:1}.ftbf button{min-height:26px;padding:0 12px}
.ftbf .go{background:var(--tm-accentFill,#2f6fe6);color:var(--tm-onAccent,#fff);border:0;border-radius:7px;font-weight:600}.ftbc{display:block;width:100%;height:46px}`;document.head.appendChild(st);
  const el=document.createElement('div');el.className='ftb';el.hidden=true;el.setAttribute('role','dialog');el.setAttribute('aria-label','Build designer');el.innerHTML=`<div class="ftbh"><b>Build designer</b><button data-a="x" title="Close (Esc)" aria-label="Close">✕</button></div><div class="ftbb">
<div class="ftbr"><span>Length</span><div class="seg" data-g="bars">${[8,16,32].map(n=>`<button data-bars="${n}" title="A ${n}-bar build before the drop">${n} bars</button>`).join('')}</div></div>
<div class="ftbr"><span>Drop at bar</span><input type="number" min="1" step="1" data-a="drop" title="The bar where the drop lands. The build ends right before it."><small class="ftbm" data-a="range"></small></div>
<div class="ftbr"><span>Shape</span><div class="seg" data-g="shape">${FTB_SH.map(([k,l])=>`<button data-shape="${k}" title="${({lin:'Even rise',exp:'Slow at first, fast at the end',late:'Stays low, then rises in the last quarter',step:'Eight steps, one jump each'})[k]}">${l}</button>`).join('')}</div></div>
<canvas class="ftbc" data-a="cv" aria-hidden="true"></canvas>
<div class="ftbr"><span>Build</span><input type="range" min="0" max="100" step="1" data-a="amt" title="How far every curve goes: 0 keeps everything where it is, 100 is the full build"><small class="ftbm" data-a="amtv"></small></div>
<div class="ftbl">${FTB_ROWS.map(([k,l,h])=>`<div class="ftbr" data-row="${k}"><label title="${h}"><input type="checkbox" data-on="${k}">${l}</label>${k==='noise'?'':`<select data-trk="${k}" title="The track this curve is written on"></select>`}</div>`).join('')}</div>
<div class="ftbm" data-a="msg"></div></div><div class="ftbf"><span class="ftbm">Everything is written as normal automation you can edit.</span><i class="sp"></i><button data-a="x" title="Close without writing">Close</button><button class="go" data-a="go" title="Write the build. One undo step takes it back.">Write build</button></div>`;
  document.body.appendChild(el);FTB.el=el;
  el.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;if(b.dataset.a==='x'){ftbClose();return}if(b.dataset.a==='go'){const r=ftbWrite();FTB.msg=r.err?r.err:`Written: ${r.lanes.length} part${r.lanes.length===1?'':'s'}, bar ${barPos(r.start).bar+1} to ${barPos(r.end).bar}. Undo takes it all back.`;if(!r.err)toast(FTB.msg);ftbPaint();return}
    if(b.dataset.bars){FTB.o.bars=+b.dataset.bars;ftbPaint()}else if(b.dataset.shape){FTB.o.shape=b.dataset.shape;ftbPaint()}});
  el.addEventListener('input',e=>{const a=e.target.dataset.a;if(a==='amt'){FTB.o.amt=+e.target.value;ftbPaint()}else if(a==='drop'){const n=Math.round(+e.target.value);if(n>=1){FTB.o.drop=barStart(n-1);ftbPaint(true)}}else if(e.target.dataset.on){FTB.o.on[e.target.dataset.on]=e.target.checked?1:0;ftbPaint(true)}});
  el.addEventListener('change',e=>{if(e.target.dataset.trk){FTB.o.trk[e.target.dataset.trk]=e.target.value;ftbPaint(true)}});
  const h=el.querySelector('.ftbh');h.addEventListener('pointerdown',e=>{if(e.target.closest('button'))return;const r=el.getBoundingClientRect(),z=ZOOM||1;el.style.transform='none';el.style.left=r.left/z+'px';el.style.top=r.top/z+'px';FTB.drag={x:e.clientX/z-r.left/z,y:e.clientY/z-r.top/z};h.setPointerCapture(e.pointerId)});
  h.addEventListener('pointermove',e=>{if(!FTB.drag)return;const z=ZOOM||1;el.style.left=Math.max(0,e.clientX/z-FTB.drag.x)+'px';el.style.top=Math.max(0,e.clientY/z-FTB.drag.y)+'px'});h.addEventListener('pointerup',()=>{FTB.drag=null});
  el.addEventListener('keydown',e=>{if(e.key==='Escape'){ftbClose();e.stopPropagation()}});return el}
function ftbPaint(light){const el=FTB.el;if(!el||el.hidden)return;const o=FTB.o,q=a=>el.querySelector(`[data-a="${a}"]`);
  for(const b of el.querySelectorAll('[data-bars]'))b.classList.toggle('on',+b.dataset.bars===o.bars);for(const b of el.querySelectorAll('[data-shape]'))b.classList.toggle('on',b.dataset.shape===o.shape);
  const L=ftbLines(o.drop,o.bars),dn=document.activeElement===q('drop');if(!dn)q('drop').value=String(barPos(o.drop).bar+1);q('range').textContent=L?`Builds from bar ${barPos(L[0]).bar+1} to bar ${barPos(L[L.length-1]).bar}`:`Needs ${o.bars} bars before the drop`;
  q('amt').value=String(o.amt);q('amtv').textContent=o.amt+'%';q('msg').textContent=FTB.msg||(L?'':'Pick a later drop or a shorter build.');
  for(const[k]of FTB_ROWS){const row=el.querySelector(`[data-row="${k}"]`),cb=row.querySelector('[data-on]'),sel=row.querySelector('select');cb.checked=!!o.on[k];
    if(sel&&document.activeElement!==sel){const ts=k==='roll'?ftbDrums():S.tracks,cur=ftbPick(k),opt=[];if(k==='pitch'&&o.on.noise)opt.push(['@riser','Build riser (new)']);for(const t of ts)opt.push([t.id,t.name]);if(!opt.length)opt.push(['','No track']);
      sel.innerHTML=opt.map(([v,n])=>`<option value="${v}"${v===cur?' selected':''}>${esc(n)}</option>`).join('');sel.disabled=!o.on[k]||(k==='roll'&&!ts.length)}}
  if(!light){const cv=q('cv'),dpr=(devicePixelRatio||1)*(ZOOM||1),w=cv.clientWidth||400,h=46;if(cv.width!==Math.round(w*dpr)){cv.width=Math.round(w*dpr);cv.height=Math.round(h*dpr)}
    const g=cv.getContext('2d'),cs=getComputedStyle(el),hr=(window.LOOK&&typeof LOOK.hair==='function')?LOOK.hair(dpr):1/dpr;g.setTransform(dpr,0,0,dpr,0,0);g.clearRect(0,0,w,h);const nb=o.bars,am=o.amt/100;
    g.strokeStyle='rgba(255,255,255,.12)';g.lineWidth=hr;g.beginPath();for(let i=0;i<=nb;i++){const x=4+(w-8)*i/nb;g.moveTo(x,4);g.lineTo(x,h-4)}g.stroke();
    g.strokeStyle=cs.getPropertyValue('--tm-sel').trim()||'#f5c84c';g.lineWidth=1.6;g.beginPath();for(let k=0;k<=240;k++){const u=k/240,x=4+(w-8)*u,y=h-4-(h-8)*am*ftbShape(o.shape,Math.min(.9999,u),8);k?g.lineTo(x,y):g.moveTo(x,y)}g.stroke()}}
FT_HOOKS.buildDesigner={open:ftbOpen,close:ftbClose,write:ftbWrite,shape:ftbShape,lines:ftbLines,curve:ftbCurve};
