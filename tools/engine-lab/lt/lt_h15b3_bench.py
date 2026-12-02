"""task LT H15 B3: style updates and layouts a second while the song plays, mixer closed then open (CDP Performance metrics).
Measured in the cloud (software GPU): the shape, not the Mac's numbers.
  python3 tools/engine-lab/lt/lt_h15b3_bench.py [index.html] [--secs 6] [--w 1920 --h 1080] [--fast: no frame-rate cap]"""
import sys, os, json, argparse
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'test-songs'))
from alsong import alsong
from playwright.sync_api import sync_playwright
ap = argparse.ArgumentParser(); ap.add_argument('index', nargs='?', default='index.html'); ap.add_argument('--secs', type=float, default=6); ap.add_argument('--w', type=int, default=1920); ap.add_argument('--h', type=int, default=1080); ap.add_argument('--fast', action='store_true')
a = ap.parse_args(); src = open(a.index, encoding='utf-8').read()
def handle(route):
    u = route.request.url
    if u.endswith('/') or u.endswith('index.html'): route.fulfill(body=src, content_type='text/html')
    else: route.fulfill(status=404, body='')
K = ('RecalcStyleCount', 'LayoutCount', 'RecalcStyleDuration', 'LayoutDuration', 'ScriptDuration')
FR = "(()=>{let n=0;const t0=performance.now()-%d;for(let k=0;k<LTP_N;k++)if(LTP.T[k]&&LTP.T[k]>=t0)n++;return n})()"
with sync_playwright() as pw:
    br = pw.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'] + (['--disable-gpu-vsync', '--disable-frame-rate-limit'] if a.fast else []))
    ctx = br.new_context(viewport={'width': a.w, 'height': a.h}); pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.route('https://app.test/**', alsong(handle)); pg.goto('https://app.test/')
    pg.wait_for_function('() => window.AudioLab && window.AudioLab.version', timeout=90000); pg.wait_for_timeout(3000)
    R = lambda c: pg.evaluate('c => AudioLab.run(c)', c)
    print(R("(()=>{for(const m of document.querySelectorAll('.modal,#ws,#wsStart'))if(!m.hidden&&m.id!=='set')m.hidden=true;return VERSION+' '+S.tracks.length+' tracks'})()"))
    R("window.__mc=0;new MutationObserver(l=>{for(const r of l)if(r.target.tagName==='B')__mc++}).observe(hdrin,{attributes:true,subtree:true,attributeFilter:['style']});0")
    cdp = ctx.new_cdp_session(pg); cdp.send('Performance.enable')
    M = lambda: {m['name']: m['value'] for m in cdp.send('Performance.getMetrics')['metrics']}
    R("try{ensureCtx();ctx.resume();if(!play.on)start()}catch(e){};0"); pg.wait_for_timeout(2500)
    for lab in ('closed', 'open'):
        if lab == 'open': R("openMixer();0"); pg.wait_for_timeout(2500)
        R("__mc=0;0"); m0 = M(); pg.wait_for_timeout(int(a.secs * 1000)); m1 = M(); fr = R(FR % (a.secs * 1000))
        o = {'frames_s': round(fr / a.secs, 1), 'meter_writes_s': round(R("__mc") / a.secs, 1)}
        for k in K: o[k + ('_ms_s' if 'Duration' in k else '_s')] = round((m1[k] - m0[k]) * (1000 if 'Duration' in k else 1) / a.secs, 1)
        print(lab, json.dumps(o))
    print('LTB3', R("typeof LTB3==='object'?JSON.stringify(LTB3):'-'"))
    R("try{stop()}catch(e){};0"); br.close()
print('errors', errs[:3])
