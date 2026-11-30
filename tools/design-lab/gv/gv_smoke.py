#!/usr/bin/env python3
"""task GV: quick start-up smoke in headless Chromium (stands in where the Electron smoke cannot start): the page starts, the Fractals song opens
   and plays 15 s, Settings > General shows the Developer row; prints the page errors (none = pass)."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../test-songs')); from alsong import alsong
from playwright.sync_api import sync_playwright
SRC = open(sys.argv[1], encoding='utf-8').read()
with sync_playwright() as p:
    b = p.chromium.launch(args=["--autoplay-policy=no-user-gesture-required", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
    pg = b.new_page(viewport={'width': 1400, 'height': 860}); errs = []
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:300]))
    pg.on('console', lambda m: errs.append('console: ' + m.text[:200]) if m.type == 'error' and 'fetching the script' not in m.text else None)
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(status=200, content_type='text/html', body=SRC) if r.request.url.endswith('.html') else r.fulfill(status=404, body='')))
    pg.add_init_script("if(!localStorage.getItem('audiolab-ui'))localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1}))")
    pg.goto('https://app.test/index.html'); pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version", timeout=120000); pg.wait_for_timeout(3000)
    R = lambda c: pg.evaluate("c=>AudioLab.run(c)", c)
    R("openDemoFractals()"); pg.wait_for_timeout(6000)
    R("start()"); pg.wait_for_timeout(15000)
    st = R("JSON.stringify({v:VERSION,play:play.on,t:ctx?+ctx.currentTime.toFixed(1):0,tracks:S.tracks.length,gle:GLE.on,lv:GLE.lv})")
    R("stop()"); R("openSettings('general')"); pg.wait_for_timeout(1000)
    dev = pg.evaluate("()=>{const g=document.getElementById('gvGo');return !!g&&g.getClientRects().length>0&&document.querySelectorAll('#gvSws input').length}")
    meas = ''
    if dev and '--measure' in sys.argv:
        pg.click('#gvGo'); pg.wait_for_function("()=>/Pinch zoom/.test(document.getElementById('gvOut').textContent)", timeout=120000, polling=500)
        meas = pg.evaluate("()=>document.getElementById('gvOut').textContent.split('\\n').length+' lines, copy shown: '+!document.getElementById('gvCopy').hidden+', settings open: '+!document.getElementById('set').hidden")
    print('measure', meas)
    print('state', st, 'developer row', dev); print('errors', len(errs)); [print(' ', e) for e in errs[:10]]
    b.close()
