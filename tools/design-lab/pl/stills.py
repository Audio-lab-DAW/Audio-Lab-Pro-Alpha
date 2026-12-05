"""Task PL: stills at the user's size (2194 x 1139 CSS px at 1.75x), dark (Orbit night) and Light (Chart paper): the open Settings mark (and an eclipse in it),
an eclipse in the splash drawing (W1), About with an eclipse.   python3 tools/design-lab/pl/stills.py [index.html] [out dir]"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../sm')); from smboot import boot
from playwright.sync_api import sync_playwright
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'; OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'stills'); os.makedirs(OUT, exist_ok=True)
src = open(F, encoding='utf-8').read(); PH = 121.5  # the inner moon just off the line from the sun to the middle moon: umbra and penumbra on the middle moon
with sync_playwright() as p:
    for th in ['orbit', 'chart']:
        b, pg, logs, R = boot(p, src)
        if th != 'orbit': R("tmApply('%s')" % th); pg.wait_for_timeout(400)
        R("document.hasFocus=()=>true;SM_HOOKS.hold(1);SM_HOOKS.setPhi(23)")
        r = pg.evaluate("()=>{const t=document.getElementById('tr').getBoundingClientRect();return [t.x,t.y,t.height]}")
        clip = {'x': 0, 'y': r[1] - 6, 'width': 120, 'height': r[2] + 12}
        R("SM_HOOKS.toggle()"); pg.wait_for_timeout(900); pg.screenshot(path=os.path.join(OUT, 'pl_%s_mark_open.png' % th), clip=clip)
        pg.screenshot(path=os.path.join(OUT, 'pl_%s_mark_open_full.jpg' % th), type='jpeg', quality=80)
        R("SM_HOOKS.setPhi(%r)" % PH); pg.wait_for_timeout(200); pg.screenshot(path=os.path.join(OUT, 'pl_%s_mark_eclipse.png' % th), clip=clip)
        R("SM_HOOKS.toggle()"); pg.wait_for_timeout(1500)
        # the splash drawing at the eclipse, full window
        R("SPLBG.retheme();(()=>{const cv=document.createElement('canvas');cv.id='plSt';cv.style.cssText='position:fixed;inset:0;width:100vw;height:100vh;z-index:99999;background:'+SPLBG.PAL.fw1.bg;"
          "document.body.appendChild(cv);const w=innerWidth,h=innerHeight,d=devicePixelRatio;cv.width=w*d;cv.height=h*d;const g=cv.getContext('2d');g.setTransform(d,0,0,d,0,0);SPLBG.FN.fw1(g,w,h,%r/15,SPLBG.PAL.fw1,{dpr:d,prog:1})})()" % PH)
        pg.wait_for_timeout(200); pg.screenshot(path=os.path.join(OUT, 'pl_%s_splash_eclipse.png' % th)); R("document.getElementById('plSt').remove()")
        # About at the eclipse
        R("showAbout()"); pg.wait_for_timeout(1500)
        R("FBMK.blur=true;FBMK.ph=%r;for(const e of FBMK.e)e.ph=null;fbmKick()" % PH); pg.wait_for_timeout(400)
        pg.screenshot(path=os.path.join(OUT, 'pl_%s_about_eclipse.png' % th))
        print(th, logs[:4]); b.close()
