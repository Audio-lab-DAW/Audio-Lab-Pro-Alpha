/* live fix, reworked by task H30 (the user, 4 Dec 2026): every device, effects and instruments alike, folds to its side bar: a click anywhere on
   the bar, apart from its buttons, folds it, and another opens the whole device again (picture and controls both shown).
   - Change sits on the side bar, above Remove (an icon; it still swaps on one click, keeps on a double-click, Escape brings the old one back).
   - A device with a picture and a set of controls has ONE small button shaped like a mini device, left of the preset picker (or, while the
     controls are hidden or the glass rail is closed, in the pill next to the eye). Its left half shows or hides the picture (o.lfPic===false),
     its right half the controls (o.lfKn===false, which also closes the rail: o.kOpen===false, with no hover reveal). Hiding the second part
     folds the device to its bar (o.lfFold). All three are kept in the project.
   - Pro EQ: the left half is the curve display, the right half the band list and knobs on the side.
   The press and release on the bar are read themselves, so nothing on the way can swallow the click */
{const st=document.createElement('style');st.textContent=['#fxin .dev>.devh.dsl{cursor:pointer}',
 'body #fxin .dev.lffold{width:30px!important;min-width:30px!important;max-width:30px!important;flex:0 0 30px!important}body #fxin .dev.lffold>:not(.devh){display:none!important}',
 'body #fxin .dev.lfpar{width:auto!important;min-width:0!important;max-width:none!important;flex:0 0 auto!important}body #fxin .dev.lfpar>.devb{min-width:0!important;flex:0 0 auto!important;width:auto!important}',
 'body #fxin .dev.lfpar>.devb>:not(.dfs):not(.eqside):not(.dug):not(.dvtr){display:none!important}',
 'body #fxin .dev.du.lfpar>.devb>:is(.dfs,.eqside){display:flex!important;position:relative!important;left:auto!important;right:auto!important;top:auto!important;bottom:auto!important;opacity:1!important;pointer-events:auto!important;transform:none!important;margin:0!important}',
 'body #fxin .dev.du.lfpar>.devb>.dug{position:relative!important;left:0!important;right:0!important;top:auto!important;bottom:auto!important;opacity:1!important;pointer-events:auto!important;transform:none!important;margin:0!important}',
 'body #fxin .dev.du.lfpar>.devb>.dvtr{opacity:1!important;pointer-events:auto!important;transform:none!important}',
 /* task H30: controls hidden: the picture alone, no rail, no values line, nothing revealed on hover */
 'body #fxin .dev.dev.dev.dev.lfnokn.lfnokn.lfnokn>.devb>:is(.dfs,.eqside,.dug,.dvrail,.dvval,.dvface,.dspr){display:none!important}',
 'body #fx #fxin .dev.eq2.lfpar.lfpar>.devb>.eqmain,body :is(.pinw,#fxin) .pinb.pinb>.dev.eq2.lfpar.lfpar>.devb>.eqmain{display:none!important}',
 'body #fxin .dev.dev .dspr>.lfdm+.kpre{flex:1 1 0!important;min-width:0!important;max-width:max-content!important}body #fxin .dev.dev .dspr>.lfdm+.kpre>select{min-width:0!important;flex:1 1 auto!important;width:auto!important}',
 'body #fxin .dev.dev.dev.dev.lfnokn .dveye.dveye,body #fxin .dev.dev.dev.dev.lfpar .dveye.dveye,body #fxin .dev.lfnokn>.dsr>.duar{display:none!important}',
 'body #fxin .dev.du.lfnokn>.devb>.dvtr{opacity:1!important;pointer-events:auto!important;transform:none!important}',
 /* the mini-device button */
 'body #fxin .dev.dev .lfdm.lfdm{display:inline-flex;flex:none;align-items:stretch;height:22px;margin:0 4px 0 0;padding:0;border-radius:6px;box-shadow:inset 0 0 0 1px rgba(255,255,255,.16);background:rgba(255,255,255,.03);overflow:hidden;vertical-align:middle;align-self:center}',
 'body #fxin .dev.dev.dev .lfdm.lfdm>button.lfdh{width:19px!important;min-width:19px!important;max-width:19px!important;height:22px!important;min-height:22px!important;padding:0!important;margin:0!important;border:0!important;border-radius:0!important;background:transparent!important;box-shadow:none!important;color:#b4b8c4;display:grid!important;place-items:center;cursor:pointer;font-size:0;line-height:0;opacity:1;flex:none}',
 'body #fxin .dev.dev.dev .lfdm.lfdm>button.lfdh+button.lfdh{box-shadow:inset 1px 0 0 rgba(255,255,255,.16)!important}',
 'body #fxin .dev.dev.dev .lfdm.lfdm>button.lfdh[aria-pressed=false]{color:#8a8f9c;opacity:.42}',
 'body #fxin .dev.dev.dev .lfdm.lfdm>button.lfdh:hover{color:#fff;opacity:1;background:rgba(255,255,255,.13)!important}',
 'body #fxin .dev.dev.dev .lfdm.lfdm>button.lfdh:focus-visible{outline:2px solid #7fb0ff;outline-offset:-2px}',
 'body #fxin .dev.dev .lfdm.lfdm svg{width:13px;height:14px;display:block;pointer-events:none}',
 'body #fxin .dev.dev>.devb>.dvtr>.lfdm.lfdm{margin:0 2px 0 0;box-shadow:inset 0 0 0 1px rgba(255,255,255,.12)}',
 'body #fxin .dev.dev>.dsr>.lfdm.lfdm{flex-direction:column;height:auto;margin:0}body #fxin .dev.dev.dev>.dsr>.lfdm.lfdm>button.lfdh{width:22px!important;min-width:22px!important;max-width:22px!important;height:19px!important;min-height:19px!important}',
 'body #fxin .dev.dev.dev>.dsr>.lfdm.lfdm>button.lfdh+button.lfdh{box-shadow:inset 0 1px 0 rgba(255,255,255,.16)!important}',
 /* Change on the side bar, above Remove */
 'body #fxin .dev.du.ds>.devh.dsl>.duchg.lfchg{display:inline-flex!important;align-items:center;justify-content:center;width:22px!important;min-width:22px!important;max-width:22px!important;height:22px!important;min-height:22px!important;padding:0!important;margin:0 0 4px!important;flex:none!important;color:#9aa0ad;background:transparent!important;border:0!important;border-radius:6px;box-shadow:none!important;cursor:pointer;font-size:0!important;line-height:0;writing-mode:horizontal-tb!important;transform:none!important;position:static!important}',
 'body #fxin .dev.du.ds>.devh.dsl>.duchg.lfchg:hover{color:#fff;background:rgba(255,255,255,.1)!important}body #fxin .dev.du.ds>.devh.dsl>.duchg.lfchg:focus-visible{outline:2px solid #7fb0ff;outline-offset:1px}',
 'body #fxin .dev.du.ds>.devh.dsl>.duchg.lfchg svg{width:14px;height:14px;display:block;pointer-events:none}'
].join('');document.head.appendChild(st)}
const LFDPIC='<svg viewBox="0 0 12 14" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="1" y="2" width="10" height="10" rx="1.6" fill="currentColor" fill-opacity=".2"/><path d="M2.6 9.3 4.8 5.7l2 2.6 2.6-3.7"/></svg>';
const LFDKN='<svg viewBox="0 0 12 14" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linecap="round" aria-hidden="true"><path d="M3 2.5v9M6 2.5v9M9 2.5v9"/><path d="M1.9 9.2h2.2M4.9 4.9h2.2M7.9 7.4h2.2" stroke-width="2.3"/></svg>';
const LFDCHG='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 8.5h14.5M15 4.5l4 4-4 4M20 15.5H5.5M9 11.5l-4 4 4 4"/></svg>';
function lfFoldOwn(D){if(!D||(D.dataset.d!=='fx'&&D.dataset.d!=='inst'))return null;const w=D.closest&&D.closest('.pinw');if(w&&w._o&&!PIN.inner)return w._o;const t=curT();return t?(D.dataset.d==='fx'?t.fx.find(q=>q.id===D.dataset.id):t.inst)||null:null}
function lfSplit(D){const B=D.querySelector(':scope>.devb');if(!B)return false;const side=B.querySelector(':scope>.dfs,:scope>.eqside');return!!side&&[...B.children].some(c=>c!==side&&!c.matches('.dfs,.eqside,.dug,.dvtr,.dvrail,.dvval,.dvface,.dspr'))}
const LFDR={n:0};
function lfdCls(D,c,on){if(D.classList.contains(c)!==on)D.classList.toggle(c,on)}/* a remove of absent classes still writes the attribute and wakes the observers (task LT H15 B2) */
function lfdMk(){const m=document.createElement('span');m.className='lfdm';m.setAttribute('role','group');m.setAttribute('aria-label','Parts of this device');
  for(const[k,ic] of[['p',LFDPIC],['k',LFDKN]]){const b=document.createElement('button');b.type='button';b.className='lfdh lfd'+k;b.dataset.lfd=k;b.innerHTML=ic;m.append(b)}return m}
/* Change goes to the side bar, above Remove */
function lfdChg(D,h){const c=D.querySelector('.duchg');if(!c)return;if(!c.classList.contains('lfchg')){c.classList.add('lfchg');c.innerHTML=LFDCHG;c.setAttribute('aria-label',D.dataset.d==='fx'?'Change this effect':'Change the instrument')}
  const rm=h.querySelector(':scope>.dsrm');if(c.parentElement!==h||c.nextElementSibling!==rm)h.insertBefore(c,rm)}
function lfFoldPaint(){const all=[...fxin.querySelectorAll(':scope>.dev')];if(!PIN.inner)for(const D of document.querySelectorAll('.pinw .pinb>.dev'))all.push(D);
 for(const D of all){const o=lfFoldOwn(D),h=D.querySelector(':scope>.devh.dsl');if(!o||!h){for(const c of['lffold','lfpar','lfnokn'])lfdCls(D,c,false);continue}
  try{lfdChg(D,h)}catch(e){}
  if(o.lfKn===false&&o.kOpen!==false&&!LFDR.n)delete o.lfKn;/* the controls were opened some other way (a script, the old buttons); while the panel is built kOpen can read true for a moment */
  const can=lfSplit(D),fold=!!o.lfFold,pic=!can||o.lfPic!==false,kn=!can||!(o.lfKn===false&&(o.kOpen===false||LFDR.n));
  lfdCls(D,'lffold',fold);lfdCls(D,'lfpar',!fold&&!pic);lfdCls(D,'lfnokn',!fold&&!kn);
  if(!fold&&!kn){const B=D.querySelector(':scope>.devb');if(B&&B.style.minWidth)B.style.minWidth=''}/* a closed device is kept as wide as its revealed controls: here nothing is revealed, so the picture sets the width */
  for(const b of h.querySelectorAll(':scope>.lfpbtn'))b.remove();
  let m=D.querySelector('.lfdm');if(!can){if(m)m.remove();continue}if(!m)m=lfdMk();
  const B=D.querySelector(':scope>.devb'),row=B&&B.querySelector(':scope>:is(.dfs,.eqside)>.dspr'),pre=row&&row.querySelector(':scope>.kpre');
  if(row&&kn&&!D.classList.contains('dvshut')){const bef=pre||row.firstElementChild;if(m.parentElement!==row||(bef!==m&&m.nextElementSibling!==bef))row.insertBefore(m,bef===m?m.nextElementSibling:bef)}
  else{const P=(B&&B.querySelector(':scope>.dvtr'))||D.querySelector(':scope>.dsr');if(P){if(P.firstElementChild!==m)P.insertBefore(m,P.firstElementChild)}else if(m.parentElement!==h)h.insertBefore(m,h.querySelector(':scope>.duchg,:scope>.dsrm'))}
  const[bp,bk]=m.children,sp=(b,on,lab,hide,show,last)=>{const t=on?(last?hide+' too: the device folds to its side bar (a click on the bar opens it again)':hide):show;if(b.title!==t){b.title=t;b.setAttribute('aria-label',lab)}const a=String(on);if(b.getAttribute('aria-pressed')!==a)b.setAttribute('aria-pressed',a)};
  sp(bp,pic,'Picture','Hide the picture: only the controls stay','Show the picture again',!kn);
  sp(bk,kn,'Controls','Hide the controls: only the picture stays','Show the controls again',!pic)}}
function lfFoldApply(o){lfFoldPaint();dirty=true;try{drawChain()}catch(e){}try{dvgDirty()}catch(e){}if(!o.lfFold)renderFx()}
function lfdOpenAll(o){delete o.lfFold;delete o.lfPic;delete o.lfKn;o.kOpen=true}
function lfdSave(){try{if(typeof changed==='function')changed(false)}catch(e){}}
function lfdSet(D,k){const o=lfFoldOwn(D);if(!o)return;const pic=o.lfPic!==false,kn=o.lfKn!==false,fid=D.dataset.d==='fx'?D.dataset.id:null;
  if(k==='p'){if(pic&&!kn)o.lfFold=true;else if(pic){o.lfPic=false;o.kOpen=true}else delete o.lfPic}
  else{if(kn&&!pic)o.lfFold=true;else if(kn){o.lfKn=false;o.kOpen=false}else{delete o.lfKn;o.kOpen=true;DUOPEN=fid||'inst'}}
  lfdSave();lfFoldApply(o);
  requestAnimationFrame(()=>{if(document.activeElement&&document.activeElement!==document.body)return;const D2=fid?document.querySelector(`#fxin .dev[data-id="${CSS.escape(fid)}"]`):document.querySelector('#fxin .dev[data-d=inst]');const b=D2&&D2.querySelector(`.lfdm>[data-lfd="${k}"]`);if(b&&b.offsetWidth)b.focus({preventScroll:true})})}
{let dn=null;
 addEventListener('pointerdown',e=>{dn=null;if(e.button)return;const h=e.target.closest&&e.target.closest(':is(#fxin,.pinb)>.dev>.devh.dsl');if(!h||e.target.closest('button,input,select'))return;dn={x:e.clientX,y:e.clientY,t:performance.now(),D:h.parentElement}},true);
 addEventListener('pointerup',e=>{const d=dn;dn=null;if(!d||Math.hypot(e.clientX-d.x,e.clientY-d.y)>6||performance.now()-d.t>700||!d.D.isConnected)return;const o=lfFoldOwn(d.D);if(!o)return;if(o.lfFold)lfdOpenAll(o);else o.lfFold=true;lfdSave();lfFoldApply(o)},true);
 addEventListener('click',e=>{const b=e.target.closest&&e.target.closest('.dev .lfdm>button.lfdh');if(!b)return;e.stopImmediatePropagation();e.preventDefault();lfdSet(b.closest('.dev'),b.dataset.lfd)},true)}
/* painted again after every other step of the device panel (the side bar, the preset row and the glass frame are made after this point).
   A pinned device with its controls hidden is built open (like the glass frame does for the panel), so the controls exist and are hidden here,
   instead of the old shut layout that has no place for the button */
setTimeout(()=>{const _rf=renderFx;renderFx=function(){const fl=[];try{for(const p of PIN.list){const ob=pinObj(p),o=ob&&ob.o;if(o&&o.lfKn===false&&o.kOpen===false){o.kOpen=true;fl.push(o)}}}catch(e){}
  let r;LFDR.n++;try{r=_rf.apply(this,arguments)}finally{LFDR.n--;for(const o of fl)o.kOpen=false}try{lfFoldPaint()}catch(e){console.error('AudioLab device parts',e)}return r}},0);
