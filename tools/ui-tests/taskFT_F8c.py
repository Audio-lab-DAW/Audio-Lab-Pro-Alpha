#!/usr/bin/env python3
# for: task FT-F8c
"""Task FT-F8c (lane I2): clip launcher part 3, record the launcher into the arrangement.
   python3 tools/ui-tests/taskFT_F8c.py [index.html] [out dir]"""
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
    H = "FT_HOOKS.clipSlots"
    ok(R("typeof %s.record.arm" % H) == 'function' and R("SCA.some(a=>a.id==='ses.record')") == True, 'record hook and command ses.record')
    # one MIDI track, arrangement notes pitch 40 over 32 bars, scene One (pitch 60, 1 bar), scene Two (pitch 72, 2 bars), 240 bpm
    R("""(()=>{if(play.on)stop();S.tracks=S.tracks.filter(t=>t.kind!=='inst'&&t.kind!=='audio');S.bpm=240;S.loop=false;const t=mkTrack('inst','keys','Keys');S.tracks.push(t);const bl=barStart(1)-barStart(0);
      t.clips.push(mkClip({start:0,len:32*bl,name:'Arr',notes:Array.from({length:32*4},(_,i)=>({p:40,s:i,l:.5,v:.8}))}));
      S.ses={v:1,sc:[{id:'s1',n:'One'},{id:'s2',n:'Two'}],sl:{}};
      S.ses.sl[String(t.id)]={s1:mkClip({start:0,len:bl,name:'A',notes:[{p:60,s:0,l:.5,v:.8}]}),s2:mkClip({start:0,len:2*bl,name:'B',notes:[{p:72,s:0,l:.5,v:.8}]})};
      window.__t=t;window.__bl=bl;pos=0;changed(true)})()""")
    bl = R("__bl")
    # without arming nothing is written
    R("%s.launch(__t.id,'s1')" % H); pg.wait_for_timeout(1200); R("stop()"); pg.wait_for_timeout(300)
    ok(R("__t.clips.length") == 1 and R("__t.clips[0].name") == 'Arr', 'not armed: the arrangement is untouched')
    R("%s.back()" % H); R("pos=0")
    R("FT_HOOKS.clipSlots.open()"); pg.wait_for_timeout(200)
    ok(pg.locator('.ftl8 [data-rc]').count() == 1, 'Record to arrangement button in the header')
    pg.locator('.ftl8 [data-rc]').click(); pg.wait_for_timeout(150)
    ok(R("%s.record.armed()" % H) == True and pg.locator('.ftl8 .f8rc.on').count() == 1, 'the button arms recording')
    u0 = R("UNDO.length")
    # launch One while stopped (starts playback at 0), then scene Two at the next bar, then Stop all, then Stop
    R("%s.launch(__t.id,'s1')" % H); pg.wait_for_timeout(1300)
    ok(R("%s.record.recording()" % H) == True, 'recording while playing')
    R("%s.launchScene('s2')" % H); q2 = J("%s.launched()[0].next.q" % H)
    pg.wait_for_function("()=>FT_HOOKS.clipSlots.launched()[0].cur.sc==='s2'", timeout=5000); pg.wait_for_timeout(2200)
    R("%s.stopAll()" % H); q3 = J("%s.launched()[0].next.q" % H)
    pg.wait_for_function("()=>FT_HOOKS.clipSlots.launched()[0].cur.k==='stop'", timeout=5000); pg.wait_for_timeout(1100)
    lg = J("%s.record.log()" % H)
    ok(lg and [x['k'] for x in lg[0]['log']] == ['slot', 'slot', 'stop'], 'every switch is logged', lg)
    E = R("curDisp()"); R("stop()"); pg.wait_for_timeout(300)
    cl = J("__t.clips.map(c=>({s:+c.start.toFixed(3),l:+c.len.toFixed(3),n:c.name,p:c.notes.map(x=>x.p)})).sort((a,b)=>a.s-b.s)")
    a_ = [c for c in cl if c['p'] and set(c['p']) == {60}]; b_ = [c for c in cl if c['p'] and set(c['p']) == {72}]; arr = [c for c in cl if c['n'] == 'Arr']
    ok(a_ and a_[0]['s'] == 0 and all(c['s'] + c['l'] <= q2 + 1e-3 for c in a_), 'scene One copies from the start up to the switch', (a_, q2))
    ok(b_ and abs(b_[0]['s'] - q2) < 1e-3 and all(c['s'] + c['l'] <= q3 + 1e-3 for c in b_), 'scene Two copies from the switch point to the stop point', (b_, q2, q3))
    ok(len(arr) == 1 and arr[0]['s'] >= E - 0.05 and not any(c['s'] < E - 0.05 for c in arr), 'the arrangement is replaced up to the stop (the stopped part cleared), kept after it', (arr, E))
    ok(R("__t.clips.every(c=>!c.fa&&!c.link&&!String(c.id).includes('~'))") == True and len(set(R("JSON.stringify(__t.clips.map(c=>c.id))")[2:-2].split('","'))) == len(cl), 'plain clips with their own ids')
    ok(R("UNDO.length") == u0 + 1, 'one undo step')
    rt = R("""(async()=>{const{blob}=await pfPack(curP());const K=await unpackProject(new File([blob],'R.421'));const t=K.project.tracks.find(x=>String(x.id)===String(__t.id));
      return t&&t.clips.length===__t.clips.length?'same':JSON.stringify(t&&t.clips.length)})()""")
    ok(rt == 'same', 'the recorded clips save and reopen in the .421 file', rt)
    R("%s.back()" % H); R("undo()"); pg.wait_for_timeout(200)
    ok(R("(()=>{const t=S.tracks.find(x=>String(x.id)===String(__t.id));return t.clips.length===1&&t.clips[0].name==='Arr'})()") == True, 'Undo brings the arrangement back')
    # song loop on: nothing recorded
    R("(()=>{__t=S.tracks.find(x=>String(x.id)===String(__t.id));S.loop=true;S.loopA=0;S.loopB=4*__bl;pos=0})()")
    R("%s.launch(__t.id,'s1')" % H); pg.wait_for_timeout(900)
    ok(R("%s.record.recording()" % H) == False, 'with the song loop on nothing is recorded')
    R("stop()"); pg.wait_for_timeout(200); R("%s.back()" % H); R("S.loop=false")
    ok(R("__t.clips.length") == 1, 'loop on: arrangement untouched')
    pg.wait_for_timeout(200); pg.screenshot(path=os.path.join(OUT, 'ft_f8c_panel.png'))
    pg.emulate_media(color_scheme='light'); R("(()=>{UI.tmFollow=true;tmApply('blueprint')})()"); pg.wait_for_timeout(500)
    pg.screenshot(path=os.path.join(OUT, 'ft_f8c_light.png'))
    R("%s.record.arm(false)" % H)
    ok(not logs, 'no console errors', logs)
    b.close()
print('FAILED' if FAIL else 'all %d ok' % N[0]); sys.exit(1 if FAIL else 0)
