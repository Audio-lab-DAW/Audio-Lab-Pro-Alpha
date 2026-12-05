"""task XT-EX4: user device frame, My devices, presets. Re-runnable: python3 tools/edits/taskXT_EX4.py [index.html]"""
import sys, re, os
P = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
s = open(P, encoding='utf-8').read()
BLK = open(os.path.join(os.path.dirname(__file__), 'taskXT_EX4_block.js'), encoding='utf-8').read()
if 'task XT-EX4)' in s:
    print('already applied'); sys.exit(0)
a = "XT_HOOKS.safety={build:xtSgBuild"
assert s.count(a) == 1
i = s.index(a); j = s.index('\n', i) + 1
s = s[:j] + BLK + s[j:]
m = re.search(r"const VERSION='(\d+)\.(\d+)'", s); v = int(m.group(2)) + 1
s = s.replace(m.group(0), "const VERSION='%s.%d'" % (m.group(1), v), 1)
open(P, 'w', encoding='utf-8').write(s)
print('ok', "%s.%d" % (m.group(1), v))
