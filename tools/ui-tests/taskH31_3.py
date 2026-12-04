#!/usr/bin/env python3
# for: task H31
"""Task H31 steps 3 and 4 (lane U, task UF5 and UF6): the level meter on the left of the track header, the colour strip hidden, both saved
   with the layout and surviving a reload; Reset puts them back; the editor's chips show the bare control with no words, the name on hover.
   Screenshots dark and Light at 2194x1139 at 1.75x.  python3 tools/ui-tests/taskH31_3.py [index.html] [out dir]"""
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
HDR = "[...hdrin.querySelectorAll('.hdr')].find(h=>{const t=trkById(h.dataset.id);return t&&(t.kind==='inst'||t.kind==='audio')&&h.offsetHeight})"
with sync_playwright() as p:
    b = p.chromium.launch(args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
    ctx = b.new_context(viewport={'width': 2194, 'height': 1139}, device_scale_factor=1.75); pg = ctx.new_page(); logs = []
    pg.on('pageerror', lambda e: logs.append('pageerror: ' + str(e)[:300]))
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(status=200, content_type='text/html', body=SRC) if r.request.url.endswith('.html') else r.fulfill(status=404, body='')))
    pg.add_init_script(INIT)
    def boot():
        pg.goto('https://app.test/index.html'); pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version", timeout=120000); pg.wait_for_timeout(3500)
        pg.evaluate("()=>{for(const i of['splash','liteNote','wsScr','ws']){const s=document.getElementById(i);if(s)s.remove()}}")
    boot()
    R = lambda c: pg.evaluate("c=>AudioLab.run(c)", c)
    box = lambda sel: R("(()=>{const h=%s,e=h.querySelector('%s');if(!e||!e.offsetWidth)return null;const r=e.getBoundingClientRect(),q=h.getBoundingClientRect();return [r.left-q.left,r.right-q.left]})()" % (HDR, sel))
    ok(R("UF_HOOKS.hdrOpt().mside") == 'right' and R("UF_HOOKS.hdrOpt().tcol") == 'shown', 'default: meter right, colour shown')
    vm0, zm0 = box('.vm'), box('.zm'); ok(vm0 and zm0 and vm0[0] > zm0[0], 'default: meter right of the controls', [vm0, zm0])
    R("hczOpen()"); pg.wait_for_timeout(700)
    ok(R("!!document.querySelector('#hczEd [data-zo=\"mside\"] [data-v=\"left\"]')") and R("!!document.querySelector('#hczEd [data-zo=\"tcol\"] [data-v=\"hidden\"]')"), 'the editor has the two new rows')
    pg.click('#hczEd [data-zo="mside"] [data-v="left"]'); pg.wait_for_timeout(300)
    vm, tc, ms = box('.vm'), box('.tc'), box('.ms')
    ok(vm and tc and ms and tc[1] <= vm[0] + .5 and vm[1] <= ms[0] + .5, 'meter left: colour strip, meter, icon', [tc, vm, ms])
    ok(R("UI.hcz&&UI.hcz.mside") == 'left' and R("hdrin.classList.contains('ufmL')"), 'saved and applied')
    ok(R("document.querySelector('#hczEd [data-zo=\"mside\"] [data-v=\"left\"]').classList.contains('on')"), 'the editor shows Left as chosen')
    ok(R("!!document.querySelector('#hczEd .lfzlive.ufmL')"), 'the editor\'s copy of the track has the meter on the left too')
    pg.click('#hczEd [data-zo="tcol"] [data-v="hidden"]'); pg.wait_for_timeout(300)
    vm, tc, ms = box('.vm'), box('.tc'), box('.ms')
    ok(tc is None and vm and vm[0] < 1.5 and ms[0] >= vm[1] - .5, 'colour hidden: the meter is at the very left', [vm, ms])
    # chips: no words, name on hover
    ch = R("[...document.querySelectorAll('#hczEd .ztray .zt')].map(z=>({w:[...z.querySelectorAll('span')].filter(s=>s.offsetWidth).length,t:z.title,a:z.getAttribute('aria-label')}))")
    ok(ch and all(c['w'] == 0 for c in ch), 'the chips show no words', len(ch))
    ok(ch and all(c['t'] and c['a'] for c in ch), 'each chip has its name on hover and for screen readers', ch[:1])
    pg.screenshot(path=os.path.join(OUT, 'h31_3_dark.png'))
    R("lfTmPick(TM_HOOKS.list().find(x=>x.modes.includes('light')).id,'light')"); pg.wait_for_timeout(600)
    pg.screenshot(path=os.path.join(OUT, 'h31_3_light.png'))
    # presets keep the options, reload keeps them, Reset puts them back
    pg.click('#hczEd [data-zp="mix"]'); pg.wait_for_timeout(300)
    ok(R("hczGet().mside") == 'left' and R("hczGet().tcol") == 'hidden', 'a ready-made layout keeps meter side and colour strip')
    R("hczSet(HCZD,true)"); R("hczSet({mside:'left'},true)"); ok(R("UI.hcz&&UI.hcz.mside") == 'left' and R("hdrin.classList.contains('ufmL')"), 'only the meter side changed from the default is still saved')
    R("hczSet({tcol:'hidden'},true)"); R("saveUI()"); pg.wait_for_timeout(500)
    boot()
    ok(R("hczGet().mside") == 'left' and R("hczGet().tcol") == 'hidden' and R("hdrin.classList.contains('ufmL')&&hdrin.classList.contains('uftcH')"), 'both survive a reload')
    R("hczSet(HCZD,true)"); ok(R("hczGet().mside") == 'right' and R("hczGet().tcol") == 'shown' and not R("!!UI.hcz") and not R("hdrin.classList.contains('ufmL')"), 'Reset to default puts both back')
    vm, zm = box('.vm'), box('.zm'); ok(vm[0] > zm[0], 'meter back on the right')
    R("hczSet({mside:'left'},true)"); grp = R("(()=>{const h=[...hdrin.querySelectorAll('.hdr')].find(h=>{const t=trkById(h.dataset.id);return t&&t.kind==='group'&&h.offsetHeight});if(!h)return null;const v=h.querySelector('.vm').getBoundingClientRect(),z=h.querySelector('.zm').getBoundingClientRect();return v.right<=z.left+.5})()")
    ok(grp is None or grp, 'a group header puts its meter left as well', grp)
    R("hczSet(HCZD,true)")
    ok(not logs, 'no page errors', logs[:3])
    b.close()
print('%d failed' % len(FAIL) if FAIL else 'all ok'); sys.exit(1 if FAIL else 0)
