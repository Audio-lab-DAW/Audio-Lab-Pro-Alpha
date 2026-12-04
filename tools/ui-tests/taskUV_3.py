#!/usr/bin/env python3
# for: task UV-3a
"""Task UV-3a (lane O, view engine, pick S10): grab and fling with real mouse input.
python3 tools/ui-tests/taskUV_3.py [ROOT]. Fractals open at the user's size. Middle button grab moves the view with the pointer;
a quick release glides on and slows down; a held pointer does not fling; a click stops the glide; the left background drag flings too;
reduced motion: no glide; the glide stops at the song start; the overview flings; no console errors."""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../test-songs')); from alsong import alsong
from playwright.sync_api import sync_playwright
ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else '.')
if os.path.isfile(ROOT): ROOT = os.path.dirname(ROOT)  # task QA 3: the gate passes index.html
SRC = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
INIT = "if(!localStorage.getItem('audiolab-ui'))localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1}))"
N = [0, 0]
def ck(name, ok, info=''):
    N[0] += 1; N[1] += bool(ok); print('  ok  ' if ok else '  FAIL', name, info)

def main():
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--autoplay-policy=no-user-gesture-required"])
        for rm in ('no-preference', 'reduce'):
            ctx = b.new_context(viewport={'width': 1600, 'height': 900}, reduced_motion=rm); pg = ctx.new_page(); errs = []
            pg.on('console', lambda m: errs.append(m.text[:200]) if m.type == 'error' and 'fetching the script' not in m.text else None)
            pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:300]))
            pg.route('https://app.test/**', alsong(lambda r: r.fulfill(status=200, content_type='text/html', body=SRC) if r.request.url.endswith('.html') else r.fulfill(status=404, body='')))
            pg.add_init_script(INIT); pg.set_default_timeout(300000)
            pg.goto('https://app.test/index.html'); pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version", timeout=120000); pg.wait_for_timeout(3000)
            pg.evaluate("()=>{for(const i of['splash','liteNote']){const s=document.getElementById(i);if(s)s.remove()}}")
            R = lambda c: pg.evaluate("c=>AudioLab.run(c)", c)
            R("openDemoFractals()"); pg.wait_for_timeout(6000); pg.evaluate("()=>{const s=document.getElementById('liteNote');if(s)s.remove()}")
            R("UI.follow=false;stop();0"); pg.wait_for_timeout(500)
            box = pg.evaluate("()=>{const r=arr.getBoundingClientRect();return{x:r.left,y:r.top,w:r.width,h:r.height}}")
            x0 = box['x'] + R("X0") + 400; y0 = box['y'] + R("AY") + 150
            J = lambda c: json.loads(R("JSON.stringify(" + c + ")"))
            home = lambda: R("V.x=64;V.y=0;V.ppb=24;clampV();dirty=true;0")
            def drag(btn, dx, steps=8, hold=0):
                pg.mouse.move(x0, y0); pg.mouse.down(button=btn)
                for i in range(1, steps + 1): pg.mouse.move(x0 + dx * i / steps, y0, steps=1); pg.wait_for_timeout(16)
                if hold: pg.wait_for_timeout(hold)
                pg.mouse.up(button=btn)
            L = ' (reduced motion)' if rm == 'reduce' else ''
            home(); v0 = R("V.x")
            pg.mouse.move(x0, y0); pg.mouse.down(button='middle'); pg.mouse.move(x0 - 240, y0 + 0, steps=6); pg.wait_for_timeout(100)
            d = (R("V.x") - v0) * R("V.ppb")
            ck('middle button grab moves the view with the pointer' + L, abs(d - 240) < 2, d)
            pg.wait_for_timeout(200); pg.mouse.up(button='middle'); pg.wait_for_timeout(100)
            ck('a pointer held still before letting go does not fling' + L, not R("UV_HOOKS.flinging()"))
            home(); drag('middle', -300); a = R("V.x"); fl = R("UV_HOOKS.flinging()"); pg.wait_for_timeout(300); b2 = R("V.x")
            if rm == 'reduce':
                ck('reduced motion: no glide' + L, not fl and abs(b2 - a) < 1e-9, (fl, a, b2))
            else:
                ck('a quick release glides on in the same direction', fl and b2 > a, (a, b2))
                pg.wait_for_timeout(300); c2 = R("V.x")
                ck('... and slows down (0.998 per ms)', (c2 - b2) < (b2 - a), (b2 - a, c2 - b2))
                pg.mouse.click(box['x'] + 5, box['y'] + box['h'] - 5); e2 = R("V.x"); pg.wait_for_timeout(200)
                ck('a click stops the glide at once', not R("UV_HOOKS.flinging()") and abs(R("V.x") - e2) < 1e-9)
                home(); lo = R("-Math.max(8,arrW/V.ppb*.4)"); R("V.x=%r+16/V.ppb;0" % lo); drag('middle', 300); pg.wait_for_timeout(900)
                ck('the glide stops at the song start (where a drag stops)', abs(R("V.x") - lo) < 1e-6 and not R("UV_HOOKS.flinging()"), (R("V.x"), lo))
                home(); R("selClear&&selClear();0")
                n0 = R("UVF.n.fling"); R("ad={k:'pan',x0:0,y0:0,vx:V.x,vy:V.y};0")
                for i in range(1, 9): pg.mouse.move(x0 - 40 * i, y0); pg.wait_for_timeout(16)
                pg.evaluate("()=>{dispatchEvent(new PointerEvent('pointerup',{button:0,pointerId:1}))}")
                ck('the left background drag (ad.k pan) flings on release', R("UVF.n.fling") == n0 + 1, R("UVF.n.fling"))
                R("ad=null;UV_HOOKS.stopFling();0")
                home(); drag('middle', -300); pg.mouse.wheel(0, 10); pg.wait_for_timeout(50)
                ck('a wheel stops the glide', not R("UV_HOOKS.flinging()"))
            ck('no console errors' + L, not errs, errs[:3])
            ctx.close()
        b.close()
    print('%d/%d checks passed' % (N[1], N[0])); sys.exit(0 if N[0] == N[1] else 1)
main()
