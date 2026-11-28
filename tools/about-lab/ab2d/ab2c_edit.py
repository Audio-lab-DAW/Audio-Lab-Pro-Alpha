"""Task AB2c (About: the Sound engine tab): replaces AB2b's Design block and CSS in index.html with the three-tab version (data stays).
    python3 tools/about-lab/ab2d/ab2c_edit.py index.html     Every anchor asserted."""
import sys, os
H = os.path.dirname(os.path.abspath(__file__)); P = sys.argv[1]
s = open(P, encoding='utf-8').read(); assert 'ab2eP' not in s, 'already in'
rd = lambda f: open(os.path.join(H, f), encoding='utf-8').read().rstrip('\n')
def swap(start, end_incl, new):
    global s; assert s.count(start) == 1, start[:60]; i = s.index(start); j = s.index(end_incl, i); s = s[:i] + new + s[j + len(end_incl):]
swap('/* --- v0.XXX (task AB2): About, Design page.', "console.warn('About, Design page (AB2)',e)}return r}}", rd('ab2d_block.js'))
swap('/* v0.XXX (task AB2): About, Design page. A tab row', '#splash.ab2 .ab2dPl{flex:1 0 100%;margin:4px 0 0;font:var(--fw5) var(--fs1)/15px var(--ffu);color:var(--dmut)}', rd('ab2d_css.txt').replace('\n/* task AB2c', '\n/* task AB2c', 1))
open(P, 'w', encoding='utf-8').write(s); print('AB2c in', P)
