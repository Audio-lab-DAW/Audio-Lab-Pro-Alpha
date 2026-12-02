/* ===== task SC-I2 (lane G, science look): X2 the tick ring round every knob with an amber dot riding outside it, X1 a fine tick scale on the faders (the track fader, the device volume).
   The marks are added once when the control is made (a wrap of ctl) and the dot moves with the value (a wrap of paintCtl): nothing is drawn at rest, nothing per frame.
   Ticks are hairlines through --lk-hair in the theme's quiet colour (--tm-dis), the dot and nothing else is amber (--unit). Setting UI.scRings (Appearance, Density and motion). */
const SCR_T=(()=>{let d='';for(let i=0;i<=10;i++){const a=-135+27*i,l=i%5===0,p=kp(a,l?14.9:15.7),q=kp(a,16.9);d+='M'+p[0].toFixed(2)+' '+p[1].toFixed(2)+'L'+q[0].toFixed(2)+' '+q[1].toFixed(2)}return d})();
function scrMarks(spec){/* positions 0..1 of the scale marks and which are long: dB faders at -40 -24 -12 -6 0 +6, others quarter steps */
  if(spec===SPEC_VOL||spec===SPEC_MASTER)return[[-40,0],[-24,0],[-12,0],[-6,0],[0,1],[6,0]].map(m=>[dbN(m[0]),m[1]]);
  return[[0,1],[.25,0],[.5,1],[.75,0],[1,1]]}
function scrTicks(spec,k){return scrMarks(spec).map(m=>'<b'+(m[1]?' class="L"':'')+' style="'+(k==='fd'?'left:calc((100% - 9px) * '+m[0].toFixed(4)+' + 4.5px)':'bottom:'+(m[0]*100).toFixed(2)+'%')+'"></b>').join('')}
{const _c=ctl;ctl=function(kind,id,label,spec,get,set,after){const h=_c.apply(this,arguments);if(typeof h!=='string')return h;
  if(kind==='kn')return h.replace('<path class="kb"','<path class="scT" d="'+SCR_T+'"/><circle class="scD" r="1.15" cx="-9" cy="-9"/><path class="kb"');
  if(kind==='fd')return h.replace('<b class="z"></b>','<b class="z"></b><span class="scS">'+scrTicks(spec,'fd')+'</span>');
  if(kind==='tv')return h.replace('<i class="tvl"></i>','<span class="scS">'+scrTicks(spec,'tv')+'</span><i class="tvl"></i>');
  return h}}
{const _p=paintCtl;paintCtl=function(el){const r=_p.apply(this,arguments);try{if(el.classList.contains('kn')){const C=CT.get(el.dataset.c),d=el.querySelector('.scD');if(C&&d){const q=kp(-135+270*C.spec.n(C.get()),16.3);d.setAttribute('cx',q[0].toFixed(2));d.setAttribute('cy',q[1].toFixed(2))}}}catch(e){}return r}}
function scrOn(){document.documentElement.classList.toggle('scRingsOff',typeof UI==='object'&&UI.scRings===false)}scrOn();
const SCI2_ROWS=[{"id":"rings","l":"Scales and rings on controls","pg":"layout","ap":"appearance","b":"Density and motion","sc":"app","k":"UI.scRings","c":"#scRingsChk","t":"check","d":true,"h":"A fine tick ring round every knob with a small amber dot riding outside it, and a tick scale beside the faders. They are drawn once and move only with the value.","w":"scale ring ticks knob fader dot measure marks interface"}];
{const m=document.getElementById('scDeltaChk'),row=m&&m.closest('.row');if(row&&!document.getElementById('scRingsChk')){const r=document.createElement('div');r.className='row';r.title=SCI2_ROWS[0].h;r.innerHTML='<label class="chk" style="margin:0"><input type="checkbox" id="scRingsChk"> Scales and rings on controls</label>';row.after(r);
  const c=r.querySelector('input');c.checked=UI.scRings!==false;c.onchange=()=>{UI.scRings=c.checked;saveUI();scrOn();dirty=true}}}
try{for(const r of SCI2_ROWS)if(!STX.has(r.id)){STT.push(r);STX.set(r.id,r)}}catch(e){}
