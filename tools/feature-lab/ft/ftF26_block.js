/* v0.625 (task FT-F26): export to a loudness target and export presets. Two selects in the Export page next to Normalize: Loudness target (off, -16, -14, -11, -9, -7 LUFS) and True-peak
   ceiling (-1.0, -1.5, -2.0, -0.5 dBTP), and a Preset row (built-in set-ups for streaming, Apple and podcasts, club masters, CD and an unchanged archive file, plus your own, saved on this
   computer). The mix is measured as integrated loudness (BS.1770, gated, the same K-weighting as the Reference tracks) after rendering, turned up or down by the difference, and when
   the lift pushes the true peak past the ceiling the export limiter (lane N's SQTP, ceiling argument added) catches it and the lift is repeated until the file lands within 0.15 LU of
   the target or the lift reaches +15 dB. Stems are never changed by it. The result goes into export-info.txt, and a notification says so when the target could not be reached.
   Names ftl*, FTL, hook FT_HOOKS.exportLoudness. UI.ftExp = {lufs, tp, pre}; user presets in UI.ftExpP. Nothing runs while idle. */
const FTL={last:null};
const FTL_BUILT=[
 {n:'Streaming: Spotify, YouTube (-14 LUFS)',o:{fmt:'wav',exBit:'24',exDit:'tpdf',exNorm:'off',exLufs:'-14',exTp:'-1',exLim:true}},
 {n:'Apple Music and podcasts (-16 LUFS)',o:{fmt:'wav',exBit:'24',exDit:'tpdf',exNorm:'off',exLufs:'-16',exTp:'-1',exLim:true}},
 {n:'Club and festival master (-9 LUFS)',o:{fmt:'wav',exBit:'24',exDit:'tpdf',exNorm:'off',exLufs:'-9',exTp:'-1',exLim:true}},
 {n:'CD master (16-bit, 44.1 kHz)',o:{fmt:'wav',exBit:'16',exSr:'44100',exDit:'ns',exNorm:'-0.1',exLufs:'off',exTp:'-1',exLim:true}},
 {n:'Archive (32-bit float, nothing changed)',o:{fmt:'wav',exBit:'32',exNorm:'off',exLufs:'off',exLim:false}}];
const FTL_IDS=['exSr','exBit','exKbps','exDit','exNorm','exLufs','exTp','exTail'];
function ftlLufsCh(ch,sr){const n=ch[0].length,seg=Math.max(1,Math.round(sr*.1)),ns=Math.floor(n/seg);if(ns<4)return null;
  const P=ch.slice(0,2).map(x=>{const y=kFilter(x,sr),p=new Float64Array(ns);for(let s=0;s<ns;s++){let a=0;for(let i=s*seg,e=i+seg;i<e;i++)a+=y[i]*y[i];p[s]=a/seg}return p});if(P.length<2)P.push(P[0]);
  const B=[];for(let s=0;s+4<=ns;s++)B.push((P[0][s]+P[0][s+1]+P[0][s+2]+P[0][s+3]+P[1][s]+P[1][s+1]+P[1][s+2]+P[1][s+3])/4);
  const L=z=>-.691+10*Math.log10(z),a=B.filter(z=>z>0&&L(z)>-70);if(!a.length)return null;const g=L(a.reduce((p,z)=>p+z,0)/a.length)-10,b=a.filter(z=>L(z)>g);if(!b.length)return null;return L(b.reduce((p,z)=>p+z,0)/b.length)}
const ftlPeak=ch=>{let m=0;for(const a of ch)for(let i=0;i<a.length;i++){const v=a[i]<0?-a[i]:a[i];if(v>m)m=v}return m};
function ftlGain(ch,db){const k=Math.pow(10,db/20);for(const a of ch)for(let i=0;i<a.length;i++)a[i]*=k}
/* called from postProc after the peak normalize; changes ch in place; null when it did nothing */
function ftlPost(ch,sr){FTL.last=null;const el=document.getElementById('exLufs');if(!el||el.value==='off'||(typeof EXR==='object'&&EXR&&EXR.stems))return null;
  const T=+el.value,tp=+(document.getElementById('exTp').value||-1);let m=ftlLufsCh(ch,sr);if(m==null){FTL.last={skip:1};return null}
  const m0=m,lin=Math.pow(10,tp/20);let tot=0,gr=0;
  const lim=()=>{if(ftlPeak(ch)>lin&&typeof sqExLimit==='function'){const r=sqExLimit(ch,sr,tp);if(r&&r.on)gr=Math.max(gr,r.gr||0)}};
  let g=clamp(T-m,-30,15);ftlGain(ch,g);tot=g;lim();m=ftlLufsCh(ch,sr);
  for(let it=0;it<4&&m!=null&&Math.abs(T-m)>.15;it++){const g2=Math.min(T-m,15-tot);if(Math.abs(g2)<.02)break;ftlGain(ch,g2);tot+=g2;lim();m=ftlLufsCh(ch,sr)}
  FTL.last={T,tp,m0,m1:m,gain:tot,gr,short:m==null||Math.abs(T-m)>.5};return{pk:ftlPeak(ch)}}
const ftlF=v=>v==null?'-inf':(v>0?'+':'')+v.toFixed(1);
function ftlReport(){const q=FTL.last;FTL.last=null;if(!q||q.skip)return q&&q.skip?'Loudness target: the mix is silent, nothing changed\n':'';
  const txt=`Loudness target: ${q.T} LUFS, true-peak ceiling ${q.tp} dBTP\nLoudness before: ${q.m0.toFixed(1)} LUFS, changed by ${ftlF(q.gain)} dB${q.gr>.05?' (the limiter caught up to '+q.gr.toFixed(1)+' dB of peaks)':''}\nLoudness of the file: ${q.m1==null?'-inf':q.m1.toFixed(1)} LUFS\n`;
  try{if(q.short)(window.OV_HOOKS&&OV_HOOKS.notify?OV_HOOKS.notify:toast)(window.OV_HOOKS&&OV_HOOKS.notify?{text:`Export loudness: reached ${q.m1==null?'-inf':q.m1.toFixed(1)} LUFS, not ${q.T}. Getting there would need more than +15 dB of lift or peaks past ${q.tp} dBTP.`}:`Export loudness: reached ${q.m1==null?'-inf':q.m1.toFixed(1)} LUFS, not ${q.T}.`)}catch(e){}
  return txt}
{const r0=sqExReport;sqExReport=function(){return r0.apply(this,arguments)+ftlReport()}}
function ftlCapture(){const o={fmt:EX.fmt,exLim:!!$('#exLim').checked};for(const id of FTL_IDS){const e=document.getElementById(id);if(e)o[id]=e.value}return o}
function ftlUser(){const a=UI.ftExpP;return Array.isArray(a)?a.filter(p=>p&&typeof p.n==='string'&&p.o&&typeof p.o==='object'):[]}
function ftlList(){return FTL_BUILT.map((p,i)=>({id:'b'+i,n:p.n,o:p.o})).concat(ftlUser().map((p,i)=>({id:'u'+i,n:p.n,o:p.o,user:1})))}
function ftlApply(o){if(!o)return;if(o.fmt){const b=document.querySelector('#exFmt [data-f="'+o.fmt+'"]');if(b)b.click()}
  for(const id of FTL_IDS){const e=document.getElementById(id);if(!e||o[id]==null)continue;if([...e.options].some(x=>x.value===String(o[id])))e.value=String(o[id])}
  if(typeof o.exLim==='boolean')$('#exLim').checked=o.exLim;for(const id of FTL_IDS){const e=document.getElementById(id);if(e)e.dispatchEvent(new Event('change',{bubbles:true}))}try{exUI()}catch(e){}}
function ftlSaveUI(){const g=id=>(document.getElementById(id)||{}).value;const o={lufs:g('exLufs'),tp:g('exTp'),pre:g('exPre')};if(JSON.stringify(o)!==JSON.stringify(UI.ftExp||null)){UI.ftExp=o;saveUI()}}
function ftlFill(sel){const L=ftlList();sel.innerHTML='<option value="">Preset: your own choices</option>'+L.map(p=>`<option value="${p.id}">${esc(p.n)}</option>`).join('')}
function ftlMatch(){const sel=document.getElementById('exPre');if(!sel||!sel.value)return;const p=ftlList().find(q=>q.id===sel.value);if(!p){sel.value='';return}const c=ftlCapture();
  for(const k in p.o)if(String(c[k])!==String(p.o[k])){if(k==='exSr'&&c.exSr==null)continue;sel.value='';return}}
async function ftlSave(){const n=await askText('Name this export preset','My export');if(n==null)return;const nm=String(n).trim().slice(0,60);if(!nm)return;const a=ftlUser().filter(p=>p.n!==nm);a.push({n:nm,o:ftlCapture()});UI.ftExpP=a.slice(-20);saveUI();
  const sel=document.getElementById('exPre');ftlFill(sel);const p=ftlList().find(q=>q.user&&q.n===nm);if(p)sel.value=p.id;ftlSaveUI();toast('Export preset "'+nm+'" saved on this computer.')}
function ftlDelete(){const sel=document.getElementById('exPre'),p=ftlList().find(q=>q.id===sel.value);if(!p||!p.user){toast('Pick one of your own presets to delete it. The built-in ones stay.');return}
  UI.ftExpP=ftlUser().filter(q=>q.n!==p.n);saveUI();ftlFill(sel);sel.value='';ftlSaveUI();toast('Preset "'+p.n+'" deleted.')}
{const sel=document.getElementById('exPre'),sec=document.querySelector('#setBody section[data-page="export"]');
 if(sel&&sec){ftlFill(sel);const o=UI.ftExp;if(o&&typeof o==='object'){const has=(e,v)=>e&&[...e.options].some(x=>x.value===String(v));if(has($('#exLufs'),o.lufs))$('#exLufs').value=o.lufs;if(has($('#exTp'),o.tp))$('#exTp').value=o.tp;if(has(sel,o.pre))sel.value=o.pre}
  sel.addEventListener('change',()=>{const p=ftlList().find(q=>q.id===sel.value);if(p)ftlApply(p.o);ftlSaveUI()});
  sec.addEventListener('change',e=>{if(e.target&&e.target.id!=='exPre'){ftlMatch();ftlSaveUI()}});
  document.getElementById('exFmt').addEventListener('click',()=>setTimeout(ftlMatch,0));
  document.getElementById('exPreS').onclick=ftlSave;document.getElementById('exPreD').onclick=ftlDelete}}
try{SCA.push({id:'export.preset',g:'project',l:'Export presets…',d:'choose a built-in or saved export set-up, with a loudness target for streaming, club or CD',ic:'M4 5h12M4 10h12M4 15h12M7 3v4M13 8v4M9 13v4',run:()=>{try{if(typeof openSettings==='function')openSettings('export')}catch(e){}}});SCM.set('export.preset',SCA[SCA.length-1])}catch(e){}
FT_HOOKS.exportLoudness={lufs:ftlLufsCh,post:ftlPost,presets:ftlList,apply:ftlApply,capture:ftlCapture};
