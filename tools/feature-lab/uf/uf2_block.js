/* ===== v0.000 (task UF2, lane U, the user 3 Dec 22:51): one sizing rule for the track header controls. The user: "there is still some problems
   with the scaling, and some buttons don't show up at the right time. So sometimes you have to zoom out completely, and then the pan changes to
   a large pan." Found at 2194x1139 at 1.75x, the same at every interface size (75 to 125 %): the headers swapped the pan for another control
   at two heights (under 70 px the dial became the long pan slider, from 150 px a large full-width dial; zooming the tracks out to fit gives
   either), the grid spans changed at 88 px (volume and pan jumped wider), and the pan's value text ran over the record button.
   The rule now: the pan is always the style picked in Controls (half dial by default), at every height; every control keeps the same width at
   every height (the compact spans); the controls fill the rows in order, and a row is shown only when it fits whole, so a control is either
   there in full or not at all, and it comes back at the same height every time (the first row never vanishes at 46 to 47 px). A narrow pan shows its value while hovered or dragged.
   Headers: CSS only (three ids, so it wins over the earlier layers); nothing is drawn per frame. UF_HOOKS.sizing() reports the rule for the tests. */
{const st=document.createElement('style');st.id='ufSzCss';st.textContent=
 /* the same pan at every height: never the slider copy (.lfps) or the large dial (.lfpf) instead of the chosen one */
 'html body #hdrin#hdrin#hdrin.hcz .hdr.hdr .zw>.lfps,html body #hdrin#hdrin#hdrin.hcz .hdr.hdr .zw>.lfpf{display:none!important}'
 +'html body #hdrin#hdrin#hdrin.hcz .hdr.hdr .zw>.lfpw:not(.lfpf){display:flex!important}'
 /* the same width at every height: the compact spans everywhere, filled in order */
 +'html body #hdrin#hdrin#hdrin.hcz .hdr.hdr .zm .zw>*{grid-column:span var(--spc,2)}'
 +'html body #hdrin#hdrin#hdrin.hcz .hdr.hdr .zm .zw{grid-auto-flow:row dense}'
 /* the stacked layout (name above the controls) always shows its first row: from 46 to 47 px the row vanished between the one-line
 layout and the first full row, so volume and pan disappeared there and came back at 48 */
 +'html body #hdrin#hdrin#hdrin.hcz:not(.tiny) .hdr.hdr .zm .zw{max-height:max(calc(var(--zp,21px) - 3px),calc(round(down,calc(var(--th) - 27px),var(--zp,21px)) - 3px))!important}'
 /* the small layout (under 46 px: name row, then one row of controls): at 34 to 35 px the two rows needed 2 px more than the track had,
 so every control was cut at the bottom; the name row and the gap give 1 px each */
 +'html body #hdrin#hdrin#hdrin.hcz.tiny:not(.micro) .hdr.hdr .zm{gap:1px!important}'
 +'html body #hdrin#hdrin#hdrin.hcz.tiny:not(.micro) .hdr.hdr .zr1{height:15px!important}'
 +'html body #hdrin#hdrin#hdrin.hcz.tiny:not(.micro) .hdr.hdr .zr1 button[data-a]{height:15px!important;min-height:15px!important}'
 +'html body #hdrin#hdrin#hdrin.hcz.tiny:not(.micro) .hdr.hdr .zm .zw{grid-auto-rows:min(15px,calc(var(--th) - 19px));max-height:min(15px,calc(var(--th) - 19px))!important}'
 /* a narrow pan: the dial alone, its value in a small label while hovered or dragged (it ran over the next button) */
 +'html body #hdrin#hdrin#hdrin.hcz .hdr .zw>.lfpw{container-type:inline-size;min-width:0;overflow:visible}'
 +'@container (max-width:52px){html body #hdrin#hdrin#hdrin.hcz .hdr .zw>.lfpw .hpd output{position:absolute;left:50%;bottom:calc(100% + 2px);transform:translateX(-50%);display:none;z-index:6;'
 +'padding:1px 4px;border-radius:4px;background:var(--tm-panel,#121216);color:var(--tm-ink,#ececf1);border:var(--lk-hair,1px) solid var(--tm-line,#25252c);white-space:nowrap;pointer-events:none}'
 +'html body #hdrin#hdrin#hdrin.hcz .hdr .zw>.lfpw:hover .hpd output,html body #hdrin#hdrin#hdrin.hcz .hdr .zw>.lfpw .hpd.act output{display:block}}';
 document.head.appendChild(st)}
window.UF_HOOKS=window.UF_HOOKS||{};
/* the mixer: at its opening size (and any window under about 700 px) the strips were taller than the window, so the pan dial was cut in
   half and M, S and record sat under the strip, on the cable lane. Same rule: the fader gets shorter first (down to 60 px), then the small
   picture above it is left out; the pan and the buttons always stay whole. Runs after the mixer fits itself (open, resize, cables). */
/* how far the lowest control of any channel reaches past its strip (in-flow children only; scrollHeight also counts painted extras) */
function ufMxOver(ms){let n=0;const z=ZOOM||1;for(const mx of ms.querySelectorAll('.mx[data-id]:not(.master)')){const r=mx.getBoundingClientRect(),pb=parseFloat(getComputedStyle(mx).paddingBottom)||0;
  for(const c of mx.children){if(!c.offsetParent&&getComputedStyle(c).display==='none')continue;const p=getComputedStyle(c).position;if(p==='absolute'||p==='fixed')continue;n=Math.max(n,(c.getBoundingClientRect().bottom-(r.bottom-pb*z))/z)}}return n}
function ufMxFit(){const w=document.getElementById('mixWin');if(!w||w.hidden)return;const ms=w.querySelector('.mxs');if(!ms)return;
  let need=ufMxOver(ms);if(need<=1)return;const p=ms.querySelector('.mx[data-id]:not(.master) .fwrap');if(!p)return;
  const fh=p.offsetHeight;if(fh>60){ms.style.setProperty('--fh',Math.max(60,Math.floor(fh-need))+'px');w._ufFh=1;need=ufMxOver(ms)}
  if(need>1){w.classList.add('ufmxt');w._ufFh=1}}
/* outermost, after the cable lane's two passes (they measure the mixer as if it were shorter): the strips are measured as they really are */
{const _f=mxFit;mxFit=function(){const w=document.getElementById('mixWin');if(w&&w._ufFh){w._ufFh=0;w.classList.remove('ufmxt')}/* start again from the mixer's own size each time (mxFit sets --fh afresh) */
  const r=_f.apply(this,arguments);try{ufMxFit()}catch(e){console.error(e)}return r}}
{const st=document.createElement('style');st.id='ufMxCss';st.textContent='#mixWin.ufmxt .mx:not(.master) .mxv{display:none!important}';document.head.appendChild(st)}
UF_HOOKS.sizing=()=>({rule:'one pan style at every height; compact spans at every height; whole rows only; mixer: fader shrinks, pan and buttons stay whole',pan:(typeof hczGet==='function'?hczGet().pan:'?'),th:V.th});
/* ===== end of task UF2 ===== */