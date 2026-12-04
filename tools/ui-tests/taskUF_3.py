#!/usr/bin/env python3
# for: task UF3
"""Task UF3 (lane U): a stereoscope (goniometer) in the track headers' pan dials, fed like the mixer strips' stereo field,
   also from 421Brain's meter line; drawn only while playing and on screen, nothing while idle. Screenshots dark and Light
   at the user's size (2194x1139 at 1.75x).
   python3 tools/ui-tests/taskUF_3.py [index.html] [out dir]"""
import sys, os
import sys as _ws_sys, os as _ws_os; _ws_sys.path.insert(0, _ws_os.path.join(_ws_os.path.dirname(_ws_os.path.abspath(__file__)), '../test-songs')); from alsong import alsong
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
# a test signal straight into the first tracks' stereo taps (the demo's samples are not served here): a tone in both sides, a detuned copy and some noise
FEED = r"""(()=>{let k=0;window._ufT=[];for(const t of S.tracks.slice(0,14)){const N=NODES.get(t.id);if(!N||!N.aL)continue;const w=(k%5)/4;k++;
 const a=ctx.createOscillator(),b=ctx.createOscillator(),n=ctx.createBufferSource(),buf=ctx.createBuffer(1,ctx.sampleRate,ctx.sampleRate),d=buf.getChannelData(0);for(let i=0;i<d.length;i++)d[i]=Math.random()*2-1;n.buffer=buf;n.loop=true;
 a.frequency.value=110+k*30;b.frequency.value=(110+k*30)*1.003;const ga=ctx.createGain(),gb=ctx.createGain(),gn=ctx.createGain(),gn2=ctx.createGain();ga.gain.value=.3;gb.gain.value=.3*(1-w*.6);gn.gain.value=.05*w;gn2.gain.value=.03*w;
 a.connect(ga);ga.connect(N.aL);ga.connect(N.aR);b.connect(gb);gb.connect(N.aR);n.connect(gn);gn.connect(N.aL);n.connect(gn2);gn2.connect(N.aR);a.start();b.start();n.start();_ufT.push(a,b,n)}return k})()"""
INK = r"""(()=>{let o=0,c=0;for(const p of document.querySelectorAll('#hdrin .zw>.lfpw:not(.lfpf)')){const cv=p._ufsc;if(!cv||!cv.width)continue;const r=p.getBoundingClientRect();if(r.top>innerHeight||!r.width)continue;c++;
 const d=cv.getContext('2d').getImageData(0,0,cv.width,cv.height).data;let a=0;for(let i=3;i<d.length;i+=4)a+=d[i];if(a>2000)o++}return [o,c]})()"""
with sync_playwright() as p:
    b = p.chromium.launch(args=ARGS)
    ctx = b.new_context(viewport={'width': 2194, 'height': 1139}, device_scale_factor=1.75); pg = ctx.new_page(); logs = []
    pg.on('console', lambda m: logs.append(m.type + ': ' + m.text[:200]) if m.type == 'error' and 'fetching the script' not in m.text and 'Failed to load resource' not in m.text else None)
    pg.on('pageerror', lambda e: logs.append('pageerror: ' + str(e)[:300]))
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(status=200, content_type='text/html', body=SRC) if r.request.url.endswith('.html') else r.fulfill(status=404, body='')))
    pg.add_init_script(INIT)
    pg.goto('https://app.test/index.html'); pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version", timeout=120000); pg.wait_for_timeout(3500)
    pg.evaluate("()=>{for(const i of['splash','liteNote','wsScr','ws']){const s=document.getElementById(i);if(s)s.remove()}}")
    R = lambda c: pg.evaluate("c=>AudioLab.run(c)", c)
    ok(R("typeof UF_HOOKS.scope") == 'function', 'hook UF_HOOKS.scope')
    ok(R("!!document.getElementById('ufScCss')"), 'the scope style is in')
    R("V.th=80;layoutRows();renderHeaders();dirty=true;play.on&&toggle()"); pg.wait_for_timeout(1200)
    t0 = R("UF_HOOKS.scope().last"); pg.wait_for_timeout(800)
    ok(R("UF_HOOKS.scope().last") == t0 and not R("UF_HOOKS.scope().on"), 'stopped: nothing is drawn at all')
    k = R(FEED); ok(k >= 6, 'test signal into the first tracks', k)
    R("play.on||toggle()"); pg.wait_for_timeout(1200)
    s = R("UF_HOOKS.scope()"); ink = R(INK)
    ok(s['on'] and s['drawn'] >= 4, 'playing: the scopes on screen draw', s)
    ok(ink[0] >= 4, 'the header pans show dots', ink)
    ok(R("getComputedStyle(document.querySelector('#hdrin .lfpw .w9pf')||document.createElement('i')).display") in ('none', 'inline'), 'the old faint fan behind the header dial is hidden')
    geo = R("(()=>{const p=[...document.querySelectorAll('#hdrin .zw>.lfpw:not(.lfpf)')].find(p=>p._ufsc);const a=p._ufsc.getBoundingClientRect(),s=p.querySelector('svg').getBoundingClientRect();return Math.abs(a.x-s.x)<1&&Math.abs(a.y-s.y)<1&&Math.abs(a.width-s.width)<1&&Math.abs(a.height-s.height)<1})()")
    ok(geo, 'the scope sits exactly in the dial')
    ok(R("getComputedStyle(document.querySelector('#hdrin .lfpw .ufsc')).pointerEvents") == 'none', 'the scope does not take the mouse (the dial still drags)')
    ms = R("(()=>{const t=performance.now();for(let i=0;i<20;i++)ufScTick();return (performance.now()-t)/20})()")
    ok(ms < 4, 'one scope frame for all headers on screen stays cheap', '%.2f ms' % ms)
    R("UI.th=V.th")
    for th, nm in ((80, 'dark'), (46, 'dark_small')):
        R("V.th=%d;layoutRows();renderHeaders();dirty=true" % th); pg.wait_for_timeout(900)
        pg.screenshot(path=os.path.join(OUT, 'uf3_%s.png' % nm), clip={'x': 0, 'y': 80, 'width': 700, 'height': 560})
    R("V.th=80;layoutRows();renderHeaders();dirty=true"); pg.wait_for_timeout(900)
    ok(R(INK)[0] >= 4, 'after the headers are rebuilt the scopes come back')
    # the switch (Mixer menu: Stereo field behind pan)
    R("UI.w9pf=false"); pg.wait_for_timeout(300); t1 = R("UF_HOOKS.scope().last"); pg.wait_for_timeout(500)
    ok(R("UF_HOOKS.scope().last") == t1, 'switched off: nothing is drawn'); R("UI.w9pf=true")
    # stop: each scope fades once, then nothing
    R("play.on&&toggle()"); pg.wait_for_function("()=>!AudioLab.run('UF_HOOKS.scope().on')", timeout=6000); pg.wait_for_timeout(200)
    t2 = R("UF_HOOKS.scope().last"); pg.wait_for_timeout(600)
    ok(R("UF_HOOKS.scope().last") == t2 and not R("UF_HOOKS.scope().on"), 'after stop: faded out, then nothing per frame', R("UF_HOOKS.scope()"))
    ok(R(INK)[0] == 0, 'after stop the scopes are clear', R(INK))
    # 421Brain on: the web engine silent (its taps get nothing), the engine's meter line feeds the same taps
    R("for(const o of _ufT)try{o.stop()}catch(e){}")
    nb = R(r"""(()=>{const ids=S.tracks.slice(0,14).map(t=>t.id);NBE.on=true;const f=()=>{const t=[];for(let i=0;i<ids.length;i++)t.push(.4,.3,.2,.15,.35);nbMIn({ids,t,m:[.4,.4,.2,.2,.9,0,-14],sr:48000,playing:true})};f();window._ufNb=setInterval(f,16);return typeof nbMLive==='function'&&nbMLive()})()""")
    ok(nb, '421Brain on: its meter line is live')
    R("play.on||toggle()"); pg.wait_for_timeout(1200)
    s = R("UF_HOOKS.scope()"); ink = R(INK)
    ok(s['drawn'] >= 4 and ink[0] >= 4, '421Brain on: the header scopes draw from the engine\'s numbers', [s, ink])
    pg.screenshot(path=os.path.join(OUT, 'uf3_dark_421brain.png'), clip={'x': 0, 'y': 80, 'width': 700, 'height': 560})
    R("clearInterval(_ufNb);NBE.on=false;play.on&&toggle()"); pg.wait_for_timeout(600)
    # Light
    R(FEED); R("(()=>{const L=TM_HOOKS.list().find(x=>x.modes.includes('light'));lfTmPick(L.id,'light')})()"); pg.wait_for_timeout(900)
    R("play.on||toggle()"); pg.wait_for_timeout(1300)
    ok(R(INK)[0] >= 4, 'Light: the scopes draw')
    pg.screenshot(path=os.path.join(OUT, 'uf3_light.png'), clip={'x': 0, 'y': 80, 'width': 700, 'height': 560})
    R("play.on&&toggle()")
    ok(not logs, 'no errors', logs[:4])
    b.close()
print('taskUF_3: %d/%d' % (N[0] - len(FAIL), N[0]))
sys.exit(1 if FAIL else 0)
