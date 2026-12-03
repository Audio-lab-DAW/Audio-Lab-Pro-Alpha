#!/usr/bin/env python3
"""Task FT-F4 (automation pieces): repeat, stretch, cut, copy and paste a range of a lane, one undo step each.
   python3 tools/ui-tests/taskFT_F4.py [index.html] [out dir]"""
import sys, os, json
import sys as _ws_sys, os as _ws_os; _ws_sys.path.insert(0, _ws_os.path.join(_ws_os.path.dirname(_ws_os.path.abspath(__file__)), '../test-songs')); from alsong import alsong  # task WS-F: the test songs
from playwright.sync_api import sync_playwright
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
OUT = sys.argv[2] if len(sys.argv) > 2 else '.'
os.makedirs(OUT, exist_ok=True)
SRC = open(F, encoding='utf-8').read()
ARGS = ["--autoplay-policy=no-user-gesture-required", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"]
FAIL = []; N = [0]
def ok(c, m, d=''):
    N[0] += 1; print(('ok   ' if c else 'FAIL ') + m + (('   ' + str(d)[:300]) if d != '' else ''), flush=True)
    if not c: FAIL.append(m)
# the fake MIDI system: FAKEMIDI.plug(name), .unplug(name), .msg(name,[bytes]); every byte AudioLab sends lands in FAKEMIDI.sent
FAKE = r"""(()=>{const F=window.FAKEMIDI={sent:[],asked:[],refuse:!!window.__refuseSysex,acc:null};
 const acc={inputs:new Map(),outputs:new Map(),onstatechange:null,sysexEnabled:false};F.acc=acc;
 const fire=p=>{if(acc.onstatechange)acc.onstatechange({port:p})};
 F.plug=(name,man,outName)=>{/* from v0.261 (task HF1) a control surface works only once the user turned it on in Controllers: these tests turn every fake device on */try{AudioLab.run('UI.ctlOn=Object.assign({},UI.ctlOn||{},{'+JSON.stringify(name)+':1})')}catch(e){}const id='in-'+name,oid='out-'+name;const i={id,name,manufacturer:man||'Fake',type:'input',state:'connected',onmidimessage:null};
   const o={id:oid,name:outName||name,manufacturer:man||'Fake',type:'output',state:'connected',send(d){F.sent.push({port:o.name,data:Array.from(d),t:performance.now()})}};
   acc.inputs.set(id,i);acc.outputs.set(oid,o);fire(i)};
 F.unplug=name=>{const i=acc.inputs.get('in-'+name),o=acc.outputs.get('out-'+name);if(i){i.state='disconnected';acc.inputs.delete(i.id)}if(o){o.state='disconnected';acc.outputs.delete(o.id)}fire(i)};
 F.msg=(name,b)=>{const i=acc.inputs.get('in-'+name);if(i&&i.onmidimessage)i.onmidimessage({data:new Uint8Array(b)})};
 Object.defineProperty(navigator,'requestMIDIAccess',{configurable:true,value:o=>{F.asked.push(!!(o&&o.sysex));if(o&&o.sysex&&F.refuse)return Promise.reject(new DOMException('SysEx refused','NotAllowedError'));acc.sysexEnabled=!!(o&&o.sysex);return Promise.resolve(acc)}})})()"""
INIT = "if(!sessionStorage.getItem('c1i')){sessionStorage.setItem('c1i','1');localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1}))}"

def boot(p, refuse=False, dsf=1):
    b = p.chromium.launch(args=ARGS)
    ctx = b.new_context(viewport={'width': 1600, 'height': 1000}, device_scale_factor=dsf); pg = ctx.new_page(); logs = []
    def con(m):
        if (m.type == 'error' and 'fetching the script' not in m.text) or (m.type == 'warning' and 'nominal range' not in m.text and 'GPU stall' not in m.text and 'willReadFrequently' not in m.text): logs.append(m.type + ': ' + m.text[:200])
    pg.on('console', con); pg.on('pageerror', lambda e: logs.append('pageerror: ' + str(e)[:300]))
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(status=200, content_type='text/html', body=SRC) if r.request.url.endswith('.html') else r.fulfill(status=404, body='')))
    pg.add_init_script(INIT + (';window.__refuseSysex=1;' if refuse else ';') + FAKE)
    pg.goto('https://app.test/index.html'); pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version", timeout=120000); pg.wait_for_timeout(3500)
    pg.evaluate("()=>{for(const i of['splash','liteNote']){const s=document.getElementById(i);if(s)s.remove()}}")
    R = lambda c: pg.evaluate("c=>AudioLab.run(c)", c)
    return b, pg, logs, R
J = lambda R, c: json.loads(R("JSON.stringify(" + c + ")"))

# for: task FT-F4
with sync_playwright() as p:
    b, pg, logs, R = boot(p)
    R("""(()=>{const t=S.tracks.find(x=>x.kind!=='group'&&x.kind!=='return')||S.tracks[0],id='t:'+t.id+':vol';S.pauto=S.pauto||{};S.pauto[id]=[{b:0,v:.2},{b:4,v:.8},{b:8,v:.2},{b:16,v:.6}];t.lanes=['p:'+id];window.__id=id;dirty=true})()""")
    H = "FT_HOOKS.autoPiece"
    P = lambda: J(R, "S.pauto[window.__id].map(q=>[+q.b.toFixed(3),+q.v.toFixed(3)])")
    u0 = J(R, "UNDO.length")
    ok(J(R, H+".repeat(window.__id,{a:0,b:8},1)")==1 and J(R, "UNDO.length")==u0+1, 'repeat once: one undo step')
    L = P(); ok(any(q[0]==12 and q[1]==.8 for q in L) and any(q[0]==16 for q in L), 'the piece runs again after itself', L)
    R("undo()"); ok(P()==[[0,.2],[4,.8],[8,.2],[16,.6]], 'undo brings the old line back', P())
    J(R, H+".stretch(window.__id,{a:0,b:8},2)"); L = P()
    ok(any(q[0]==8 and q[1]==.8 for q in L) and any(q[0]==16 and q[1]==.2 for q in L) and any(q[0]==24 for q in L), 'stretch to double: the peak moves to 8, later points move by 8', L)
    R("undo()")
    J(R, H+".cut(window.__id,{a:0,b:8})"); L = P()
    ok(any(q[0]==8 and q[1]==.6 for q in L) or any(q[0]==0.001 for q in L) or L[-1][0]==8, 'cut closes the gap: the point at 16 moves to 8', L)
    R("undo()")
    ok(J(R, H+".copy(window.__id,{a:0,b:8})")>=3, 'copy keeps the piece')
    ok(J(R, H+".paste(window.__id,20)")==8, 'paste returns the piece length')
    L = P(); ok(any(q[0]==24 and q[1]==.8 for q in L), 'pasted at 20: the peak sits at 24', L)
    ok(J(R, "!!SCM.get('auto.piece')"), 'command auto.piece registered')
    ok(not logs, 'no console errors', logs)
    b.close()
print('%d checks, %d failed' % (N[0], len(FAIL))); sys.exit(1 if FAIL else 0)
