/* ===== task XT-DL7 (lane H): control ids, part 2 =====
   1. controls other lanes added late get their id when they appear (one observer, no work while idle);
   2. the piano roll is a fourth area (CONTROLS rows pianoroll.*);
   3. device controls get an id made from the FXDEF keys: device.<type>.<param> (knobs and sliders), device.<type>.power / .remove /
      .params / .<select>; instruments device.inst.<preset>.<control>; the track's own device device.track.<control>.
   xtDevIdList() lists every id the FXDEF table can produce (docs/ids-devices.txt keeps the released ones). Menus are commands (DL2),
   Settings rows have their ids from DL3 (XT_SET_NS), so neither needs more here. */
function xtCamel(s){s=String(s).replace(/[^A-Za-z0-9]+(.)?/g,(m,c)=>c?c.toUpperCase():'');return /^[a-z]/.test(s)?s:'p'+s}
function xtDevIdList(){const o=[];for(const ty in FXDEF){const T=xtCamel(ty);for(const k in (FXDEF[ty].p||{}))o.push('device.'+T+'.'+xtCamel(k));for(const k of['power','remove','params','change','outputGain'])o.push('device.'+T+'.'+k)}return o}
function xtTagDevices(){const r=document.getElementById('fxin');if(!r)return 0;let n=0;const t=typeof curT==='function'?curT():null;
  const put=(e,id)=>{if(e&&e.dataset.al!==id){e.dataset.al=id;n++}};
  for(const d of r.querySelectorAll('.dev[data-d]')){let T=null,own='';
    if(d.dataset.d==='fx'){const f=t&&t.fx&&t.fx.find(x=>x.id===d.dataset.id);if(!f)continue;T=xtCamel(f.type);own=d.dataset.id}
    else if(d.dataset.d==='track')T='track';
    else if(d.dataset.d==='inst'||t&&t.inst&&!d.dataset.id){const I=t&&t.inst;if(!I||!I.preset)continue;T='inst.'+xtCamel(I.preset)}
    else continue;
    const D='device.'+T+'.';
    for(const e of d.querySelectorAll('[data-c^="fx:"]')){let c=e.dataset.c.slice(3);if(own&&c==='og:'+own){put(e,D+'outputGain');continue}if(own&&c.startsWith(own+':'))c=c.slice(own.length+1);else if(own)continue;put(e,D+c.split(':').map(xtCamel).join(''))}
    if(own){put(d.querySelector('.devh>.pw'),D+'power');put(d.querySelector('.devh>.x'),D+'remove');put(d.querySelector('.devh>.kbtn'),D+'params');put(d.querySelector('.devh .duchg'),D+'change');
      for(const s of d.querySelectorAll('.devh [data-x]'))put(s.tagName==='LABEL'?s:s,D+xtCamel(s.dataset.x))}}
  return n}
{let _xtT=0;const run=()=>{_xtT=0;try{xtTagDevices();for(const a in CONTROL_AREAS)xtTagSoon(a)}catch(e){console.error('AudioLab control ids',e)}};
  const isCtl=n=>n.nodeType===1&&((n.matches&&n.matches('button,input,select,textarea,[data-c]')&&!n.dataset.al)||(n.querySelector&&n.querySelector('button:not([data-al]),select:not([data-al]),input:not([data-al]),[data-c]:not([data-al])')));
  const mo=new MutationObserver(rs=>{if(_xtT)return;for(const r of rs){if(!r.target.closest||!r.target.closest('#tr,#hdrin,#mixWin,#fxin,#pr'))continue;for(const n of r.addedNodes)if(isCtl(n)){_xtT=setTimeout(run,50);return}}});
  const arm=()=>{try{mo.observe(document.body,{childList:true,subtree:true})}catch(e){}};if(document.body)arm();else document.addEventListener('DOMContentLoaded',arm)}
