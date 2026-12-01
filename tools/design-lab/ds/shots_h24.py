#!/usr/bin/env python3
"""task DS H24: editor + headers at several heights. python3 shots_h24.py index.html OUTDIR [heights...]"""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../test-songs')); from alsong import alsong
from playwright.sync_api import sync_playwright
F = sys.argv[1]; OUT = sys.argv[2]; os.makedirs(OUT, exist_ok=True)
HS = [int(x) for x in sys.argv[3:]] or [114, 96, 80, 60, 40, 30, 22]
SRC = open(F, encoding='utf-8').read()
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
    R("hczOpen()"); pg.wait_for_timeout(1500)
    pg.screenshot(path=f'{OUT}/editor.png')
    print('th after open', R("V.th"))
    for h in HS:
        R("(()=>{V.th=%d;V.y=0;clampV();dirty=true;renderHeaders()})()" % h); pg.wait_for_timeout(900)
        r = pg.evaluate("()=>{const a=hdrin.getBoundingClientRect();const w=hdrin.querySelector('.hdr');return{x:a.left,y:a.top,w:a.width,hc:hdrin.className,hh:w?w.getBoundingClientRect().height:0}}")
        print(h, r)
        pg.screenshot(path=f'{OUT}/h{h}.png', clip={'x': max(0, r['x'] - 4), 'y': r['y'], 'width': min(520, r['w'] + 300), 'height': min(700, max(2.4 * r['hh'] + 30, 160))})
    print('errors', logs)
