# task OV4 part b (lane F): the other sheets (.modal: stem split, import, Audio to MIDI, update, instrument browser, new project, metronome, VST3) get the Tab trap and the focus return of askChoice/askText
p='index.html';s=open(p,encoding='utf8').read()
a="function askChoice(title,text,btns,icon){"
assert s.count(a)==1
blk=r'''/* ===== task OV4 part b (lane F): every other .modal sheet traps Tab and gives the focus back to what opened it. askChoice and askText (#cdlg, #dlg) do it themselves (part a). Key hints are not added: Escape is handled by each dialog on its own. ===== */
const OV4B={open:[],last:null};
const ov4Shown=m=>m.isConnected&&!m.hidden&&m.getClientRects().length>0;
addEventListener('focusin',e=>{const t=e.target;if(t&&t.closest&&!t.closest('.modal'))OV4B.last=t},true);
function ov4Sync(){for(const m of document.querySelectorAll('.modal')){if(m.id==='dlg'||m.id==='cdlg')continue;const i=OV4B.open.findIndex(o=>o.m===m),on=ov4Shown(m);
    if(on&&i<0){const l=OV4B.last;OV4B.open.push({m,from:l&&l.isConnected?l:null})}}
  for(let i=OV4B.open.length-1;i>=0;i--){const o=OV4B.open[i];if(ov4Shown(o.m))continue;OV4B.open.splice(i,1);const a=document.activeElement,f=o.from;
    if(f&&f.isConnected&&(!a||a===document.body||o.m.contains(a)||!a.isConnected)&&!(typeof OV4B.hold==='function'&&OV4B.hold()))try{f.focus({preventScroll:true})}catch(e){}}}
new MutationObserver(ml=>{for(const r of ml){if(r.type==='attributes'){if(r.target.classList&&r.target.classList.contains('modal')){ov4Sync();return}}else for(const n of [...r.addedNodes,...r.removedNodes])if(n.nodeType===1&&n.classList&&n.classList.contains('modal')){ov4Sync();return}}}).observe(document.body,{childList:true,attributes:true,attributeFilter:['hidden'],subtree:true});
addEventListener('keydown',e=>{if(e.key!=='Tab'||!OV4B.open.length)return;const o=OV4B.open[OV4B.open.length-1];if(!ov4Shown(o.m)){ov4Sync();return}const m=o.m;
  const f=[...m.querySelectorAll('button,input,select,textarea,a[href],[tabindex]:not([tabindex="-1"])')].filter(x=>!x.disabled&&x.offsetParent!==null);if(!f.length)return;
  const a=document.activeElement,i=f.indexOf(a);if(!m.contains(a)){e.preventDefault();f[e.shiftKey?f.length-1:0].focus();return}
  if(i<0||(e.shiftKey&&i===0)||(!e.shiftKey&&i===f.length-1)){e.preventDefault();f[e.shiftKey?f.length-1:0].focus()}},true);
'''
s=s.replace(a,blk+a)
s=s.replace("const VERSION='0.381'","const VERSION='0.382'")
open(p,'w',encoding='utf8').write(s)
