"""Task AB2b: the real splash (and start screen) of old builds and today's, for the Design tab's splash row.
    python3 tools/about-lab/ab2d/shoot_splash.py [tags...] -> shots/splash_<tag>.png, shots/start_now.png"""
import sys, os, subprocess
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../test-songs')); from alsong import alsong
from playwright.sync_api import sync_playwright
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(H, '..', '..', '..')); OUT = os.path.join(H, 'shots')
tags = sys.argv[1:] or ['v0.115.0', 'v0.130.0', 'v0.158.0', 'v0.270.0', 'HEAD']
with sync_playwright() as p:
    b = p.chromium.launch()
    for t in tags:
        src = subprocess.check_output(['git', 'show', t + ':index.html'], cwd=ROOT)
        pg = b.new_page(viewport={'width': 1280, 'height': 720})
        pg.route('https://app.test/**', alsong(lambda r: r.fulfill(status=200, content_type='text/html', body=src) if r.request.url.endswith('.html') else r.fulfill(status=404, body=b'')))
        pg.goto('https://app.test/index.html'); pg.wait_for_timeout(1500); pg.screenshot(path=os.path.join(OUT, 'splash_' + t.replace('HEAD', 'now') + '.png'))
        if t == 'HEAD':
            pg.wait_for_timeout(9000); pg.screenshot(path=os.path.join(OUT, 'start_now.png'))
        pg.close()
    b.close()
