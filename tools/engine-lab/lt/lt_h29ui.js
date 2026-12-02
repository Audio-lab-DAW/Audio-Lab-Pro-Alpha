/* ===== task LT H29 UI (lane J): the timing nudge on each mixer strip. docs/backlog-log.md 'task LT H29' =====
   Each channel strip (full and compact mixer) gets a row under the pan: ‹ (earlier) the ms number › (later), 1 ms, Shift 10 ms; double-click
   the number to type (0 resets); a thin centre-zero bar fills left for early and right for late. The device panel's latency read-out names it. */
/* the row: ‹ number › and a thin centre-zero bar under it (early fills left, late fills right) */
{const st=document.createElement('style');st.id='ltNgCss';st.textContent=`#mixWin .mx>.ltng{position:relative;display:flex;align-items:center;gap:2px;flex:none;height:14px;margin:1px 0 4px;font:var(--fw6,600) var(--fs1,10px)/1 var(--ffu);color:#cfd2da}
#mixWin .ltng button{flex:none;width:14px;height:14px;min-height:0;min-width:0;padding:0;border:0;border-radius:3px;background:rgba(255,255,255,.07);color:#aab0bd;font:inherit;font-size:11px;line-height:13px;cursor:pointer}
#mixWin .ltng button:hover{background:rgba(255,255,255,.17);color:#fff}
#mixWin .ltng output{flex:1;min-width:0;text-align:center;font-variant-numeric:tabular-nums;color:#8d93a0;white-space:nowrap;overflow:hidden;cursor:text;user-select:none}
#mixWin .ltng.e output{color:#7fd0ff}#mixWin .ltng.l output{color:#f5a54c}
#mixWin .ltng .ltngI{flex:1;min-width:0;width:100%;height:14px;padding:0 2px;border:1px solid #7fd0ff;border-radius:3px;background:#07080b;color:#fff;font:inherit;text-align:center;outline:none}
#mixWin .ltng .ltngB{position:absolute;left:16px;right:16px;bottom:-3px;height:2px;background:rgba(255,255,255,.09);border-radius:1px;pointer-events:none}
#mixWin .ltng .ltngB::before{content:'';position:absolute;left:50%;top:-1px;width:1px;height:4px;margin-left:-.5px;background:rgba(255,255,255,.38)}
#mixWin .ltng .ltngB b{position:absolute;top:0;height:2px;border-radius:1px}
#mixWin .ltng.e .ltngB b{background:#7fd0ff}#mixWin .ltng.l .ltngB b{background:#f5a54c}
#mixWin.mxcmp .ltng{gap:0}#mixWin.mxcmp .ltng button{width:8px;font-size:10px;background:none}#mixWin.mxcmp .ltng button:hover{background:rgba(255,255,255,.17)}#mixWin.mxcmp .ltng .ltngB{left:8px;right:8px}#mixWin.mxcmp .ltng output .u{display:none}#mixWin.mxcmp .ltng output{font-size:9px;letter-spacing:-.3px;overflow:visible}`;document.head.appendChild(st)}
const LTN_TIP='Timing nudge: plays this channel earlier or later, in milliseconds. ‹ earlier, › later: 1 ms, with Shift 10 ms. Double-click the number to type a value; 0 resets. Later delays this channel. Earlier delays every other channel by the same amount, so the song gets that much extra latency. Playback and every export (mix, stems, bounces) use the same numbers, with Delay compensation on or off (off: only the nudges are applied). A track you are playing live keeps only its own later nudge, so playing stays immediate.';
function ltNgRow(t){const r=document.createElement('div');r.className='ltng';r.dataset.tid=t.id;r.title=LTN_TIP+(t.kind==='return'?' A return can only be nudged later: its sound comes from the sends.':t.kind==='group'?' A group moves every track in it.':'');
  r.innerHTML='<button class="ltngE" data-ng="-1" aria-label="Nudge earlier">‹</button><output class="ltngV"></output><button class="ltngL" data-ng="1" aria-label="Nudge later">›</button><i class="ltngB"><b></b></i>';return r}
function ltNgPaintRow(r,t){const v=ltNgMs(t),k=v+'|'+t.kind;if(r._k===k)return;r._k=k;const o=r.querySelector('output');o.innerHTML=ltNgFmt(v)+(v?'<span class="u"> ms</span>':'');
  r.classList.toggle('e',v<0);r.classList.toggle('l',v>0);const f=Math.min(1,Math.sqrt(Math.abs(v)/50))*50,b=r.querySelector('.ltngB b');
  b.style.left=v<0?(50-f)+'%':'50%';b.style.width=f+'%';r.setAttribute('aria-label','Timing nudge '+(v?Math.abs(v)+' ms '+(v<0?'early':'late'):'0 ms'));
  o.title=v?Math.abs(v)+' ms '+(v<0?'early':'late')+(v<0?': the other channels wait '+Math.abs(v)+' ms':''):'In time (0 ms)'}
function ltNgPaint(){const w=document.getElementById('mixWin');if(!w||w.hidden)return;for(const r of w.querySelectorAll('.ltng')){const t=trkById(r.dataset.tid);if(t)ltNgPaintRow(r,t)}}
function ltNgMount(){const w=document.getElementById('mixWin');if(!w||w.hidden)return;
  for(const mx of w.querySelectorAll('.mx[data-id]:not(.master)')){const t=trkById(mx.dataset.id);if(!t)continue;let r=mx.querySelector(':scope>.ltng');
    if(!r){r=ltNgRow(t);const b=mx.querySelector(':scope>.mxb');b?mx.insertBefore(r,b):mx.appendChild(r)}ltNgPaintRow(r,t)}
  if(!w._ltNg){w._ltNg=1;
    w.addEventListener('click',e=>{const b=e.target.closest&&e.target.closest('.ltng button');if(!b)return;e.stopPropagation();const r=b.closest('.ltng');ltNgStep(trkById(r.dataset.tid),+b.dataset.ng,e.shiftKey)},true);
    w.addEventListener('dblclick',e=>{const o=e.target.closest&&e.target.closest('.ltng output');if(!o)return;e.stopPropagation();e.preventDefault();ltNgEdit(o.closest('.ltng'))},true);
    w.addEventListener('pointerdown',e=>{if(e.target.closest&&e.target.closest('.ltng'))e.stopPropagation()},true)}}
function ltNgEdit(r){const t=trkById(r.dataset.tid);if(!t||r.querySelector('input'))return;const o=r.querySelector('output'),i=document.createElement('input');
  i.type='text';i.inputMode='decimal';i.className='ltngI';i.value=String(ltNgMs(t));i.setAttribute('aria-label','Timing nudge in ms, negative is earlier');o.hidden=true;r.insertBefore(i,o);i.focus();i.select();
  let done=false;const end=ok=>{if(done)return;done=true;const s=i.value.replace('−','-').replace(',','.').replace(/ms/i,'').trim();i.remove();o.hidden=false;r._k=null;
    if(ok&&s!==''){const v=parseFloat(s);if(isFinite(v))ltNgSet(t,v)}ltNgPaintRow(r,t)};
  i.addEventListener('keydown',e=>{e.stopPropagation();if(e.key==='Enter')end(true);else if(e.key==='Escape')end(false)});i.addEventListener('blur',()=>end(true))}
{const _rm=renderMixer;renderMixer=function(){const x=_rm.apply(this,arguments);try{ltNgMount()}catch(e){console.error('AudioLab timing nudge',e)}return x}}
{const _ch=changed;changed=function(){const x=_ch.apply(this,arguments);try{ltNgPaint()}catch(e){}return x}}
/* the fader gives way for the row when the strip is short (mxFit does not know it) */
{const _mf=mxFit;mxFit=function(){const x=_mf.apply(this,arguments);try{const w=document.getElementById('mixWin');if(!w||w.hidden)return x;const ms=w.querySelector('.mxs'),r=ms&&ms.querySelector('.mx:not(.master)>.ltng');
  if(r&&r.offsetHeight){const fh=parseFloat(ms.style.getPropertyValue('--fh'));if(fh>0){const c=r.parentElement.querySelector('canvas.mxv'),ch=c?c.offsetHeight:99,need=Math.max(0,40-ch);if(need>0)ms.style.setProperty('--fh',Math.max(64,fh-need)+'px')}}}catch(e){}return x}}
/* the channel strip's latency read-out (device panel) names the nudge too */
{const _lp=mxLatPaint;mxLatPaint=function(){const x=_lp.apply(this,arguments);try{const D=document.querySelector('#fxin .tdev2[data-id]');if(!D)return x;const t=trkById(D.dataset.id),nm=D.querySelector('.devh .tdn');if(!t||!nm)return x;
  const v=ltNgMs(t);let o=nm.querySelector('.mxlat');if(!v){if(o&&o._ltN){o.remove();_lp()}return x}
  if(!o){o=document.createElement('small');o.className='mxlat';nm.appendChild(o)}const n=trkLat(t,mxSr()),k='ng'+v+'|'+n+'|'+(UI.pdc===false);if(o._k!==k){o._k=k;o._ltN=1;o.innerHTML=(n>0?mxMs(n,mxSr())+' <span class="lku">ms</span> · ':'')+ltNgFmt(v)+' <span class="lku">ms nudge</span>'}
  o.title=(n>0?mxLatTip(t)+' ':'')+'Timing nudge '+Math.abs(v)+' ms '+(v<0?'early (the other channels wait)':'late')+'.';o.setAttribute('aria-label',o.textContent)}catch(e){}return x}}
/* ===== end of lane J H29 UI ===== */
