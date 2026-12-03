#!/usr/bin/env python3
"""Task FH H36 part 3 (apply and listen): one undo step each, before/after.
   python3 tools/ui-tests/taskFH_H36c.py [index.html] [out dir]"""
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
        if (m.type == 'error' and 'fetching the script' not in m.text and 'Failed to load resource' not in m.text) or (m.type == 'warning' and 'nominal range' not in m.text and 'GPU stall' not in m.text and 'willReadFrequently' not in m.text): logs.append(m.type + ': ' + m.text[:200])
    pg.on('console', con); pg.on('pageerror', lambda e: logs.append('pageerror: ' + str(e)[:300]))
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(status=200, content_type='text/html', body=SRC) if r.request.url.endswith('.html') else r.fulfill(status=404, body='')))
    pg.add_init_script(INIT + (';window.__refuseSysex=1;' if refuse else ';') + FAKE)
    pg.goto('https://app.test/index.html'); pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version", timeout=120000); pg.wait_for_timeout(3500)
    pg.evaluate("()=>{for(const i of['splash','liteNote']){const s=document.getElementById(i);if(s)s.remove()}}")
    R = lambda c: pg.evaluate("c=>AudioLab.run(c)", c)
    return b, pg, logs, R
J = lambda R, c: json.loads(R("JSON.stringify(" + c + ")"))

import json
# for: task FH H36 part 3
with sync_playwright() as p:
    b, pg, logs, R = boot(p, dsf=1.75)
    pg.set_viewport_size({'width': 1253, 'height': 651})
    ok(J(R, "typeof FH_HOOKS.apply==='function'"), 'the apply hook exists')
    R("""(()=>{const mk=(n,o)=>Object.assign({id:'x'+n,name:n,kind:'audio',clips:[],fx:[],inst:null,vol:1,pan:0},o||{});
      const g=mk('Drums',{kind:'group'});S.tracks=[mk('Kick'),mk('Bass'),g,mk('Snare',{grp:g.id}),mk('Lead')];S.master=0;FHW.res=null})()""")
    snap = "JSON.stringify(S).replace(/,\\\"lfArt\\\":\\{[^{}]*\\}/g,'').replace(/\"work\":\\{[^{}]*\\}/,'')"
    s0 = J(R, snap)
    def app(sug, m='{peak:1,beat:8,causes:[{id:"xLead",name:"Lead",peak:-1,amp:.9,low:.1,crest:15,share:.8,color:"#fff"}]}'):
        return J(R, "FH_HOOKS.apply(%s,%s)" % (sug, m))
    def undone():
        R("undo()"); a = J(R, snap)
        if a != s0:
            i = next((k for k,(x,y) in enumerate(zip(s0,a)) if x!=y), min(len(a),len(s0))); print('DIFF', len(s0), len(a), s0[max(0,i-60):i+60], '|||', a[max(0,i-60):i+60])
        return a == s0
    ok(app("{kind:'trim',id:'xLead',db:-3}") and J(R, "S.tracks.find(t=>t.id==='xLead').vol") < .71 and J(R, "S.tracks.find(t=>t.id==='xLead').vol") > .70, 'lower a track by 3 dB')
    ok(undone(), 'one undo puts it back exactly')
    ok(app("{kind:'master',db:-2.5}") and abs(J(R, "S.master") + 2.5) < 1e-9, 'lower the master by 2.5 dB'); ok(undone(), 'undo: master back')
    ok(app("{kind:'clip',id:'xLead',cutDb:3}") and J(R, "S.tracks.find(t=>t.id==='xLead').fx.map(f=>f.type).join()") == 'clip', 'a Clipper at the end of the track')
    ok(J(R, "S.tracks.find(t=>t.id==='xLead').fx[0].p.ceil") <= -3.5 and J(R, "S.tracks.find(t=>t.id==='xLead').fx[0].p.ceil") >= -24, 'its ceiling sits about 3 dB under the peak', J(R, "S.tracks.find(t=>t.id==='xLead').fx[0].p.ceil"))
    ok(undone(), 'undo: clipper gone')
    ok(app("{kind:'comp',id:'xDrums',thr:-12,ratio:3}") and J(R, "S.tracks.find(t=>t.id==='xDrums').fx[0].type") == 'comp' and J(R, "S.tracks.find(t=>t.id==='xDrums').fx[0].p.threshold") == -12, 'a Compressor on the group'); ok(undone(), 'undo: compressor gone')
    ok(app("{kind:'duck',id:'xBass',src:'xKick'}") and J(R, "S.tracks.find(t=>t.id==='xBass').fx[0].type") == 'ftvs' and J(R, "S.tracks.find(t=>t.id==='xBass').fx[0].p.src") == 'xKick', 'the bass ducks under the kick (Volume Shaper)')
    ok(not app("{kind:'duck',id:'xBass',src:'xKick'}"), 'a second duck on the same pair is refused'); ok(J(R, "S.tracks.find(t=>t.id==='xBass').fx.length") == 1, 'nothing doubled')
    ok(undone(), 'undo: shaper gone')
    ok(not app("{kind:'trim',id:'nope',db:-3}"), 'a missing track applies nothing'); ok(J(R, snap) == s0, 'and changes nothing')
    # before / after
    app("{kind:'trim',id:'xLead',db:-6}"); sA = J(R, snap)
    ok(J(R, "FH_HOOKS.ab().kind")=='trim', 'the applied state is remembered')
    R("FH_HOOKS.open()"); pg.wait_for_timeout(500)
    ok(J(R, "!document.querySelector('#fhWin .fhab').hidden"), 'the window shows the applied bar')
    ok(J(R, "document.querySelectorAll('#fhWin .fhab button').length")==3, 'Hear before, Hear after, Undo')
    R("FH_HOOKS.listen('before')"); ok(J(R, snap) == s0, 'Hear before: the song is as it was')
    R("FH_HOOKS.listen('after')"); ok(J(R, snap) == sA, 'Hear after: the fix is back')
    R("stop()")
    R("S.tracks[0].name='Edited'"); R("FH_HOOKS.listen('before')"); ok(J(R, "S.tracks[0].name") == 'Edited' and J(R, "FH_HOOKS.ab()") is None, 'an edit since turns the listen off and does not overwrite it')
    ok(J(R, "!/\u2014/.test(document.getElementById('fhWin').innerText)"), 'no em dashes in the window')
    ok(not logs, 'no console errors', logs[:3])
    b.close()
print('FAIL' if FAIL else 'ALL OK', N[0]); sys.exit(1 if FAIL else 0)
