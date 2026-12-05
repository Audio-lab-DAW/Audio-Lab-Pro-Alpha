"""task XT-EX7: Workshop Make tab. Re-runnable: python3 tools/edits/taskXT_EX7.py [index.html]"""
import sys, re, os
P = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
s = open(P, encoding='utf-8').read()
BLK = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'taskXT_EX7_block.js'), encoding='utf-8').read()
if 'WORKSHOP: MAKE TAB (v' in s:
    print('already applied'); sys.exit(0)
a = "/* ===================== USER DEVICES: FRAME, MY DEVICES, PRESETS"
m = re.search(r"const VERSION='(\d+)\.(\d+)'", s); v = '%s.%03d' % (m.group(1), int(m.group(2)) + 1)
assert s.count(a) == 1
s = s.replace(a, BLK.replace('(v0.693,', '(v%s,' % v) + a)
s = s.replace(m.group(0), "const VERSION='%s'" % v, 1)
open(P, 'w', encoding='utf-8').write(s)
print('ok', v)
