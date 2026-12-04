#!/usr/bin/env python3
"""Task FT-F26 (export loudness target and presets): lands on the target, holds the ceiling, falls short honestly, stems untouched, presets apply, save and delete, off = unchanged.
   python3 tools/ui-tests/taskFT_F26.py [index.html] [out dir]"""
import sys, os, json
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'taskFT_F25a.py'), encoding='utf-8').read()
head = src[:src.index('# for: task FT-F25a')]
exec(compile(head, 'taskFT_F25a_head', 'exec'))
# for: task FT-F26
with sync_playwright() as p:
    b, pg, logs, R = boot(p, dsf=1.75)
    pg.set_viewport_size({'width': 2194, 'height': 1139}); pg.wait_for_timeout(500)
    ok(R("SCA.some(a=>a.id==='export.preset')&&typeof FT_HOOKS.exportLoudness.post==='function'"), 'command and hook')
    ok(R("['exLufs','exTp','exPre'].every(i=>document.getElementById(i))&&['exLufs','exTp','exPre'].every(i=>XT_SET_NS[i]==='export.'+i)"), 'controls and ids')
    R("""(()=>{const sr=48000,n=sr*12,mk=f=>{const a=new Float32Array(n);for(let i=0;i<n;i++)a[i]=f(i);return a};
      window.__mk=(amp,peaky)=>{const a=mk(i=>Math.sin(2*Math.PI*220*i/sr)*amp*(1+(peaky&&i%12000<40?8:0)));return [a,a.slice()]};window.__sr=sr})()""")
    R("document.getElementById('exLufs').value='-14';document.getElementById('exTp').value='-1'")
    r = R("""(()=>{const ch=__mk(.05,false),m0=FT_HOOKS.exportLoudness.lufs(ch,__sr),q=ftlPost(ch,__sr),m1=FT_HOOKS.exportLoudness.lufs(ch,__sr),tp=sqTpScan(ch).tp;return{m0,m1,tp:20*Math.log10(tp),last:FTL.last}})()""")
    ok(r['m0'] < -25 and abs(r['m1'] + 14) < .3, 'a quiet tone is lifted to -14 LUFS', r)
    ok(r['tp'] <= -.8, 'true peak holds the ceiling', r['tp'])
    r = R("""(()=>{const ch=__mk(.9,false),q=ftlPost(ch,__sr),m1=FT_HOOKS.exportLoudness.lufs(ch,__sr);return{m1,gain:FTL.last.gain}})()""")
    ok(abs(r['m1'] + 14) < .3 and r['gain'] < 0, 'a loud tone is turned down to -14', r)
    R("document.getElementById('exLufs').value='-7'")
    r = R("""(()=>{const ch=__mk(.2,true),q=ftlPost(ch,__sr),tp=20*Math.log10(sqTpScan(ch).tp);return{tp,last:FTL.last}})()""")
    ok(r['tp'] <= -.7, 'a peaky mix at -7 still stays under the ceiling', r)
    ok(R("typeof ftlReport()==='string'"), 'the report builds')
    R("document.getElementById('exLufs').value='off'")
    ok(R("(()=>{const ch=__mk(.3,false),b=ch[0].slice();const q=ftlPost(ch,__sr);return q===null&&ch[0].every((v,i)=>v===b[i])})()"), 'target off: nothing changes')
    R("document.getElementById('exLufs').value='-9'")
    ok(R("(()=>{EXR={stems:true};const ch=__mk(.05,false),b=ch[0].slice(),q=ftlPost(ch,__sr);EXR=null;return q===null&&ch[0].every((v,i)=>v===b[i])})()"), 'stems are not changed')
    R("ftlApply(FTL_BUILT[3].o)")
    ok(R("document.getElementById('exBit').value==='16'&&document.getElementById('exLufs').value==='off'&&document.getElementById('exNorm').value==='-0.1'"), 'CD preset applies')
    R("ftlApply(FTL_BUILT[2].o)")
    ok(R("document.getElementById('exLufs').value==='-9'&&document.getElementById('exBit').value==='24'"), 'club preset applies')
    R("(()=>{ftlSave();return 1})()"); pg.wait_for_timeout(200); R("dlgClose('My club')"); pg.wait_for_timeout(300)
    ok(R("ftlList().some(p=>p.user&&p.n==='My club')&&UI.ftExpP.length===1"), 'a preset is saved')
    ok(R("document.getElementById('exPre').selectedOptions[0].textContent==='My club'"), 'and picked')
    R("document.getElementById('exTp').value='-2';document.getElementById('exTp').dispatchEvent(new Event('change',{bubbles:true}))")
    ok(R("document.getElementById('exPre').value===''"), 'a changed choice drops the preset name')
    R("document.getElementById('exPre').value=ftlList().find(p=>p.user).id;ftlDelete()")
    ok(R("!ftlList().some(p=>p.user)"), 'a preset is deleted')
    ok(not [l for l in logs if 'Failed to load resource' not in l], 'no console errors', logs)
    b.close()
print('\n%d checks, %d failed' % (N[0], len(FAIL)))
sys.exit(1 if FAIL else 0)
