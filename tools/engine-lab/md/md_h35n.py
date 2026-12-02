"""task MD native (lane O): the page's side of the native headroom guard (re-runnable, asserted anchors).
    python3 tools/engine-lab/md/md_h35n.py index.html
- the guard goes to the native engine as the last device of the master chain ('mdhg'), with an id that lets its
  value go up only after Reset, switching it on or another project (as the web guard's MDHG.up);
- a native export gets one fixed gain (fixed:true, the value at export start);
- the engine's meters line carries the playing guard's value ('mdhg':[target, gain, id]): the page takes a lower value;
- the old wrapper that sent exports to the web engine while the guard was lowering is removed."""
import sys, re
p = sys.argv[1]; s = open(p).read()
OLD = "{const _nb=nbBounceOk;nbBounceOk=function(){if(mdHgOn()&&mdHgP().g<0)return false;return _nb.apply(this,arguments)}}\n"
OLDC = "/* the native engine has no guard yet (task MD native): while the guard is lowering, exports render in the web engine */\n"
NEWC = "/* the native engine has the guard too (task MD native, ==MDH35N== below): exports there use the same one fixed gain */\n"
if OLD in s:
    assert s.count(OLD) == 1 and OLDC in s; s = s.replace(OLDC + OLD, NEWC)
assert 'nbBounceOk=function(){if(mdHgOn()' not in s
M0, M1 = '/* ==MDH35N== */\n', '/* ==MDH35N end== */\n'
BODY = M0 + r'''/* task MD native (lane O): the headroom guard in the native engine. While it is on, the master chain sent to the engine ends
   with the device 'mdhg' {thr, tau, g, id}: the engine's guard lowers by itself and takes a higher g only with a new id
   (MDHG.nid: Reset, switching on, another project). The export's scene gets fixed:true (one fixed gain, the value at
   export start). The engine reports the playing guard on its meters line; a lower value is taken as the web guard's is. */
MDHG.nid=1;MDHG.npj=null;MDHG.nbx=0;
{const _s=mdHgSet;mdHgSet=function(){MDHG.nid++;return _s.apply(this,arguments)}}
{const _r=mdHgReset;mdHgReset=function(){MDHG.nid++;return _r.apply(this,arguments)}}
function mdHgNbFx(sc,lite){if(!sc||!mdHgOn())return;const pj=typeof PJ!=='undefined'&&PJ?PJ.cur:null;if(pj!==MDHG.npj){MDHG.npj=pj;MDHG.nid++}
  const P=mdHgP(),q={thr:P.thr,tau:P.tau,g:P.g,id:MDHG.nid};if(!lite&&MDHG.nbx===1){MDHG.nbx=2;q.fixed=true;MDHG.exp=P.g<0?P.g:null}
  (sc.masterFx=sc.masterFx||[]).push({type:'mdhg',p:q})}
{const _ns=nbScene;nbScene=function(lite){const r=_ns.apply(this,arguments);try{mdHgNbFx(r&&r.scene,lite)}catch(e){console.error('AudioLab headroom guard',e)}return r}}
{const _nbb=nbBounce;nbBounce=async function(){try{await NBE.q}catch(e){}MDHG.nbx=1;const g0=mdHgOn()?mdHgP().g:0;let buf;try{buf=await _nbb.apply(this,arguments)}finally{MDHG.nbx=0}
  /* an engine built before the native guard leaves 'mdhg' out: the same one fixed gain is put on the rendered song here */
  try{if(g0<0&&buf&&NBX.last&&(NBX.last.skipped||[]).some(x=>/\bmdhg\b/.test(x))){const k=Math.pow(10,g0/20);for(let c=0;c<buf.numberOfChannels;c++){const d=buf.getChannelData(c);for(let i=0;i<d.length;i++)d[i]*=k}}}catch(e){}
  return buf}}   /* the flag is set once the engine's queue is empty, so only the export's own scene takes it */
function mdHgNat(a){if(!Array.isArray(a)||!mdHgOn()||!S.hg||+a[2]!==MDHG.nid)return;const t=Math.min(0,+a[0]),g=+a[1];if(!isFinite(t))return;
  if(MDHGN&&isFinite(g))MDHGN.cur=g;if(t<mdHgP().g-1e-4){S.hg.g=t;try{mdHgSync()}catch(e){}}try{mdHgPaint()}catch(e){}}
try{const A=nbApi();if(A&&A.on)A.on(e=>{if(e&&e.ev==='meters'&&e.mdhg)mdHgNat(e.mdhg)})}catch(e){}
''' + M1
if M0 in s:
    i = s.index(M0); j = s.index(M1, i) + len(M1); s = s[:i] + BODY + s[j:]
else:
    a = "  return _nbRMC.apply(this,arguments)}}catch(e){}\n"; assert s.count(a) == 1, 'anchor nbRMC'; s = s.replace(a, a + BODY)
open(p, 'w').write(s); print('md_h35n: ok')
