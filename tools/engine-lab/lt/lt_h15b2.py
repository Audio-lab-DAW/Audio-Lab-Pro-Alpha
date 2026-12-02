"""Task LT H15 B2 (lane J): forced style and layout in mid-frame (canvas fonts, canvas visibility, floating glass boxes) and the report's 'other'
split by name. Inserts lt_h15b2.js after lane J's H29 UI block and makes lane O's glfTick read boxes through ltGlfBox.
Run from the repository root: python3 tools/engine-lab/lt/lt_h15b2.py"""
import os, sys
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(H, '../../..'))
p = os.path.join(ROOT, 'index.html'); s = open(p, encoding='utf-8').read()
if 'task LT H15 B2 (lane J)' in s: print('H15 B2 already in index.html'); sys.exit(0)
A = "/* ===== end of lane J H29 UI ===== */\n"
assert s.count(A) == 1, 'H29 UI block missing'
G = "for(const[el,k] of C){if(!glfShown(el))continue;const r=el.getBoundingClientRect();"
assert s.count(G) == 1, 'glfTick anchor moved'
s = s.replace(G, "for(const[el,k] of C){const r=ltGlfBox(el,now);if(!r)continue;/* task LT H15 B2: boxes kept while nothing moves them */")
F = "if(!o||!h){D.classList.remove('lffold','lfpar');continue}"
assert s.count(F) == 1, 'lfFoldPaint anchor moved'
s = s.replace(F, "if(!o||!h){if(D.classList.contains('lffold')||D.classList.contains('lfpar'))D.classList.remove('lffold','lfpar');continue}/* task LT H15 B2: a remove of absent classes still wrote the attribute, which woke the live fix's observers, which ran this again: every frame */")
s = s.replace(A, A + open(os.path.join(H, 'lt_h15b2.js'), encoding='utf-8').read())
open(p, 'w', encoding='utf-8').write(s); print('H15 B2 inserted')
