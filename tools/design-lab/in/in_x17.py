"""Task IN-X17 (lane E): band listen on any spectrum. Edit script, unique asserted anchors.
  python3 tools/design-lab/in/in_x17.py [index.html]"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); P = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
s = open(P, encoding='utf-8').read()
if '/* ===== lane E (task IN-X17)' in s: print('IN-X17 already applied'); sys.exit(0)
assert '/* ===== lane E (task IN-A)' in s
def rep(s, old, new):
    assert s.count(old) == 1, (old[:90], s.count(old)); return s.replace(old, new)
s = rep(s, "function askChoice(title,text,btns,icon){", open(os.path.join(HERE, 'in_x17_block.js'), encoding='utf-8').read() + "function askChoice(title,text,btns,icon){")
open(P, 'w', encoding='utf-8').write(s); print('IN-X17 applied')
