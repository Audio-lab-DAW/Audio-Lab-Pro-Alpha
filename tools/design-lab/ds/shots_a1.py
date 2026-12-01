#!/usr/bin/env python3
"""task DS-A1: grid, ruler, playhead at three zooms, dark and Light. python3 shots_a1.py index.html OUTDIR"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../test-songs')); from alsong import alsong
from playwright.sync_api import sync_playwright
F = sys.argv[1]; OUT = sys.argv[2]; os.makedirs(OUT, exist_ok=True); SRC = open(F, encoding='utf-8').read()
ARGS = ["--autoplay-policy=no-user-gesture-required", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"]
INIT = "if(!localStorage.getItem('audiolab-ui'))localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1}))"
with sync_playwright() as p:
    b = p.chromium.launch(args=ARGS); ctx = b.new_context(viewport={'width': 2194, 'height': 1139}, device_scale_factor=1.75); pg = ctx.new_page(); logs = []
    pg.on('pageerror', lambda e: logs.append('pageerror: ' + str(e)[:300]))
    pg.on('console', lambda m: logs.append('console: ' + m.text[:200]) if m.type == 'error' else None)
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(status=200, content_type='text/html', body=SRC) if r.request.url.endswith('.html') else r.fulfill(status=404, body='')))
    pg.add_init_script(INIT); pg.goto('https://app.test/index.html'); pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version", timeout=90000); pg.wait_for_timeout(3000)
    R = lambda c: pg.evaluate("c=>AudioLab.run(c)", c)
    pg.evaluate("()=>{for(const i of['splash','liteNote']){const s=document.getElementById(i);if(s)s.remove()}}")
    R("pmSetOn(false)"); R("openDemoFractals()"); pg.wait_for_timeout(7000)
    for tag, ppb in (('whole', 1.7), ('16bars', 31), ('1bar', 495), ('mid', 90)):
        R("(()=>{V.ppb=%s;V.x=%s;pos=%s;clampV();dirty=true})()" % (ppb, 0 if ppb < 100 else 16, 8)); pg.wait_for_timeout(900)
        pg.screenshot(path=f'{OUT}/{tag}.png', clip={'x': 0, 'y': 0, 'width': 1300, 'height': 150})
    print('errors', logs)
