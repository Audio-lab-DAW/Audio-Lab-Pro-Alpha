"""Task TM1 (lane S): put the themes block into index.html.

  python3 tools/design-lab/tm/tm1_edit.py [index.html]                 insert the block (JS before askChoice, CSS before .dacv)
  python3 tools/design-lab/tm/tm1_edit.py [index.html] --release 0.3xx also set VERSION, the update-notes line and the docs rows

Unique anchors, asserted. Re-run on a fresh file after every rebase. TM_THEMES comes from tools/design-lab/tm/themes.json
(written by c2_nasa.py), TM_RULES from the round 2 rules of tools/design-lab/th2/check.py, so nothing is typed by hand."""
import json, os, re, sys, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
args = [a for a in sys.argv[1:]]
rel = None
if '--release' in args:
    i = args.index('--release'); rel = args[i + 1]; del args[i:i + 2]
PATH = args[0] if args else os.path.join(ROOT, 'index.html')
src = open(PATH, encoding='utf-8').read()
A_JS = 'function askChoice(title,text,btns,icon){'
A_CSS = '.dacv{display:flex;'
for a in (A_JS, A_CSS):
    assert src.count(a) == 1, 'anchor not unique: ' + a
assert 'task TM1 (lane S): themes' not in src, 'TM1 block already in the file'
for name in ('TMS', 'TM_THEMES', 'tmApply', 'tmPaint', 'TM_HOOKS', 'tmContrast'):
    assert not re.search(r'\b(const|let|var|function)\s+' + name + r'\b', src), 'name taken: ' + name

# the theme sets, grouped by theme id
D = json.load(open(os.path.join(HERE, 'themes.json')))['themes']
NAMES = {'orbit': 'Orbit night', 'chart': 'Chart paper', 'space': 'Space Race', 'chalk': 'Chalkboard', 'blueprint': 'Blueprint',
         'cutaway': 'Cutaway nucleus', 'rutherford': 'Rutherford scattering', 'patent': 'Patent drawing'}
TT = {}
for th in D:
    tid = th['tm']; e = TT.setdefault(tid, dict(name=NAMES[tid], mode=th['mode'] if not th.get('partner') else None, sets={}))
    if not th.get('partner'): e['mode'] = th['mode']
    t = {k: v for k, v in th['t'].items()}
    e['sets'][th['mode']] = dict(v=th['id'], mode=th['mode'], name=th['name'], t=t, pal=th['pal'], style=th['style'], icons=th['icons'],
                                 floor=round(th['m']['glass_floor'] or 0, 2))
assert list(TT) == ['orbit', 'chart', 'space', 'chalk', 'blueprint', 'cutaway', 'rutherford', 'patent'], list(TT)
assert TT['space']['sets']['dark']['v'] == 'C2N' and set(TT['blueprint']['sets']) == {'dark', 'light'} and set(TT['patent']['sets']) == {'dark', 'light'}

_s = importlib.util.spec_from_file_location('th2check', os.path.join(HERE, '..', 'th2', 'check.py'))
C = importlib.util.module_from_spec(_s); _s.loader.exec_module(C)
RULES = [[r[0], r[2], [s for s in r[3] if s != '@glass'], r[4], r[5].get('lc'), r[5].get('wc')] for r in C.B.RULES]

js = open(os.path.join(HERE, 'tm1_block.js'), encoding='utf-8').read()
js = js.replace('/*TM_THEMES*/{}', json.dumps(TT, separators=(',', ':')), 1).replace('/*TM_RULES*/[]', json.dumps(RULES, separators=(',', ':')), 1)
css = open(os.path.join(HERE, 'tm1_block.css'), encoding='utf-8').read()
src = src.replace(A_JS, js + A_JS, 1).replace(A_CSS, css + A_CSS, 1)

if rel:
    m = re.search(r"const VERSION='([0-9.]+)'", src); assert m
    src = src.replace(m.group(0), "const VERSION='%s'" % rel, 1)
open(PATH, 'w', encoding='utf-8').write(src)
print('TM1 block in %s (%d themes, %d colour sets, %d rules)%s' % (PATH, len(TT), sum(len(e['sets']) for e in TT.values()), len(RULES), ', VERSION ' + rel if rel else ''))

if rel:
    def add(path, after_re, line, once):
        p = os.path.join(ROOT, path); s = open(p, encoding='utf-8').read()
        if once in s: return
        m = list(re.finditer(after_re, s, re.M)); assert m, (path, after_re)
        k = m[-1].end(); s = s[:k] + '\n' + line + s[k:]; open(p, 'w', encoding='utf-8').write(s)
    add('docs/settings-ids.md', r'^\| `appearance\.[^\n]*$',
        '| `appearance.theme` | Theme | `theme` | %s |\n| `appearance.themeFollow` | Follow system appearance | `themeFollow` | %s |\n| `appearance.iconFollow` | Icon follows theme | `iconFollow` | %s |' % (rel, rel, rel), '`appearance.theme`')
    add('docs/commands.md', r'^\| `view\.[^\n]*$',
        '| `view.themeNext` | Next theme (lane S, task TM1) |  |  | %s |\n| `view.themePick` | Choose a theme… (opens Settings, Appearance, at the Theme block) (lane S, task TM1) |  |  | %s |' % (rel, rel), '`view.themeNext`')
    p = os.path.join(ROOT, 'docs', 'ids.md'); s = open(p, encoding='utf-8').read()
    if 'settings.theme.card' not in s:
        s = s.rstrip('\n') + '\n\n## Settings, the Theme block (lane S, task TM1): written as `data-al` by the code itself\n\n' + \
            '- `settings.theme.card`: a theme card, with `data-tm` = the theme id (%s)\n- `settings.theme.follow`: Follow system appearance (%s)\n- `settings.theme.icon`: Icon follows theme (%s)\n' % (rel, rel, rel)
        open(p, 'w', encoding='utf-8').write(s)
    p = os.path.join(ROOT, 'desktop', 'update-notes.txt'); s = open(p, encoding='utf-8').read()
    line = 'Themes: eight themes in Settings, Appearance (Orbit night, Chart paper, Space Race, Chalkboard, Blueprint, Cutaway nucleus, Rutherford scattering, Patent drawing), switched live, no reload.'
    if line not in s: open(p, 'w', encoding='utf-8').write(line + '\n' + s)
    print('release rows written for', rel)
