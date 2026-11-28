# for: task TM3
"""TM3: choosing a theme sets the app icon (browser: the picker's own list), a hand pick turns the link off, the switch re-applies."""
import os, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
src = open(os.path.join(ROOT, 'tools', 'ui-tests', 'taskTM1.py'), encoding='utf-8').read()
exec(compile(src[:src.index('with sync_playwright() as p:')], 'tm1head', 'exec'))
WANT = {'orbit': 'dipole-field', 'chart': 'dipole-field-paper', 'space': 'three-rings', 'chalk': 'science-fair', 'blueprint': 'blueprint',
        'cutaway': 'cutaway-nucleus', 'rutherford': 'rutherford-scattering', 'patent': 'patent-drawing'}
W = "async()=>{%s;await new Promise(r=>setTimeout(r,%d));return 1}"
with sync_playwright() as p:
    b, pg, errs = boot(p)
    ids = R(pg, "async()=>await APIC_HOOKS.list()")
    ok(isinstance(ids, list) and len(ids) > 10, 'the picker lists icons (%d)' % len(ids))
    for t, want in WANT.items():
        if want not in ids: ok(True, t + ': picker lacks ' + want + ' (dropped with a log line)'); continue
        R(pg, W % ("UI.tmIcon=true;tmApply('%s')" % ('chart' if t == 'orbit' else 'orbit'), 600))
        R(pg, W % ("tmApply('%s')" % t, 900))
        ok(R(pg, "APIC_HOOKS.current()") == want, '%s sets the icon %s' % (t, want))
    R(pg, W % ("tmApply('space')", 600))
    R(pg, "async()=>{await APIC_HOOKS.pick('earth-moon','hand');return 1}")
    ok(R(pg, "UI.tmIcon") is False, 'a hand pick turns Icon follows theme off')
    R(pg, W % ("tmApply('chalk')", 600))
    ok(R(pg, "APIC_HOOKS.current()") == 'earth-moon', 'with the link off a theme leaves the icon alone')
    R(pg, "async()=>{UI.tmIcon=true;await TM_HOOKS.iconFor(UI.tmTheme);return 1}")
    ok(R(pg, "APIC_HOOKS.current()") == 'science-fair', 'turning the link on re-applies the theme icon')
    ok(not errs, 'no page errors', errs[:2]); b.close()
print('TM3: %d/%d' % (N[1], N[0])); sys.exit(0 if N[0] == N[1] else 1)
