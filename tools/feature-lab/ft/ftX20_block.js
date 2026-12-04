/* v0.616 (task FT-X20): fair compare, a bypass with matched gain (AE3 pick X20). Alt + click on a device's on/off button switches it off AND lifts or lowers the track by the
   level the device was adding, so you judge its sound and not its loudness. The difference is measured offline over the same bars as the level journey (loop, else 8 bars around
   the playhead): the track's level after the device against the level going into it. The match lives in FTXF (not saved, not in exports, not in undo): it is dropped the moment the
   device is switched on again, from any place. Nothing changes until the Alt click; without it the volume node gets a plain 1. Command fx.fairOff, hook FT_HOOKS.fairCompare.
   Names ftXf*. Nothing runs while idle. */
const FTXF=new Map();/* track id -> {fid, g (linear), db} */
let FTXF_BUSY=false;
function ftXfG(t){if(!FTXF.size||!t)return 1;const e=FTXF.get(t.id);if(!e)return 1;const f=(t.fx||[]).find(q=>q.id===e.fid);if(!f||f.on){FTXF.delete(t.id);return 1}return e.g}
async function ftXfMeasure(t,f){const d=FXDEF[f.type]||{};if(d.midi)return null;const r=NI_jourRange(),m=await NI_jourMeasure(t,r.b0,r.b1),i=m.steps.findIndex(s=>s.f===f);if(i<0)return null;
  const s=m.steps[i];let p=null;for(let j=i-1;j>=0;j--){const q=m.steps[j];if(q.rms!=null&&(q.k==='src'||q.k==='fx')){p=q;break}}
  if(!p||s.rms==null||!(s.rms>-140)||!(p.rms>-140))return null;return s.rms-p.rms}
async function ftXfToggle(t,f){if(FTXF_BUSY||!t||!f)return false;
  if(!f.on){pushUndo();f.on=true;FTXF.delete(t.id);changed(true);try{renderFx()}catch(e){}return true}
  const nm=(FXDEF[f.type]||{}).name||f.type;FTXF_BUSY=true;let db=null;
  try{db=await ftXfMeasure(t,f)}catch(e){console.warn('Fortuan 4:2:1 fair compare',e)}finally{FTXF_BUSY=false}
  if(!f.on)return false;pushUndo();f.on=false;FTXF.delete(t.id);
  if(db!=null&&Math.abs(db)>=.1){db=clamp(db,-18,18);FTXF.set(t.id,{fid:f.id,g:Math.pow(10,db/20),db})}else db=null;
  changed(true);try{renderFx()}catch(e){}
  toast(db!=null?`${nm} is off and ${t.name} is ${db>0?'lifted':'lowered'} by ${Math.abs(Math.round(db*10)/10)} dB, the level ${nm} was adding. Switch ${nm} on again to hear it as it is.`
    :`${nm} is off. There was no level to match here, so the track is not changed.`);return true}
document.addEventListener('click',e=>{if(!e.altKey||e.button)return;const pw=e.target.closest&&e.target.closest('.pw');if(!pw)return;let t=null,f=null;
  const sl=pw.closest('.slot[data-fid]');if(sl){const m=sl.closest('[data-tid]');t=m&&trkById(m.dataset.tid);f=t&&(t.fx||[]).find(q=>q.id===sl.dataset.fid)}
  else{const dv=pw.closest('.dev[data-d="fx"][data-id]');if(dv){t=curT();f=t&&t.fx&&t.fx.find(q=>q.id===dv.dataset.id)}}
  if(!f)return;e.stopPropagation();e.preventDefault();ftXfToggle(t,f)},true);
document.addEventListener('mouseover',e=>{const pw=e.target.closest&&e.target.closest('.pw');if(pw&&pw.title==='On / off')pw.title='On / off. Alt + click: switch off with the level matched, for a fair compare'},true);
function ftXfOff(){const t=curT();const e=t&&FTXF.get(t.id);if(!e){toast('No fair compare is running on this track.');return false}const f=(t.fx||[]).find(q=>q.id===e.fid);if(f)return ftXfToggle(t,f);FTXF.delete(t.id);return true}
try{SCA.push({id:'fx.fairOff',g:'edit',l:'End fair compare: switch the compared device back on',d:'',ic:'M4 10h12M10 4v12',run:ftXfOff});SCM.set('fx.fairOff',SCA[SCA.length-1])}catch(e){}
FT_HOOKS.fairCompare={toggle:ftXfToggle,gain:ftXfG,measure:ftXfMeasure,off:ftXfOff};
