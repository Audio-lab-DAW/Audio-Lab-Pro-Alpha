"""Task XT-DL8: own toolbar, macros, `when` for keys (docs/extensions-plan.md 9.6 c, 9.7 DL8).
Fails when a macro is not one undo step, a broken macro runs, a key with a place acts in the wrong place, the toolbar is not drawn or lost on restart.
  python3 tools/ui-tests/taskXT_DL8.py [index.html] [out dir]"""
# for: task XT-DL8 (lane H)
import sys, os, json
import sys as _ws_sys, os as _ws_os; _ws_sys.path.insert(0, _ws_os.path.join(_ws_os.path.dirname(_ws_os.path.abspath(__file__)), '../test-songs')); from alsong import alsong
from playwright.sync_api import sync_playwright
SRC = open(sys.argv[1] if len(sys.argv) > 1 else 'index.html', encoding='utf-8').read()
N = [0, 0]; FAIL = []
def ok(c, m, info=''):
    N[0] += 1
    if c: N[1] += 1; print('ok   ', m, info if info != '' else '')
    else: FAIL.append(m); print('FAIL ', m, info)
INIT = "if(!sessionStorage.getItem('dl8')){sessionStorage.setItem('dl8','1');localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1,xtWsSeen:1,wsShow:false}))}"
with sync_playwright() as p:
    b = p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']); pg = b.new_page(viewport={'width': 1600, 'height': 1000}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.on('console', lambda m: errs.append('console: ' + m.text[:300]) if m.type == 'error' and 'fetching the script' not in m.text and 'Failed to load resource' not in m.text and 'AudioLab command' not in m.text else None)
    pg.add_init_script(INIT)
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(body=SRC, content_type='text/html') if r.request.url.split('?')[0].endswith('/') else r.fulfill(status=404, body='')))
    R = lambda c: pg.evaluate('c => AudioLab.run(c)', c); J = lambda c: json.loads(R('JSON.stringify(' + c + ')'))
    def ready(t=2500):
        pg.wait_for_function('() => window.AudioLab && window.AudioLab.version', timeout=90000); pg.wait_for_timeout(t)
    pg.goto('https://app.test/'); ready()
    ok(tuple(map(int, R('VERSION').split('.'))) >= (0, 660), 'version 0.660 or later', R('VERSION'))
    ok(not J("!!document.getElementById('xtBar')"), 'no toolbar strip while it is empty')
    n0 = J('S.tracks.length')
    k = R("XT_HOOKS.commands.newMacro('Two tracks')")
    ok(k == 'two-tracks', 'a macro gets its id from the name', k)
    ok(not J("XT_HOOKS.commands.check('two-tracks').ok"), 'a macro with no steps does not run')
    R("XT_HOOKS.commands.setMacro('two-tracks',{name:'Two tracks',steps:['track.newAudio','track.newAudio']})")
    ok(J("xtCommands().has('macro.two-tracks')"), 'the macro is in the registry')
    ok(J("XT_HOOKS.commands.check('two-tracks').ok"), 'valid macro checks out')
    u0 = J('UNDO.length'); R("runCommand('macro.two-tracks')")
    ok(J('S.tracks.length') == n0 + 2, 'the macro ran both steps', J('S.tracks.length'))
    ok(J('UNDO.length') == u0 + 1, 'one undo step for the whole macro', J('UNDO.length') - u0)
    R('undo()'); ok(J('S.tracks.length') == n0, 'one undo puts back both tracks', J('S.tracks.length'))
    # broken macros
    R("XT_HOOKS.commands.setMacro('bad',{name:'Bad',steps:['nope.nothing']})")
    ok(not J("XT_HOOKS.commands.check('bad').ok") and not R("runCommand('macro.bad')"), 'an unknown step marks the macro broken and it does not run')
    R("XT_HOOKS.commands.setMacro('u',{name:'U',steps:['edit.undo']})"); ok(not J("XT_HOOKS.commands.check('u').ok"), 'undo cannot be a step')
    R("XT_HOOKS.commands.setMacro('self',{name:'Self',steps:['macro.self']})"); ok(not J("XT_HOOKS.commands.check('self').ok"), 'a macro that calls itself is broken')
    R("XT_HOOKS.commands.setMacro('a1',{name:'A1',steps:['macro.a2']});XT_HOOKS.commands.setMacro('a2',{name:'A2',steps:['macro.a1']})"); ok(not J("XT_HOOKS.commands.check('a1').ok"), 'a loop of two macros is broken')
    # keys and places
    R("XT_HOOKS.commands.setKey('macro.two-tracks','Shift+T','pianoroll')")
    pg.keyboard.press('Shift+T'); pg.wait_for_timeout(200)
    ok(J('S.tracks.length') == n0, 'a piano roll key does nothing while the piano roll is closed', J('S.tracks.length'))
    R("XT_HOOKS.commands.setKey('macro.two-tracks','Shift+T','global')")
    pg.keyboard.press('Shift+T'); pg.wait_for_timeout(200)
    ok(J('S.tracks.length') == n0 + 2, 'a global key runs the macro', J('S.tracks.length'))
    R('undo()')
    r = J("XT_HOOKS.commands.setKey('macro.bad','Shift+T','global')")
    ok(r['ok'] and r.get('lost') == 'Two tracks', 'a key given twice moves to the newer command and names the loser', r)
    ok(not J("XT_HOOKS.commands.setKey('macro.bad','Mod+C','global').ok"), 'a reserved key is refused')
    # toolbar
    R("XT_HOOKS.commands.toolbar('macro.two-tracks',true);XT_HOOKS.commands.toolbar('transport.metronome',true)")
    ok(J("document.querySelectorAll('#xtBar button').length") == 2, 'the toolbar strip has two buttons')
    ok(J("document.getElementById('xtBar').dataset.al") == 'transport.userBar', 'the strip has its control id')
    pg.locator('#xtBar button').first.click(); pg.wait_for_timeout(200)
    ok(J('S.tracks.length') == n0 + 2, 'a toolbar button runs its command', J('S.tracks.length')); R('undo()')
    # file
    t = R("XT_HOOKS.commands.file()"); ok('"macros"' in t and '"toolbar"' in t and '"keys"' in t, 'the file view shows macros, toolbar and keys')
    ok(not J("XT_HOOKS.commands.parse('{}').ok") and not J("XT_HOOKS.commands.parse('{\"audiolab\":\"commands\",\"version\":9}').ok"), 'a wrong file is refused')
    # Workshop tab
    R("XT_HOOKS.commands.open()"); pg.wait_for_timeout(500)
    ok(J("!!document.querySelector('#xtWs .xtwb.xtmcon')") and J("document.querySelectorAll('#xtWs .xtmr').length") > 20, 'the Commands tab lists the commands', J("document.querySelectorAll('#xtWs .xtmr').length"))
    ok(J("document.querySelectorAll('#xtWs .xtmm').length") >= 2, 'macros show as cards')
    # What is changed
    ok(J("xtChgList().filter(x=>String(x.id).startsWith('xtc:')).length") >= 4, 'What is changed lists the macros, keys and toolbar')
    # restart keeps it
    pg.wait_for_timeout(600); pg.reload(); ready()
    ok(J("!!document.getElementById('xtBar')") and J("xtCommands().has('macro.two-tracks')"), 'macros and toolbar survive a restart')
    R("xtChgUndo('lay','xtc:t|')"); ok(not J("!!document.getElementById('xtBar')"), 'the x on the toolbar entry empties it')
    ok(not errs, 'no errors', errs[:3])
    b.close()
print(N[1], '/', N[0]); sys.exit(0 if not FAIL else 1)
