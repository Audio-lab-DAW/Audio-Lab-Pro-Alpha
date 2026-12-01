#!/usr/bin/env python3
"""Task DV-11 (display-first devices, step 11: MIDI and analysis):
python3 tools/edits/taskDV11.py index.html 0.431
Needs DV-4 applied first. New JS before askChoice, new CSS before .dacv; nothing inside other blocks changes. Every replacement asserted unique; running it
twice changes nothing."""
import sys, os, re
F = sys.argv[1]; VER = sys.argv[2]
D = os.path.dirname(os.path.abspath(__file__))
s = open(F, encoding='utf-8').read()
if '(task DV-11)' in s:
    print('already applied'); sys.exit(0)
assert '(task DV-10)' in s, 'DV-10 first'
BLOCK = open(os.path.join(D, 'taskDV11_block.js'), encoding='utf-8').read().replace('v0.445', 'v' + VER)
CSS = open(os.path.join(D, 'taskDV11_css.txt'), encoding='utf-8').read().replace('v0.445', 'v' + VER)
old = re.findall(r"VERSION='(\d+\.\d+)'", s); assert len(old) == 1, old
assert tuple(map(int, VER.split('.'))) > tuple(map(int, old[0].split('.'))), (old, VER)
def rep(a, b):
    global s
    n = s.count(a); assert n == 1, (a[:70], n); s = s.replace(a, b)
rep('function askChoice(title,text,btns,icon){', BLOCK.rstrip('\n') + '\nfunction askChoice(title,text,btns,icon){')
rep('.dacv{display:flex;', CSS.rstrip('\n') + '\n.dacv{display:flex;')
rep("VERSION='%s'" % old[0], "VERSION='%s'" % VER)
open(F, 'w', encoding='utf-8').write(s); print('task DV-11 applied to', F, 'version', VER)
