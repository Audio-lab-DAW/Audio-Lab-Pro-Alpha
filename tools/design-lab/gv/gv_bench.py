#!/usr/bin/env python3
"""task GV: runs the app's own "Measure scrolling and zooming" (gvMeasure) in headless Chromium with the Fractals song open.
   python3 tools/design-lab/gv/gv_bench.py index.html [--sw h2=0,h7=1] [--pre 'js'] [--reps 2] [--capped]
   Numbers from here are measured in the cloud (software WebGL, no vsync), not on the Mac."""
import sys, os, json, argparse
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../test-songs')); from alsong import alsong
from playwright.sync_api import sync_playwright
ap = argparse.ArgumentParser(); ap.add_argument('index'); ap.add_argument('--sw', default=''); ap.add_argument('--pre', default=''); ap.add_argument('--reps', type=int, default=1)
ap.add_argument('--capped', action='store_true'); ap.add_argument('--w', type=int, default=2194); ap.add_argument('--h', type=int, default=1139); ap.add_argument('--dsf', type=float, default=1.75)
ap.add_argument('--shot', default=''); ap.add_argument('--secs', default=''); ap.add_argument('--profile', action='store_true')
A = ap.parse_args(); SRC = open(A.index, encoding='utf-8').read()
ARGS = ["--autoplay-policy=no-user-gesture-required", "--enable-gpu-rasterization", "--ignore-gpu-blocklist", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"]
if not A.capped: ARGS += ["--disable-frame-rate-limit", "--disable-gpu-vsync"]
INIT = "if(!localStorage.getItem('audiolab-ui'))localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1}))"
with sync_playwright() as p:
    b = p.chromium.launch(args=ARGS); ctx = b.new_context(viewport={'width': A.w, 'height': A.h}, device_scale_factor=A.dsf); pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.on('console', lambda m: errs.append(m.text[:200]) if m.type == 'error' and 'fetching the script' not in m.text else None)
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(status=200, content_type='text/html', body=SRC) if r.request.url.endswith('.html') else r.fulfill(status=404, body='')))
    pg.add_init_script(INIT); pg.goto('https://app.test/index.html'); pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version", timeout=120000); pg.wait_for_timeout(4000)
    pg.evaluate("()=>{for(const i of['splash','liteNote']){const s=document.getElementById(i);if(s)s.remove()}}")
    R = lambda c: pg.evaluate("c=>AudioLab.run(c)", c)
    R("openDemoFractals()"); pg.wait_for_timeout(7000); pg.evaluate("()=>{const s=document.getElementById('liteNote');if(s)s.remove()}")
    R("pmSetOn(false)"); pg.wait_for_timeout(1500)
    for kv in [x for x in A.sw.split(',') if x]:
        k, v = kv.split('='); R("gvSetSw('%s',%s)" % (k, 'true' if v == '1' else 'false'))
    if A.pre: print('pre ->', R(A.pre + ";'ok'"))
    pg.wait_for_timeout(800)
    cdp = ctx.new_cdp_session(pg)
    if A.profile: cdp.send('Profiler.enable'); cdp.send('Profiler.setSamplingInterval', {'interval': 200}); cdp.send('Profiler.start')
    for i in range(A.reps):
        pg.evaluate("()=>{window.__gv=null}")
        R("gvMeasure(%s).then(t=>{window.__gv=t})" % (("{secs:[" + A.secs + "]}") if A.secs else "")); pg.wait_for_function("()=>window.__gv", timeout=120000, polling=500)
        print(pg.evaluate("()=>window.__gv"), flush=True); print('---')
    if A.profile:
        prof = cdp.send('Profiler.stop')['profile']; nodes = {n['id']: n for n in prof['nodes']}; cnt = {}
        dt = prof['timeDeltas'];
        for sid, d in zip(prof['samples'], dt):
            n = nodes[sid]; k = n['callFrame']['functionName'] or '(anon)'; cnt[k] = cnt.get(k, 0) + d
        tot = sum(cnt.values())
        for k, v in sorted(cnt.items(), key=lambda x: -x[1])[:25]: print('%6.1f ms %4.1f%% %s' % (v / 1000, 100 * v / tot, k))
    if A.shot: pg.screenshot(path=A.shot)
    print('errors:', errs[:5])
    b.close()
