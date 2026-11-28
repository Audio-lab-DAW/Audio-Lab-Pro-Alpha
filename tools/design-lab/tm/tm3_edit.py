"""Task TM3 (lane S): the app icon follows the theme. python3 tools/design-lab/tm/tm3_edit.py [index.html] [--release 0.3xx]
Inserts tm3_block.js after the TM1 block (before askChoice); unique anchors asserted; re-run on a fresh file after a rebase."""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
a = sys.argv[1:]; rel = None
if '--release' in a: i = a.index('--release'); rel = a[i + 1]; del a[i:i + 2]
P = a[0] if a else os.path.join(ROOT, 'index.html'); s = open(P, encoding='utf-8').read()
A = 'function askChoice(title,text,btns,icon){'
assert s.count(A) == 1 and 'task TM3 (lane S)' not in s and 'task TM1 (lane S): themes' in s
assert not re.search(r'TM_HOOKS\.iconFor=[^=]', s) and 'function tmIconFor' not in s
s = s.replace(A, open(os.path.join(HERE, 'tm3_block.js'), encoding='utf-8').read() + A, 1)
if rel:
    m = re.search(r"const VERSION='([0-9.]+)'", s); s = s.replace(m.group(0), "const VERSION='%s'" % rel, 1)
open(P, 'w', encoding='utf-8').write(s)
if rel:
    p = os.path.join(ROOT, 'desktop', 'update-notes.txt'); t = open(p, encoding='utf-8').read()
    l = 'Themes: the app icon follows the theme (Settings, Appearance, Icon follows theme; picking an icon by hand turns it off).'
    if l not in t: open(p, 'w', encoding='utf-8').write(l + '\n' + t)
print('TM3 block in', P)
