# for: task SND-16b
"""Task SND-16b: the Grid's Fold and Drive follow their curve past full scale and alias less. python3 tools/ui-tests/taskSND_16b.py [index.html]"""
import sys, os, json
import sys as _ws_sys, os as _ws_os; _ws_sys.path.insert(0, _ws_os.path.join(_ws_os.path.dirname(_ws_os.path.abspath(__file__)), '../test-songs')); from alsong import alsong
from playwright.sync_api import sync_playwright
IDX = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
SRC = open(IDX, encoding='utf-8').read(); N = [0, 0]; FAIL = []
def ok(c, m, info=''):
    N[0] += 1
    if c: N[1] += 1; print('ok   ', m, info if info != '' else '')
    else: FAIL.append(m); print('FAIL ', m, info)
INIT = "if(!sessionStorage.getItem('snd16b')){sessionStorage.setItem('snd16b','1');localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1}))}"
with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']); pg = b.new_page(viewport={'width': 1400, 'height': 900}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.add_init_script(INIT)
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(body=SRC, content_type='text/html') if r.request.url.endswith('/') else r.fulfill(status=404, body='')))
    pg.goto('https://app.test/'); pg.wait_for_function('() => window.AudioLab && window.AudioLab.version', timeout=90000); pg.wait_for_timeout(2000)
    J = lambda c: json.loads(pg.evaluate('c => AudioLab.run(c)', 'JSON.stringify(' + c + ')'))
    r = pg.evaluate("""async()=>{const run=async(type,amt,hq,amp)=>{const sr=48000,n=24000,c=new OfflineAudioContext(1,n,sr),o=c.createOscillator();o.frequency.value=3137;const g=c.createGain();g.gain.value=amp;o.connect(g);
      const X=AudioLab.run("gridPlay2")(c,{q:hq?'clean':'classic'},c.destination,60,0,.5,1,{},{type,id:'m',p:type==='fold'?{amt}:{drive:amt}},261,.5);
      g.connect(X.in[0].node);X.out[0].connect(c.destination);o.start(0);const b=await c.startRendering();return Array.from(b.getChannelData(0))};
      const out={};for(const [t,a] of [['fold',50],['drive',50]]){for(const amp of [.2,.9,1.8]){const y=await run(t,a,1,amp);let pk=0,fin=true;for(const v of y){if(!isFinite(v))fin=false;pk=Math.max(pk,Math.abs(v))}out[t+amp]={pk,fin}}}return out}""")
    for k, v in r.items(): ok(v['fin'] and 0.05 < v['pk'] < 1.35, k + ' finite and bounded', v)
    ok(abs(r['drive1.8']['pk'] - 1) < .25 and r['drive0.2']['pk'] > .3, 'Drive: loud input saturates at full scale, quiet input is shaped', (r['drive1.8'], r['drive0.2']))
    ok(not errs, 'no page errors', errs)
    b.close()
print('%d of %d' % (N[1], N[0]))
sys.exit(0 if N[1] == N[0] else 1)
