# for: task SND-18b
"""Task SND-18b: Growl with Hi-Fi on renders at 4x with ADAA drive and fold: fewer aliases, level close, finite. python3 tools/ui-tests/taskSND_18b.py [index.html]"""
import sys, os, json
import numpy as np
import sys as _ws_sys, os as _ws_os; _ws_sys.path.insert(0, _ws_os.path.join(_ws_os.path.dirname(_ws_os.path.abspath(__file__)), '../test-songs')); from alsong import alsong
from playwright.sync_api import sync_playwright
IDX = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
SRC = open(IDX, encoding='utf-8').read(); N = [0, 0]; FAIL = []
def ok(c, m, info=''):
    N[0] += 1
    if c: N[1] += 1; print('ok   ', m, info if info != '' else '')
    else: FAIL.append(m); print('FAIL ', m, info)
INIT = "if(!sessionStorage.getItem('snd18b')){sessionStorage.setItem('snd18b','1');localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1}))}"
with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']); pg = b.new_page(viewport={'width': 1400, 'height': 900}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.add_init_script(INIT)
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(body=SRC, content_type='text/html') if r.request.url.endswith('/') else r.fulfill(status=404, body='')))
    pg.goto('https://app.test/'); pg.wait_for_function('() => window.AudioLab && window.AudioLab.version', timeout=90000); pg.wait_for_timeout(2000)
    def render(hq, over, f0=3137):
        return pg.evaluate("""([hq,over,f0])=>{const R=AudioLab.run('grwRender'),P=AudioLab.run('grwPar')({fm:0,mfm:0,depth:0,sub:0,wide:0,squash:0,mouth:100,q:3,drive:80,fold:60,tone:18000,va:50,vb:50,...over});delete P.gain;
          const d=R(P,f0,2,65536,120,hq);return Array.from(d[0].subarray(20000,20000+65536>d[0].length?d[0].length:20000+32768))}""", [hq, over, f0])
    def alias(y, f0=3137):
        y = np.array(y); n = len(y); S = np.abs(np.fft.rfft(y * np.hanning(n))) ** 2
        fr = np.arange(len(S)) * 65536 / n; h = np.round(fr / f0) * f0; near = np.abs(fr - h) < 40
        return 10 * np.log10(S[~near & (fr > 200)].sum() / S[near].sum() + 1e-30), 10 * np.log10(np.mean(y ** 2) + 1e-30)
    a0, l0 = alias(render(0, {})); a1, l1 = alias(render(1, {}))
    ok(a1 < a0 - 6, 'Hi-Fi lowers the alias energy of drive and fold by 6 dB or more', (round(a0, 1), round(a1, 1)))
    ok(abs(l1 - l0) < 3, 'level close with Hi-Fi on and off (dB)', (round(l0, 1), round(l1, 1)))
    for k, o in [('fold only', {'drive': 0, 'fold': 80}), ('crush', {'crush': 50}), ('wide', {'wide': 60, 'det': 20}), ('squeal', {'sq': 60, 'scr': 50})]:
        y = np.array(render(1, o)); ok(np.isfinite(y).all() and np.abs(y).max() < 2 and np.abs(y).max() > .01, k + ' finite, bounded, not silent', float(np.abs(y).max()))
    ok(not errs, 'no page errors', errs)
    b.close()
print('%d of %d' % (N[1], N[0]))
sys.exit(0 if N[1] == N[0] else 1)
