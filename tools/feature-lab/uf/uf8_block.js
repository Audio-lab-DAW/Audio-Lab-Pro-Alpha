/* ===== v0.000 (task UF8, lane U: task H31 step 6, the user's live session 4 Dec 03:11, "Yes to everything" 03:18): the track controls in
   Settings. The user: "the Controls button opens the header editor. The same control settings must also be available in Settings."
   Found: Settings > Appearance > Layout has a Track controls row (lane B's table, stfBuild) with a picture of a track, Customise… (closes
   Settings and opens the same editor) and Reset, all through hczGet/hczSet; its words still described the old ordered layout, and the two
   newer options (level meter side, colour strip) were only in the editor.
   Now: the row also has Meter (Right, Left) and Colour strip (Shown, Hidden) as two small menus that set the same saved layout (hczSet), so
   Settings, the editor and the tracks never differ; the picture follows at once; the words say what the editor does now (any control on any
   square, meter side, colour strip, small controls on low tracks). Added to lane B's row from outside after it is built (openSettings,
   hczSet); nothing of lane B's is rewritten. UF_HOOKS.setMirror for the tests. */
function ufSetMirror(){const b=document.getElementById('hczSetB'),v=b&&b.closest('.stfv');if(!v)return null;let m=v.querySelector('.ufsmir');
  if(!m){m=document.createElement('span');m.className='ufsmir';
    const sel=(k,lab,tip,L)=>'<label class="stfc" title="'+tip+'">'+lab+' <select data-ufo="'+k+'" aria-label="'+lab+'">'+L.map(a=>'<option value="'+a[0]+'">'+a[1]+'</option>').join('')+'</select></label>';
    m.innerHTML=sel('mside','Meter','Where the level meter sits on every track',[['right','Right'],['left','Left']])+sel('tcol','Colour strip','The track colour and number on the far left of every track',[['shown','Shown'],['hidden','Hidden']]);
    const rs=document.getElementById('hczSetR');if(rs&&rs.parentElement===v)v.insertBefore(m,rs);else v.appendChild(m);
    m.addEventListener('change',e=>{const s=e.target.closest('select[data-ufo]');if(!s)return;hczSet({[s.dataset.ufo]:s.value});try{hczCardSync()}catch(x){}});
    b.title='Customise track controls: put any button or slider on any square of the grid, choose which ones every track shows, the icon size, the pan style, the size of Mute and Solo, the meter side and the colour strip. Low tracks drop the bottom row first, then show small controls. Also under the Controls button above the tracks, or right-click a track.'}
  const c=hczGet();for(const s of m.querySelectorAll('select[data-ufo]'))if(s.value!==c[s.dataset.ufo])s.value=c[s.dataset.ufo];return m}
{const _o=openSettings;openSettings=function(){const r=_o.apply(this,arguments);try{ufSetMirror()}catch(e){console.error(e)}return r}}
{const _s=hczSet;hczSet=function(){const r=_s.apply(this,arguments);try{if(document.querySelector('.ufsmir'))ufSetMirror()}catch(e){}return r}}
{const st=document.createElement('style');st.id='ufSmirCss';st.textContent='#setBody .ufsmir{display:inline-flex;flex-wrap:wrap;gap:4px 10px;align-items:center}#setBody .ufsmir select{margin-left:4px;width:auto!important;min-width:0!important;flex:none!important}#setBody .ufsmir label{display:inline-flex;align-items:center;white-space:nowrap}';document.head.appendChild(st)}
UF_HOOKS.setMirror=()=>{const m=document.querySelector('#setBody .ufsmir');return m?{shown:!!m.offsetWidth,mside:m.querySelector('[data-ufo="mside"]').value,tcol:m.querySelector('[data-ufo="tcol"]').value}:null};
/* ===== end of task UF8 ===== */
