"""Task XT-DL7: control ids part 2 (devices and their knobs, the piano roll). docs/ids.md, docs/ids-devices.txt.
Fails when a device id released in docs/ids-devices.txt can no longer be made from FXDEF, when a knob or button of an open device has no id,
or when a piano roll control has none.   python3 tools/ui-tests/taskXT_DL7.py [index.html]"""
# for: task XT-DL7 (lane H)
import sys, os, json, re
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../test-songs')); from alsong import alsong
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
IDX = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
SRC = open(IDX, encoding='utf-8').read()
REL = [l.strip() for l in open(os.path.join(HERE, '..', '..', 'docs', 'ids-devices.txt'), encoding='utf-8') if l.strip() and not l.startswith('#')]
N = [0, 0]; FAIL = []
def ok(c, m, info=''):
    N[0] += 1
    if c: N[1] += 1; print('ok   ', m, info)
    else: FAIL.append(m); print('FAIL ', m, info)
with sync_playwright() as p:
    b = p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']); pg = b.new_page(viewport={'width': 1600, 'height': 1000}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.add_init_script("localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1}))")
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(body=SRC, content_type='text/html') if r.request.url.endswith('/') else r.fulfill(status=404, body='')))
    pg.goto('https://app.test/'); pg.wait_for_function('() => window.AudioLab && window.AudioLab.version', timeout=90000); pg.wait_for_timeout(2500)
    J = lambda c: json.loads(pg.evaluate('c => JSON.stringify(AudioLab.run(c))', c))
    live = set(J('xtDevIdList()'))
    ok(all(re.match(r'^device\.[a-z][A-Za-z0-9]*\.[a-z][A-Za-z0-9]*$', i) for i in live), 'every device id is dotted camelCase', len(live))
    ok(len(REL) >= 600, 'docs/ids-devices.txt lists the released device ids', len(REL))
    gone = [i for i in REL if i not in live]
    ok(not gone, 'every released device id can still be made', gone[:10])
    miss = J("[...document.querySelectorAll('#fxin .dev[data-d=fx] [data-c^=\"fx:\"],#fxin .dev[data-d=track] [data-c^=\"fx:\"],#fxin .dev[data-d=fx] .devh>.pw,#fxin .dev[data-d=fx] .devh>.x')].filter(e=>!e.dataset.al).map(e=>e.className+' '+(e.dataset.c||''))")
    ok(not miss, 'every knob, power and remove button of the open devices has an id', miss[:8])
    n = J("document.querySelectorAll('#fxin [data-al^=\"device.\"]').length")
    ok(n >= 8, 'the open track shows device ids', n)
    # a device added now gets ids without a reload
    J("(()=>{const t=curT();const f=mkFx('delay');t.fx.push(f);renderFx();return 1})()"); pg.wait_for_timeout(200)
    d = J("[...document.querySelectorAll('#fxin .dev[data-d=fx] [data-al^=\"device.delay.\"]')].map(e=>e.dataset.al)")
    ok(len(d) >= 4, 'a new Delay gets its device ids', d[:6])
    pr = J("[...document.querySelectorAll('#pr button,#pr select')].filter(e=>!e.dataset.al).map(e=>e.id||e.className)")
    ok(not pr, 'every piano roll control has an id', pr)
    ok(J("document.querySelector('#pr [data-tool=draw]').dataset.al") == 'pianoroll.tool.draw', 'the Draw tool is pianoroll.tool.draw')
    # a button another lane adds late is tagged by itself
    J("(()=>{const b=document.createElement('button');b.className='ltmon';document.querySelector('#hdrin .hdr')?.appendChild(b);return 1})()"); pg.wait_for_timeout(300)
    ok(J("!!document.querySelector('#hdrin .hdr button.ltmon')?.dataset.al"), 'a late button of the track header is tagged by the observer')
    ok(not errs, 'no page errors', errs[:3])
print(N[1], 'of', N[0]); 
if FAIL: print('FAILED:', FAIL); sys.exit(1)
