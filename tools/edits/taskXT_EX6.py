"""task XT-EX6: script devices (effects). Re-runnable: python3 tools/edits/taskXT_EX6.py [index.html]"""
import sys, re, os
P = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
s = open(P, encoding='utf-8').read()
BLK = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'taskXT_EX6_block.js'), encoding='utf-8').read()
if 'SCRIPT DEVICES: EFFECTS (v' in s:
    print('already applied'); sys.exit(0)
def rep(old, new):
    global s
    assert s.count(old) == 1, ('anchor', old[:70], s.count(old)); s = s.replace(old, new)
a = "/* ===================== USER DEVICES: FRAME, MY DEVICES, PRESETS"
m = re.search(r"const VERSION='(\d+)\.(\d+)'", s); v = '%s.%d' % (m.group(1), int(m.group(2)) + 1)
assert s.count(a) == 1
s = s.replace(a, BLK.replace('(v0.689,', '(v%s,' % v) + a)
rep("minApp:1};", "minApp:1,script:1};")
rep("  if(!Array.isArray(o.params))E.push('\"params\" must be a list.');", "  if(typeof o.script==='string')return xtScPart(o,d,E,W);\n  if(!Array.isArray(o.params))E.push('\"params\" must be a list.');")
rep("const b=xtDvBuild(c,d,vals);let s;", "let b;try{b=d.script?await xtScBuild(c,d,vals):xtDvBuild(c,d,vals)}catch(e){return{ok:false,why:String(e&&e.message||'The device could not be built.')}}let s;")
rep("stat:st,reset(){s.port.postMessage({reset:1})}", "stat:st,cost:b.cost,reset(){s.port.postMessage({reset:1});if(b.reset)b.reset()}")
rep("const b2=xtDvBuild(c,d,vals||xtDvVals(d));", "const b2=d.script?await xtScBuild(c,d,vals||xtDvVals(d)):xtDvBuild(c,d,vals||xtDvVals(d));")
rep("  return{ok:level==='ok'||level==='loud'||level==='silent',level,sentence,",
    "  if(d.script){const pr=await xtScBench(d.script,xtDvVals(d,null)),sg=xtScGet(d.script);if(pr&&pr.pct!=null)sentence+=' Script: '+(sg.opsTotal||0)+' steps per sample, test run '+(pr.pct<.1?'under 0.1':pr.pct.toFixed(1))+'% of one core.'}\n  return{ok:level==='ok'||level==='loud'||level==='silent',level,sentence,")
rep("X.dv=r;X.an=r.analyser;", "X.dv=r;X.an=r.analyser;if(r.cost)r.cost.onTrip=()=>toast('\"'+d.name+'\" was switched off: it kept taking longer than one block. The sound passes untouched.');")
rep("else if(X.st&&X.st.gr<.9)txt(g,'Safety limiter '+(20*Math.log10(X.st.gr)).toFixed(1)+' dB',w-8,14,L.mut,9,'right')}",
    "else if(X.st&&X.st.gr<.9)txt(g,'Safety limiter '+(20*Math.log10(X.st.gr)).toFixed(1)+' dB',w-8,14,L.mut,9,'right');\n  if(d.script)xtScMeter(g,w,h,d,X)}")
rep("i.accept='.audiolabdevice,.json,application/json';i.onchange=()=>{const f=i.files&&i.files[0];if(f)f.text().then(xtuAdd)}",
    "i.accept='.audiolabdevice,.alscript,.json,application/json';i.onchange=()=>{const f=i.files&&i.files[0];if(f)f.text().then(t=>xtuAdd(xtScWrap(t,f.name)))}")
rep(m.group(0), "const VERSION='%s'" % v) if False else None
s = s.replace("const VERSION='%s.%s'" % (m.group(1), m.group(2)), "const VERSION='%s'" % v, 1)
open(P, 'w', encoding='utf-8').write(s)
print('ok', v)
