# for: task TM4
"""TM4: each small mark in each theme (and both halves) reaches 3:1 on its surfaces and is a token of the theme; the Settings strip carries the gear."""
import os, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
src = open(os.path.join(ROOT, 'tools', 'ui-tests', 'taskTM1.py'), encoding='utf-8').read()
exec(compile(src[:src.index('with sync_playwright() as p:')], 'tm1head', 'exec'))
with sync_playwright() as p:
    b, pg, errs = boot(p)
    names = R(pg, "TM_HOOKS.marks()")
    ok(sorted(names) == ['cap', 'check', 'corner', 'focus', 'gear', 'toggle'], 'six marks', names)
    for tid in R(pg, "TM_HOOKS.list().map(x=>x.id)"):
        for mode in R(pg, "Object.keys(TM_THEMES['%s'].sets)" % tid):
            r = R(pg, "(()=>{const t=tmTokens('%s','%s');return TM_HOOKS.marks().map(n=>{const i=TM_HOOKS.markInfo(n,t);return[n,i&&i.ratio,i&&i.color,i&&i.tok,TM_HOOKS.mark(n,{tokens:t}).indexOf('svg')>0]})})()" % (tid, mode))
            bad = [x for x in r if not (x[1] and x[1] >= 3 and x[4])]
            ok(not bad, '%s/%s marks reach 3:1' % (tid, mode), bad)
    R(pg, "tmApply('space')")
    ok(R(pg, "!!document.querySelector('#set .sh .tmgear svg')"), 'the Settings strip carries the gear')
    c1 = R(pg, "document.querySelector('#set .tmgear path').getAttribute('stroke')")
    R(pg, "tmApply('chart')")
    c2 = R(pg, "document.querySelector('#set .tmgear path').getAttribute('stroke')")
    ok(c1 != c2, 'the gear follows the theme (%s, %s)' % (c1, c2))
    ok(not errs, 'no page errors', errs[:2]); b.close()
print('TM4: %d/%d' % (N[1], N[0])); sys.exit(0 if N[0] == N[1] else 1)
