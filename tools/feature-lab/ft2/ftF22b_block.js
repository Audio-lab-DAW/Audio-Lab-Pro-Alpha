/* v0.6xx (task FT-F22b, lane I2): Spectral editing, part 2: the edits and the render. A row under the Spectral editor's tools:
   Delete (Delete or Backspace) takes the selection out, Gain turns it up or down by the dB in the box (-48 to +12), Heal fills it with
   the level just before and after it in each band (for clicks, coughs, a phone ring; never more than 12 dB louder), Extract copies the
   selection to a new audio track below, lined up with the clip. Every edit renders into a NEW recording of the same length
   (PF_HOOKS.addAudio), swapped into the clip in one Undo step: the old recording stays for Undo, other clips that share it do not
   change, and the .421 file saves the new one like any recording. Ctrl+Z inside the window right after an edit takes the edit back
   (after a new stroke it takes the stroke back, as before). Outside the selection the recording is the same to float precision (the
   square-root Hann STFT reconstructs exactly). NB needs: nothing new to play an edited clip (a new song recording, as with Reverse);
   a native STFT render later would make long edits faster. */
const FT22B={gd:-6,busy:false,last:null};
/* the per-cell gains for an edit; M8 is the selection grid (frame k, bin j at k*nb+j) */
function ftF22bMask(op,X,M8,g){const n=M8.length,M=new Float32Array(n),nF=X.nF,nb=X.nb;
  if(op==='del')for(let i=0;i<n;i++)M[i]=1-M8[i];
  else if(op==='gain')for(let i=0;i<n;i++)M[i]=M8[i]?g:1;
  else if(op==='keep')for(let i=0;i<n;i++)M[i]=M8[i];
  else if(op==='heal'){M.fill(1);const mag=(k,j)=>Math.hypot(X.re[k*nb+j],X.im[k*nb+j]);
    for(let j=0;j<nb;j++){let k=0;while(k<nF){if(!M8[k*nb+j]){k++;continue}let e=k;while(e<nF&&M8[e*nb+j])e++;
      let l=k>0?mag(k-1,j):null,r=e<nF?mag(e,j):null;if(l==null)l=r;if(r==null)r=l;
      for(let q=k;q<e;q++){const f=(q-k+1)/(e-k+1),tg=l==null?0:l*(1-f)+r*f,cu=mag(q,j);M[q*nb+j]=cu>1e-12?Math.min(4,tg/cu):0}k=e}}}
  return M}
/* one edit over the selection's stretch of the recording: {F per channel, a, b samples, sr}, like FT_HOOKS.spectral.process */
function ftF22bCompute(op,sel,g){sel=sel||FT22.sel;const B=ftF22Box(sel);if(!B||!FT22.B)return null;const buf=FT22.B.buf,sr=buf.sampleRate,N=Math.max(2048,ftF22Cfg().n),hop=N/4,pad=N;
  const a=Math.max(0,Math.floor((FT22.r0+B.t0)*sr)-pad),b=Math.min(buf.length,Math.ceil((FT22.r0+B.t1)*sr)+pad),F=[];if(b<=a)return null;
  for(let ch=0;ch<buf.numberOfChannels;ch++){const x=buf.getChannelData(ch).subarray(a,b),X=ftF22Stft(x,N,hop),T=new Float64Array(X.nF),Fq=new Float64Array(X.nb);
    for(let k=0;k<X.nF;k++)T[k]=(a+k*hop-X.off+N/2)/sr-FT22.r0;for(let i=0;i<X.nb;i++)Fq[i]=i*sr/N;
    F.push(ftF22Istft(X,ftF22bMask(op,X,ftF22MaskGrid(T,Fq,sel),g)))}
  return{F,a,b,sr}}
/* the whole recording with the edited stretch put in (full) or silence around it (for Extract) */
function ftF22bSplice(R,full){const buf=FT22.B.buf,F=[];for(let ch=0;ch<buf.numberOfChannels;ch++){const d=full?buf.getChannelData(ch).slice():new Float32Array(buf.length);d.set(R.F[ch],R.a);F.push(d)}return F}
const FT22BL={del:'Deleted the selection',gain:'Changed the selection\'s level',heal:'Healed the selection',ext:'Extracted the selection to a new track'};
function ftF22bApply(op,dB){if(FT22B.busy)return false;const f=ftF22Find();if(!f||!FT22.A||FT22.busy){toast('Open an audio clip in the Spectral editor first.');return false}
  if(!FT22.sel.length||!ftF22Box()){toast('Select something first.');return false}if(!FT22BL[op])return false;
  if(dB!=null)FT22B.gd=clamp(+dB||0,-48,12);ftF22Stop();FT22B.busy=true;FT22.msg='Rendering…';ftF22bPaint();ftF22PaintMsg();
  try{const R=ftF22bCompute(op==='ext'?'keep':op,FT22.sel,Math.pow(10,FT22B.gd/20));if(!R){FT22.msg='';return false}const c=f.c,E=BUFS.get(c.buf)||{},nm=E.name||c.name||'Audio';
    if(op==='ext'){const id=PF_HOOKS.addAudio(ftF22bSplice(R,false),R.sr,nm+' (extract)');pushUndo();
      const t=mkTrack('audio',null,(f.t.name||'Audio')+' extract'),k=JSON.parse(JSON.stringify(c));k.id=rid();k.buf=id;k.name=(c.name||'Audio')+' (extract)';t.clips.push(k);
      const i=S.tracks.indexOf(f.t);S.tracks.splice(i<0?S.tracks.length:i+1,0,t);changed(true)}
    else{const id=PF_HOOKS.addAudio(ftF22bSplice(R,true),R.sr,nm);pushUndo();c.buf=id;changed(false)}
    FT22.msg=FT22BL[op]+(op==='gain'?' by '+(FT22B.gd>0?'+':'')+FT22B.gd+' dB':'')+'. Ctrl+Z takes it back.';FT22B.last={op,u:UNDO.length};return true}
  catch(e){FT22.msg='';toast('The spectral edit failed: '+(e&&e.message||e));return false}
  finally{FT22B.busy=false;ftF22bPaint();ftF22PaintMsg()}}
function ftF22bPaint(){const el=FT22.el;if(!el||el.hidden)return;const has=FT22.sel.length>0&&!!FT22.A&&!FT22.busy&&!FT22B.busy;
  el.querySelectorAll('[data-a="ed"] button').forEach(b=>b.disabled=!has);const g=el.querySelector('[data-a="gd"]');if(g&&document.activeElement!==g)g.value=FT22B.gd}
/* the row, and the keys: Delete or Backspace deletes, Ctrl+Z right after an edit undoes it */
{const _b=ftF22Build;ftF22Build=function(){const had=!!FT22.el,el=_b.apply(this,arguments);if(had||!el||el.querySelector('[data-a="ed"]'))return el;
  const st=document.createElement('style');st.textContent='.ft22t[data-a="ed"]{padding-top:0}.ft22t[data-a="ed"] .lb{color:var(--tm-mut,#9f9fab);margin-right:2px}.ft22t[data-a="ed"] small{color:var(--tm-mut,#9f9fab)}';document.head.appendChild(st);
  const row=document.createElement('div');row.className='ft22t';row.dataset.a='ed';row.setAttribute('role','group');row.setAttribute('aria-label','Spectral edits');
  row.innerHTML=`<span class="lb">Edit</span><button data-e="del" title="Take the selection out of the recording (Delete)">Delete</button>
<button data-e="gain" title="Turn the selection up or down by the dB in the box">Gain</button><label title="Gain in dB, -48 to +12"><input type="number" min="-48" max="12" step="0.5" data-a="gd"> dB</label>
<button data-e="heal" title="Fill the selection with the level just before and after it in each band (clicks, coughs, a ring)">Heal</button>
<button data-e="ext" title="Copy the selection to a new audio track below, lined up with this clip">Extract</button><i class="sp"></i><small>Fortuan 4:2:1 renders each edit into a new recording; Undo takes it back.</small>`;
  el.insertBefore(row,el.querySelector('canvas'));
  row.addEventListener('click',e=>{const b=e.target.closest('button[data-e]');if(b){e.stopPropagation();ftF22bApply(b.dataset.e)}});
  row.addEventListener('change',e=>{if(e.target.dataset.a==='gd'){FT22B.gd=clamp(parseFloat(e.target.value)||0,-48,12);e.target.value=FT22B.gd}});
  el.addEventListener('keydown',e=>{if(/INPUT|SELECT|TEXTAREA/.test(e.target.tagName)||FT22.drag)return;const mod=e.ctrlKey||e.metaKey,k=e.key.toLowerCase();
    if(!mod&&!e.altKey&&(e.key==='Delete'||e.key==='Backspace')){e.preventDefault();e.stopPropagation();ftF22bApply('del');return}
    if(mod&&k==='z'&&!e.shiftKey&&FT22B.last&&FT22B.last.u===UNDO.length){e.preventDefault();e.stopImmediatePropagation();FT22B.last=null;undo();FT22.msg='Undone.';ftF22PaintMsg()}},true);
  return el}}
{const _p=ftF22Paint;ftF22Paint=function(){const r=_p.apply(this,arguments);try{ftF22bPaint()}catch(e){}return r}}
{const _s=ftF22SetSel;ftF22SetSel=function(){FT22B.last=null;return _s.apply(this,arguments)}}
Object.assign(FT_HOOKS.spectral,{edit:ftF22bApply,compute:ftF22bCompute,mask:ftF22bMask,edits:()=>Object.keys(FT22BL)});
