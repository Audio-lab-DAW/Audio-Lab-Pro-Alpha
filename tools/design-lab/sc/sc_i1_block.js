/* ===== task SC-I1 (lane G, science look): X6, the change while dragging. While a knob, slider or fader of the control layer (CT, data-c) is dragged, a small amber chip over it
   shows the change from where it started (Δ +1.5 dB), and for levels the gain factor (× 1.189); a dashed hairline marks the start position on linear controls.
   Read from the control's own text (C.spec.f), so every unit stays the control's. Drawn only while a drag runs, from one animation frame per move; nothing at rest.
   Setting UI.scDelta (Appearance, Density and motion: "Change while dragging"). Colours --unit and the theme panel. */
const SCX={chip:null,tick:null,a0:null,raf:0};
function scxOn(){return typeof UI!=='object'||UI.scDelta!==false}
function scxParse(t){const m=/^\s*([−+\-]?)\s*(\d*\.?\d+)\s*([A-Za-zµ%°]*)\s*$/.exec(String(t).replace(/ | /g,' '));if(!m)return null;let v=parseFloat(m[2])*(m[1]==='−'||m[1]==='-'?-1:1),u=m[3];const dec=(m[2].split('.')[1]||'').length;if(u==='kHz'){v*=1000;u='Hz'}return{v,u,dec}}
function scxText(C,v){let t;try{t=C.spec.f(v)}catch(e){return null}const a=scxParse(t);if(!a)return null;if(C.spec===SPEC_VOL&&!a.u)a.u='dB';return a}
function scxEls(){if(SCX.chip)return;const c=document.createElement('div');c.id='scxChip';c.setAttribute('aria-hidden','true');const k=document.createElement('div');k.id='scxTick';k.setAttribute('aria-hidden','true');document.body.append(c,k);SCX.chip=c;SCX.tick=k}
function scxHide(){if(SCX.chip){SCX.chip.classList.remove('on');SCX.tick.classList.remove('on')}SCX.a0=null;if(SCX.raf){cancelAnimationFrame(SCX.raf);SCX.raf=0}}
function scxDelta(C,a0,a1){/* the change in the control's unit, and the factor for levels */let d=a1.v-a0.v;const u=a1.u;let s;
  if(u==='Hz'){s=(d<0?'−':'+')+INS.fmt(Math.abs(d),'Hz')}else{const q=Math.abs(d),t=q.toFixed(Math.min(3,a1.dec));s=(q<Math.pow(10,-a1.dec)/2?'±':d<0?'−':'+')+t+(u?' '+u:'')}
  let f='';if(C.spec===SPEC_VOL){const g0=C.get0,g1=C.get();if(g0>1e-4&&g1>1e-4)f=g1/g0}else if(u==='dB')f=Math.pow(10,d/20);
  if(f!==''&&isFinite(f))s+='  × '+f.toFixed(3);return s}
function scxUpd(){SCX.raf=0;const c=cd;if(!c||!SCX.a0||!scxOn()){scxHide();return}scxEls();const C=c.C;C.get0=SCX.g0;const a1=scxText(C,C.get());if(!a1||a1.u!==SCX.a0.u){SCX.chip.classList.remove('on');return}
  const z=typeof ZOOM==='number'&&ZOOM>0?ZOOM:1,r=c.el.getBoundingClientRect(),ch=SCX.chip;ch.textContent='Δ '+scxDelta(C,SCX.a0,a1);ch.classList.add('on');
  const w=ch.offsetWidth,x=Math.max(2,Math.min(innerWidth-w-2,r.left+r.width/2-w/2)),y=r.top-ch.offsetHeight-3>2?r.top-ch.offsetHeight-3:r.bottom+3;ch.style.left=x/z+'px';ch.style.top=y/z+'px';
  /* the dashed mark at the start, on linear controls */const k=C.kind,n0=c.n0,tk=SCX.tick,sub=k==='fd'?'.ft':k==='cs'?'.cr':k==='tv'?'.tvt':k==='vb'?'.vt':'',t=sub?c.el.querySelector(sub)||c.el:c.el;
  if(k==='hb'||k==='cs'||k==='fd'){const q=t.getBoundingClientRect(),pad=k==='hb'?0:k==='cs'?7:4.5,px=q.left+pad+n0*(q.width-2*pad);tk.className='on h';tk.style.left=px/z+'px';tk.style.top=(q.top-3)/z+'px';tk.style.height=(q.height+6)/z+'px';tk.style.width='0'}
  else if(k==='tv'||k==='vb'){const q=t.getBoundingClientRect(),pad=k==='vb'?3:5,py=q.bottom-pad-n0*(q.height-2*pad);tk.className='on v';tk.style.top=py/z+'px';tk.style.left=(q.left-3)/z+'px';tk.style.width=(q.width+6)/z+'px';tk.style.height='0'}
  else tk.className='';
  if(c.cn!=null&&c.cn!==c.tn)SCX.raf=requestAnimationFrame(scxUpd)}
document.addEventListener('pointerdown',e=>{if(!cd||e.button!==0||!scxOn())return;const a=scxText(cd.C,cd.C.get());SCX.a0=a;SCX.g0=a?cd.C.get():null},true);
document.addEventListener('pointermove',()=>{if(cd&&SCX.a0&&!SCX.raf&&cd.pushed)SCX.raf=requestAnimationFrame(scxUpd)});
document.addEventListener('pointerup',scxHide);document.addEventListener('pointercancel',scxHide);
const SCI1_ROWS=[{"id":"delta","l":"Change while dragging","pg":"layout","ap":"appearance","b":"Density and motion","sc":"app","k":"UI.scDelta","c":"#scDeltaChk","t":"check","d":true,"h":"While you drag a knob, slider or fader, a small amber note shows how far it moved from where it started (Δ +1.5 dB), for levels also the gain factor (× 1.189), and a dashed line marks the start on sliders and faders.","w":"change delta while dragging knob slider fader start gain factor measure interface"}];
{const m=document.getElementById('mdCalChk'),row=m&&m.closest('.row');if(row&&!document.getElementById('scDeltaChk')){const r=document.createElement('div');r.className='row';r.title=SCI1_ROWS[0].h;r.innerHTML='<label class="chk" style="margin:0"><input type="checkbox" id="scDeltaChk"> Change while dragging</label>';row.after(r);
  const c=r.querySelector('input');c.checked=UI.scDelta!==false;c.onchange=()=>{UI.scDelta=c.checked;saveUI();dirty=true}}}
try{for(const r of SCI1_ROWS)if(!STX.has(r.id)){STT.push(r);STX.set(r.id,r)}}catch(e){}
