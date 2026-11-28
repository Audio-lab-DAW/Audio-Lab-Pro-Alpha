"""Task AB2b: today's arrangement, piano roll, transport, browser, mixer, Settings and a track menu, for the Interface section ("now" tiles).
    python3 tools/about-lab/ab2d/shoot_now.py [index.html] -> shots/now_*.png"""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../test-songs')); from alsong import alsong
from playwright.sync_api import sync_playwright
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, 'shots'); os.makedirs(OUT, exist_ok=True)
src = open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(H, '..', '..', '..', 'index.html'), encoding='utf-8').read()
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': 1600, 'height': 900}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(status=200, content_type='text/html', body=src.encode()) if r.request.url.endswith('.html') else r.fulfill(status=404, body=b'')))
    pg.add_init_script("localStorage.setItem('audiolab-ui',JSON.stringify(%s))" % json.dumps({'splash': False, 'lat3': 1, 'lite': False, 'liteMan': False}))
    pg.goto('https://app.test/index.html'); pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version", timeout=90000); pg.wait_for_timeout(4000)
    R = lambda c: pg.evaluate("c=>window.AudioLab.run(c)", c)
    R("(()=>{try{wsClose()}catch(e){}UI.lite=false;UI.liteMan=false;applyLite();const n=document.getElementById('liteNote');if(n)n.remove();return 1})()"); pg.wait_for_timeout(800)
    rect = lambda s: pg.evaluate("s=>{const e=document.querySelector(s);if(!e)return null;const r=e.getBoundingClientRect();return {x:r.x,y:r.y,width:r.width,height:r.height}}", s)
    pg.screenshot(path=OUT + '/now_full.png')
    r = rect('#tr'); pg.screenshot(path=OUT + '/now_transport.png', clip={'x': 0, 'y': r['y'], 'width': 1600, 'height': r['height'] + 4})
    r = rect('#arr'); pg.screenshot(path=OUT + '/now_arr.png', clip={'x': 0, 'y': r['y'], 'width': 1600, 'height': min(r['height'], 520)})
    R("(()=>{const t=S.tracks.find(t=>t.clips&&t.clips.some(c=>c.notes&&c.notes.length))||S.tracks[1];openPR(t,t.clips.find(c=>c.notes&&c.notes.length)||t.clips[0]);return 1})()"); pg.wait_for_timeout(900)
    pg.screenshot(path=OUT + '/now_pr.png'); pg.keyboard.press('Escape'); pg.wait_for_timeout(400)
    R("(()=>{openBrowser();return 1})()"); pg.wait_for_timeout(900); pg.screenshot(path=OUT + '/now_browser.png'); pg.keyboard.press('Escape'); pg.wait_for_timeout(400)
    R("openMixer()"); pg.wait_for_timeout(1500); pg.screenshot(path=OUT + '/now_mixer.png')
    R("(()=>{document.querySelectorAll('.fwin .x,.fwin [data-close]').forEach(e=>e.click());return 1})()"); pg.wait_for_timeout(300)
    R("openSettings()"); pg.wait_for_timeout(900); pg.screenshot(path=OUT + '/now_settings.png'); pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    R("(()=>{const t=S.tracks[1];trackMenu(500,300,t,4);return 1})()"); pg.wait_for_timeout(500); pg.screenshot(path=OUT + '/now_menu.png')
    print('errors', errs[:3]); b.close()
