#!/usr/bin/env python3
# for: task UF4
"""Task UF4 (lane U): the track controls editor's free grid of square cells: any control on any square, empty squares stay empty
   (a lone button bottom right stays there), swap on a taken square, arrow keys, Escape cancels, a ready-made layout goes back to rows,
   old layouts (no pos) load unchanged, the grid survives a reload. Screenshots dark and Light at the user's size (2194x1139 at 1.75x).
   python3 tools/ui-tests/taskUF_4.py [index.html] [out dir]"""
import sys, os, json
import sys as _ws_sys, os as _ws_os; _ws_sys.path.insert(0, _ws_os.path.join(_ws_os.path.dirname(_ws_os.path.abspath(__file__)), '../test-songs')); from alsong import alsong
from playwright.sync_api import sync_playwright
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
OUT = sys.argv[2] if len(sys.argv) > 2 else '.'
os.makedirs(OUT, exist_ok=True)
SRC = open(F, encoding='utf-8').read()
ARGS = ["--autoplay-policy=no-user-gesture-required", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"]
FAIL = []; N = [0]
def ok(c, m, d=''):
    N[0] += 1; print(('ok   ' if c else 'FAIL ') + m + (('   ' + str(d)[:300]) if d != '' else ''), flush=True)
    if not c: FAIL.append(m)
INIT = "if(!sessionStorage.getItem('c1i')){sessionStorage.setItem('c1i','1');localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1}))}"
HDR = "[...hdrin.querySelectorAll('.hdr')].find(h=>{const t=trkById(h.dataset.id);return t&&(t.kind==='inst'||t.kind==='audio')&&h.offsetHeight})"
def where(pg, sel):  # the control's box inside its header's grid, in grid units
    return pg.evaluate("c=>AudioLab.run(c)", "(()=>{const h=%s,z=h.querySelector('.zm .zw'),e=h.querySelector('%s');if(!e)return null;const a=e.getBoundingClientRect(),b=z.getBoundingClientRect();return {l:a.left-b.left,t:a.top-b.top,r:b.right-a.right,bt:b.bottom-a.bottom,w:a.width,h:a.height,inName:!!e.closest('.zr1')}})()" % (HDR, sel))
with sync_playwright() as p:
    b = p.chromium.launch(args=ARGS)
    ctx = b.new_context(viewport={'width': 2194, 'height': 1139}, device_scale_factor=1.75); pg = ctx.new_page(); logs = []
    pg.on('console', lambda m: logs.append(m.type + ': ' + m.text[:200]) if m.type == 'error' and 'fetching the script' not in m.text and 'Failed to load resource' not in m.text else None)
    pg.on('pageerror', lambda e: logs.append('pageerror: ' + str(e)[:300]))
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(status=200, content_type='text/html', body=SRC) if r.request.url.endswith('.html') else r.fulfill(status=404, body='')))
    pg.add_init_script(INIT)
    def boot():
        pg.goto('https://app.test/index.html'); pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version", timeout=120000); pg.wait_for_timeout(3500)
        pg.evaluate("()=>{for(const i of['splash','liteNote','wsScr','ws']){const s=document.getElementById(i);if(s)s.remove()}}")
    boot()
    R = lambda c: pg.evaluate("c=>AudioLab.run(c)", c)
    ok(R("typeof UF_HOOKS.grid") == 'function' and R("!!document.getElementById('ufGdCss')"), 'hook and style are in')
    # old layouts: no pos, rows as before, M and S in the name row
    g = R("UF_HOOKS.grid()"); ok(not g['free'] and g['pos'] is None, 'the default layout has no free grid', g)
    ok(not R("hdrin.classList.contains('ufgd')") and where(pg, 'button[data-a="mute"]')['inName'], 'default: M sits in the name row as before')
    R("hczSet({order:['vol','pan','mute','solo','arm'],icon:'normal',pan:'half',ms:'normal',meter:1},true)")
    ok(not R("UF_HOOKS.grid().free") and R("JSON.stringify(UI.hcz.order)") == '["vol","pan","mute","solo","arm"]' and 'pos' not in R("UI.hcz"), 'an old saved layout (no pos) is kept as it was')
    R("hczSet({pos:{vol:[9,9]}},true)"); ok(not R("UF_HOOKS.grid().free"), 'a broken pos is ignored (rows)')
    R("hczSet(HCZD,true)")
    # the editor: drag Record into the bottom right square
    R("hczOpen()"); pg.wait_for_timeout(800)
    src = R("(()=>{const e=document.querySelector('#hczEd .lfzlive [data-zk=\"read\"]');const r=e.getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]})()")
    pg.mouse.move(*src); pg.mouse.down(); pg.mouse.move(src[0] + 8, src[1] + 4, steps=3); pg.mouse.move(src[0] + 16, src[1] + 8, steps=2)
    G = R("(()=>{const G=[...document.querySelectorAll('#hczEd .lfzlive .ufgc')];return G.map(g=>{const r=g.getBoundingClientRect();return [+g.dataset.gc,+g.dataset.gr,r.x+r.width/2,r.y+r.height/2,r.width,r.height]})})()")
    ok(len(G) == 28, 'dragging shows the 7 by 4 squares', len(G))
    sq = [abs(c[4] - c[5]) for c in G]; ok(G and max(sq) < 2.5, 'the cells are square', [round(G[0][4], 1), round(G[0][5], 1)])
    br = [c for c in G if c[0] == 6 and c[1] == 3][0]
    pg.mouse.move(br[2], br[3], steps=8); pg.wait_for_timeout(150)
    ok(R("document.querySelectorAll('#hczEd .lfzlive .ufgc.ufgt').length") == 1, 'the target square lights up')
    pg.screenshot(path=os.path.join(OUT, 'uf4_dark_dragging.png'), clip={'x': 0, 'y': 0, 'width': 620, 'height': 640})
    pg.mouse.up(); pg.wait_for_timeout(500)
    g = R("UF_HOOKS.grid()")
    ok(g['free'] and g['pos'].get('read') == [6, 3], 'Record is in the bottom right square', g['pos'])
    ok(g['pos'].get('arm') == [0, 1] and g['pos'].get('write') == [3, 1] and g['pos'].get('mute') == [0, 0], 'the other controls kept their squares (passing over them moves nothing)', g['pos'])
    ok(R("hdrin.classList.contains('ufgd')"), 'the tracks use the free grid')
    w = where(pg, 'button[data-a="read"]'); ok(w and w['r'] < 1.5 and w['bt'] < 1.5, 'in the real track header Record sits bottom right', w)
    ok(not where(pg, 'button[data-a="mute"]')['inName'], 'M is in the grid now (any control anywhere)')
    cw = R("(()=>{const z=%s.querySelector('.zm .zw'),c=getComputedStyle(z).gridTemplateColumns.split(' ').map(parseFloat),r=parseFloat(getComputedStyle(z).gridAutoRows);return [c.length,c[0],r]})()" % HDR)
    ok(cw[0] == 7 and abs(cw[1] - cw[2]) < 2.5, 'the header grid has square columns (width close to the row height)', cw)
    ok(R("[...document.querySelectorAll('#hczEd .lfzlive .ufgc')].length") == 28, 'the squares stay drawn in the editor with the free grid')
    pg.screenshot(path=os.path.join(OUT, 'uf4_dark_editor.png'), clip={'x': 0, 'y': 0, 'width': 620, 'height': 900})
    # swap: drop Edit onto Arm's square
    r = R("UF_HOOKS.gridMove('edit',0,1)"); g = R("UF_HOOKS.grid()")
    ok(r['ok'] and g['pos']['edit'] == [0, 1] and g['pos']['arm'] == [1, 1], 'dropping on a taken square swaps the two', g['pos'])
    r = R("UF_HOOKS.gridMove('vol',0,0)"); ok(not r['ok'] and R("UF_HOOKS.grid().pos.vol") == [2, 0], 'a wide control onto two others is refused (nothing moves)')
    # arrow keys
    R("hczEdSync()"); pg.wait_for_timeout(300); R("document.querySelector('#hczEd .lfzlive [data-zk=\"read\"]').focus()"); pg.keyboard.press('ArrowUp'); pg.wait_for_timeout(200)
    ok(R("UF_HOOKS.grid().pos.read") == [6, 2], 'arrow up moves Record one square', R("UF_HOOKS.grid().pos.read"))
    pg.keyboard.press('ArrowDown'); pg.wait_for_timeout(200); ok(R("UF_HOOKS.grid().pos.read") == [6, 3], 'arrow down moves it back')
    # Escape cancels a drag
    src = R("(()=>{const e=document.querySelector('#hczEd .lfzlive [data-zk=\"lanes\"]');const r=e.getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]})()")
    G = R("[...document.querySelectorAll('#hczEd .lfzlive .ufgc')].map(g=>{const r=g.getBoundingClientRect();return [+g.dataset.gc,+g.dataset.gr,r.x+r.width/2,r.y+r.height/2]})")
    t = [c for c in G if c[0] == 0 and c[1] == 3][0]
    p0 = R("JSON.stringify(UF_HOOKS.grid().pos)")
    pg.mouse.move(*src); pg.mouse.down(); pg.mouse.move(src[0] + 6, src[1] + 6, steps=3); pg.mouse.move(t[2], t[3], steps=6); pg.keyboard.press('Escape'); pg.mouse.up(); pg.wait_for_timeout(300)
    ok(R("JSON.stringify(UF_HOOKS.grid().pos)") == p0, 'Escape during a drag changes nothing')
    # tray: add Freeze by click goes to the first free square
    R("document.querySelector('#hczEd [data-za=\"freeze\"]').click()"); pg.wait_for_timeout(300)
    q = R("UF_HOOKS.grid().pos.freeze"); ok(q is not None and q[1] < 4, 'a control added from the tray gets a free square', q)
    # lower tracks: the top rows, whole
    R("hczClose()"); pg.wait_for_timeout(300)
    for th in (46, 74, 114):
        R("V.th=%d;layoutRows();renderHeaders();dirty=true" % th); pg.wait_for_timeout(500)
        cut = R("(()=>{const h=%s,z=h.querySelector('.zm .zw'),b=z.getBoundingClientRect();let n=0;for(const e of z.children){const r=e.getBoundingClientRect();if(!r.width||!r.height)continue;if(r.top<b.bottom-1&&r.bottom>b.bottom+1)n++}return n})()" % HDR)
        ok(cut == 0, 'track height %d: no control is cut in half' % th, cut)
        pg.screenshot(path=os.path.join(OUT, 'uf4_dark_th%d.png' % th), clip={'x': 0, 'y': 80, 'width': 700, 'height': 560})
    # 421Brain on: the headers keep the grid when they are rebuilt
    R("NBE.on=true;renderHeaders()"); pg.wait_for_timeout(300)
    w = where(pg, 'button[data-a="read"]'); ok(R("hdrin.classList.contains('ufgd')") and w and w['r'] < 1.5, '421Brain on: the grid holds after a rebuild', w)
    R("NBE.on=false")
    # saved: survives a reload
    R("saveUI()"); pg.wait_for_timeout(300); boot()
    g = R("UF_HOOKS.grid()"); ok(g['free'] and g['pos'].get('read') == [6, 3], 'after a reload the grid is the same', g['pos'])
    # Light
    R("(()=>{const L=TM_HOOKS.list().find(x=>x.modes.includes('light'));lfTmPick(L.id,'light')})()"); pg.wait_for_timeout(700)
    R("hczOpen()"); pg.wait_for_timeout(900)
    pg.screenshot(path=os.path.join(OUT, 'uf4_light_editor.png'), clip={'x': 0, 'y': 0, 'width': 620, 'height': 900})
    # a ready-made layout goes back to rows
    R("document.querySelector('#hczEd [data-zp=\"std\"]').click()"); pg.wait_for_timeout(400)
    ok(not R("UF_HOOKS.grid().free") and not R("hdrin.classList.contains('ufgd')") and where(pg, 'button[data-a="mute"]')['inName'], 'Standard: back to rows, M in the name row again')
    ok(not R("UI.hcz") or 'pos' not in R("UI.hcz"), 'nothing of the grid left in the setting')
    R("hczClose()")
    ok(not logs, 'no errors', logs[:4])
    b.close()
print('%d/%d' % (N[0] - len(FAIL), N[0]))
sys.exit(1 if FAIL else 0)
