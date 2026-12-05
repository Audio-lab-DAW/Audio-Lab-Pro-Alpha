"""task XT-EX3: device file format, checker, builder. Re-runnable: python3 tools/edits/taskXT_EX3.py [index.html]"""
import sys, re, os
P = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
s = open(P, encoding='utf-8').read()
BLK = open(os.path.join(os.path.dirname(__file__), 'taskXT_EX3_block.js'), encoding='utf-8').read()
if 'task XT-EX3)' in s:
    print('already applied'); sys.exit(0)
def rep(old, new):
    global s
    assert s.count(old) == 1, ('anchor', old[:60], s.count(old)); s = s.replace(old, new)
# after the EX2 block: find its end by the XT_HOOKS.themes line
m = re.search(r"XT_HOOKS\.themes=[^\n]*\n", s); assert m, 'themes hook'
s = s[:m.end()] + BLK + s[m.end():]
m = re.search(r"const VERSION='(\d+)\.(\d+)'", s); v = int(m.group(2)) + 1
rep(m.group(0), "const VERSION='%s.%d'" % (m.group(1), v))
open(P, 'w', encoding='utf-8').write(s)
ver = "%s.%d" % (m.group(1), v)
c = open('docs/commands.md', encoding='utf-8').read()
if 'Device files (task XT-EX3' not in c:
    c += "\n## Device files (task XT-EX3, v%s)\n\n`.audiolabdevice` is plain JSON read as data (`xtDvCheck`, `XT_HOOKS.devices.check/read`): at most 16 knobs, 24 blocks, 64 wires, ids unique, a feedback loop needs a delay, gain inside a loop capped at 95%%, formulas parsed by `xtDvExpr` (no eval), unknown keys listed and ignored, a newer format refused. `XT_HOOKS.devices.build(ctx, d, vals)` returns `{in, out, set, bypass, dispose}` for a live or offline context. Not connected to any track yet (EX4 frame, EX5 safety stage first).\n" % ver
    open('docs/commands.md', 'w', encoding='utf-8').write(c)
print('ok', ver)
