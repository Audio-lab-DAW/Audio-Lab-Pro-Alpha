"""Task XT-DL6: move a control within its container, rules per layout, the picker and the file view (docs/extensions-plan.md 9.6 b, 9.7 DL6).
Fails when a before/after rule does not move a control inside its own container, when removing it does not restore the order, when a rule for one
layout applies in the other, when the picker lets the click act, when a broken file changes anything, or when a rule is lost on restart.
  python3 tools/ui-tests/taskXT_DL6.py [index.html] [out dir]"""
# for: task XT-DL6 (lane H)
import sys, os, json
import sys as _ws_sys, os as _ws_os; _ws_sys.path.insert(0, _ws_os.path.join(_ws_os.path.dirname(_ws_os.path.abspath(__file__)), '../test-songs')); from alsong import alsong  # task WS-F: the test songs
from playwright.sync_api import sync_playwright
SRC = open(sys.argv[1] if len(sys.argv) > 1 else 'index.html', encoding='utf-8').read()
OUT = sys.argv[2] if len(sys.argv) > 2 else '.'; os.makedirs(OUT, exist_ok=True)
N = [0, 0]; FAIL = []
def ok(c, m, info=''):
    N[0] += 1
    if c: N[1] += 1; print('ok   ', m, info if info != '' else '')
    else: FAIL.append(m); print('FAIL ', m, info)
INIT = "if(!sessionStorage.getItem('dl6')){sessionStorage.setItem('dl6','1');localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1,xtWsSeen:1,wsShow:false}))}"
with sync_playwright() as p:
    b = p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']); pg = b.new_page(viewport={'width': 1600, 'height': 1000}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.on('console', lambda m: errs.append('console: ' + m.text[:300]) if m.type == 'error' and 'fetching the script' not in m.text and 'Failed to load resource' not in m.text else None)
    pg.add_init_script(INIT)
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(body=SRC, content_type='text/html') if r.request.url.split('?')[0].endswith('/') else r.fulfill(status=404, body='')))
    R = lambda c: pg.evaluate('c => AudioLab.run(c)', c); J = lambda c: json.loads(R('JSON.stringify(' + c + ')'))
    def ready(t=2500):
        pg.wait_for_function('() => window.AudioLab && window.AudioLab.version', timeout=90000); pg.wait_for_timeout(t)
    def menu():
        return J("ctxm.hidden?null:{adv:!!ctxm.querySelector('.ovgl.adv'),advText:(ctxm.querySelector('.ovgl.adv')||{}).textContent||'',rows:[...ctxm.querySelectorAll('button[data-i]')].map(b=>({l:b.querySelector('.mlab')?b.querySelector('.mlab').firstChild.textContent:b.textContent,dis:b.disabled,tip:b.dataset.tip||''})),html:ctxm.innerHTML.length}")
    def rclick(sel, i=0):
        R("closeMenu()"); el = pg.locator(sel).nth(i); el.scroll_into_view_if_needed(); bb = el.bounding_box()
        pg.mouse.click(bb['x'] + bb['width'] / 2, bb['y'] + bb['height'] / 2, button='right'); pg.wait_for_timeout(250); return menu()
    def click_row(label):
        i = J("[...ctxm.querySelectorAll('button[data-i]')].findIndex(b=>b.textContent.startsWith(%s))" % json.dumps(label)); assert i >= 0, label
        pg.locator('#ctxm button[data-i]').nth(i).click(); pg.wait_for_timeout(250)
    vis = lambda sel: J("(()=>{const e=document.querySelector(%s);return!!e&&getComputedStyle(e).display!=='none'})()" % json.dumps(sel))
    pg.goto('https://app.test/'); ready()
    ok(tuple(map(int, R('VERSION').split('.'))) >= (0, 642), 'version 0.641 or later', R('VERSION'))
    order = lambda: J("[...document.querySelector('#tr').querySelectorAll('[data-al]')].map(e=>e.dataset.al)")
    base = order(); ok(len(base) > 8 and 'transport.loop' in base and 'transport.home' in base, 'transport controls have ids', base[:6])
    ok(J("XT_RL.mov.size===0&&XT_RL.mp.size===0"), 'with no rules nothing is moved')
    # a move: loop before home
    i0 = base.index('transport.loop'); j0 = base.index('transport.home')
    ok(J("xtRuleSet('transport.loop',{before:'transport.home'}).ok"), 'a move rule is accepted')
    o = order(); ok(o.index('transport.loop') == o.index('transport.home') - 1, 'Loop now sits right before Go to start', o[:8])
    ok(J("xtRuleSet('transport.loop',{after:'transport.loop'}).why").startswith('a control cannot'), 'a control cannot be moved next to itself')
    ok('own area' in J("xtRuleCheck({id:'transport.loop',before:'mixer.close'}).why"), 'a control cannot leave its area')
    ok('no control has the id' in J("xtRuleCheck({id:'transport.loop',before:'nope.nothing'}).why"), 'an unknown target is refused with its name')
    ok('not both' in J("xtRuleCheck({id:'transport.loop',before:'transport.home',after:'transport.play'}).why"), 'before and after together are refused')
    # persistence
    pg.reload(); ready(); o = order()
    ok(o.index('transport.loop') == o.index('transport.home') - 1, 'the move survives a restart')
    # after replaces before; undo from What is changed restores the order
    ok(J("xtRuleSet('transport.loop',{after:'transport.play'}).ok")and J("!('before' in xtRuleOf('transport.loop'))"), 'after replaces before in the one rule')
    o = order(); ok(o.index('transport.loop') == o.index('transport.play') + 1, 'Loop now sits right after Play')
    rows = J("xtChgList(false).filter(r=>r.id.startsWith('xtr:'))")
    ok(len(rows) == 1 and 'moved after' in rows[0]['v'], 'What is changed lists the move', rows)
    R("xtChgUndo('lay',%s)" % json.dumps(rows[0]['id'])); pg.wait_for_timeout(100)
    ok(order() == base, 'undo puts every control back in its first place')
    ok(J("UI.xtRules===undefined"), 'with every rule gone nothing is stored')
    # per layout: a rule for mix applies only while the mixer is open
    R("xtRuleSet('transport.loop',{before:'transport.home'},'mix')"); o = order()
    ok(o == base, 'a rule for the mixer layout does nothing while the mixer is closed')
    R("openMixer()"); pg.wait_for_timeout(300); o = order()
    ok(J("xtLayNow()")=='mix' and o.index('transport.loop') == o.index('transport.home') - 1, 'it applies when the mixer opens', o[:8])
    ok(J("xtChgList(false).some(r=>r.id==='xtr:mix|transport.loop'&&r.l.includes('mixer open'))"), 'What is changed names the layout')
    pg.locator('#mixWin .fwc').click(); pg.wait_for_timeout(300)
    ok(J("xtLayNow()")=='arrange' and order() == base, 'and goes away when the mixer closes')
    R("xtChgUndo('lay','xtr:mix|transport.loop')")
    ok(J("UI.xtRules===undefined"), 'undo of the layout rule leaves nothing')
    # a move across containers is kept and listed as not used
    R("UI.xtRules={audiolab:'ui-rules',version:1,layouts:{all:[{id:'transport.logo',before:'transport.tapx'},{id:'transport.loop',before:'mixer.close'}],weird:[{id:'transport.loop',hide:true}]}};saveUINow();xtRulesApply()")
    L = J("xtChgList(false).filter(r=>r.id.startsWith('xtr:')).map(r=>r.v)")
    ok(len(L) == 3 and all('not used' in v for v in L), 'unknown id, other area and unknown layout are kept and listed as not used', L)
    R("delete UI.xtRules;saveUINow();xtRulesApply()")
    # the file view checks
    ok('Not valid JSON' in J("xtCtlParse('{oops').why"), 'broken JSON gives a message')
    ok('not a rules file' in J("xtCtlParse('{\"a\":1}').why"), 'a file of another kind gives a message')
    ok('version 2' in J("xtCtlParse('{\"audiolab\":\"ui-rules\",\"version\":2,\"layouts\":{}}').why"), 'another version gives a message')
    # hidden rule present at start (the rules code runs before the Workshop code is defined)
    R("xtRuleSet('transport.loop',{hide:true})"); pg.reload(); ready()
    ok(not vis('#bLoop') and J("typeof xtRulesApply==='function'"), 'a hidden control stays hidden after a restart, the app starts')
    R("delete UI.xtRules;saveUINow();xtRulesApply()")
    # the Workshop tab and the picker
    R("xtCtlOpen()"); pg.wait_for_timeout(300)
    ok(vis('#xtWs .xtctl') and not vis('#xtWs .xtmain'), 'the Controls tab shows its own panel')
    pg.screenshot(path=os.path.join(OUT, 'xt_dl6_tab.png'))
    pg.locator('#xtWs button[data-xk=pick]').click(); pg.wait_for_timeout(100)
    ok(J("document.documentElement.classList.contains('xtpicking')"), 'Pick an element starts the picker')
    lp0 = J("S.loop&&S.loop.on||false"); pg.locator('#bLoop').click(); pg.wait_for_timeout(250)
    ok(J("XT_PK.sel")=='transport.loop' and not J("XT_PK.on"), 'the next click on a control chooses it and ends picking', J("XT_PK.sel"))
    ok(J("(S.loop&&S.loop.on||false)")==lp0, 'nothing under the click acted (Loop did not toggle)')
    ok('transport.loop' in pg.locator('#xtWs .xtkh code').inner_text(), 'the card shows the id')
    pg.locator('#xtWs button[data-xk=up]').click(); pg.wait_for_timeout(150); o = order()
    ok(o.index('transport.loop') < base.index('transport.loop') or i0 == 0, 'Earlier moves it one place earlier', o[:8])
    pg.locator('#xtWs button[data-xk=down]').click(); pg.wait_for_timeout(150)
    ok('after' in J("xtRuleOf('transport.loop')") or 'before' in J("xtRuleOf('transport.loop')"), 'Later writes a move rule')
    ok('transport.loop' in pg.locator('#xtWs .xtkta').input_value(), 'the file view shows the rule')
    pg.locator('#xtWs .xtkta').fill('{oops'); pg.wait_for_timeout(100)
    ok('Not valid JSON' in pg.locator('#xtWs .xtkmsg').inner_text(), 'typing a broken file shows the message at once')
    before = J("JSON.stringify(UI.xtRules)"); pg.locator('#xtWs button[data-xk=apply]').click(); pg.wait_for_timeout(150)
    ok(J("JSON.stringify(UI.xtRules)") == before, 'Apply on a broken file changes nothing')
    pg.locator('#xtWs button[data-xk=reload]').click(); pg.locator('#xtWs button[data-xk=reset]').click(); pg.wait_for_timeout(150)
    ok(order() == base and J("UI.xtRules===undefined"), 'Reset puts the control back and stores nothing')
    # hide + ghost + pick a hidden one
    R("xtRuleSet('transport.loop',{hide:true})"); ok(not vis('#bLoop'), 'hidden')
    pg.locator('#xtkGhost').check(); pg.wait_for_timeout(150)
    ok(vis('#bLoop') and J("getComputedStyle(document.getElementById('bLoop')).opacity")=='0.35', 'Show hidden ones faintly shows it')
    pg.screenshot(path=os.path.join(OUT, 'xt_dl6_ghost.png'))
    pg.locator('#xtkGhost').uncheck(); pg.wait_for_timeout(100); ok(not vis('#bLoop'), 'and switches back')
    R("delete UI.xtRules;saveUINow();xtRulesApply()")
    # the file applied
    R("XT_PK.sel=null"); t = '{"audiolab":"ui-rules","version":1,"layouts":{"all":[{"id":"transport.loop","before":"transport.home"}]}}'
    R("xtCtlDraw(true)"); pg.locator('#xtWs .xtkta').fill(t); pg.locator('#xtWs button[data-xk=apply]').click(); pg.wait_for_timeout(200); o = order()
    ok(o.index('transport.loop') == o.index('transport.home') - 1 and 'Applied: 1 rule' in pg.locator('#xtWs .xtkmsg').inner_text(), 'Apply the file uses a valid file')
    R("document.body.classList.add('lite')"); pg.wait_for_timeout(150); pg.screenshot(path=os.path.join(OUT, 'xt_dl6_light.png'))
    # Esc cancels
    pg.locator('#xtWs button[data-xk=pick]').click(); pg.keyboard.press('Escape'); pg.wait_for_timeout(100)
    ok(not J("XT_PK.on")and not J("document.documentElement.classList.contains('xtpicking')"), 'Esc cancels picking')
    ok(not errs, 'no console errors', errs[:4])
    b.close()
print('%d of %d checks passed' % (N[1], N[0]))
if FAIL: sys.exit(1)
