#!/usr/bin/env python3
# for: task H31
"""Task H31 step 6 (lane U, task UF8): Settings > Appearance > Layout, Track controls: Customise opens the same editor, and Meter side and
   Colour strip set the same saved layout as the editor (both ways). Screenshots dark and Light at 2194x1139 at 1.75x.
   python3 tools/ui-tests/taskH31_6.py [index.html] [out dir]"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../test-songs')); from alsong import alsong
from playwright.sync_api import sync_playwright
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
OUT = sys.argv[2] if len(sys.argv) > 2 else '.'
os.makedirs(OUT, exist_ok=True)
SRC = open(F, encoding='utf-8').read()
FAIL = []
def ok(c, m, d=''):
    print(('ok   ' if c else 'FAIL ') + m + (('   ' + str(d)[:300]) if d != '' else ''), flush=True)
    if not c: FAIL.append(m)
INIT = "if(!sessionStorage.getItem('c1i')){sessionStorage.setItem('c1i','1');localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1}))}"
HDR = "[...hdrin.querySelectorAll('.hdr')].find(h=>{const t=trkById(h.dataset.id);return t&&t.kind==='inst'&&h.offsetHeight})"
# which controls of the first instrument track are fully shown (inside the header and the control area)
VIS = ("(()=>{const h=%s,hr=h.getBoundingClientRect(),zw=h.querySelector('.zw'),zr=zw.getBoundingClientRect(),o=[];for(const e of zw.children){const r=e.getBoundingClientRect();"
       "if(!r.width||e.classList.contains('ufgc'))continue;if(r.bottom<=Math.min(hr.bottom,zr.bottom)+.5)o.push(ufGdKey(e))}return o})()" % HDR)
FREE = "{mute:[0,0],solo:[1,0],vol:[2,0],pan:[5,0],arm:[0,1],edit:[1,1],read:[2,1],write:[0,2],lanes:[0,3]}"
with sync_playwright() as p:
    b = p.chromium.launch(args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
    ctx = b.new_context(viewport={'width': 2194, 'height': 1139}, device_scale_factor=1.75); pg = ctx.new_page(); logs = []
    pg.on('pageerror', lambda e: logs.append('pageerror: ' + str(e)[:300]))
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(status=200, content_type='text/html', body=SRC) if r.request.url.endswith('.html') else r.fulfill(status=404, body='')))
    pg.add_init_script(INIT)
    pg.goto('https://app.test/index.html'); pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version", timeout=120000); pg.wait_for_timeout(3500)
    pg.evaluate("()=>{for(const i of['splash','liteNote','wsScr','ws']){const s=document.getElementById(i);if(s)s.remove()}}")
    R = lambda c: pg.evaluate("c=>AudioLab.run(c)", c)
    R("openSettings('appearance')"); pg.wait_for_timeout(900)
    m = R("UF_HOOKS.setMirror()"); ok(m and m['shown'] and m['mside'] == 'right' and m['tcol'] == 'shown', 'Settings shows Meter and Colour strip with the current layout', m)
    ok(R("!!document.getElementById('hczSetB')&&!!document.getElementById('hczSetB').offsetWidth"), 'Settings has Customise for the same editor')
    R("document.getElementById('hczSetB').scrollIntoView({block:'center'})"); pg.wait_for_timeout(300)
    pg.select_option('#setBody .ufsmir select[data-ufo="mside"]', 'left'); pg.wait_for_timeout(400)
    ok(R("hczGet().mside") == 'left' and R("hdrin.classList.contains('ufmL')") and R("UI.hcz&&UI.hcz.mside") == 'left', 'Meter Left in Settings moves the meter on every track and is saved')
    ok(R("!!document.querySelector('#setBody .hczprev .ufmL')"), 'the picture in Settings follows')
    pg.screenshot(path=os.path.join(OUT, 'h31_6_dark.png'))
    R("lfTmPick(TM_HOOKS.list().find(x=>x.modes.includes('light')).id,'light')"); pg.wait_for_timeout(600)
    pg.screenshot(path=os.path.join(OUT, 'h31_6_light.png'))
    pg.click('#hczSetB'); pg.wait_for_timeout(800)
    ok(R("!!document.getElementById('hczEd')&&!document.getElementById('hczEd').hidden"), 'Customise opens the editor')
    ok(R("document.querySelector('#hczEd [data-zo=\"mside\"] [data-v=\"left\"]').classList.contains('on')"), 'the editor shows the meter side set in Settings')
    pg.click('#hczEd [data-zo="tcol"] [data-v="hidden"]'); pg.wait_for_timeout(300)
    R("hczClose()"); R("openSettings('appearance')"); pg.wait_for_timeout(900)
    m = R("UF_HOOKS.setMirror()"); ok(m and m['tcol'] == 'hidden' and m['mside'] == 'left', 'a change in the editor shows in Settings', m)
    pg.select_option('#setBody .ufsmir select[data-ufo="tcol"]', 'shown'); pg.wait_for_timeout(300)
    ok(R("hczGet().tcol") == 'shown' and not R("hdrin.classList.contains('uftcH')"), 'Colour strip Shown in Settings brings the strip back')
    R("document.getElementById('hczSetR').click()"); pg.wait_for_timeout(300)
    m = R("UF_HOOKS.setMirror()"); ok(m and m['mside'] == 'right' and R("!UI.hcz"), 'Reset in Settings puts everything back, the menus follow', m)
    ok(not logs, 'no page errors', logs[:3])
    b.close()
print('%d failed' % len(FAIL) if FAIL else 'all ok'); sys.exit(1 if FAIL else 0)
