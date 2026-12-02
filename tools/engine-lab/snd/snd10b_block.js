/*==SND10B-js== (task SND-10b, lane L): your own wavetables for Wavetable and Venom. A table is saved in the project (S.wtu): up to 16 frames, each 255 harmonics as sine and cosine parts.
 Wavetable reads it as 'u<k>' (8 frames picked along the table), Venom as index 16+k (16 frames). Every edit gives the table a new k and repoints the instruments, so every cache and every worklet sees a fresh table. */
let WTU_LAST=0;const WTU_SIN=(()=>{const t=new Float32Array(2048);for(let i=0;i<2048;i++)t[i]=Math.sin(2*Math.PI*i/2048);return t})();
function wtuRec(name){if(!name||name.charCodeAt(0)!==117||!S.wtu)return null;const k=+name.slice(1);for(const r of S.wtu)if(r.k===k)return r;return null}
function wtuFind(k){return S.wtu?S.wtu.find(r=>r.k===k)||null:null}
function wtuNewK(){let m=WTU_LAST;for(const r of(S.wtu||[]))m=Math.max(m,r.k);WTU_LAST=Math.max(((Date.now()/1000)|0)-1780000000,m+1);return WTU_LAST}
function wtuFrame(R,i,nf){const n=R.a.length,p=nf>1?i/(nf-1)*(n-1):0,i0=Math.min(n-1,Math.floor(p)),i1=Math.min(n-1,i0+1),t=p-i0,a=new Float32Array(WTH),b=new Float32Array(WTH),a0=R.a[i0],a1=R.a[i1],b0=R.b[i0],b1=R.b[i1];
 for(let h=1;h<WTH;h++){a[h]=a0[h]+(a1[h]-a0[h])*t;b[h]=b0[h]+(b1[h]-b0[h])*t}return{a,b}}
function wtuVnReg(k){const R=wtuFind(k),F=[];if(R)for(let i=0;i<16;i++)F.push(wtuFrame(R,i,16));VT.DEF[16+k]=['h',(fr,n,fi)=>{if(!R||n>=WTH)return[0,0];const f=F[fi],a=f.a[n],b=f.b[n];return[Math.sqrt(a*a+b*b),Math.atan2(b,a)]}]}
function wtuNames(){return(S.wtu||[]).map(r=>['u'+r.k,'★ '+r.name])}
function wtuVnNames(){const o=VT.NAMES.map((n,i)=>[i,n]);for(const r of(S.wtu||[]))o.push([16+r.k,'★ '+r.name]);return o}
function wtuDrop(k){WTC.delete('u'+k);WTM.delete('u'+k);VNTAB[16+k]=undefined;VNWC[16+k]=undefined;delete VT.DEF[16+k]}
function wtuRepoint(ok,nk){for(const t of S.tracks){const I=t.inst;if(!I)continue;if(I.preset==='wtab'&&I.wt==='u'+ok)I.wt='u'+nk;if(I.preset==='venom'){if((I.aw|0)===16+ok)I.aw=16+nk;if((I.bw|0)===16+ok)I.bw=16+nk}}}
function wtuAnalyse(cyc){const N=cyc.length,st=2048/N,a=new Array(WTH).fill(0),b=new Array(WTH).fill(0);let m=0;for(let i=0;i<N;i++)m+=cyc[i];m/=N;let e=0;
 for(let n=1;n<WTH;n++){let s=0,c=0;for(let k=0;k<N;k++){const ph=(n*k*st)&2047,v=cyc[k]-m;s+=v*WTU_SIN[ph];c+=v*WTU_SIN[(ph+512)&2047]}a[n]=2*s/N;b[n]=2*c/N;e+=a[n]*a[n]+b[n]*b[n]}
 const g=e>1e-18?1/Math.sqrt(e):0;for(let n=1;n<WTH;n++){a[n]=Math.round(a[n]*g*1e5)/1e5;b[n]=Math.round(b[n]*g*1e5)/1e5}if(!g)a[1]=1;return{a,b}}
function wtuSynth(R,f,N){/* one cycle of N points of frame f */const o=new Float32Array(N),a=R.a[f],b=R.b[f];for(let n=1;n<WTH;n++){if(!a[n]&&!b[n])continue;const st=2048/N;for(let k=0;k<N;k++){const ph=(n*k*st)&2047;o[k]+=a[n]*WTU_SIN[ph]+b[n]*WTU_SIN[(ph+512)&2047]}}return o}
function wtuMake(name,cycles){const a=[],b=[];for(const c of cycles.slice(0,16)){const r=wtuAnalyse(c);a.push(r.a);b.push(r.b)}return{k:wtuNewK(),name:String(name||'My table').slice(0,28),a,b}}
function wtuAdd(R){(S.wtu=S.wtu||[]).push(R);return R}
function wtuCycle(x,s,len){const o=new Float32Array(2048);for(let k=0;k<2048;k++){const p=s+k*len/2048,i=Math.floor(p),f=p-i,a=x[i]||0,b=x[i+1]===undefined?a:x[i+1];o[k]=a+(b-a)*f}return o}
function wtuPeriod(x,s,W){const n=Math.min(W,x.length-s);let e0=0;for(let i=0;i<n;i++)e0+=x[s+i]*x[s+i];if(e0<1e-9)return 0;const mx=Math.min(2048,n>>1),r=new Float32Array(mx+1);let rm=0;
 for(let L=32;L<=mx;L++){let c=0,e=0;for(let i=0;i<n-L;i++){c+=x[s+i]*x[s+i+L];e+=x[s+i+L]*x[s+i+L]}r[L]=c/Math.sqrt(e0*e+1e-12);if(r[L]>rm)rm=r[L]}
 if(rm<.35)return 0;for(let L=33;L<mx;L++)if(r[L]>=.9*rm&&r[L]>=r[L-1]&&r[L]>=r[L+1])return L;return 0}
function wtuSlice(x){const L=x.length,out=[];
 for(const fs of[2048,1024,512,256])if(L>=fs&&L%fs===0&&L/fs<=512){const nf=L/fs,pick=Math.min(16,nf);for(let i=0;i<pick;i++)out.push(wtuCycle(x,(pick>1?Math.round(i*(nf-1)/(pick-1)):0)*fs,fs));return out}
 if(L<=6000){out.push(wtuCycle(x,0,L));return out}
 const W=4096;for(let p=0;p<16;p++){const s=Math.floor(p/15*Math.max(0,L-W-1)),T=wtuPeriod(x,s,W);out.push(wtuCycle(x,s,T||2048))}return out}
async function wtuImport(file){const ab=await file.arrayBuffer(),oc=new OfflineAudioContext(1,1,44100),bf=await oc.decodeAudioData(ab),n=Math.min(bf.length,bf.sampleRate*60),x=new Float32Array(n);
 for(let c=0;c<bf.numberOfChannels;c++){const d=bf.getChannelData(c);for(let i=0;i<n;i++)x[i]+=d[i]/bf.numberOfChannels}
 const R=wtuMake(file.name.replace(/\.[^.]+$/,''),wtuSlice(x));pushUndo();wtuAdd(R);return R}
function wtuCopyOf(t){/* an editable copy of the table the device plays now */const I=t.inst;let cyc=[],nm;
 if(I.preset==='wtab'){const nmn=I.wt||'basic',U=wtuRec(nmn);if(U){const R=JSON.parse(JSON.stringify(U));R.k=wtuNewK();R.name=(U.name+' copy').slice(0,28);return R}
  nm=(WTN[nmn]||nmn)+' copy';const R={k:wtuNewK(),name:nm.slice(0,28),a:[],b:[]};for(let i=0;i<WTF;i++){const a=wtFrame(nmn,i),A=[],B=[];for(let n=0;n<WTH;n++){A.push(Math.round(a[n]*1e5)/1e5);B.push(0)}R.a.push(A);R.b.push(B)}return R}
 const ti=I.aw|0,tb=vnTab(ti);nm=((ti<16?VT.NAMES[ti]:(wtuFind(ti-16)||{name:'table'}).name)+' copy');for(let f=0;f<16;f++){const c=new Float32Array(2048),o=f*8*2049;for(let k=0;k<2048;k++)c[k]=tb[o+k];cyc.push(c)}
 const R=wtuMake(nm,cyc);return R}
function wtuCommit(R){/* R is the working copy of a saved table: a new k, repoint, drop the caches */const L=S.wtu||[],i=L.findIndex(r=>r.k===R.k);if(i<0)return;const ok=R.k,nk=wtuNewK(),rec=JSON.parse(JSON.stringify(R));rec.k=nk;L[i]=rec;R.k=nk;wtuRepoint(ok,nk);wtuDrop(ok);changed(false);renderFx()}
function wtuDelete(k){const L=S.wtu||[],i=L.findIndex(r=>r.k===k);if(i<0)return;L.splice(i,1);for(const t of S.tracks){const I=t.inst;if(!I)continue;if(I.preset==='wtab'&&I.wt==='u'+k)I.wt='basic';if(I.preset==='venom'){if((I.aw|0)===16+k)I.aw=0;if((I.bw|0)===16+k)I.bw=0}}wtuDrop(k);changed(false);renderFx()}
const WTUE={t:null,k:0,f:0,R:null,cy:null};
function wtuEHtml(){const t=WTUE.t,L=S.wtu||[],R=WTUE.R,I=t&&t.inst,ven=I&&I.preset==='venom';
 const cur=I?(ven?(I.aw|0)-16:(+String(I.wt||'').slice(1)||-1)):-1;
 return`<div class="wtue"><div class="wtur"><select data-wtu="pick" title="Your tables saved in this project">${L.length?L.map(r=>`<option value="${r.k}"${WTUE.k===r.k?' selected':''}>${esc(r.name)}</option>`).join(''):'<option value="">No tables yet</option>'}</select>
 <button data-wtu="imp" title="Import an audio file: a file of single cycles (256, 512, 1024 or 2048 samples each) becomes one frame per cycle; any other sound is cut into 16 snapshots along its length">Import audio…</button>
 <button data-wtu="copy" title="Make an editable copy of the table this device plays now">Copy current table</button>
 <button data-wtu="use" title="${ven?'Use this table on oscillator A':'Play this table on this device'}"${R?'':' disabled'}>${ven?'Use on A':'Use on this device'}</button>${ven?`<button data-wtu="useb" title="Use this table on oscillator B"${R?'':' disabled'}>Use on B</button>`:''}
 <button data-wtu="del" title="Delete this table from the project"${R?'':' disabled'}>Delete</button></div>
 ${R?`<div class="wtur"><input data-wtu="name" value="${esc(R.name)}" maxlength="28" title="Name of the table" style="width:150px"><label>Frame <input type="range" data-wtu="frame" min="0" max="${R.a.length-1}" value="${WTUE.f}" title="Frame to edit (${R.a.length} frames)"> <b>${WTUE.f+1}/${R.a.length}</b></label>
 <button data-wtu="fadd" title="Add a copy of this frame after it (16 frames at most)">Add frame</button><button data-wtu="fdel" title="Remove this frame">Remove frame</button><button data-wtu="smooth" title="Soften the top harmonics of this frame">Smooth</button><button data-wtu="norm" title="Scale this frame to the same strength as the others">Normalize</button><button data-wtu="flip" title="Turn the wave upside down">Flip</button><button data-wtu="rev" title="Play the frames in the opposite order">Reverse frames</button></div>
 <canvas data-wtu="wave" width="600" height="190" title="Drag to draw the wave of this frame"></canvas><canvas data-wtu="bars" width="600" height="120" title="Drag to set the strength of each harmonic (the first 64 are shown)"></canvas><div class="wtuh">${cur>=0&&cur===R.k?'This table is playing on the device.':'Play it on the device with the button above.'}</div>`:'<div class="wtuh">Import an audio file or copy the current table to start. A table is saved in the project.</div>'}</div>`}
function wtuEDraw(){const w=document.getElementById('wtuWin');if(!w||w.hidden||!WTUE.R)return;const R=WTUE.R,f=WTUE.f,cw=w.querySelector('canvas[data-wtu=wave]'),cb=w.querySelector('canvas[data-wtu=bars]');if(!cw||!cb)return;
 const col=getComputedStyle(cw).color||'#888',ac=getComputedStyle(document.documentElement).getPropertyValue('--ac').trim()||'#6ea8ff';
 let g=cw.getContext('2d');g.clearRect(0,0,cw.width,cw.height);g.strokeStyle=col;g.globalAlpha=.25;g.beginPath();g.moveTo(0,cw.height/2);g.lineTo(cw.width,cw.height/2);g.stroke();g.globalAlpha=1;
 const cy=WTUE.cy||(WTUE.cy=wtuSynth(R,f,512));let pk=1e-9;for(const v of cy)pk=Math.max(pk,Math.abs(v));WTUE.pk=pk;g.strokeStyle=ac;g.lineWidth=1.6;g.beginPath();for(let k=0;k<=512;k++){const v=cy[k%512]/pk,x=k/512*cw.width,y=cw.height/2-v*(cw.height/2-8);k?g.lineTo(x,y):g.moveTo(x,y)}g.stroke();
 g=cb.getContext('2d');g.clearRect(0,0,cb.width,cb.height);const a=R.a[f],b=R.b[f],bw=cb.width/64;let mx=1e-9;for(let n=1;n<64;n++)mx=Math.max(mx,Math.hypot(a[n],b[n]));g.fillStyle=ac;for(let n=1;n<64;n++){const h=Math.hypot(a[n],b[n])/Math.max(mx,.35)*(cb.height-6);g.fillRect((n-1)*bw+1,cb.height-h,bw-2,h)}}
function wtuERender(){const w=document.getElementById('wtuWin');if(!w||w.hidden)return;WTUE.cy=null;const b=w.querySelector('.fwb');b.innerHTML=wtuEHtml();wtuEDraw()}
function wtuEOpen(t){WTUE.t=t;const I=t.inst,L=S.wtu||[],cur=I.preset==='venom'?(I.aw|0)-16:(+String(I.wt||'').slice(1));const r=wtuFind(cur)||L[0]||null;WTUE.k=r?r.k:0;WTUE.R=r?JSON.parse(JSON.stringify(r)):null;WTUE.f=0;
 const w=fwin('wtuWin','Wavetable editor',{x:140,y:80,w:660,h:600},()=>{});w.querySelector('.fwt').textContent='Wavetable editor · '+t.name;w.hidden=false;wtuERender()}
function wtuEEdit(fn){const R=WTUE.R;if(!R)return;pushUndo();fn(R);wtuCommit(R);WTUE.k=R.k;WTUE.cy=null;wtuERender()}
function wtuEFromCycle(R,f,cy){const r=wtuAnalyse(cy);R.a[f]=r.a;R.b[f]=r.b}
(function(){let D=null;
 document.addEventListener('click',e=>{const bt=e.target.closest&&e.target.closest('[data-wtu],[data-wtued]');if(!bt)return;
  if(bt.dataset.wtued!==undefined){const t=curT();if(t&&t.inst&&(t.inst.preset==='wtab'||t.inst.preset==='venom'))wtuEOpen(t);return}
  const act=bt.dataset.wtu,t=WTUE.t;if(!t||!t.inst||bt.tagName==='SELECT'||bt.tagName==='INPUT'||bt.tagName==='CANVAS')return;const R=WTUE.R,I=t.inst;
  if(act==='imp'){const inp=document.createElement('input');inp.type='file';inp.accept='audio/*,.wav,.aif,.aiff,.flac,.mp3,.ogg';inp.onchange=async()=>{const f=inp.files[0];if(!f)return;try{const r=await wtuImport(f);WTUE.k=r.k;WTUE.R=JSON.parse(JSON.stringify(r));WTUE.f=0;wtuERender();if(typeof toast==='function')toast('Imported '+r.name+' · '+r.a.length+(r.a.length>1?' frames':' frame'))}catch(er){if(typeof toast==='function')toast('Could not read that file as audio')}};inp.click();return}
  if(act==='copy'){pushUndo();const r=wtuAdd(wtuCopyOf(t));WTUE.k=r.k;WTUE.R=JSON.parse(JSON.stringify(r));WTUE.f=0;wtuERender();return}
  if(!R)return;
  if(act==='use'||act==='useb'){pushUndo();if(I.preset==='venom')I[act==='use'?'aw':'bw']=16+R.k;else I.wt='u'+R.k;changed(false);renderFx();wtuERender();preview(t,60,.8);return}
  if(act==='del'){pushUndo();wtuDelete(R.k);const L=S.wtu||[];WTUE.R=L[0]?JSON.parse(JSON.stringify(L[0])):null;WTUE.k=L[0]?L[0].k:0;WTUE.f=0;wtuERender();return}
  if(act==='fadd'&&R.a.length<16)wtuEEdit(r=>{r.a.splice(WTUE.f+1,0,r.a[WTUE.f].slice());r.b.splice(WTUE.f+1,0,r.b[WTUE.f].slice());WTUE.f++});
  else if(act==='fdel'&&R.a.length>1)wtuEEdit(r=>{r.a.splice(WTUE.f,1);r.b.splice(WTUE.f,1);WTUE.f=Math.min(WTUE.f,r.a.length-1)});
  else if(act==='smooth')wtuEEdit(r=>{const a=r.a[WTUE.f],b=r.b[WTUE.f];for(let n=1;n<WTH;n++){const g=1/(1+Math.pow(n/24,2));a[n]=Math.round(a[n]*g*1e5)/1e5;b[n]=Math.round(b[n]*g*1e5)/1e5}wtuEFromCycle(r,WTUE.f,wtuSynth(r,WTUE.f,512))});
  else if(act==='norm')wtuEEdit(r=>wtuEFromCycle(r,WTUE.f,wtuSynth(r,WTUE.f,512)));
  else if(act==='flip')wtuEEdit(r=>{const a=r.a[WTUE.f],b=r.b[WTUE.f];for(let n=1;n<WTH;n++){a[n]=-a[n];b[n]=-b[n]}});
  else if(act==='rev')wtuEEdit(r=>{r.a.reverse();r.b.reverse();WTUE.f=r.a.length-1-WTUE.f})});
 document.addEventListener('change',e=>{const el=e.target;if(!el.dataset||!el.dataset.wtu||!el.closest('#wtuWin'))return;const a=el.dataset.wtu;
  if(a==='pick'){const r=wtuFind(+el.value);WTUE.R=r?JSON.parse(JSON.stringify(r)):null;WTUE.k=r?r.k:0;WTUE.f=0;wtuERender()}
  else if(a==='name'&&WTUE.R){const nm=el.value.trim().slice(0,28)||'My table';WTUE.R.name=nm;const r=wtuFind(WTUE.R.k);if(r){pushUndo();r.name=nm;renderFx();wtuERender()}}});
 document.addEventListener('input',e=>{const el=e.target;if(el.dataset&&el.dataset.wtu==='frame'&&el.closest('#wtuWin')){WTUE.f=+el.value;WTUE.cy=null;const b=el.parentElement.querySelector('b');if(b)b.textContent=(WTUE.f+1)+'/'+WTUE.R.a.length;wtuEDraw()}});
 const at=(e,cv)=>{const r=cv.getBoundingClientRect();return{x:(e.clientX-r.left)/r.width,y:(e.clientY-r.top)/r.height}};
 document.addEventListener('pointerdown',e=>{const cv=e.target.closest&&e.target.closest('#wtuWin canvas[data-wtu]');if(!cv||e.button!==0||!WTUE.R)return;e.preventDefault();cv.setPointerCapture(e.pointerId);D={cv,kind:cv.dataset.wtu,last:null,ch:0,pk:WTUE.pk||1,cy:WTUE.cy||wtuSynth(WTUE.R,WTUE.f,512)};D.cy=Float32Array.from(D.cy);upd(e)},true);
 const upd=e=>{if(!D)return;const R=WTUE.R,f=WTUE.f,p=at(e,D.cv);
  if(D.kind==='wave'){const k=Math.max(0,Math.min(511,Math.round(p.x*512))),v=(1-2*Math.max(0,Math.min(1,p.y)))*D.pk*(D.cv.height/2)/(D.cv.height/2-8);const l=D.last;if(l){const k0=Math.min(l.k,k),k1=Math.max(l.k,k);for(let q=k0;q<=k1;q++){const u=k1===k0?1:(q-l.k)/(k-l.k||1);D.cy[q]=l.v+(v-l.v)*Math.max(0,Math.min(1,u))}}else D.cy[k]=v;D.last={k,v};WTUE.cy=D.cy;D.ch=1}
  else{const n=Math.max(1,Math.min(63,Math.floor(p.x*64)+1)),a=R.a[f],b=R.b[f];let mx=1e-9;for(let q=1;q<64;q++)mx=Math.max(mx,Math.hypot(a[q],b[q]));const A=Math.max(0,Math.min(1,1-p.y))*Math.max(mx,.35),ph=Math.atan2(b[n],a[n]);a[n]=A*Math.cos(ph);b[n]=A*Math.sin(ph);WTUE.cy=null;D.ch=1}
  wtuEDraw()};
 addEventListener('pointermove',e=>{if(D)upd(e)});
 addEventListener('pointerup',()=>{if(!D)return;const d=D;D=null;if(!d.ch)return;const R=WTUE.R;pushUndo();if(d.kind==='wave')wtuEFromCycle(R,WTUE.f,d.cy);else{const a=R.a[WTUE.f],b=R.b[WTUE.f];for(let n=1;n<WTH;n++){a[n]=Math.round(a[n]*1e5)/1e5;b[n]=Math.round(b[n]*1e5)/1e5}}wtuCommit(R);WTUE.k=R.k;WTUE.cy=null;wtuERender();const t=WTUE.t;if(t)preview(t,60,.8)});
})();
/*==SND10B-end==*/
