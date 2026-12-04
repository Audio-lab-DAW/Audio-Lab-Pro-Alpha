#!/usr/bin/env python3
# for: task FT-F7a
"""Task FT-F7a (lane I2): take lanes for notes: loop recording keeps every pass as a take lane, comp, undo, flatten, save.
   python3 tools/ui-tests/taskFT_F7a.py [index.html] [out dir]"""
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
INIT = "if(!sessionStorage.getItem('c1i')){sessionStorage.setItem('c1i','1');localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1}))}"

with sync_playwright() as p:
    b = p.chromium.launch(args=ARGS)
    pg = b.new_context(viewport={'width': 2194, 'height': 1139}, device_scale_factor=1.75).new_page(); logs = []
    def con(m):
        if (m.type == 'error' and 'fetching the script' not in m.text and 'Failed to load resource' not in m.text) or (m.type == 'warning' and 'nominal range' not in m.text and 'GPU stall' not in m.text and 'willReadFrequently' not in m.text): logs.append(m.type + ': ' + m.text[:200])
    pg.on('console', con); pg.on('pageerror', lambda e: logs.append('pageerror: ' + str(e)[:300]))
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(status=200, content_type='text/html', body=SRC) if r.request.url.endswith('.html') else r.fulfill(status=404, body='')))
    pg.add_init_script(INIT)
    pg.goto('https://app.test/index.html'); pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version", timeout=120000); pg.wait_for_timeout(3500)
    pg.evaluate("()=>{for(const i of['splash','liteNote']){const s=document.getElementById(i);if(s)s.remove()}}")
    R = lambda c: pg.evaluate("c=>AudioLab.run(c)", c)
    J = lambda c: json.loads(R("JSON.stringify(" + c + ")"))
    ok(R("typeof FT_HOOKS.takes.setMode") == 'function' and R("SCA.some(a=>a.id==='rec.midiTakes')") == True, 'hook FT_HOOKS.takes and command rec.midiTakes')
    R("""(()=>{if(play.on)stop();S.tracks=S.tracks.filter(t=>t.kind!=='inst'&&t.kind!=='audio');S.bpm=240;const t=mkTrack('inst','keys','Keys');t.arm=true;S.tracks.push(t);
      S.loop=true;S.loopRange={a:0,b:8};UI.recOff=0;UI.countIn=0;UI.metro=false;UI.ftF7ov=false;CPU.pdc=0;window.__t=t;pos=0;changed(true)})()""")
    def take(pass_, pitch):
        for _ in range(400):
            if R("FTF7.pass===%d&&curDisp()>1&&curDisp()<3" % pass_): break
            pg.wait_for_timeout(20)
        R("noteOn(%d,.8,'k%d')" % (pitch, pitch)); pg.wait_for_timeout(150); R("noteOff('k%d')" % pitch)
    u0 = R("UNDO.length")
    R("recStart()")
    ok(R("FTF7.on&&FTF7.k0===1") == True, 'loop recording from the loop start: passes counted from 1')
    take(1, 60); take(2, 62); take(3, 64); take(4, 65)
    R("stop()"); pg.wait_for_timeout(500)
    tk = J("(()=>{const T=__t.tk;return T&&{midi:T.midi,P:T.P.map(p=>({k:p.k,x0:p.x0,x1:p.x1,ps:p.n.map(n=>n.p)})),comp:T.comp}})()")
    ok(tk and tk['midi'] == 1 and [x['ps'] for x in tk['P']] == [[60], [62], [64], [65]], 'four note takes, one per pass', tk)
    ok(tk and tk['P'][3]['x1'] < 8 and tk['P'][0]['x0'] == 0 and tk['P'][0]['x1'] == 8, 'full passes span the loop, the last partial pass ends at Stop', tk and tk['P'])
    ok(R("__t.lanes.filter(k=>/^tk:/.test(k)).length") == 4, 'four take lane rows under the track')
    cl = J("__t.clips.map(c=>({s:c.start,l:c.len,tk:c.ltTk,ps:(c.notes||[]).map(n=>n.p)}))")
    ok(len(cl) == 1 and cl[0]['ps'] == [64] and cl[0]['s'] == 0 and cl[0]['l'] == 8, 'the track plays the last full pass (one MIDI clip)', cl)
    ok(R("UNDO.length") == u0 + 1, 'one undo step for the recording')
    n1 = J("__t.tk.P[0].n[0].s"); k0 = J("__t.tk.P[0].k")
    R("ltTkUse(__t,%d,0,4)" % k0)
    cl = J("__t.clips.slice().sort((a,b)=>a.start-b.start).map(c=>({s:c.start,l:c.len,ps:(c.notes||[]).map(n=>n.p)}))")
    ok([c['s'] for c in cl] == [0, 4] and cl[0]['ps'] == ([60] if n1 < 4 else []) and cl[1]['ps'] == ([64] if J("__t.tk.P[2].n[0].s") >= 4 else []), 'dragging over beats 1 to 4 of take 1 comps that part in', (cl, n1))
    R("undo()"); pg.wait_for_timeout(200); R("__t=S.tracks.find(x=>String(x.id)===String(__t.id))")
    ok(J("__t.clips.map(c=>(c.notes||[]).map(n=>n.p))") == [[64]], 'Undo brings back the previous comp')
    rt = R("""(async()=>{const{blob}=await pfPack(curP());const K=await unpackProject(new File([blob],'R.421'));const t=K.project.tracks.find(x=>String(x.id)===String(__t.id));
      return t&&t.tk&&t.tk.midi&&t.tk.P.length===4&&JSON.stringify(t.tk.P.map(p=>p.n.map(n=>n.p)))===JSON.stringify(__t.tk.P.map(p=>p.n.map(n=>n.p)))&&t.lanes.filter(k=>/^tk:/.test(k)).length===4?'same':JSON.stringify(t&&t.tk)})()""")
    ok(rt == 'same', 'the note takes save and reopen in the .421 file', rt)
    # recording again over the same loop adds lanes
    R("pos=0;recStart()"); take(1, 67); take(2, 69); pg.wait_for_timeout(200); R("stop()"); pg.wait_for_timeout(500)
    ok(J("__t.tk.P.length") == 6 and J("__t.clips.length") == 1, 'recording again adds the new passes as more lanes, one comp', J("__t.tk.P.length"))
    pg.wait_for_timeout(200); pg.screenshot(path=os.path.join(OUT, 'ft_f7a_lanes.png'))
    pg.emulate_media(color_scheme='light'); R("(()=>{UI.tmFollow=true;tmApply('blueprint')})()"); pg.wait_for_timeout(500)
    pg.screenshot(path=os.path.join(OUT, 'ft_f7a_light.png'))
    R("ltTkFlat(__t)")
    ok(R("!__t.tk&&!__t.lanes.some(k=>/^tk:/.test(k))&&__t.clips.length===1") == True, 'Flatten keeps the comp clip, removes the lanes')
    # overdub mode: the old way
    R("FT_HOOKS.takes.setMode('overdub');__t.clips=[];pos=0;recStart()"); take(1, 50); take(2, 52); pg.wait_for_timeout(200); R("stop()"); pg.wait_for_timeout(500)
    ok(R("!__t.tk&&__t.clips.length===1&&__t.clips[0].notes.length===2") == True, 'overdub mode: every pass in one take, no lanes', J("__t.clips.map(c=>c.notes.length)"))
    R("FT_HOOKS.takes.setMode('lanes')")
    # loop off: unchanged recording
    R("S.loop=false;__t.clips=[];pos=0;recStart()"); pg.wait_for_timeout(400); R("noteOn(55,.8,'x');"); pg.wait_for_timeout(150); R("noteOff('x')"); pg.wait_for_timeout(100); R("stop()"); pg.wait_for_timeout(400)
    ok(R("!__t.tk&&__t.clips.length===1&&__t.clips[0].notes[0].p===55&&__t.clips[0].notes[0].ftP===undefined") == True, 'loop off: one plain take as before')
    ok(not logs, 'no console errors', logs)
    b.close()
print('FAILED' if FAIL else 'all %d ok' % N[0]); sys.exit(1 if FAIL else 0)
