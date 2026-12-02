#!/usr/bin/env python3
"""Task MD: screenshots of one device panel at the user's size (2194x1139 at 1.75x), dark (glass) and Light mode, Fractals open.
   python3 tools/engine-lab/md/md_shots.py index.html OUTDIR TYPE PRESET [--play]
   Measured in the cloud (software WebGL), not on the Mac."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../test-songs')); from alsong import alsong
from playwright.sync_api import sync_playwright
IDX, OUT, TYPE, PRE = sys.argv[1:5]; PLAY = '--play' in sys.argv
SRC = open(IDX, encoding='utf-8').read(); os.makedirs(OUT, exist_ok=True)
ARGS = ["--autoplay-policy=no-user-gesture-required", "--enable-gpu-rasterization", "--ignore-gpu-blocklist", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"]
INIT = "if(!localStorage.getItem('audiolab-ui'))localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1,glassChecked:1,wsShow:false}))"
with sync_playwright() as p:
    b = p.chromium.launch(args=ARGS)
    for mode in ('dark', 'light'):
        ctx = b.new_context(viewport={'width': 2194, 'height': 1139}, device_scale_factor=1.75); pg = ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
        pg.route('https://app.test/**', alsong(lambda r: r.fulfill(status=200, content_type='text/html', body=SRC) if r.request.url.endswith('.html') else r.fulfill(status=404, body='')))
        pg.add_init_script(INIT); pg.goto('https://app.test/index.html'); pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version", timeout=120000); pg.wait_for_timeout(3000)
        R = lambda c: pg.evaluate("c=>AudioLab.run(c)", c)
        R("openDemoFractals()"); pg.wait_for_timeout(6000); pg.evaluate("()=>{for(const i of['splash','liteNote','ws']){const s=document.getElementById(i);if(s)s.remove()}}")
        if mode == 'light': R("UI.lite=true;UI.liteMan=true;saveUI();applyLite();'ok'"); pg.wait_for_timeout(800)
        fid = R("(()=>{const t=S.tracks.find(t=>/bass/i.test(t.name))||S.tracks[0];const f=mkFx('%s');const P=FXPRE['%s']&&FXPRE['%s']['%s'];if(P){Object.assign(f.p,JSON.parse(JSON.stringify(P[1])));f.p.pre='%s'}t.fx.push(f);selectTrack(t.id);changed(true);renderFx();return f.id})()" % (TYPE, TYPE, TYPE, PRE, PRE))
        pg.wait_for_timeout(1500)
        if PLAY: R("$('#bPlay').click()"); pg.wait_for_timeout(2500)
        R("document.querySelector('.dev[data-id=\"%s\"]').scrollIntoView();'ok'" % fid); pg.wait_for_timeout(800)
        el = pg.locator('.dev[data-id="%s"]' % fid)
        el.screenshot(path=os.path.join(OUT, '%s_%s_%s.png' % (TYPE, PRE, mode)))
        el.hover(); pg.wait_for_timeout(900); el.screenshot(path=os.path.join(OUT, '%s_%s_%s_hover.png' % (TYPE, PRE, mode)))
        print(mode, 'errors:', errs[:5]); ctx.close()
    b.close()
