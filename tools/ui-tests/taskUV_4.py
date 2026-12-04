#!/usr/bin/env python3
# for: task UV-3b
"""Task UV-3b (lane O, view engine, pick S11): coalesced points in the piano roll's freehand drawing, predicted point hook.
python3 tools/ui-tests/taskUV_4.py [ROOT]. A real mouse press starts the stroke; one pointermove carrying 16 coalesced points
(a fast stroke as the browser delivers it) must paint every step; with UVC.on=false only the frame's last point counts.
The erase tool removes every note the stroke crossed; UV_HOOKS.ahead gives the predicted point; no console errors."""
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

MOVE = """([pts,buttons])=>{const ev=pts.map(p=>new PointerEvent('pointermove',{clientX:p[0],clientY:p[1],buttons,pointerId:1,pointerType:'mouse',isPrimary:true}));
  const last=ev[ev.length-1];prc.dispatchEvent(new PointerEvent('pointermove',{clientX:last.clientX,clientY:last.clientY,buttons,pointerId:1,pointerType:'mouse',isPrimary:true,bubbles:true,coalescedEvents:ev}));return 0}"""

def main():
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--autoplay-policy=no-user-gesture-required"])
        ctx = b.new_context(viewport={'width': 1600, 'height': 900}); pg = ctx.new_page(); errs = []
        pg.on('console', lambda m: errs.append(m.text[:200]) if m.type == 'error' and 'fetching the script' not in m.text else None)
        pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:300]))
        pg.route('https://app.test/**', alsong(lambda r: r.fulfill(status=200, content_type='text/html', body=SRC) if r.request.url.endswith('.html') else r.fulfill(status=404, body='')))
        pg.add_init_script(INIT); pg.set_default_timeout(300000)
        pg.goto('https://app.test/index.html'); pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version", timeout=120000); pg.wait_for_timeout(3000)
        pg.evaluate("()=>{for(const i of['splash','liteNote']){const s=document.getElementById(i);if(s)s.remove()}}")
        R = lambda c: pg.evaluate("c=>AudioLab.run(c)", c)
        J = lambda c: json.loads(R("JSON.stringify(" + c + ")"))
        R("openDemoFractals()"); pg.wait_for_timeout(6000); pg.evaluate("()=>{const s=document.getElementById('liteNote');if(s)s.remove()}")
        R("UI.follow=false;stop();0")
        R("(()=>{const t=S.tracks.find(t=>t.kind==='inst'&&t.clips.some(c=>c.notes));const c=t.clips.find(c=>c.notes);c.notes=[];openPR(t,c);window._uvc=c;return 0})()")
        pg.wait_for_timeout(800)
        R("PR.ppb=60;PR.x=window._uvc.off;PR.snap=.25;PR.tool='paint';dirty=true;0"); pg.wait_for_timeout(300)
        geo = J("(()=>{const r=prc.getBoundingClientRect(),z=ZOOM,p=60;PR.y=clamp((127-p)*PR.rh-(prc.clientHeight-VELH-PRUL)/2,0,1e6);return{l:r.left,t:r.top,z,kw:KEYW,ppb:PR.ppb,px:PR.x,y:py(p)+PR.rh/2}})()")
        bx = lambda beat: geo['l'] + (geo['kw'] + (beat - geo['px'] + .1) * geo['ppb']) * geo['z']
        y = geo['t'] + geo['y'] * geo['z']
        def stroke(on, tool='paint'):
            R("UVC.on=%s;PR.tool='%s';0" % ('true' if on else 'false', tool))
            pg.mouse.move(bx(0), y); pg.mouse.down()
            pts = [[bx(i * .25), y] for i in range(1, 17)]
            pg.evaluate(MOVE, [pts, 1]); pg.wait_for_timeout(50); pg.mouse.up(); pg.wait_for_timeout(100)
        stroke(False); n_off = R("new Set(window._uvc.notes.map(n=>n.s)).size")
        ck('without coalesced points a fast stroke paints only its ends', n_off == 2, n_off)
        R("window._uvc.notes=[];0"); n0 = R("UVC.n.pts")
        stroke(True); n_on = R("new Set(window._uvc.notes.map(n=>n.s)).size")
        ck('with coalesced points every step of the stroke is painted (17)', n_on == 17, n_on)
        ck('... the in-between points went through lane A\'s handler', R("UVC.n.pts") - n0 == 15, R("UVC.n.pts") - n0)
        ck('... one note per step, no doubles', R("window._uvc.notes.length") == R("new Set(window._uvc.notes.map(n=>n.s+'/'+n.p)).size"))
        stroke(True, 'delete'); left = R("window._uvc.notes.filter(n=>n.p===%s).length" % R("pAt(%r)" % geo['y']))
        ck('the erase tool removes every note the fast stroke crossed', left == 0, left)
        R("PR.tool='draw';0")
        a = J("UV_HOOKS.ahead(new PointerEvent('pointermove',{clientX:10,clientY:20,predictedEvents:[new PointerEvent('pointermove',{clientX:14,clientY:22})]}))")
        ck('UV_HOOKS.ahead gives the predicted point', a == {'clientX': 14, 'clientY': 22, 'predicted': True}, a)
        a = J("UV_HOOKS.ahead(new PointerEvent('pointermove',{clientX:10,clientY:20}))")
        ck('... or the event itself when nothing is predicted', a == {'clientX': 10, 'clientY': 20, 'predicted': False}, a)
        ck('not replaying outside a stroke', R("UV_HOOKS.replaying()") is False)
        ck('no console errors', not errs, errs[:3])
        b.close()
    print('taskUV_4: %d/%d' % (N[1], N[0])); sys.exit(0 if N[0] == N[1] else 1)

main()
