"""Task AB2b: screenshots of the real old builds (git tags) and today's, for the About Design tab's Interface section.
    python3 tools/about-lab/ab2d/shoot_old.py [tags...]   -> shots/<tag>.png (1280 x 720, arrangement view as the build opens)"""
import sys, os, subprocess
from playwright.sync_api import sync_playwright
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(H, '..', '..', '..')); OUT = os.path.join(H, 'shots'); os.makedirs(OUT, exist_ok=True)
tags = sys.argv[1:] or ['v0.115.0', 'v0.130.0', 'v0.140.0', 'v0.158.0', 'v0.270.0', 'HEAD']
with sync_playwright() as p:
    b = p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required', '--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
    for t in tags:
        src = subprocess.check_output(['git', 'show', t + ':index.html'], cwd=ROOT)
        pg = b.new_page(viewport={'width': 1280, 'height': 720}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:120]))
        pg.route('https://app.test/**', lambda r: r.fulfill(status=200, content_type='text/html', body=src) if r.request.url.endswith('.html') else r.fulfill(status=404, body=b''))
        pg.add_init_script("try{localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1}))}catch(e){}")
        pg.goto('https://app.test/index.html'); pg.wait_for_timeout(7000)
        pg.screenshot(path=os.path.join(OUT, t.replace('HEAD', 'now') + '.png')); print(t, errs[:2]); pg.close()
    b.close()
