"""Task SM: stills of the Settings mark (idle, hover, open, close) at the user's size (2194 x 1139 CSS px at 1.75x), dark theme and a light theme.
   python3 tools/design-lab/sm/stills.py [index.html] [out dir]   (writes sm_<theme>_<state>.png: the bar's left end, and _full for the window)"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from smboot import boot
from playwright.sync_api import sync_playwright
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'; OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'stills'); os.makedirs(OUT, exist_ok=True)
src = open(F, encoding='utf-8').read()
with sync_playwright() as p:
    for th in ['orbit', 'chart']:  # dark (Orbit night) and Light (Chart paper)
        b, pg, logs, R = boot(p, src)
        if th != 'orbit': R("tmApply('%s')" % th); pg.wait_for_timeout(400)
        R("SM_HOOKS.hold(1);SM_HOOKS.setPhi(23)")
        r = pg.evaluate("()=>{const t=document.getElementById('tr').getBoundingClientRect();return [t.x,t.y,t.height]}")
        clip = {'x': 0, 'y': r[1] - 14, 'width': 260, 'height': r[2] + 28}
        lb = pg.evaluate("()=>{const r=document.getElementById('bLogo').getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]}")
        def shot(n, full=False):
            pg.screenshot(path=os.path.join(OUT, 'sm_%s_%s.png' % (th, n)), clip=clip)
            if full: pg.screenshot(path=os.path.join(OUT, 'sm_%s_%s_full.jpg' % (th, n)), type='jpeg', quality=82)
        pg.mouse.move(600, 500); pg.wait_for_timeout(300); shot('idle', True)
        pg.mouse.move(lb[0], lb[1]); pg.wait_for_timeout(700); shot('hover')
        pg.mouse.down(); pg.wait_for_timeout(100); shot('press'); pg.mouse.up()
        pg.wait_for_timeout(500); shot('open', True)
        R("SM_HOOKS.setPhi(61)"); pg.wait_for_timeout(100); shot('open2')
        pg.keyboard.press('Escape'); pg.mouse.move(600, 500); pg.wait_for_timeout(90); shot('closing')
        pg.wait_for_timeout(1200); shot('closed')
        print(th, logs[:4]); b.close()
