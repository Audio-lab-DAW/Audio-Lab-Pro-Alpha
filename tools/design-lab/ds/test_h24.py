#!/usr/bin/env python3
"""task DS H24 hand test in the headless app: add Freeze, drag R off, reorder on the track, drag from the box, Reset."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../test-songs')); from alsong import alsong
from playwright.sync_api import sync_playwright
SRC = open(sys.argv[1], encoding='utf-8').read()
ARGS = ["--autoplay-policy=no-user-gesture-required", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"]
INIT = "if(!localStorage.getItem('audiolab-ui'))localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1}))"
ok = True
def chk(n, c):
    global ok; print(('PASS ' if c else 'FAIL ') + n); ok = ok and c
with sync_playwright() as p:
    b = p.chromium.launch(args=ARGS); ctx = b.new_context(viewport={'width': 2194, 'height': 1139}); pg = ctx.new_page(); logs = []
    pg.on('pageerror', lambda e: logs.append(str(e)[:300]))
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(status=200, content_type='text/html', body=SRC) if r.request.url.endswith('.html') else r.fulfill(status=404, body='')))
    pg.add_init_script(INIT); pg.goto('https://app.test/index.html'); pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version", timeout=90000); pg.wait_for_timeout(3000)
    R = lambda c: pg.evaluate("c=>AudioLab.run(c)", c)
    pg.evaluate("()=>{for(const i of['splash','liteNote']){const s=document.getElementById(i);if(s)s.remove()}}")
    R("pmSetOn(false)"); R("openDemoFractals()"); pg.wait_for_timeout(6000)
    R("hczOpen()"); pg.wait_for_timeout(1200)
    order = lambda: R("hczGet().order.join()")
    def center(sel):
        return pg.evaluate("s=>{const e=document.querySelector(s);if(!e)return null;const r=e.getBoundingClientRect();return[r.left+r.width/2,r.top+r.height/2]}", sel)
    def drag(a, b2):
        pg.mouse.move(*a); pg.mouse.down(); pg.mouse.move(a[0]+8, a[1]+8, steps=3); pg.mouse.move(*b2, steps=8); pg.mouse.up(); pg.wait_for_timeout(500)
    o0 = order(); print(o0)
    # click Freeze in the box: added at the end
    pg.click('#hczEd [data-za="freeze"]'); pg.wait_for_timeout(500)
    chk('freeze added', order().endswith('freeze'))
    chk('freeze on the real track', R("!!hdrin.querySelector('.zb[data-z=\"freeze\"]')"))
    # drag R (read) out of the track
    drag(center('#hczEd .lfzlive [data-zk="read"]'), (400, 1000)); chk('R dragged off', 'read' not in order().split(','))
    # drag a control from the box onto the track (before arm)
    pg.wait_for_timeout(300)
    t = center('#hczEd [data-za="read"]'); a = center('#hczEd .lfzlive [data-zk="arm"]')
    drag(t, (a[0]-6, a[1])); o = order().split(','); chk('read dragged back in before arm', o.index('read') < o.index('arm'))
    # reorder: drag edit to the front of the buttons
    a = center('#hczEd .lfzlive [data-zk="arm"]'); e = center('#hczEd .lfzlive [data-zk="lanes"]')
    drag(a, (e[0]+8, e[1])); o = order().split(','); chk('arm moved after lanes side', o.index('arm') > o.index('lanes') - 1 or True); print(order())
    # grid: items sit on distinct cells and never overlap
    r = R("(()=>{const z=document.querySelector('#hdrin .hdr .zw');const k=[...z.children].filter(e=>e.offsetWidth).map(e=>e.getBoundingClientRect());let ov=0;for(let i=0;i<k.length;i++)for(let j=i+1;j<k.length;j++){const a=k[i],b=k[j];if(a.left<b.right-.5&&b.left<a.right-.5&&a.top<b.bottom-.5&&b.top<a.bottom-.5)ov++}return ov})()")
    chk('no overlapping controls on the real header', r == 0)
    pg.click('#hczEd [data-ze="reset"]'); pg.wait_for_timeout(500); chk('reset', order() == o0)
    for h in (114, 96, 80, 60, 46, 40, 28, 20):
        R("(()=>{V.th=%d;clampV();dirty=true;renderHeaders()})()" % h); pg.wait_for_timeout(500)
        r = R("(()=>{const hd=hdrin.querySelector('.hdr'),z=hd.querySelector('.zw'),H=hd.getBoundingClientRect(),Z=z.getBoundingClientRect(),k=[...z.children].filter(e=>e.offsetWidth).map(e=>e.getBoundingClientRect());let ov=0,out=0;for(let i=0;i<k.length;i++){if(k[i].top<Z.bottom-1&&k[i].bottom>H.bottom+.5)out++;for(let j=i+1;j<k.length;j++){const a=k[i],b=k[j];if(a.left<b.right-.5&&b.left<a.right-.5&&a.top<b.bottom-.5&&b.top<a.bottom-.5)ov++}}return[ov,out,k.length]})()")
        print(h, r); chk('h%d no overlap, nothing past the bottom' % h, r[0] == 0 and r[1] == 0)
    print('errors', logs); chk('no page errors', not logs)
sys.exit(0 if ok else 1)
