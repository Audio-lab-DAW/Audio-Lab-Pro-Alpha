"""task XT-EX5: safety stage worklet for user devices. Re-runnable: python3 tools/edits/taskXT_EX5.py [index.html]"""
import sys, re, os
P = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
s = open(P, encoding='utf-8').read()
BLK = open(os.path.join(os.path.dirname(__file__), 'taskXT_EX5_block.js'), encoding='utf-8').read()
if 'task XT-EX5)' in s or 'SAFETY STAGE FOR USER DEVICES (task XT-EX5)' in s:
    print('already applied'); sys.exit(0)
def rep(old, new):
    global s
    assert s.count(old) == 1, ('anchor', old[:60], s.count(old)); s = s.replace(old, new)
a = "XT_HOOKS.devices={check:xtDvCheck"
i = s.index(a); assert s.count(a) == 1; j = s.index('\n', i) + 1
s = s[:j] + BLK + s[j:]
rep("+'\\n;'+(typeof sndWL==='function'?sndWL():'')]", "+'\\n;'+(typeof XTSGWL==='string'?XTSGWL:'')+'\\n;'+(typeof sndWL==='function'?sndWL():'')]")
m = re.search(r"const VERSION='(\d+)\.(\d+)'", s); v = int(m.group(2)) + 1
rep(m.group(0), "const VERSION='%s.%d'" % (m.group(1), v))
open(P, 'w', encoding='utf-8').write(s)
print('ok', "%s.%d" % (m.group(1), v))
