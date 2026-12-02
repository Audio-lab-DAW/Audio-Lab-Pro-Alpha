#!/usr/bin/env python3
"""Task UV H23: frame time and main-thread CPU while playing, with and without a glass window over the transport, devices and headers.
   python3 tools/design-lab/uv/uv_h23_bench.py index.html [--secs 8] [--reps 2] [--trans 100] [--light]
   Scenarios: 'none' = no window; 'cover' = Settings moved over the track headers, the device chain and the transport bar;
   'move' = the same window dragged in small steps (the copies must not repaint for that);
   'top' = the window over the ruler, section names and loop (task UV H28 part 2).
   CPU = main-thread script + task time per second of wall clock (CDP Performance metrics). Measured in the cloud (software WebGL,
   no vsync), not on the Mac: only before/after differences mean something."""
import sys, os, json, argparse
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../test-songs')); from alsong import alsong
from playwright.sync_api import sync_playwright
ap = argparse.ArgumentParser(); ap.add_argument('index'); ap.add_argument('--secs', type=float, default=8); ap.add_argument('--reps', type=int, default=2)
ap.add_argument('--trans', type=int, default=100); ap.add_argument('--light', action='store_true'); ap.add_argument('--scen', default='none,cover,move')
A = ap.parse_args(); SRC = open(A.index, encoding='utf-8').read()
ARGS = ["--autoplay-policy=no-user-gesture-required", "--enable-gpu-rasterization", "--ignore-gpu-blocklist", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"]
INIT = "if(!localStorage.getItem('audiolab-ui'))localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1,glassChecked:1}))"
FRAMES = """(ms)=>new Promise(res=>{const t=[];let last=performance.now();const end=last+ms;function f(n){t.push(n-last);last=n;if(n<end)requestAnimationFrame(f);else{t.sort((a,b)=>a-b);
  res({n:t.length,med:+t[t.length>>1].toFixed(2),p99:+t[Math.floor(t.length*.99)].toFixed(2)})}}requestAnimationFrame(f)})"""
with sync_playwright() as p:
    b = p.chromium.launch(args=ARGS); ctx = b.new_context(viewport={'width': 2194, 'height': 1139}, device_scale_factor=1.75); pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(status=200, content_type='text/html', body=SRC) if r.request.url.endswith('.html') else r.fulfill(status=404, body='')))
    pg.add_init_script(INIT); pg.goto('https://app.test/index.html'); pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version", timeout=120000); pg.wait_for_timeout(4000)
    pg.evaluate("()=>{for(const i of['splash','liteNote','ws']){const s=document.getElementById(i);if(s)s.remove()}}")
    R = lambda c: pg.evaluate("c=>AudioLab.run(c)", c)
    R("openDemoFractals()"); pg.wait_for_timeout(7000); pg.evaluate("()=>{const s=document.getElementById('liteNote');if(s)s.remove()}")
    R("pmSetOn(false);UI.trans=%d;applyTrans();%s'ok'" % (A.trans, "UI.gl={lv:'light'};gleApply();" if A.light else "")); pg.wait_for_timeout(1500)
    R("$('#bPlay').click()"); pg.wait_for_timeout(2000)
    cdp = ctx.new_cdp_session(pg); cdp.send('Performance.enable')
    def met():
        m = {x['name']: x['value'] for x in cdp.send('Performance.getMetrics')['metrics']}; return m.get('ScriptDuration', 0) + m.get('TaskDuration', 0) * 0, m.get('TaskDuration', 0)
    has = R("typeof UVP!=='undefined'")
    for rep in range(A.reps):
        for sc in A.scen.split(','):
            if sc == 'none': R("$('#set').hidden=true")
            else:
                R("openSettings('glass');const sh=document.querySelector('#set .sheet');sh.style.position='fixed';sh.style.left='60px';sh.style.top='%s';sh.style.width='900px';sh.style.margin='0';'ok'" % ('14px' if sc == 'top' else '420px'))
            pg.wait_for_timeout(1500)
            if has: R("Object.assign(UVP.n,{paint:0,ms:0,maxMs:0,els:0})")
            mv = None
            if sc == 'move': R("window.__mv=setInterval(()=>{const sh=document.querySelector('#set .sheet');const x=60+Math.round(40*Math.sin(performance.now()/300));sh.style.left=x+'px'},16)")
            s0, t0 = met(); w0 = pg.evaluate("performance.now()")
            fr = pg.evaluate(FRAMES, int(A.secs * 1000))
            s1, t1 = met(); w1 = pg.evaluate("performance.now()")
            if sc == 'move': R("clearInterval(window.__mv)")
            st = R("JSON.stringify(UVP.n)") if has else '-'
            wall = (w1 - w0) / 1000
            print(json.dumps({'rep': rep, 'scen': sc, 'frame_med_ms': fr['med'], 'frame_p99_ms': fr['p99'], 'frames': fr['n'], 'script_pct': round(100 * (s1 - s0) / wall, 1), 'task_pct': round(100 * (t1 - t0) / wall, 1), 'uvp': st}), flush=True)
    print('errors:', errs[:5]); b.close()
