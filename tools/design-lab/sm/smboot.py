"""Task SM: shared boot for the stills and the test (the user's size, 2194 x 1139 CSS px at 1.75x)."""
import os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../test-songs')); from alsong import alsong
ARGS = ["--autoplay-policy=no-user-gesture-required", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"]
INIT = "if(!sessionStorage.getItem('smi')){sessionStorage.setItem('smi','1');localStorage.setItem('audiolab-ui',JSON.stringify(Object.assign({splash:false,lat3:1},window.__smUI||{})))}"
def boot(p, src, w=2194, h=1139, dsf=1.75, reduce=False, ui=None):
    b = p.chromium.launch(args=ARGS)
    ctx = b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=dsf, reduced_motion='reduce' if reduce else 'no-preference'); pg = ctx.new_page(); logs = []
    def con(m):
        if (m.type == 'error' and 'fetching the script' not in m.text): logs.append(m.type + ': ' + m.text[:200])
    pg.on('console', con); pg.on('pageerror', lambda e: logs.append('pageerror: ' + str(e)[:300]))
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(status=200, content_type='text/html', body=src) if r.request.url.endswith('.html') else r.fulfill(status=404, body='')))
    pg.add_init_script(('window.__smUI=%s;' % json.dumps(ui or {})) + INIT)
    pg.goto('https://app.test/index.html'); pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version", timeout=120000); pg.wait_for_timeout(3000)
    pg.evaluate("()=>{for(const i of['splash','liteNote','wsS']){const s=document.getElementById(i);if(s)s.remove()}}")
    R = lambda c: pg.evaluate("c=>AudioLab.run(c)", c)
    R("if(UI.lite){UI.lite=false;applyLite()}")  # Light mode may switch itself on in a slow test browser: the stills and checks want it off
    return b, pg, logs, R
