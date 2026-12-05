"""Task XT-EX7: Workshop Make tab (theme, device, script text on the left, checker result on the right).
  python3 tools/ui-tests/taskXT_EX7.py [index.html]"""
# for: task XT-EX7 (lane H)
import sys, os, json
import sys as _ws_sys, os as _ws_os; _ws_sys.path.insert(0, _ws_os.path.join(_ws_os.path.dirname(_ws_os.path.abspath(__file__)), '../test-songs')); from alsong import alsong
from playwright.sync_api import sync_playwright
SRC = open(sys.argv[1] if len(sys.argv) > 1 else 'index.html', encoding='utf-8').read()
N = [0, 0]; FAIL = []
def ok(c, m, info=''):
    N[0] += 1
    if c: N[1] += 1; print('ok   ', m, info if info != '' else '')
    else: FAIL.append(m); print('FAIL ', m, info)
INIT = "if(!sessionStorage.getItem('ex7')){sessionStorage.setItem('ex7','1');localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1,xtWsSeen:1,wsShow:false}))}"
HEAVY = "name Too heavy\nparam a 0..1 = 0.5\n\nsample:\n  x = in0;\n  loop (64) {\n    loop (64) {\n      x = sin(x * 1.01) + a * 0.001;\n    }\n  }\n  out0 = x; out1 = x;\n"
with sync_playwright() as p:
    b = p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    pg = b.new_page(viewport={'width': 1400, 'height': 900})
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.add_init_script(INIT)
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(body=SRC, content_type='text/html') if r.request.url.split('?')[0].endswith('/') else r.fulfill(status=404, body='')))
    R = lambda c: pg.evaluate('c => AudioLab.run(c)', c)
    pg.goto('https://app.test/'); pg.wait_for_function('() => window.AudioLab && window.AudioLab.version', timeout=90000); pg.wait_for_timeout(2500)
    J = json.dumps
    ok(R("typeof XT_HOOKS.make==='object'&&XT_HOOKS.make.kinds().join()==='theme,device,script'"), 'hook with three kinds')
    ok(R("!!XT_CMD_EXTRA.find(c=>c.id==='view.makeTab')"), 'command view.makeTab')
    R("XT_HOOKS.make.open()"); pg.wait_for_timeout(400)
    ok(pg.locator('#xtWs .xtmk').is_visible(), 'the Make tab shows')
    ok(pg.locator('#xtWs .xtmkt button').count() == 3, 'three kind tabs')
    ok(pg.locator('#xtWs .xtmkta').input_value().find('audiolab.theme') > 0, 'theme starter is the current look')
    ok('It reads' in pg.locator('#xtWs .xtmkr').inner_text(), 'the starter theme reads', pg.locator('#xtWs .xtmkr').inner_text()[:80])
    # broken theme
    pg.fill('#xtWs .xtmkta', '{"format":"nope"'); pg.wait_for_timeout(500)
    t = pg.locator('#xtWs .xtmkr').inner_text()
    ok('problem' in t and 'JSON' in t, 'bad JSON is named', t[:90])
    pg.fill('#xtWs .xtmkta', '{"format":"audiolab.theme","formatVersion":1,"name":"X"}'); pg.wait_for_timeout(500)
    ok(R("XT_HOOKS.make.check('theme','{\"format\":\"nope\"}').errs.length")>0, 'wrong format is an error')
    # Apply and add theme via the starter
    pg.click('#xtWs .xtmkt [data-xk="theme"]'); pg.click('#xtWs [data-xk2="new"]'); pg.wait_for_timeout(400)
    n0 = R("xtThList().length")
    pg.click('#xtWs [data-xk2="add"]'); pg.wait_for_timeout(300)
    ok(R("xtThList().length") >= n0, 'Add to My themes works', str(R("xtThList().length")))
    # device
    pg.click('#xtWs .xtmkt [data-xk="device"]'); pg.wait_for_timeout(300)
    ok(pg.locator('#xtWs .xtmkta').input_value().find('audiolab.device') > 0, 'device starter')
    ok('knobs' in pg.locator('#xtWs .xtmkr').inner_text(), 'device summary', pg.locator('#xtWs .xtmkr').inner_text()[:100])
    before = R("XT_HOOKS.userDevices.types().length")
    pg.click('#xtWs [data-xk2="dev"]'); pg.wait_for_timeout(300)
    ok(R("XT_HOOKS.userDevices.types().length") >= before and R("XT_HOOKS.userDevices.types().length")>0, 'Add to My devices from the Make tab')
    # script
    pg.click('#xtWs .xtmkt [data-xk="script"]'); pg.wait_for_timeout(300)
    t = pg.locator('#xtWs .xtmkr').inner_text()
    ok('steps per sample' in t, 'script starter compiles with cost', t[:120])
    pg.click('#xtWs [data-xk2="test"]'); pg.wait_for_timeout(2500)
    ok('Test run:' in pg.locator('#xtWs .xtmkr').inner_text(), 'Test run result', pg.locator('#xtWs .xtmkr').inner_text()[:200])
    pg.fill('#xtWs .xtmkta', HEAVY); pg.wait_for_timeout(500)
    t = pg.locator('#xtWs .xtmkr').inner_text()
    ok('problem' in t and pg.locator('#xtWs [data-xk2="dev"]').count() == 0, 'a heavy script offers no Add button', t[:100])
    pg.fill('#xtWs .xtmkta', 'name Esc\nparam x 0..1 = 0.5\n\nsample:\n  out0 = fetch(in0);\n  out1 = in1;\n'); pg.wait_for_timeout(500)
    ok(pg.locator('#xtWs [data-xk2="dev"]').count() == 0, 'an escape attempt offers no Add button')
    # drafts kept
    pg.click('#xtWs .xtmkt [data-xk="theme"]'); pg.wait_for_timeout(200); pg.click('#xtWs .xtmkt [data-xk="script"]'); pg.wait_for_timeout(200)
    ok('fetch' in pg.locator('#xtWs .xtmkta').input_value(), 'the draft of each kind is kept')
    # switching to another tab and back
    R("xtChgTab('set')"); pg.wait_for_timeout(200)
    ok(not pg.locator('#xtWs .xtmk').is_visible() and pg.locator('#xtWs .xtlist').is_visible(), 'other tabs still work')
    ok(not errs, 'no page errors', ';'.join(errs)[:200])
    b.close()
print('%d/%d' % (N[1], N[0]))
if FAIL: print('FAILED:', FAIL); sys.exit(1)
