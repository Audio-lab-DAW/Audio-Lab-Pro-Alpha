/* ===== lane J, task LT H15 B3 (lane J): performance round 1, the rest of finding B. docs/backlog-log.md 'task LT H15' =====
   - The mixer cables' direction dots: a CSS animation of stroke-dashoffset on every cable path, which restyles each path every frame
     (about 500 style updates a second with the mixer open at 240 Hz). Now the same offset written on the paths 30 times a second (at most once a
     drawn frame) while the mixer is shown and the cables are not still (the dots move 5 px a second: 0.17 px a step, the same look).
   - Track header meters: the bar height was written whenever it changed by 0.1 % (most frames while playing: a style update and a layout
     of the meter each time). Now the height moves in half-device-pixel steps of its own box (no visible difference), so a bar falling
     slowly is written a few times less. Kept as height (not transform): the colour gradient is fixed to the box and lane E's RMS veil
     is drawn at the bar's top edge; a transform would squash both.
   Switches: UI.ltH15={cd:false} (dots back to the CSS animation), {mq:false} (meter steps of 0.1 %). */
const LTB3={cd:0,mq:0,mw:0};
function ltB3Off(k){const o=typeof UI!=='undefined'&&UI.ltH15;return!!(o&&o[k]===false)}
/* cable dots */
{const st=document.createElement('style');st.textContent='body.ltcd #mixWin svg.cabs .cdir{animation:none!important}';document.head.appendChild(st)}
function ltCdTick(){const on=!ltB3Off('cd');document.body.classList.toggle('ltcd',on);if(!on||document.hidden)return;
  const w=document.getElementById('mixWin');if(!w||w.hidden)return;const sv=w._ltSv&&w._ltSv.isConnected?w._ltSv:(w._ltSv=w.querySelector('svg.cabs'));
  if(!sv||sv.classList.contains('cstill')||sv._ltF===FRN)return;sv._ltF=FRN;/* at most once a drawn frame */const v=(-12.5*((performance.now()%2400)/2400)).toFixed(2);if(sv._ltCd===v)return;sv._ltCd=v;let L=sv._ltL;if(!L||!L.length||!L[0].isConnected||L[0].parentNode!==sv&&!sv.contains(L[0]))L=sv._ltL=sv.querySelectorAll('.cdir');for(const e of L)e.style.strokeDashoffset=v;LTB3.cd++}
setInterval(()=>{try{ltCdTick()}catch(e){}},33);
/* track meter height in half-device-pixel steps of its box (INM.hpx reads the box about every 60 frames) */
function ltMh(b,v){const p=dbN(v)*100;if(ltB3Off('mq')||!b||!b.parentElement||typeof INM==='undefined')return p.toFixed(1)+'%';
  const h=INM.hpx(b.parentElement);if(!(h>0))return p.toFixed(1)+'%';const s=50/(h*(window.devicePixelRatio||1));LTB3.mq++;return (Math.round(p/s)*s).toFixed(2)+'%'}
/* ===== end of lane J H15 B3 ===== */
