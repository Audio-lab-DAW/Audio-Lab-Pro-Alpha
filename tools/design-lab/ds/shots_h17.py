#!/usr/bin/env python3
"""task DS H17: crops of the headers and lanes around the selected track, dark and light themes. python3 shots_h17.py index.html OUTDIR"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../test-songs')); from alsong import alsong
from playwright.sync_api import sync_playwright
F = sys.argv[1]; OUT = sys.argv[2]; os.makedirs(OUT, exist_ok=True); SRC = open(F, encoding='utf-8').read()
ARGS = ["--autoplay-policy=no-user-gesture-required", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"]
INIT = "if(!localStorage.getItem('audiolab-ui'))localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1}))"
with sync_playwright() as p:
    b = p.chromium.launch(args=ARGS); ctx = b.new_context(viewport={'width': 2194, 'height': 1139}, device_scale_factor=1.75); pg = ctx.new_page(); logs = []
    pg.on('pageerror', lambda e: logs.append(str(e)[:300]))
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(status=200, content_type='text/html', body=SRC) if r.request.url.endswith('.html') else r.fulfill(status=404, body='')))
    pg.add_init_script(INIT); pg.goto('https://app.test/index.html'); pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version", timeout=90000); pg.wait_for_timeout(3000)
    R = lambda c: pg.evaluate("c=>AudioLab.run(c)", c)
    pg.evaluate("()=>{for(const i of['splash','liteNote']){const s=document.getElementById(i);if(s)s.remove()}}")
    R("pmSetOn(false)"); R("openDemoFractals()"); pg.wait_for_timeout(7000)
    for th in ['orbit', 'chalk', 'patent']:
        R("tmApply('%s')" % th); pg.wait_for_timeout(800)
        for h in (64, 110):
            R("(()=>{V.th=%d;V.y=0;clampV();selectTrack(S.tracks[3].id);dirty=true;renderHeaders();selectTrack(S.tracks[3].id)})()" % h); pg.wait_for_timeout(1200)
            r = pg.evaluate("()=>{const a=hdrin.querySelector('.hdr.sel').getBoundingClientRect();return{y:a.top,h:a.height}}")
            pg.screenshot(path=f'{OUT}/{th}_{h}.png', clip={'x': 0, 'y': max(0, r['y'] - r['h'] - 8), 'width': 900, 'height': r['h'] * 3 + 16})
    print('errors', logs)
