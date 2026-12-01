#!/usr/bin/env python3
"""task DS-B1b (lane A, pick S3): the browser pops up where you click, frecency per search word, Enter inserts the best match.
Re-run on a fresh index.html: asserts its anchors, adds one block after the DS-B1a hidden-observer."""
import sys
P = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
s = open(P, encoding='utf-8').read()
if 'task DS-B1b' in s: sys.exit('already applied')
A = "new MutationObserver(()=>{if($('#ib').hidden){DSB.q='';DSB.cat=-1;DSB.ph=null;DSB.job++;clearTimeout(DSB.wt)}}).observe($('#ib'),{attributes:true,attributeFilter:['hidden']});\n"
assert s.count(A) == 1
E1 = "if(k==='Enter'&&inQ&&!e.repeat){e.preventDefault();e.stopImmediatePropagation();if(ib.sel)chooseIB();else dsB1Step(1);return}"
assert s.count(E1) == 1
L1 = "const rows=hit.filter(it=>DSB.cat<0||it.gi===DSB.cat),was="
assert s.count(L1) == 1
s = s.replace(E1, "if(k==='Enter'&&inQ&&!e.repeat){e.preventDefault();e.stopImmediatePropagation();dsB1Enter();return}")
s = s.replace(L1, "const rows=dsB1FrSort(hit.filter(it=>DSB.cat<0||it.gi===DSB.cat)),was=")
BLK = r"""/* task DS-B1b (lane A, pick S3): the pop-up browser where you click. (a) It opens with its top-left corner by the click that opened it (a click less than 1.5 s before; nothing changes when you moved the window yourself, or opened it from the keyboard), a little smaller than the big sheet unless you resized it, with the focus in the search field. (b) Frecency per word: choosing a sound remembers the words you had typed; the next time those words (or their start) are typed, what you chose most and last comes first (it fades with a half-life of two weeks). (c) With words typed, Enter inserts the chosen row, or the first row when the chosen one is not in the list: type and Enter. The position is not saved: the window's own saved position (UI.ibPos, dragged by hand) wins and is put back after a pop-up. Remembered words: UI.dsbFr */
const DSFR_HL=14*864e5;
function dsB1FrT(){const f=UI.dsbFr||(UI.dsbFr={i:{},f:{}}),m=dsB1Fx()?'f':'i';return f[m]||(f[m]={})}
function dsB1FrScore(k,W,T,now){let s=0;for(const sw in T){let hit=false;for(const w of W)if(sw.startsWith(w)){hit=true;break}if(!hit)continue;const e=T[sw][k];if(e)s+=e[0]*Math.pow(.5,(now-e[1])/DSFR_HL)}return s}
function dsB1FrSort(rows){const W=dsB1Words();if(!W.length||rows.length<2)return rows;const T=dsB1FrT(),now=Date.now();if(!Object.keys(T).length)return rows;
  const sc=new Map(rows.map(it=>[it.k,dsB1FrScore(it.k,W,T,now)]));if(![...sc.values()].some(v=>v>0))return rows;
  return rows.map((it,i)=>[it,i]).sort((a,b)=>(sc.get(b[0].k)-sc.get(a[0].k))||(a[1]-b[1])).map(x=>x[0])}
function dsB1FrNote(k){try{const W=dsB1Words();if(!W.length||!k)return;const T=dsB1FrT(),now=Date.now();
  for(const w of W){const o=T[w]||(T[w]={}),e=o[k];o[k]=e?[e[0]*Math.pow(.5,(now-e[1])/DSFR_HL)+1,now]:[1,now]}
  const ws=Object.keys(T);if(ws.length>150){const last=w=>Math.max(0,...Object.values(T[w]).map(e=>e[1]));ws.sort((a,b)=>last(a)-last(b));for(const w of ws.slice(0,ws.length-150))delete T[w]}
  saveUI()}catch(e){}}
{const _ch=chooseIB;chooseIB=function(){if(ib&&ib.sel&&dsB1Cat())dsB1FrNote(ib.sel);return _ch.apply(this,arguments)}}
function dsB1Enter(){const R=[...document.querySelectorAll('#dsbRows .dsbr')];if(!R.length)return;const cur=R.find(r=>r.dataset.k===ib.sel);
  if(!cur&&!DSB.q.trim()){dsB1Step(1);return}ib.sel=(cur||R[0]).dataset.k;chooseIB()}
let DSCP=null,DSPOP=null;
addEventListener('pointerdown',e=>{if(!e.target||!e.target.closest||e.target.closest('#ib'))return;DSCP={x:e.clientX,y:e.clientY,t:performance.now()}},true);
function dsB1Pop(){try{DSPOP=null;const sh=$('#ib .sheet'),P0=UI.ibPos||{x:0,y:0};if(!sh||$('#ib').hidden||!DSCP||performance.now()-DSCP.t>1500||P0.x||P0.y)return;
  const sz=!UI.ibSize;if(sz){sh.style.width='min(1120px,94vw)';sh.style.height='min(720px,88vh)'}
  const z=ZOOM,vw=innerWidth,vh=innerHeight,cr=sh.getBoundingClientRect(),w=sz?Math.min(1120,.94*vw)*z:cr.width,h=sz?Math.min(720,.88*vh)*z:cr.height,
   L=clamp(DSCP.x-56,8,Math.max(8,vw-w-8)),T=clamp(DSCP.y-18,8,Math.max(8,vh-h-8)),x=(L-(vw-w)/2)/z,y=(T-(vh-h)/2)/z;
  UI.ibPos={x,y};sh.style.translate=`${x}px ${y}px`;DSPOP={x,y,sz,prev:P0}}catch(e){DSPOP=null}}
{const dsPopAft=r=>{dsB1Pop();const q=$('#dsbQ');if(q&&!$('#ib').hidden)try{q.focus({preventScroll:true})}catch(e){}return r};const _ob=openBrowser,_of=openFxBrowser;openBrowser=function(){return dsPopAft(_ob.apply(this,arguments))};openFxBrowser=function(){return dsPopAft(_of.apply(this,arguments))}}
new MutationObserver(()=>{if(!$('#ib').hidden||!DSPOP)return;const o=DSPOP;DSPOP=null;const sh=$('#ib .sheet'),P=UI.ibPos;if(P&&P.x===o.x&&P.y===o.y){UI.ibPos=o.prev;if(sh)sh.style.translate=`${o.prev.x}px ${o.prev.y}px`;saveUI()}if(o.sz&&sh){sh.style.width='';sh.style.height=''}}).observe($('#ib'),{attributes:true,attributeFilter:['hidden']});
"""
assert s.count(A) == 1
s = s.replace(A, A + BLK)
open(P, 'w', encoding='utf-8').write(s)
print('ok')
