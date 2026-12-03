/* v0.560 (task FT-F5): the arrangement snap and grid menu. Right-click the ruler (or the command Snap menu, snap.menu; Snap: next step, snap.next) to pick what clips,
   loop edges, the playhead and automation points lock to: automatic with the zoom, bar, beat, 1/2, 1/4, 1/8 beat, triplet beat (1/3), triplet half beat (1/6) or off. The same
   choice is the Snap row in Settings, Editing (lane B, UI.arSnap); stSnapA knows the new steps and automation points (uvSnapB) follow it too. The menu also switches the sixteenth lines
   (UI.subTicks). Alt still places freely. Hook FT_HOOKS.snapMenu = {open, list, set}. */
const FTSN={list:[['auto','Automatic: follows the zoom'],['bar','Bar'],['beat','Beat'],['half','1/2 beat'],['quarter','1/4 beat (a sixteenth)'],['eighth','1/8 beat'],['third','Triplet beat (1/3)'],['sixth','Triplet half beat (1/6)'],['off','Off: place freely']]};
function ftSnCur(){return UI.arSnap||'auto'}
function ftSnSet(v){if(!FTSN.list.some(o=>o[0]===v))return false;UI.arSnap=v==='auto'?undefined:v;try{saveUI()}catch(e){}try{const s=document.getElementById('st17Snap');if(s)s.value=v}catch(e){}dirty=true;return true}
function ftSnName(v){const o=FTSN.list.find(q=>q[0]===v);return o?o[1].split(':')[0]:v}
function ftSnMenu(cx,cy){openMenu(cx,cy,[{head:'Snap in the arrangement'},
  ...FTSN.list.map(([v,t])=>({label:t,check:ftSnCur()===v,act:()=>{ftSnSet(v);toast('Snap: '+ftSnName(v)+'. Hold Alt while dragging to place freely.')}})),
  {head:'Grid lines'},{label:'Show sixteenth lines',check:UI.subTicks!==false,act:()=>{UI.subTicks=UI.subTicks===false?true:false;try{saveUI()}catch(e){}dirty=true;toast(UI.subTicks===false?'Sixteenth lines hidden.':'Sixteenth lines shown.')}}])}
function ftSnNext(){const i=FTSN.list.findIndex(o=>o[0]===ftSnCur()),n=FTSN.list[(i+1)%FTSN.list.length][0];ftSnSet(n);toast('Snap: '+ftSnName(n));return true}
function ftSnCtx(e){if((typeof RS!=='undefined'&&RS&&!RS.fake)||performance.now()-RSEND<450)return;const{x,y}=arrPt(e);if(x<X0||y<TY||y>=TY+RUL)return;
  const P=loopX();if(P&&S.loopRange&&x>=P.x1-8&&x<=P.x2+8)return;e.preventDefault();e.stopImmediatePropagation();ftSnMenu(e.clientX,e.clientY)}
arr.addEventListener('contextmenu',ftSnCtx,true);
try{SCA.push({id:'snap.menu',g:'edit',l:'Snap and grid menu',d:'',ic:'M4 4h12M4 10h12M4 16h12M7 3v14M13 3v14',run:()=>{const r=arr.getBoundingClientRect();ftSnMenu(r.left+r.width/2,r.top+TY+RUL+6);return true}});SCM.set('snap.menu',SCA[SCA.length-1]);
  SCA.push({id:'snap.next',g:'edit',l:'Snap: next step',d:'',ic:'M4 10h12M12 6l4 4-4 4',run:ftSnNext});SCM.set('snap.next',SCA[SCA.length-1])}catch(e){}
FT_HOOKS.snapMenu={open:ftSnMenu,list:FTSN.list,set:ftSnSet};
