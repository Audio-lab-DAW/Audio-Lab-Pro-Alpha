"""task MD native (lane O): the page's side of the native Volume Shaper (re-runnable, asserted anchors).
    python3 tools/engine-lab/md/md_vsn.py index.html
The engine reads the shaper's settings as the project holds them (f.p); for a curve started by the notes of another
track it also needs those notes' beats: each 'ftvs' in the scene sent to the engine gets a copy of its settings with
tb (ftVsTb, the same cached list the web worklet gets). The project's own f.p is never changed."""
import sys
p = sys.argv[1]; s = open(p).read()
M0, M1 = '/* ==MDVSN== */\n', '/* ==MDVSN end== */\n'
BODY = M0 + r'''/* task MD native (lane O): the Volume Shaper in the native engine ('ftvs', dev_md.h). A curve started by notes needs their beats. */
function mdShNbFx(sc){if(!sc)return;const one=L=>{for(let i=0;i<(L||[]).length;i++){const f=L[i];if(!f||f.type!=='ftvs'||!f.p||f.p.trig!=='note')continue;let tb=[];try{tb=ftVsTb(f.p)}catch(e){}L[i]={type:f.type,p:Object.assign({},f.p,{tb})}}};
  one(sc.masterFx);for(const n of sc.nodes||[])one(n.fx)}
{const _ns=nbScene;nbScene=function(lite){const r=_ns.apply(this,arguments);try{mdShNbFx(r&&r.scene)}catch(e){console.error('AudioLab volume shaper (native)',e)}return r}}
''' + M1
if M0 in s:
    i = s.index(M0); j = s.index(M1, i) + len(M1); s = s[:i] + BODY + s[j:]
else:
    a = '/* ==MDH35N end== */\n'; assert s.count(a) == 1, 'anchor MDH35N end'; s = s.replace(a, a + BODY)
assert s.count('function mdShNbFx(') == 1
open(p, 'w').write(s); print('md_vsn: ok')
