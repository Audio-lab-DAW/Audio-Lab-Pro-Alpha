"""Task AB2: a quick look at the About window's Design page (not a gate test). Dark and Light screenshots, counters, ids, no errors.
    python3 tools/about-lab/ab2d/check.py [index.html] [out dir]"""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../test-songs')); from alsong import alsong
from playwright.sync_api import sync_playwright
H = os.path.dirname(os.path.abspath(__file__))
IDX = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(H, '..', '..', '..', 'index.html'))
OUT = os.path.abspath(sys.argv[2] if len(sys.argv) > 2 else os.path.join(H, 'out', 'check')); os.makedirs(OUT, exist_ok=True)
SRC = open(IDX, encoding='utf-8').read()
with sync_playwright() as p:
    b = p.chromium.launch(); ctx = b.new_context(viewport={'width': 1254, 'height': 651}, device_scale_factor=1.75)
    ctx.route('https://app.test/**', alsong(lambda r: r.fulfill(body=SRC, content_type='text/html') if r.request.url.endswith('/') else r.fulfill(status=404, body='')))
    pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:300])); pg.on('console', lambda m: errs.append(m.text[:300]) if m.type == 'error' and '404' not in m.text else None)
    R = lambda c: pg.evaluate('c=>AudioLab.run(c)', c); J = lambda c: json.loads(R('JSON.stringify(' + c + ')'))
    pg.goto('https://app.test/'); pg.wait_for_function('()=>window.AudioLab&&window.AudioLab.version', timeout=120000); pg.wait_for_timeout(2500)
    R("(typeof wsClose==='function'&&WS&&WS.on)?wsClose():0")
    print('before open', J('AB2D.n'))
    R('showAbout()'); pg.wait_for_timeout(800)
    print('tabs', J("[...document.querySelectorAll('.ab2dTabs button')].map(b=>b.id+':'+b.getAttribute('aria-selected'))"), 'n', J('AB2D.n'))
    pg.screenshot(path=OUT + '/about.png')
    pg.click('#ab2dTabD'); pg.wait_for_timeout(900)
    print('after design', J('AB2D.n'), 'running bg', J('AB1.running()'), 'tiles', J("document.querySelectorAll('.ab2dT').length"), 'circles+lines', J("document.querySelectorAll('.ab2dSv path').length"))
    pg.screenshot(path=OUT + '/design-dark.png')
    el = pg.query_selector('#splash'); h = J("document.getElementById('splash').scrollHeight")
    pg.evaluate("document.getElementById('splash').scrollTop=520"); pg.wait_for_timeout(300); pg.screenshot(path=OUT + '/design-dark-2.png')
    pg.evaluate("document.getElementById('splash').scrollTop=0"); pg.click('#ab2dLight'); pg.wait_for_timeout(300); pg.screenshot(path=OUT + '/design-light.png')
    pg.evaluate("document.getElementById('splash').scrollTop=99999"); pg.wait_for_timeout(300); pg.screenshot(path=OUT + '/design-light-end.png')
    pg.click('#ab2dTabA'); pg.wait_for_timeout(500); print('back', J('AB1.running()||AB1.state().st'), 'tree draws', J('AB2D.n'))
    pg.set_viewport_size({'width': 420, 'height': 800}); pg.click('#ab2dTabD'); pg.wait_for_timeout(500)
    print('narrow sideways', J("(()=>{const e=document.getElementById('splash');return e.scrollWidth-e.clientWidth})()")); pg.screenshot(path=OUT + '/narrow.png')
    pg.keyboard.press('Escape'); pg.wait_for_timeout(600); print('closed', J('!AB2D.state()'), J("!!document.getElementById('ab2dP')"))
    print('errors', errs)
