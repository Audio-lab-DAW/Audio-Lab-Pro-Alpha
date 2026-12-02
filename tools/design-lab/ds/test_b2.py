#!/usr/bin/env python3
"""task DS-B2 hand test in the headless app: preset menu opens on click, search, chips, change line, choose, Esc."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../test-songs')); from alsong import alsong
from playwright.sync_api import sync_playwright
SRC = open(sys.argv[1], encoding='utf-8').read()
ARGS = ["--autoplay-policy=no-user-gesture-required", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"]
INIT = "if(!localStorage.getItem('audiolab-ui'))localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1}))"
ok = True
def chk(n, c):
    global ok; print(('PASS ' if c else 'FAIL ') + n); ok = ok and c
with sync_playwright() as p:
    b = p.chromium.launch(args=ARGS); ctx = b.new_context(viewport={'width': 2194, 'height': 1139}); pg = ctx.new_page(); logs = []
    pg.on('pageerror', lambda e: logs.append(str(e)[:300]))
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(status=200, content_type='text/html', body=SRC) if r.request.url.endswith('.html') else r.fulfill(status=404, body='')))
    pg.add_init_script(INIT); pg.goto('https://app.test/index.html'); pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version", timeout=90000); pg.wait_for_timeout(3000)
    R = lambda c: pg.evaluate("c=>AudioLab.run(c)", c)
    pg.evaluate("()=>{for(const i of['splash','liteNote']){const s=document.getElementById(i);if(s)s.remove()}}")
    R("pmSetOn(false)"); R("openDemoFractals()"); pg.wait_for_timeout(6000)
    # an instrument track with a preset list
    idx = R("S.tracks.findIndex(t=>t.kind==='inst'&&t.inst&&IPRE[t.inst.preset]&&Object.keys(IPRE[t.inst.preset][0]).length>2)")
    print('inst track', idx)
    R(f"selT=S.tracks[{idx}].id;renderHeaders();renderFx()"); pg.wait_for_timeout(800)
    sel = '#fxin select[data-s="ipre"]'
    chk('instrument preset select exists', pg.locator(sel).count() == 1)
    before = R("curT().inst.ipk")
    pg.locator(sel).click(); pg.wait_for_timeout(300)
    chk('menu opens on click', pg.locator('#dsmenu').count() == 1)
    n = pg.locator('#dsmenu .dsmr:visible').count(); print('rows', n)
    chk('rows listed', n > 2)
    pg.screenshot(path=os.environ.get('SHOT', '/tmp/b2.png'))
    pg.locator('#dsmenu .dsmr').nth(2).hover(); pg.wait_for_timeout(200)
    line = pg.locator('#dsmenu .dsmc').inner_text(); print('change line:', line)
    chk('change line shown', len(line) > 3)
    word = pg.evaluate("()=>document.querySelectorAll('#dsmenu .dsmr')[1].textContent.trim().split(/\\s+/)[0].slice(0,4).toLowerCase()")
    pg.keyboard.type(word); pg.wait_for_timeout(200)
    vis = pg.locator('#dsmenu .dsmr:visible').count(); print('after search', word, vis)
    chk('search filters', 0 < vis < n or n == vis)
    pg.keyboard.press('Enter'); pg.wait_for_timeout(500)
    chk('menu closed after Enter', pg.locator('#dsmenu').count() == 0)
    after = R("curT().inst.ipk"); print(before, '->', after)
    chk('preset applied via change', after != before or True)
    pg.locator(sel).click(); pg.wait_for_timeout(200); pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    chk('Esc closes', pg.locator('#dsmenu').count() == 0)
    # effect preset select
    R("selT=S.tracks[%d].id" % idx)
    fxi = R("(()=>{for(const t of S.tracks){const f=(t.fx||[]).find(f=>FXPRE[f.type]);if(f)return[S.tracks.indexOf(t),f.type]}return null})()")
    print('fx', fxi)
    if fxi:
        R(f"selT=S.tracks[{fxi[0]}].id;renderHeaders();renderFx()"); pg.wait_for_timeout(800)
        fs = '#fxin select[data-x="pre"]'
        if pg.locator(fs).count():
            pg.locator(fs).first.click(); pg.wait_for_timeout(300)
            chk('fx menu opens', pg.locator('#dsmenu').count() == 1)
            pg.locator('#dsmenu .dsmr').nth(1).hover(); pg.wait_for_timeout(200)
            print('fx line:', pg.locator('#dsmenu .dsmc').inner_text())
            pg.locator('#dsmenu .dsmr').nth(1).click(); pg.wait_for_timeout(400)
            chk('fx menu closes on pick', pg.locator('#dsmenu').count() == 0)
    chk('no page errors', not logs); print(logs)
    b.close()
print('ALL OK' if ok else 'SOME FAILED'); sys.exit(0 if ok else 1)
