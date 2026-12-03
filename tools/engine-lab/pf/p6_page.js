/* task PF P6 (H37): the start screen's recent list shows each song's cover and its key (from S.info, P5a), drawn over the left of lane Q's
   small song map; lane Q's wsFill is wrapped, not changed (lane Q may take this into wsMini later and drop the wrapper). */
const PF_WSC=new Map();
async function pfWsCover(cv,id){if(!cv||!id||typeof pfCovBitmap!=='function')return false;let b=PF_WSC.get(id);
 if(b===undefined){try{b=await pfCovBitmap(id)}catch(e){b=null}PF_WSC.set(id,b);if(PF_WSC.size>40){const k=PF_WSC.keys().next().value,o=PF_WSC.get(k);PF_WSC.delete(k);try{o&&o.close()}catch(e){}}}
 if(!b||!cv.isConnected)return false;const d=cv.width/72||1,g=cv.getContext('2d'),s=Math.min(b.width,b.height);g.save();g.setTransform(d,0,0,d,0,0);
 g.clearRect(0,0,29,28);g.drawImage(b,(b.width-s)/2,(b.height-s)/2,s,s,0,0,28,28);g.restore();cv.dataset.pfCov='1';return true}
function pfWsRows(){try{const el=typeof WS!=='undefined'&&WS&&WS.el,R=el&&WS.recent;if(!R)return;
 for(const row of el.querySelectorAll('#wsList .wsRow[data-i]')){const r=R[+row.dataset.i];if(!r||!r.S)continue;const I=typeof pfInfoOf==='function'?pfInfoOf(r.S):null;if(!I)continue;
  const m=row.querySelector('.wsM');if(m&&I.key&&!m.querySelector('.pfWsKey')){const k=document.createElement('span');k.className='pfWsKey';k.textContent=' · '+I.key;m.appendChild(k)}
  if(I.coverId){const cv=row.querySelector('canvas.wsMini');if(cv&&!cv.dataset.pfCov)pfWsCover(cv,I.coverId)}}}catch(e){}}
if(typeof wsFill==='function'){const _f=wsFill;wsFill=function(){const r=_f.apply(this,arguments);pfWsRows();return r}}
/* pf-p6 end */
