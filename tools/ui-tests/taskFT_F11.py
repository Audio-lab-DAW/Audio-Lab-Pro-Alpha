#!/usr/bin/env python3
# for: task FT-F11
"""Task FT-F11 (project key hook, Project key in the MIDI Toolkit).
   python3 tools/ui-tests/taskFT_F11.py [index.html] [out dir]"""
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

with sync_playwright() as p:
    b, pg, logs, R = boot(p)
    k = R("JSON.stringify(FT_HOOKS.projectKey())")
    ok('"root"' in k, 'projectKey hook answers', k)
    R("FT_HOOKS.setProjectKey({root:0,scale:'major'})")
    ok(json.loads(R("JSON.stringify(FT_HOOKS.projectKey())"))=={'root':0,'scale':'major'}, 'setProjectKey changes the key')
    ok(R("S.prKey&&S.prKey.root")==0 and R("S.prKey.scale")=='major', 'key is kept in the project (S.prKey)')
    ok(R("FT_HOOKS.setProjectKey({root:0,scale:'major'})")==False, 'same key again: no change')
    ok(R("FT_HOOKS.setProjectKey({root:99,scale:'nope'})")==False, 'bad key refused')
    ok(R("SCN.some(a=>a[0]==='project')")==True, 'Toolkit lists Project key')
    mk = "(()=>{const f={type:'mutil',on:true,p:Object.assign({},mup({scale:'project'}))};const o=MFXRUN.mutil(f,[{p:61,s:0,l:1,v:.8},{p:66,s:1,l:1,v:.8}]);return o.map(n=>n.p).join(',')})()"
    r1 = R(mk)
    ok(r1 == '60,65', 'C major: C sharp goes to C, F sharp to F', r1)
    R("FT_HOOKS.setProjectKey({root:1,scale:'major'})")
    r2 = R(mk)
    ok(r2 == '61,66', 'key C sharp major: both notes in key stay', r2)
    R("FT_HOOKS.setProjectKey({root:9,scale:'minor pentatonic'})")
    ok(R("ftKeyTk({scale:'project',root:0}).sc")=='pentmin', 'minor pentatonic maps to the Toolkit pentatonic')
    ok(R("ftKeyTk({scale:'dorian',root:2}).root")==2, 'fixed scale unchanged')
    # cache follows the key
    R("(()=>{const t=S.tracks[0];window.__t=t;t.fx.push(Object.assign(mkFx('mutil'),{on:true}));t.fx[t.fx.length-1].p.scale='project'})()")
    R("FT_HOOKS.setProjectKey({root:0,scale:'major'})")
    n0 = "(()=>{const t=window.__t,ns=[{p:61,s:0,l:1,v:.8}];return mfxNotes(t,ns)[0].p})()"
    a = R(n0); R("FT_HOOKS.setProjectKey({root:1,scale:'major'})"); c = R(n0)
    ok(a == 60 and c == 61, 'MIDI effect cache follows the key', (a, c))
    ok(not logs, 'no console errors', logs)
    b.close()
print('FAILED' if FAIL else 'all %d ok' % N[0]); sys.exit(1 if FAIL else 0)
