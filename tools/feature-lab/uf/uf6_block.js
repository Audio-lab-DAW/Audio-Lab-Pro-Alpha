/* ===== v0.000 (task UF6, lane U: task H31 step 4, the user's live session 4 Dec 03:11): the drag-and-drop chips under the track in the Track
   controls editor show only the control, as it looks in the track header, with no words. The user: "today the chip is a button plus its text.
   There should be no text, only the button as it looks in the header; the name shows only when you hover over it."
   Now each chip is the bare control on a quiet tile; the name (and what it does) shows on hover through the title attribute (lane F's tooltip
   layer picks it up as before) and screen readers get the name. Dragging, click to add, Enter and Space work as before. CSS and attributes only. */
{const _s=hczEdSync;hczEdSync=function(){const r=_s.apply(this,arguments),p=document.getElementById('hczEd');if(!p||p.hidden)return r;
  try{for(const z of p.querySelectorAll('.ztray .zt[data-za]')){const I=HCZI[z.dataset.za];if(!I)continue;z.classList.add('ufchip');z.setAttribute('aria-label',I.l+'. Drag it into the track, or press to add it at the end.');
    if(!z.title)z.title=I.l+': '+I.d+'. Drag it into the track, or click to add it at the end.'}}catch(e){console.error(e)}
  return r}}
{const st=document.createElement('style');st.id='ufChipCss';st.textContent=
 'html body #hczEd#hczEd#hczEd .ztray .zt.ufchip>span{display:none!important}'+
 'html body #hczEd#hczEd#hczEd .ztray .zt.ufchip{min-width:0!important;padding:4px 5px!important;gap:0!important;justify-content:center;align-items:center}'+
 'html body #hczEd#hczEd#hczEd .ztray .zt.ufchip>i{margin:0!important;min-height:0!important}'+
 'html body #hczEd#hczEd#hczEd .ztray .zt.ufchip>i>.hczM,html body #hczEd#hczEd#hczEd .ztray .zt.ufchip>i .hdr,html body #hczEd#hczEd#hczEd .ztray .zt.ufchip>i .zm{width:max-content!important;min-width:0!important}'+
 'html body #hczEd#hczEd#hczEd .ztray .zt.ufchip>i .zw{display:flex!important;width:max-content!important;min-width:0!important;gap:3px}'+
 'html body #hczEd#hczEd#hczEd .ztray .zt.ufchip>i .zw>*{flex:0 0 auto}'+
 'html body #hczEd#hczEd#hczEd .ztray .zt.ufchip>i .zw>button{min-width:24px!important;height:20px!important;min-height:20px!important}';
 document.head.appendChild(st)}
/* ===== end of task UF6 ===== */
