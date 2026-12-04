#!/usr/bin/env python3
# for: task H31
"""Task H31 step 5 (lane U, task UF7): lower tracks lose their bottom control row first; once a track shows only two rows (name and one row
   of controls) every control switches to the small set: small buttons without numbers, a thin volume slider (at least 6 by 40 px) that still
   moves, a small pan dial; the small rows also go from the bottom up. Screenshots dark and Light at 2194x1139 at 1.75x.
   python3 tools/ui-tests/taskH31_5.py [index.html] [out dir]"""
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
    def th(n): R("V.th=%d;renderHeaders();drawArr()" % n); pg.wait_for_timeout(600)
    R("hczSet({pos:%s},true)" % FREE)
    seen = {}
    for n in (114, 90, 74, 68, 62, 50, 46):
        th(n); seen[n] = (R("UF_HOOKS.small().on"), R(VIS))
    print(seen)
    ok(not seen[114][0] and not seen[90][0] and not seen[74][0], 'full size while the track shows its name and two or more control rows')
    ok('lanes' in seen[114][1] and 'lanes' not in seen[90][1] and 'write' in seen[90][1], 'the bottom row goes first (90 px)')
    ok('write' not in seen[74][1] and 'arm' in seen[74][1], 'then the row above it (74 px)')
    ok(seen[68][0] and seen[62][0] and seen[50][0] and seen[46][0], 'two rows left: the small set (68, 62, 50, 46 px)')
    ok(set(['vol', 'pan', 'arm', 'write']) <= set(seen[62][1]) and 'lanes' not in seen[62][1], 'small set at 62 px: three small rows, the bottom one still goes first', seen[62][1])
    ok('arm' in seen[50][1] and 'write' not in seen[50][1], 'small set at 50 px: two small rows', seen[50][1])
    ok('vol' in seen[46][1] and 'arm' not in seen[46][1], 'small set at 46 px: one small row', seen[46][1])
    th(50)
    vb = R("(()=>{const e=%s.querySelector('.zw>[data-c^=\"hd:\"]');const r=e.getBoundingClientRect(),o=e.querySelector('output');return{w:r.width/ZOOM,h:r.height/ZOOM,num:getComputedStyle(o).display}})()" % HDR)
    ok(vb['h'] >= 6 and vb['w'] >= 40, 'the small volume slider is at least 6 by 40 px', vb)
    ok(vb['num'] == 'none', 'no number on the small volume until hovered', vb)
    nums = R("[...%s.querySelectorAll('.zw output,.zw .lnb b')].filter(o=>o.offsetWidth).length" % HDR)
    ok(nums == 0, 'no numbers anywhere in the small controls', nums)
    # the small slider still moves
    v0 = R("trkById(%s.dataset.id).vol" % HDR)
    r = R("(()=>{const r=%s.querySelector('.zw>[data-c^=\"hd:\"]').getBoundingClientRect();return[r.left,r.top,r.width,r.height]})()" % HDR)
    pg.mouse.move(r[0] + r[2] * .5, r[1] + r[3] / 2); pg.mouse.down(); pg.mouse.move(r[0] + r[2] * .15, r[1] + r[3] / 2, steps=6); pg.mouse.up(); pg.wait_for_timeout(200)
    v1 = R("trkById(%s.dataset.id).vol" % HDR)
    ok(v1 < v0, 'dragging the small volume slider lowers the volume', [v0, v1])
    R("undo&&undo()") if R("typeof undo==='function'") else None
    pg.screenshot(path=os.path.join(OUT, 'h31_5_dark.png'))
    R("lfTmPick(TM_HOOKS.list().find(x=>x.modes.includes('light')).id,'light')"); pg.wait_for_timeout(600)
    pg.screenshot(path=os.path.join(OUT, 'h31_5_light.png'))
    # the flowing layout (no free grid) and the one-line layout under 46 px
    R("hczSet(HCZD,true)"); th(74); ok(not R("UF_HOOKS.small().on"), 'default layout at the default height: full size')
    th(56); ok(R("UF_HOOKS.small().on") and len(R(VIS)) >= 7, 'default layout at 56 px: every control in the small set', R(VIS))
    th(36); ok(R("UF_HOOKS.small().on&&hdrin.classList.contains('tiny')") and len(R(VIS)) >= 3, 'one-line layout under 46 px: small set too', R(VIS))
    # the editor's copies follow the same rule
    ok('ufsm' in R("hczCls(hczGet(),50)") and 'ufsm' not in R("hczCls(hczGet(),114)"), "the editor's track copies use the same rule")
    # groups, returns and master keep their controls inside the header
    th(50)
    bad = R("[...hdrin.querySelectorAll('.hdr')].filter(h=>h.offsetHeight).filter(h=>{const r=h.getBoundingClientRect(),z=h.querySelector('.zw');return z&&[...z.children].some(e=>{const q=e.getBoundingClientRect();return q.width&&q.top<r.bottom&&q.bottom>r.bottom+1&&q.bottom<=z.getBoundingClientRect().bottom+.5})}).map(h=>trkById(h.dataset.id).kind)")
    ok(not bad, 'no control cut by the bottom of any header (groups, returns, master)', bad)
    th(74)
    ok(not logs, 'no page errors', logs[:3])
    b.close()
print('%d failed' % len(FAIL) if FAIL else 'all ok'); sys.exit(1 if FAIL else 0)
