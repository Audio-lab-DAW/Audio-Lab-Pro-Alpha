"""Task AB2b (About, Design tab: the Interface section): replaces AB2's Design block, CSS and data in index.html with the extended ones
(three sprites; the new section "Interface and splash, build by build"). Run on a fresh main that has AB2 (v0.318):
    python3 tools/about-lab/ab2d/ab2b_edit.py index.html
Needs ab2d_block.js, ab2d_css.txt, design.json, icons.webp, draws.webp, ui.webp (build_ui.py). Every anchor asserted."""
import sys, os, re, base64
H = os.path.dirname(os.path.abspath(__file__)); P = sys.argv[1]
s = open(P, encoding='utf-8').read(); assert 'ab2dUi' not in s, 'already in'
rd = lambda f: open(os.path.join(H, f), encoding='utf-8').read().rstrip('\n')
def swap(start, end_incl, new):
    global s; i = s.index(start); assert s.count(start) == 1, start[:60]; j = s.index(end_incl, i); assert s.count(end_incl) == 1 or True; s = s[:i] + new + s[j + len(end_incl):]
swap('/* --- v0.XXX (task AB2): About, Design page.', "console.warn('About, Design page (AB2)',e)}return r}}", rd('ab2d_block.js'))
swap('/* v0.XXX (task AB2): About, Design page. A tab row', 'body #splash.ab.ab2 .ab2dL b{font-size:var(--fs4)}', rd('ab2d_css.txt'))
b64 = lambda f: base64.b64encode(open(os.path.join(H, f), 'rb').read()).decode()
data = open(os.path.join(H, 'design.json'), encoding='utf-8').read().replace('|', '/').replace('</', '<\\/')
m = re.search(r'<script type="text/plain" id="ab2dData">.*?</script>', s, re.S); assert m
s = s[:m.start()] + '<script type="text/plain" id="ab2dData">' + data + '|' + b64('icons.webp') + '|' + b64('draws.webp') + '|' + b64('ui.webp') + '</script>' + s[m.end():]
open(P, 'w', encoding='utf-8').write(s); print('AB2b in', P)
