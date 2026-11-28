"""The user's decision R1 (lane N): every song, old ones included, opens with the app's Hi-Fi default (on); the one-time
old-song note is dropped. Updates SQ1's block in place in index.html (sq1.js already carries the same text for a fresh insert).
Re-runnable: a file that already has it is left as it is. Anchors asserted unique.
  python3 tools/engine-lab/sq/sq_r1.py [index.html]"""
import sys, os, re, subprocess
H = os.path.dirname(os.path.abspath(__file__))
p = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
s = open(p, encoding='utf-8').read()
new = open(os.path.join(H, 'sq1.js'), encoding='utf-8').read().rstrip('\n') + '\n'
m = re.search(r'/\* ===== lane N \(task SQ1\).*?/\* ===== end of lane N SQ1 ===== \*/\n', s, flags=re.S)
assert m, 'SQ1 is not in the file'
old = m.group(0)
if old == new: print('R1 already in'); sys.exit(0)
assert "old:'This song was made before Hi-Fi mode" in old, 'unexpected SQ1 block'
s = s[:m.start()] + new + s[m.end():]
open(p, 'w', encoding='utf-8').write(s)
print('R1 applied (SQ1 block replaced in place)')
