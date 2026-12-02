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
# for: task FH H36 part 1
with sync_playwright() as p:
    b, pg, logs, R = boot(p, dsf=1.75)
    pg.set_viewport_size({'width': 1253, 'height': 651})
    ok(J(R, "SCA.some(a=>a.id==='mix.mfit')&&typeof FH_HOOKS.open==='function'"), 'command mix.mfit and the hook exist')
    # a short song (the first 6 tracks, 16 bars) keeps the headless run small; the whole-song path is the same code
    R("(()=>{const K=['Kick','Bass','Toms','Hat'];S.tracks=S.tracks.filter(t=>K.includes(t.name));for(const t of S.tracks){t.clips=t.clips.filter(c=>c.start>=64&&c.start<96);for(const c of t.clips){c.start-=64}t.group=null;t.grp=null;t.out='master';t.sends={}}S.loop=false;S.loopRange=null;changed(true)})()")
    nT = J(R, "S.tracks.length"); ok(nT > 0, 'the start song has tracks', nT)
    sig0 = J(R, "JSON.stringify(S.tracks.map(t=>[t.vol,t.pan,t.clips.length,t.fx.length]))+S.master")
    R("FH_HOOKS.open()"); R("(()=>{const w=document.getElementById('mixWin');if(w)w.hidden=true})()")
    def waitR(c, to=240):
        for _ in range(to*2):
            if J(R, c): return True
            pg.wait_for_timeout(500)
        return False
    ok(waitR("!!FH_HOOKS.res()"), 'the scan finishes')
    res = J(R, "(()=>{const r=FH_HOOKS.res();return {empty:!!r.empty,n:(r.moments||[]).length,peak:r.peak,lm:r.loudMax,sec:r.secs,m:(r.moments||[]).map(m=>({t:m.t,pk:m.peak,c:m.causes.length,top:m.causes[0]&&[m.causes[0].name,m.causes[0].share]}))}})()")
    print(res)
    ok(not res['empty'] and res['n'] >= 1, 'a scan finds loudest moments', res['n'])
    ok(res['peak'] > -60 and res['peak'] < 12, 'the master peak is a plausible dBFS', res['peak'])
    ok(res['sec'] > 5, 'the whole song was rendered', res['sec'])
    ok(all(m['c'] >= 1 for m in res['m']), 'every moment lists the tracks that make it')
    # the highest bin peak of the render equals the first listed peak when the top moment is the loudest
    ok(abs(max(m['pk'] for m in res['m']) - res['peak']) < .05, 'the loudest moment carries the master peak', (max(m['pk'] for m in res['m']), res['peak']))
    ok(J(R, "FH_HOOKS.moments().every((m,i,a)=>!i||a[i-1].t<m.t)"), 'moments are in song order')
    ok(J(R, "document.querySelectorAll('#fhWin .fhm').length===FH_HOOKS.moments().length"), 'one row per moment')
    ok(J(R, "document.querySelectorAll('#fhWin .fhr').length>=1"), 'the selected moment lists its tracks')
    ok(J(R, "!!document.querySelector('#fhWin .fhcv')&&document.querySelector('#fhWin .fhcv').width>50"), 'the timeline is drawn')
    ok(J(R, "!/\u2014/.test(document.getElementById('fhWin').innerText)"), 'no em dashes in the window')
    ok(J(R, "JSON.stringify(S.tracks.map(t=>[t.vol,t.pan,t.clips.length,t.fx.length]))+S.master")==sig0, 'the scan changes nothing in the song')
    # a second row selected shows its own tracks
    R("document.querySelectorAll('#fhWin .fhm')[Math.min(1,document.querySelectorAll('#fhWin .fhm').length-1)].click()")
    ok(J(R, "FHW.sel")==min(1, res['n']-1), 'clicking a moment selects it')
    # remembered: opening again does not scan again
    runs = J(R, "FHW.runs"); R("FH_HOOKS.close()"); R("FH_HOOKS.open()"); pg.wait_for_timeout(1200)
    ok(J(R, "FHW.runs")==runs, 'closing and opening again keeps the scan (no new run)', (runs, J(R, "FHW.runs")))
    # selecting a track from a cause row
    R("document.querySelector('#fhWin .fhr').click()"); ok(J(R, "!!selT"), 'a cause row selects its track')
    # the song changes: the scan runs again by itself after a pause
    R("(()=>{S.tracks[0].vol=Math.max(.05,S.tracks[0].vol*.5);changed(true)})()")
    ok(waitR("FHW.runs>=%d"%(runs+1), 30) and waitR("!FHW.busy&&FHW.res&&FHW.res.key===fhKey()"), 'a changed song is scanned again by itself')
    # idle: nothing runs
    r0 = J(R, "FHW.runs"); pg.wait_for_timeout(2500); ok(J(R, "FHW.runs")==r0, 'idle does not scan')
    # the master strip button
    R("openMixer()") if J(R, "typeof openMixer==='function'") else None
    pg.wait_for_timeout(600)
    ok(J(R, "!!document.querySelector('#mixWin .mx.master .fhrow button')"), 'the master strip has the Fit to headroom button')
    pg.screenshot(path=os.path.join(OUT, 'fh_h36a_dark.png'))
    R("(()=>{const l=(window.TM_HOOKS&&TM_HOOKS.list?TM_HOOKS.list():[]).find(x=>x.modes&&x.modes.includes('light'));if(l)tmApply(l.id)})()"); pg.wait_for_timeout(500); pg.screenshot(path=os.path.join(OUT, 'fh_h36a_light.png'))
    
    # tooltips
    ok(J(R, "[...document.querySelectorAll('#fhWin .fhm, #fhWin .fhr, #fhWin button, #fhWin canvas')].every(e=>e.title)"), 'tooltips on every control')
    ok(not logs, 'no console errors', logs[:3])
    b.close()
print('FAIL' if FAIL else 'ALL OK', N[0]); sys.exit(1 if FAIL else 0)
