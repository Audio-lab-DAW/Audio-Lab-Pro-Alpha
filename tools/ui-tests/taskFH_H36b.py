#!/usr/bin/env python3
"""Task FH H36 part 2 (suggestions): fixed rules, one per cause, nothing applied.
   python3 tools/ui-tests/taskFH_H36b.py [index.html] [out dir]"""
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
# for: task FH H36 part 2
with sync_playwright() as p:
    b, pg, logs, R = boot(p, dsf=1.75)
    pg.set_viewport_size({'width': 1253, 'height': 651})
    ok(J(R, "typeof FH_HOOKS.suggest==='function'"), 'the suggest hook exists')
    # synthetic tracks: Kick, Bass, three drum tracks in one group, a lead
    R("""(()=>{const mk=(n,o)=>Object.assign({id:'x'+n,name:n,kind:'audio',clips:[],fx:[],inst:null,vol:1,pan:0},o||{});
      const g=mk('Drums',{kind:'group'});window.__sv=S.tracks;S.tracks=[mk('Kick'),mk('Bass'),g,mk('Snare',{grp:g.id}),mk('Hat',{grp:g.id}),mk('Tom',{grp:g.id}),mk('Lead'),mk('Pad')]})()""")
    def cz(name, peak, low, crest, share): return "{id:'x%s',name:'%s',peak:%s,amp:Math.pow(10,%s/20),low:%s,crest:%s,share:%s,color:'#fff'}" % (name, name, peak, peak, low, crest, share)
    def S(peak, causes): return J(R, "FH_HOOKS.suggest({peak:%s,causes:[%s]}).map(s=>({k:s.kind,id:s.id,db:s.db,t:s.title}))" % (peak, ','.join(causes)))
    s = S(-4, [cz('Lead',-9,.1,6,.5)]); ok(s == [], 'a moment under -1 dBFS gets no suggestion', s)
    s = S(1.5, [cz('Kick',-3,.9,8,.4), cz('Bass',-4,.9,6,.4), cz('Lead',-12,.1,6,.2)])
    ok(s[0]['k'] == 'duck' and s[0]['id'] == 'xBass', 'kick and bass together: duck the bass', s)
    ok(not any(q['k'] == 'trim' and q['id'] == 'xBass' for q in s), 'no plain volume cut for the ducked bass', s)
    ok(s[-1]['k'] == 'master' and s[-1]['db'] == -3.0, 'the master option is last: 1.5 dBFS over -1.5 target = 3.0 dB', s[-1])
    s = S(0.5, [cz('Lead',-1,.1,15,.8), cz('Pad',-12,.1,5,.2)])
    ok(s[0]['k'] == 'clip' and s[0]['id'] == 'xLead', 'one spiky track (crest 15 dB, 80%): clipper', s)
    s = S(0.5, [cz('Lead',-1,.1,6,.8)])
    ok(s[0]['k'] == 'trim' and s[0]['db'] < 0 and s[0]['db'] * 2 == int(s[0]['db'] * 2), 'a steady loud track: lower it in half-dB steps', s)
    s = S(0.5, [cz('Snare',-3,.2,6,.3), cz('Hat',-4,.2,6,.3), cz('Tom',-5,.2,6,.3)])
    ok([q['k'] for q in s].count('comp') == 1 and s[0]['id'] == 'xDrums', 'three group tracks within 6 dB: one compressor on the group', s)
    s = S(8, [cz('Lead',-1,.1,6,.3), cz('Pad',-2,.1,6,.3)])
    ok(any(q['k'] == 'master' for q in s) and s[-1]['db'] == -9.5, 'a moment that needs more than 12 dB falls back to the master', s)
    ok(J(R, "FH_HOOKS.suggest({peak:2,causes:[]}).map(s=>s.kind).join()")=='master', 'no causes: only the master option')
    # rule words and the window
    R("S.tracks=window.__sv")
    ok(J(R, "!/\u2014/.test(FH_HOOKS.suggest({peak:1.5,causes:[]}).map(s=>s.title+s.why).join())"), 'no em dashes in the texts')
    # the window shows the suggestions for the selected moment
    R("(()=>{const K=['Kick','Bass','Toms','Hat'];S.tracks=S.tracks.filter(t=>K.includes(t.name));for(const t of S.tracks){t.clips=t.clips.filter(c=>c.start>=64&&c.start<96);for(const c of t.clips){c.start-=64}t.group=null;t.grp=null;t.out='master';t.sends={};t.vol=Math.min(1.9,t.vol*4)}S.master=9})()")
    sig0 = J(R, "JSON.stringify(S.tracks.map(t=>[t.vol,t.pan,t.clips.length,t.fx.length]))+S.master")
    R("FH_HOOKS.open()")
    def waitR(c, to=240):
        for _ in range(to*2):
            if J(R, c): return True
            pg.wait_for_timeout(500)
        return False
    ok(waitR("!!FH_HOOKS.res()"), 'the scan finishes')
    pk = J(R, "FH_HOOKS.res().peak"); print('peak', pk)
    ok(J(R, "document.querySelectorAll('#fhWin .fhs').length===1") or pk <= -1.05, 'the selected moment shows its suggestions (or is under -1)')
    if pk > -1.05:
        ok(J(R, "document.querySelectorAll('#fhWin .fhg').length>=1&&!!document.querySelector('#fhWin .fhg.k-master')"), 'at least the master option is listed')
        ok(J(R, "document.querySelector('#fhWin .fhsum').innerText.includes('lowering the master by')"), 'the song-wide line is in the summary')
        ok(J(R, "[...document.querySelectorAll('#fhWin .fhg')].every(e=>e.title&&e.title.length>20)"), 'every suggestion explains itself in its tooltip')
    ok(J(R, "JSON.stringify(S.tracks.map(t=>[t.vol,t.pan,t.clips.length,t.fx.length]))+S.master")==sig0, 'looking at suggestions changes nothing in the song')
    ok(J(R, "!/\u2014/.test(document.getElementById('fhWin').innerText)"), 'no em dashes in the window')
    pg.screenshot(path=os.path.join(OUT, 'fh_h36b_dark.png'))
    R("(()=>{const l=(window.TM_HOOKS&&TM_HOOKS.list?TM_HOOKS.list():[]).find(x=>x.modes&&x.modes.includes('light'));if(l)tmApply(l.id)})()"); pg.wait_for_timeout(2500); pg.screenshot(path=os.path.join(OUT, 'fh_h36b_light.png'))
    ok(not logs, 'no console errors', logs[:3])
    b.close()
print('FAIL' if FAIL else 'ALL OK', N[0]); sys.exit(1 if FAIL else 0)
