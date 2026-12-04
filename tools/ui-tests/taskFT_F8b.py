#!/usr/bin/env python3
# for: task FT-F8b
"""Task FT-F8b (lane I2): clip launcher part 2, launching with quantise, scenes, stop, Back to arrangement, follow actions.
   python3 tools/ui-tests/taskFT_F8b.py [index.html] [out dir]"""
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
    ok(all(R("typeof %s.%s" % (H, k)) == 'function' for k in ['launch', 'launchScene', 'stopTrack', 'stopAll', 'back', 'playState', 'quant', 'setQuant', 'follow']), 'launch hooks for Push C2d')
    ok(R("['ses.stopAll','ses.back'].every(i=>SCA.some(a=>a.id===i))") == True, 'two new commands in the registry')
    # a song: one MIDI track, arrangement notes pitch 40, two scenes with slot clips (pitch 60 and 72), 240 bpm (one bar = 1 s)
    R("""(()=>{if(play.on)stop();S.tracks=S.tracks.filter(t=>t.kind!=='inst'&&t.kind!=='audio');S.bpm=240;S.loop=false;const t=mkTrack('inst','keys','Keys');S.tracks.push(t);const bl=barStart(1)-barStart(0);
      t.clips.push(mkClip({start:0,len:32*bl,name:'Arr',notes:Array.from({length:32*4},(_,i)=>({p:40,s:i,l:.5,v:.8}))}));
      S.ses={v:1,sc:[{id:'s1',n:'One'},{id:'s2',n:'Two'}],sl:{}};
      S.ses.sl[String(t.id)]={s1:mkClip({start:0,len:bl,name:'A',notes:[{p:60,s:0,l:.5,v:.8},{p:61,s:2,l:.5,v:.8}]}),s2:mkClip({start:0,len:2*bl,name:'B',notes:[{p:72,s:0,l:.5,v:.8}]})};
      window.__t=t;window.__bl=bl;pos=0;changed(true);syncGraph&&syncGraph()})()""")
    ok(R("%s.quant()" % H) == 1, 'launch quantise is one bar by default')
    ok(R("%s.clips(__t,0,16)===__t.clips" % H) == True, 'nothing launched: the track plays its own clips (unchanged playback)')
    # record what the scheduler plays
    R("""(()=>{window.__N=[];const o=synthB;synthB=function(c,I,dest,p,w){if(c===ctx&&(I===__t.inst||(I&&I.preset===__t.inst.preset)))__N.push([p,+w.toFixed(3),+(play.b0+((w-play.t0)*S.bpm/60)).toFixed(3)]);return o.apply(this,arguments)}})()""")
    R("FT_HOOKS.clipSlots.open()"); pg.wait_for_timeout(200)
    ok(pg.locator('.ftl8 .f8bq select').count() == 1 and pg.locator('.ftl8 .sl.full .lnch').count() == 2 and pg.locator('.ftl8 .sh .lnch').count() == 2, 'launch buttons on clips and scenes, quantise in the header')
    # launch while stopped: playback starts and the slot clip plays from the playhead
    pg.locator('.ftl8 .sl.full .lnch').first.click(); pg.wait_for_timeout(1300)
    ok(R("play.on") == True, 'launching while stopped starts playback')
    ok(R("%s.playState(__t.id,'s1')" % H) == 'play', 'the slot shows as playing', R("%s.playState(__t.id,'s1')" % H))
    ps = sorted(set(x[0] for x in J("__N")))
    if 40 in ps: print('debug', [x for x in J("__N")][:12])
    ok(60 in ps and 61 in ps and 40 not in ps, 'the slot clip plays and the arrangement clip of that track is silent', ps)
    ok(pg.locator('.ftl8 .sl.pl').count() == 1, 'the playing slot is marked')
    # launch scene Two with 1 bar quantise: queued, then starts on a bar line
    R("__N.length=0")
    qs = R("(()=>{%s.launchScene('s2');return %s.playState(__t.id,'s2')})()" % (H, H))
    q = J("%s.launched()[0].next" % H)
    ok(q and q['sc'] == 's2' and abs(q['q'] - round(q['q'] / R("__bl")) * R("__bl")) < 1e-6, 'scene launch waits for the next bar line', q)
    ok(qs == 'queued', 'the queued slot is marked as queued')
    pg.wait_for_timeout(2600)
    ok(J("%s.launched()[0].cur.sc" % H) == 's2', 'after the bar line scene Two plays')
    n72 = [x for x in J("__N") if x[0] == 72]
    n60 = [x for x in J("__N") if x[0] == 60]
    ok(n72 and abs(n72[0][2] - q['q']) < 1e-3, 'its first note sounds exactly on the launch point', (n72[:1], q['q']))
    ok(all(x[2] < q['q'] - 1e-6 for x in n60), 'no note of the old clip after the launch point', n60)
    # follow action: B -> next (scene One) after one loop
    R("%s.follow(__t.id,'s2','next',1)" % H)
    ok(J("%s.slot(__t.id,'s2').fa" % H) == {'a': 'next', 'n': 1}, 'the follow action is saved on the slot clip')
    R("%s.launch(__t.id,'s2')" % H); pg.wait_for_function("()=>{const L=FT_HOOKS.clipSlots.launched()[0];return L&&L.cur&&L.cur.sc==='s2'&&!!L.next&&L.next.sc==='s1'}", timeout=4000)
    nx = J("%s.launched()[0]" % H)
    ok(nx['next'] and nx['next']['sc'] == 's1' and abs(nx['next']['q'] - nx['cur']['q'] - 2 * R("__bl")) < 1e-6, 'the follow action queues scene One one loop later', nx)
    pg.wait_for_timeout(2600)
    ok(J("%s.launched()[0].cur.sc" % H) == 's1', 'the follow action launched the next clip')
    # Back to arrangement
    R("__N.length=0"); R("%s.back()" % H); pg.wait_for_timeout(2400)
    ok(J("%s.launched()" % H) == [], 'Back to arrangement returns the track')
    pg.wait_for_timeout(600)
    ok(any(x[0] == 40 for x in J("__N")), 'the arrangement clip plays again', sorted(set(x[0] for x in J("__N"))))
    # stop: the slots stop, the track stays on the launcher
    R("%s.launch(__t.id,'s1')" % H); pg.wait_for_timeout(1500); R("stop()"); pg.wait_for_timeout(400)
    ok(J("%s.launched()[0].cur.k" % H) == 'stop' and R("%s.playState(__t.id,'s1')" % H) == '', 'transport Stop stops the launched clips')
    ok(R("%s.clips(__t,0,16).length" % H) == 0, 'a stopped track is silent until Back to arrangement')
    pg.wait_for_timeout(300); pg.screenshot(path=os.path.join(OUT, 'ft_f8b_panel.png'))
    R("%s.back()" % H)
    ok(R("%s.clips(__t,0,16)===__t.clips" % H) == True, 'Back to arrangement while stopped')
    # quantise saved; .421 round trip
    R("%s.setQuant(2)" % H)
    rt = R("""(async()=>{const p=curP();const{blob}=await pfPack(p);const K=await unpackProject(new File([blob],'Ses.421'));const s=K.project.ses;
      return JSON.stringify(s)===JSON.stringify(S.ses)?'same':JSON.stringify(s).slice(0,200)})()""")
    ok(rt == 'same' and R("S.ses.q") == 2, 'the .421 file keeps the quantise and the follow action', rt)
    # 421Brain gets the same clips
    sc = R("""(()=>{%s.launch(__t.id,'s1');const r=nbScene(false);const n=r.scene.nodes.find(x=>x.id===String(__t.id));stop();return n&&n.clips?JSON.stringify(n.clips.slice(0,3).map(c=>[c.s,c.l,c.notes.map(x=>x.p)])):'none'})()""" % H)
    ok('60' in sc and '40' not in sc, '421Brain gets the launched clip instead of the arrangement', sc)
    pg.wait_for_timeout(400); R("%s.back()" % H)
    pg.emulate_media(color_scheme='light'); R("(()=>{UI.tmFollow=true;tmApply('blueprint')})()"); R("%s.launch(__t.id,'s2')" % H); pg.wait_for_timeout(900)
    pg.screenshot(path=os.path.join(OUT, 'ft_f8b_light.png')); R("stop()"); R("%s.back()" % H)
    ok(not logs, 'no console errors', logs)
    b.close()
print('FAILED' if FAIL else 'all %d ok' % N[0]); sys.exit(1 if FAIL else 0)
