"""Task XT-EX2: theme files (docs/extensions-plan.md stage 1).
Fails when a theme file is run instead of read, a broken value is not corrected, a newer format is accepted, apply does not reach UI/PAL, the look does not round trip, or the card/Settings buttons are missing.
  python3 tools/ui-tests/taskXT_EX2.py [index.html]"""
# for: task XT-EX2 (lane H)
import sys, os, json
import sys as _ws_sys, os as _ws_os; _ws_sys.path.insert(0, _ws_os.path.join(_ws_os.path.dirname(_ws_os.path.abspath(__file__)), '../test-songs')); from alsong import alsong
from playwright.sync_api import sync_playwright
SRC = open(sys.argv[1] if len(sys.argv) > 1 else 'index.html', encoding='utf-8').read()
N = [0, 0]; FAIL = []
def ok(c, m, info=''):
    N[0] += 1
    if c: N[1] += 1; print('ok   ', m, info if info != '' else '')
    else: FAIL.append(m); print('FAIL ', m, info)
INIT = "if(!sessionStorage.getItem('ex2')){sessionStorage.setItem('ex2','1');localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1,xtWsSeen:1,wsShow:false}))}"
GOOD = {"format":"audiolab.theme","formatVersion":1,"id":"user.jupiter","name":"Jupiter","author":"you","mode":"dark","colors":{"accent":"#ff9a3c","second":"#e0633a","tracks":["#ff9a3c","#f5c84c","#e0633a","#c9a27a"]},"background":{"brightness":34,"tintHue":24,"tintAmount":45},"glass":{"level":"engine","blur":"regular","transparency":60,"edge":70},"clips":{"opacity":48,"grid":40},"layout":{"devicePanel":"tall","mixer":"right","trackHeight":"normal","show":{"sections":True,"visualizer":True,"assistant":True,"meters":True}}}
BAD = {"format":"audiolab.theme","formatVersion":1,"id":"user.oops","name":"Oops","mode":"dark","colors":{"accent":"#101014","second":"#fffffe","tracks":["#000000","red"]},"background":{"brightness":400,"tintHue":120,"tintAmount":100},"glass":{"level":"liquid","blur":"light","transparency":150,"edge":60},"clips":{"opacity":36,"grid":50},"onLoad":"window.__pwned=1"}
with sync_playwright() as p:
    b = p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']); pg = b.new_page(viewport={'width': 1600, 'height': 1000}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.add_init_script(INIT)
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(body=SRC, content_type='text/html') if r.request.url.split('?')[0].endswith('/') else r.fulfill(status=404, body='')))
    R = lambda c: pg.evaluate('c => AudioLab.run(c)', c); J = lambda c: json.loads(R('JSON.stringify(' + c + ')'))
    pg.goto('https://app.test/'); pg.wait_for_function('() => window.AudioLab && window.AudioLab.version', timeout=90000); pg.wait_for_timeout(2500)
    ok(tuple(map(int, R('VERSION').split('.'))) >= (0, 665), 'version 0.665 or later', R('VERSION'))
    g = J('(()=>{const r=XT_HOOKS.themes.check(%s);return{e:r.errs.length,w:r.warns.length,ct:r.t.ct,ca:r.t.ca}})()' % json.dumps(GOOD))
    ok(g['e'] == 0 and g['w'] == 0 and g['ct'] >= 4.5 and g['ca'] >= 3, 'a good theme reads clean with readable contrast', g)
    r = J('(()=>{const r=XT_HOOKS.themes.check(%s);return{e:r.errs.length,w:r.warns,ct:r.t.ct,ca:r.t.ca,b:r.t.background,g:r.t.glass,n:r.t.colors.tracks.length}})()' % json.dumps(BAD))
    ok(len(r['w']) >= 6 and r['ct'] >= 4.5 and r['ca'] >= 3, 'a bad theme is corrected and explained', len(r['w']))
    ok(r['b']['brightness'] == 100 and r['g']['transparency'] == 100 and r['g']['level'] == 'engine', 'numbers clamped, unknown level replaced')
    ok(any('onLoad' in w for w in r['w']) and J("typeof window.__pwned") == 'undefined', 'an unknown key is ignored, nothing is run')
    ok(J("XT_HOOKS.themes.check({format:'x',formatVersion:1}).errs.length") > 0, 'a wrong format is refused')
    ok('newer version' in J("XT_HOOKS.themes.check({format:'audiolab.theme',formatVersion:2}).errs[0]"), 'a newer format is refused with a clear line')
    ok(J("XT_HOOKS.themes.check([1]).errs.length") > 0 and J("XT_HOOKS.themes.check(null).errs.length") > 0, 'not an object is refused')
    pal0 = J('PAL.slice()')
    ok(J('XT_HOOKS.themes.apply(%s,true)' % json.dumps(GOOD)), 'apply works')
    u = J('({b:UI.bgL,h:UI.tintH,t:UI.tintA,c:UI.clipA,g:UI.gridB,tr:UI.trans,e:UI.edge,bl:UI.blur,cur:UI.xtThCur&&UI.xtThCur.id,p:PAL.slice(0,2)})')
    ok(u['b'] == 34 and u['h'] == 24 and u['t'] == 45 and u['c'] == 48 and u['g'] == 40 and u['tr'] == 60 and u['e'] == 70 and u['bl'] == 18, 'apply sets the sliders and glass', u)
    ok(u['cur'] == 'user.jupiter' and u['p'][0] != pal0[0], 'track palette and current theme set', u['p'])
    f = J('XT_HOOKS.themes.look()')
    ok(f['format'] == 'audiolab.theme' and f['background']['brightness'] == 34 and f['clips']['opacity'] == 48 and f['glass']['transparency'] == 60, 'the look saves back to the same values')
    ok(J("typeof SCM!=='undefined'&&SCM.has('theme.saveFile')&&SCM.has('theme.openFile')"), 'commands theme.saveFile and theme.openFile exist')
    J('XT_HOOKS.themes.apply(%s,true)' % json.dumps(GOOD)); J("(xtThAdd(XT_HOOKS.themes.look()),xtThList().length)")
    ok(J('xtThList().length') == 1, 'Add to My themes keeps one entry')
    pg.reload(); pg.wait_for_function('() => window.AudioLab && window.AudioLab.version', timeout=90000); pg.wait_for_timeout(2500)
    ok(J('UI.bgL') == 34 and J('xtThList().length') == 1 and J('PAL[0]') == J('UI.xtThCur.colors.tracks[0]'), 'look, My themes and palette survive a restart')
    R("xtThCardOpen(XT_HOOKS.themes.check(%s),'oops.audiolabtheme')" % json.dumps(BAD))
    ok(J("!!document.getElementById('xtThCard')") and 'Changed while reading' in R("document.getElementById('xtThCard').textContent"), 'the card lists what was changed')
    pg.keyboard.press('Escape'); pg.wait_for_timeout(100)
    ok(not J("!!document.getElementById('xtThCard')"), 'Escape closes the card')
    R("openSettings('appearance')"); pg.wait_for_timeout(1200)
    ok(J("!!document.querySelector('#tmBox #xtThRow [data-al=\\'settings.theme.saveFile\\']')") and J("!!document.querySelector('#xtThRow [data-xtt=open]')"), 'Settings has Save look and Open theme file buttons')
    ok('Jupiter' in R("document.getElementById('xtThRow').textContent"), 'My themes shows the saved theme')
    ok(not errs, 'no page errors', errs[:2])
    b.close()
print(N[1], '/', N[0]); sys.exit(0 if not FAIL else 1)
