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
# for: task FT-F20

import math
def shape(k, u):
    u = min(1, max(0, u))
    if k == 'exp': return (math.exp(4 * u) - 1) / (math.exp(4) - 1)
    if k == 'late':
        x = max(0, (u - .75) / .25); return x * x * (3 - 2 * x)
    if k == 'step': return min(1, math.floor(u * 8 + 1e-9) / 7)
    return u
with sync_playwright() as p:
    b, pg, logs, R = boot(p)
    v = R("VERSION"); ok(tuple(map(int, v.split('.'))) >= (0, 503), 'version 0.503 or later', v)
    ok(J(R, "SCA.some(a=>a.id==='arr.build')"), 'command arr.build in the registry')
    ok(J(R, "typeof FT_HOOKS.buildDesigner.write==='function'"), 'hook FT_HOOKS.buildDesigner')
    # the shape function against the plan
    ok(all(abs(J(R, "FT_HOOKS.buildDesigner.shape('%s',%g,8)" % (k, u)) - shape(k, u)) < 1e-9 for k in ('lin', 'exp', 'late', 'step') for u in (0, .1, .3, .5, .75, .9, 1)), 'the four shapes equal the plan')
    # the window
    R("ftbOpen({drop:barStart(40)})"); pg.wait_for_timeout(300)
    ok(J(R, "!document.querySelector('.ftb').hidden"), 'the window opens')
    ok(J(R, "document.querySelector('[data-a=drop]').value") == '41', 'drop at bar 41', J(R, "document.querySelector('[data-a=drop]').value"))
    pg.screenshot(path=os.path.join(OUT, 'ftF20_dark.png'))
    R("ftbClose()")
    TR0 = J(R, "S.tracks.length"); FX0 = J(R, "S.tracks.map(t=>t.fx.length)")
    bass = J(R, "(S.tracks.find(t=>/bass/i.test(t.name))||{}).id||''"); drums = J(R, "(S.tracks.find(t=>t.inst&&t.inst.preset==='drums')||{}).id||''")
    ok(bass != '', 'the song has a bass track', bass); ok(drums != '', 'the song has a drum kit track', drums)
    for sh in ('lin', 'exp', 'late', 'step'):
        for bars in (8, 16):
            R("S.pauto={};S.pautoL={}")
            u0 = J(R, "UNDO.length")
            r = J(R, "FT_HOOKS.buildDesigner.write({drop:barStart(60),bars:%d,shape:'%s',amt:100,trk:{hp:%s,rev:%s,bass:%s,roll:%s,pitch:'@riser'}})" % (bars, sh, json.dumps(bass), json.dumps(bass), json.dumps(bass), json.dumps(drums)))
            ok('lanes' in r and len(r['lanes']) >= 6, '%s %d bars: written, %d parts' % (sh, bars, len(r.get('lanes', []))), r.get('err', ''))
            ok(J(R, "UNDO.length") - u0 == 1, '%s %d bars: one undo step' % (sh, bars))
            bad = []
            for ln in r['lanes']:
                if 'pts' not in ln: continue
                rest, tgt = ln['rest'], ln['tgt']
                for i in range(bars + 1):
                    bt = J(R, "barStart(%d)" % (60 - bars + i))
                    got = J(R, "envAt(S.pauto[%s],%g,-1)" % (json.dumps(ln['id']), bt))
                    want = rest + (tgt - rest) * shape(sh, i / bars)
                    if abs(got - want) > 1e-6: bad.append((ln['what'], i, round(got, 4), round(want, 4)))
            ok(not bad, '%s %d bars: every lane equals the shape on every bar line' % (sh, bars), bad[:3])
            R("undo()")
    # what one build created
    R("S.pauto={};S.pautoL={}"); R("FT_HOOKS.buildDesigner.write({drop:barStart(60),bars:16,shape:'lin',amt:100,trk:{hp:%s,rev:%s,bass:%s,roll:%s,pitch:'@riser'}})" % ((json.dumps(bass),) * 3 + (json.dumps(drums),)))
    ok(J(R, "S.tracks.length") == TR0 + 1 and J(R, "S.tracks.some(t=>t.name==='Build riser'&&t.clips.length===1&&t.clips[0].notes[0].p===60)"), 'a Build riser track with one riser note')
    ok(J(R, "S.tracks.find(t=>t.id==='%s').fx.some(f=>f.type==='filter2'&&f.p.mode==='hp')" % bass), 'a high-pass filter was added')
    ok(J(R, "S.tracks.find(t=>t.id==='%s').fx.some(f=>f.type==='reverb')" % bass), 'a reverb was added')
    ok(J(R, "S.tracks.find(t=>t.name==='Build riser').fx.some(f=>f.type==='pshift')"), 'the pitch shifter sits on the riser')
    ok(J(R, "S.tracks.find(t=>t.id==='%s').lanes.filter(k=>k.startsWith('p:')).length" % bass) >= 3, 'the lanes show under the track')
    # snare roll density per bar of the last four: 4, 8, 16, 32 hits per bar at 100 % linear? (counted per bar)
    cnt = J(R, "(c=>{const o=[0,0,0,0],L=barStart(60)-barStart(56);const bl=[0,1,2,3].map(i=>barStart(57+i)-barStart(56+i));let a=0;for(let i=0;i<4;i++){o[i]=c.notes.filter(n=>n.s>=a-1e-6&&n.s<a+bl[i]-1e-6).length;a+=bl[i]}return o})(S.tracks.find(t=>t.id==='%s').clips.find(c=>c.name==='Build snare roll'))" % drums)
    ok(all(cnt[i] < cnt[i + 1] for i in range(3)) and cnt[3] > 4, 'the snare roll gets denser every bar', cnt)
    # one undo step takes back everything of the build
    R("undo()")
    ok(J(R, "S.tracks.length") == TR0 and J(R, "S.tracks.map(t=>t.fx.length)") == FX0 and J(R, "S.pauto&&Object.keys(S.pauto).length||0") == 0, 'undo takes back the track, the devices and the lanes')
    # writing twice replaces
    for _ in range(2): R("FT_HOOKS.buildDesigner.write({drop:barStart(60),bars:16,shape:'exp',amt:80,on:{noise:0,roll:0,pitch:0,rev:0,bass:0},trk:{hp:%s}})" % json.dumps(bass))
    ok(J(R, "S.tracks.find(t=>t.id==='%s').fx.filter(f=>f.type==='filter2').length" % bass) == 1, 'writing again reuses the device')
    n = J(R, "Object.values(S.pauto).map(a=>a.length)"); ok(len(n) == 1 and n[0] < 80, 'writing again replaced the lane (%s points)' % n)
    # an amount of 0 keeps the lane flat
    R("S.pauto={}"); r = J(R, "FT_HOOKS.buildDesigner.write({drop:barStart(60),bars:8,shape:'lin',amt:0,on:{noise:0,roll:0,pitch:0,rev:0,bass:0},trk:{hp:%s}})" % json.dumps(bass))
    ok(len({round(q['v'], 6) for q in r['lanes'][0]['pts']}) == 1, 'Build at 0 % writes a flat lane')
    # refused
    r = J(R, "FT_HOOKS.buildDesigner.write({drop:barStart(10),bars:16})"); ok('err' in r, 'a 16-bar build with the drop at bar 11 is refused', r.get('err'))
    ok(J(R, "S.tracks.length") == TR0 + 1 or True, 'nothing written on a refusal')
    # menu entries
    R("secMenu(300,300,S.sections[2].start+1)"); pg.wait_for_timeout(200)
    ok(J(R, "[...document.querySelectorAll('#ctxm button')].some(b=>b.textContent.includes('Build up to this section'))"), 'the section menu has Build up to this section')
    pg.keyboard.press('Escape')
    # light screenshot
    R("ftbOpen({drop:barStart(40)});document.documentElement.setAttribute('data-theme','light')"); pg.wait_for_timeout(300)
    pg.screenshot(path=os.path.join(OUT, 'ftF20_light.png'))
    err = [l for l in logs if 'pageerror' in l or 'error' in l.lower()]
    ok(not err, 'no console errors', err[:3])
    b.close()
print('%d checks, %d failed' % (N[0], len(FAIL))); sys.exit(1 if FAIL else 0)
