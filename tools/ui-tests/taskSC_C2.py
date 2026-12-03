#!/usr/bin/env python3
"""Task SC-C2 (science look, lane G): About as the random set Y1: the Earth 3 in 5 (AB1's corner and sheet), the orbit corner 1 in 5,
the field arcs 1 in 5, chosen at each opening; Earth only in Light mode and with Science drawings off.
   python3 tools/ui-tests/taskSC_B.py [index.html] [shots-dir]"""
# for: task SC-C2 (lane G)
import sys, json, os
import sys as _ws_sys, os as _ws_os; _ws_sys.path.insert(0, _ws_os.path.join(_ws_os.path.dirname(_ws_os.path.abspath(__file__)), '../test-songs')); from alsong import alsong  # task WS-F: the test songs
from playwright.sync_api import sync_playwright
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
SH = sys.argv[2] if len(sys.argv) > 2 and sys.argv[2] != '-' else None
ARGS = ["--autoplay-policy=no-user-gesture-required", "--enable-gpu-rasterization", "--ignore-gpu-blocklist", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"]
INIT = "if(!localStorage.getItem('audiolab-ui'))localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1}))"
FAIL = []; N = [0]
def ok(c, m, d=''):
    N[0] += 1; print(('ok   ' if c else 'FAIL ') + m + (('   ' + str(d)) if d != '' else ''), flush=True)
    if not c: FAIL.append(m)
# pixels of the background canvas that are brighter than the ground, outside the veiled text column (left and right thirds)
LIT = r"""(()=>{const c=document.querySelector('#splash .abBg');if(!c)return -1;const d=c.getContext('2d').getImageData(0,0,c.width,c.height).data,W=c.width;let s=0;for(let i=0;i<d.length;i+=4*7){const x=(i/4)%W;if(x>W*.3&&x<W*.7)continue;if(d[i]+d[i+1]+d[i+2]>110)s++}return s})()"""

with sync_playwright() as p:
    src = open(F, encoding='utf-8').read(); logs = []
    ctx = p.chromium.launch(args=ARGS).new_context(viewport={"width": 1254, "height": 651}, device_scale_factor=1.75); pg = ctx.new_page()
    pg.on('console', lambda m: logs.append(m.text[:300]) if m.type == 'error' and 'fetching the script' not in m.text and 'icons.json' not in m.text else None)
    pg.on('pageerror', lambda e: logs.append('pageerror: ' + str(e)[:300]))
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(status=200, content_type='text/html', body=src) if r.request.url.endswith('.html') else r.fulfill(status=404, body='')))
    pg.add_init_script(INIT); pg.goto('https://app.test/index.html'); pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version", timeout=90000); pg.wait_for_timeout(3000)
    pg.evaluate("()=>{for(const i of['splash','liteNote']){const s=document.getElementById(i);if(s)s.remove()}}")
    R = lambda c: pg.evaluate("c=>AudioLab.run(c)", c)
    J = lambda c: (lambda v: None if v is None else json.loads(v))(R("JSON.stringify(" + c + ")"))
    R("pmSetOn(false)"); R("UI.lkMotion='ambient';lkApply()"); pg.wait_for_timeout(500)
    print('version', R("VERSION"))
    ok(J("!!document.getElementById('scOrb')") is False, 'off by default: no pin')
    R("scOrbSet(true)"); pg.wait_for_timeout(600)
    g = J("(()=>{const e=document.getElementById('scOrb'),r=e.getBoundingClientRect();return{x:r.x,y:r.y,w:r.width,h:r.height,iw:innerWidth,ih:innerHeight,v:SCI.views()}})()")
    ok(g['w'] > 100 and g['x'] > 0 and g['y'] > 0 and g['x'] + g['w'] <= g['iw'] and g['y'] + g['h'] <= g['ih'], 'pin shown inside the window', g)
    R("pos=0;dirty=true"); pg.wait_for_timeout(700)
    n0 = J("SCI.frames()"); pg.wait_for_timeout(1000); ok(J("SCI.frames()") - n0 <= 1, 'stopped: nothing drawn per frame', J("SCI.frames()") - n0)
    R("pos=24;dirty=true"); pg.wait_for_timeout(700); ok(J("SCI.frames()") - n0 >= 1, 'a seek redraws once')
    if SH: os.makedirs(SH, exist_ok=True); pg.screenshot(path=os.path.join(SH, 'scC2_dark.png'))
    R("start()"); pg.wait_for_timeout(1200)
    for _try in range(3):  # a busy shared runner can drop frames in one second: up to three measurements, same limits (gate fix 3)
        n0 = J("SCI.frames()"); pg.wait_for_timeout(1000); d = J("SCI.frames()") - n0
        if 15 <= d <= 32: break
    ok(15 <= d <= 32, 'playing: moving at up to 30 pictures a second', d)
    if SH: pg.screenshot(path=os.path.join(SH, 'scC2_play.png'))
    R("stop()"); pg.wait_for_timeout(900); n0 = J("SCI.frames()"); pg.wait_for_timeout(900); ok(J("SCI.frames()") - n0 <= 1, 'stopped again: nothing per frame', J("SCI.frames()") - n0)
    R("UI.scOrbC='tl';scOrbPlace()"); p = J("(()=>{const r=document.getElementById('scOrb').getBoundingClientRect();return[r.x,r.y]})()"); ok(p[0] < 40 and p[1] < 140, 'corner top left', p)
    R("UI.scOrbC='tr';scOrbPlace()")
    R("document.body.classList.add('lite')"); pg.wait_for_timeout(600)
    if SH: pg.screenshot(path=os.path.join(SH, 'scC2_light.png'))
    ok(J("getComputedStyle(document.getElementById('scOrb')).display") == 'none', 'Light mode: hidden')
    ok(J("SCI.level('W1')") == 0, 'Light mode: level 0')
    R("document.body.classList.remove('lite')"); R("UI.scOn=false;SCI.refresh();scOrbSync()"); pg.wait_for_timeout(300)
    ok(J("!!document.getElementById('scOrb')") is False, 'Science drawings off: pin gone')
    R("UI.scOn=true;scOrbSync()"); pg.wait_for_timeout(300); ok(J("!!document.getElementById('scOrb')") is True, 'back on')
    R("scOrbSet(false)"); pg.wait_for_timeout(200); ok(J("!!document.getElementById('scOrb')||SCI.views()>0") is False, 'switched off: no pin, no view, no timer')
    ok(not logs, 'no console errors', logs)
    ctx.close()
print(f"{N[0]-len(FAIL)}/{N[0]}"); sys.exit(1 if FAIL else 0)
