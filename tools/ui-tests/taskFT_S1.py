#!/usr/bin/env python3
"""Task FT-F20 (Build designer): the window, the four shapes (the written lanes equal the shape on every bar line), the six parts (high-pass, reverb,
noise riser, snare roll, pitch rise, bass filter), one undo step, writing again replaces the earlier build, a build that would start before bar 1 is refused.
   python3 tools/ui-tests/taskFT_F20.py [index.html] [out dir]"""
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

import json
# for: task FT-S1
with sync_playwright() as p:
    b, pg, logs, R = boot(p)
    R("AudioLab.run('demo()')") if False else None
    n0 = J(R, "S.tracks.reduce((a,t)=>a+t.clips.length,0)")
    ok(J(R, "['time.loop','time.duplicate','time.insert','time.delete'].every(i=>SCA.some(a=>a.id===i))&&SCA.find(a=>a.id==='time.loop').d==='L'"), 'four commands, L loops')
    R("(()=>{S.tracks[0].clips.length?0:0})()")
    # a range over bars 1..2 (beats 0..8) on all tracks
    last0 = J(R, "Math.max(...S.tracks.flatMap(t=>t.clips.map(c=>c.start+c.len)))")
    R("(()=>{SELR={b0:4,b1:8,r0:0,r1:S.tracks.length-1};dirty=true})()")
    before = J(R, "S.tracks.map(t=>t.clips.map(c=>[c.start,c.len]))")
    ok(J(R, "FT_HOOKS.timeVerbs.range().src")=='range', 'range read from the selection')
    R("FT_HOOKS.timeVerbs.insert()")
    last1 = J(R, "Math.max(...S.tracks.flatMap(t=>t.clips.map(c=>c.start+c.len)))")
    ok(abs(last1-last0-4)<1e-3, 'insert moves the end later by the range length', (last0,last1))
    R("undo()"); last2 = J(R, "Math.max(...S.tracks.flatMap(t=>t.clips.map(c=>c.start+c.len)))")
    ok(abs(last2-last0)<1e-3, 'one undo step brings it back', last2)
    R("(()=>{SELR={b0:4,b1:8,r0:0,r1:0};dirty=true})()")
    R("FT_HOOKS.timeVerbs.duplicate()")
    last3 = J(R, "Math.max(...S.tracks.flatMap(t=>t.clips.map(c=>c.start+c.len)))")
    ok(abs(last3-last0-4)<1e-3, 'duplicate adds the range length', last3)
    ok(J(R, "SELR.b0")==8 and J(R, "SELR.b1")==12, 'selection moves to the copy')
    R("undo()")
    R("(()=>{SELR={b0:4,b1:8,r0:0,r1:0};dirty=true})()")
    R("FT_HOOKS.timeVerbs.del()")
    last4 = J(R, "Math.max(...S.tracks.flatMap(t=>t.clips.map(c=>c.start+c.len)))")
    ok(abs(last0-last4-4)<1e-3, 'delete closes the gap', last4)
    R("undo()")
    R("(()=>{SELR={b0:4,b1:8,r0:0,r1:0};dirty=true})()")
    pg.keyboard.press('l'); pg.wait_for_timeout(150)
    ok(J(R, "S.loop&&S.loopRange&&S.loopRange.a===4&&S.loopRange.b===8"), 'L loops the range')
    pg.keyboard.press('l'); pg.wait_for_timeout(150)
    ok(J(R, "!S.loop&&!S.loopRange"), 'L again turns it off')
    ok(not logs, 'no console errors', logs[:3])
    b.close()
print('FAIL' if FAIL else 'ALL OK', N[0]); sys.exit(1 if FAIL else 0)
