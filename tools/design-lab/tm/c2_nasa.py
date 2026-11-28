"""Task TM1 (lane S): C2 Space Race, three rings, made a little darker and more NASA in feel (the user, 28 Nov 2026, 18:31),
then the shipped colour sets written to tools/design-lab/tm/themes.json and themes/<id>.tokens.json.

  python3 tools/design-lab/tm/c2_nasa.py          build C2N, fit and measure it with the round 2 rules, write the files
  python3 tools/design-lab/tm/c2_nasa.py --check  measure only what is in tm/themes.json, exit 1 when a rule fails

Through tokens only: every surface about 0.025 lower in OKLCH lightness; the insignia-blue family (#0B3D91's hue) for
filled buttons and the accent; the flight-red family for record and over only; warm off-white console lettering; a phosphor
green for ok and the meter's low segment; cooler steel hairlines and a plotting-board grid; section labels in tracked capitals,
IBM Plex Mono numerals. No logos, insignia, mission patches, names or trademarks anywhere."""
import json, os, sys, copy, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
TH2 = os.path.join(HERE, '..', 'th2')
sys.path.insert(0, os.path.join(HERE, '..', 'th1'))
_s = importlib.util.spec_from_file_location('th2check', os.path.join(TH2, 'check.py'))
C = importlib.util.module_from_spec(_s); _s.loader.exec_module(C)
from colour import oklch, from_oklch, set_L

PICKS = [('orbit', 'A1', 'Orbit night'), ('chart', 'B1', 'Chart paper'), ('space', 'C2N', 'Space Race'), ('chalk', 'D2', 'Chalkboard'),
         ('blueprint', 'E2', 'Blueprint'), ('blueprint', 'E2L', 'Blueprint'), ('cutaway', 'G2', 'Cutaway nucleus'),
         ('rutherford', 'H1', 'Rutherford scattering'), ('patent', 'J2', 'Patent drawing'), ('patent', 'J2D', 'Patent drawing')]
SURF = ['bg', 'chrome', 'ruler', 'lane0', 'lane1', 'laneSel', 'panel', 'panel2', 'strip', 'display', 'glass', 'tip']
HUE_INSIGNIA = oklch('#0B3D91')[2]

def darker(c, d=.025):
    L, Ch, h = oklch(c); return from_oklch(max(.04, L - d), Ch, h)

def hue_to(c, h, chroma=None):
    L, Ch, _ = oklch(c); return from_oklch(L, Ch if chroma is None else chroma, h)

def build_c2n(c2):
    th = copy.deepcopy(c2); t = th['t']
    th.update(id='C2N', ver=2, name='Space Race, three rings (mission control night)', stars=4, src=None,
              desc='C2 made a little darker and closer to the mission-control rooms of the 1960s: a console blue-black ground, '
                   'the deep insignia blue for filled buttons, flight red for record only, warm console lettering, phosphor-green '
                   '"go" lights, steel hairlines and a plotting-board grid, labels in tracked capitals.',
              what=['Every surface about 0.025 darker (OKLCH lightness), the graphite kept.',
                    'Insignia blue for filled buttons and the accent, flight red for record and over, phosphor green for ok.',
                    'Warm off-white console lettering, steel hairlines, a plotting-board grid, labels in tracked capitals.'])
    for k in SURF: t[k] = darker(t[k])
    t['bg'] = hue_to(t['bg'], HUE_INSIGNIA)                       # console blue-black
    t['display'] = hue_to(t['display'], HUE_INSIGNIA)
    t['accentFill'] = from_oklch(.47, .14, HUE_INSIGNIA)           # the insignia blue family, lifted so white text and the panel edge read
    t['accent'] = from_oklch(.72, .11, HUE_INSIGNIA)              # line colour of the same blue
    t['accentD'] = t['accent']
    t['onAccent'] = '#FFFFFF'
    t['rec'] = '#F0402A'; t['over'] = '#FF6E57'; t['overD'] = '#FF6E57'   # flight red family: meanings unchanged
    t['ink'] = '#EEEAE0'; t['inkD'] = '#EEEAE0'; t['tipInk'] = '#EEEAE0'  # console lettering, never pure white
    t['lab'] = '#C3C9D3'; t['rulerTxt'] = '#C3C9D3'
    t['ok'] = '#4FD98C'; t['okS'] = '#4FD98C'; t['m1'] = '#4FD98C'; t['m0'] = '#17844F'   # phosphor "go" green
    t['line'] = '#2A3546'                                           # steel hairlines
    t['grid'] = '150,170,198'; t['gridK'] = 1.15
    t['tipEdge'] = '#6F7F99'
    th['style'] = dict(th['style'], caps=1, fNum='plex', fTitle='ui', dash=0, gridMinor=1.2)
    th.pop('fit', None); th.pop('m', None); th.pop('src', None)
    return th

def tokens_file(tid, th, name, pair):
    t = th['t']; col = {k: {'$type': 'color', '$value': v} for k, v in t.items() if isinstance(v, str) and v.startswith('#')}
    ext = dict(id=tid, version=th['id'], name=name, label=th['name'], mode=th['mode'], pair=pair, glassA=t['glassA'],
               glassFloor=round(th['m']['glass_floor'] or 0, 3), clipA=t['clipA'], grid=t['grid'], gridK=t['gridK'],
               pal=th['pal'], style=th['style'], icons=th['icons'])
    return {'$description': 'AudioLab theme %s (%s), task TM1; values from tools/design-lab/tm/themes.json, never typed by hand' % (name, th['id']),
            'color': col, '$extensions': {'audiolab': ext}}

def fails(th):
    m = th['m']; bad = [r['id'] for r in m['rules'] if r['fails']]
    bad += ['D %s/%s' % (d['a'], d['b']) for d in m['distinct'] if not d['ok']]
    if m['cvd_min'] < 10: bad.append('C %.1f' % m['cvd_min'])
    return bad

def main():
    src = json.load(open(os.path.join(TH2, 'themes.json')))['themes']
    by = {t['id']: t for t in src}
    if '--check' in sys.argv:
        out = json.load(open(os.path.join(HERE, 'themes.json')))['themes']; bad = []
        for th in out:
            th = copy.deepcopy(th); th['m'] = C.measure(th); f = fails(th)
            if f: bad.append((th['id'], f))
        print('tm themes:', 'PASS, %d colour sets' % len(out) if not bad else 'FAIL %s' % bad); sys.exit(1 if bad else 0)
    c2n = build_c2n(by['C2']); C.defaults(c2n); c2n['fit'] = C.fit(c2n); c2n['m'] = C.measure(c2n)
    out = []
    for tid, vid, name in PICKS:
        th = copy.deepcopy(c2n if vid == 'C2N' else by[vid])
        if vid != 'C2N': C.defaults(th); th['m'] = C.measure(th)
        th['tm'] = tid; out.append(th)
    bad = [(th['id'], fails(th)) for th in out if fails(th)]
    m = c2n['m']; R = {r['id']: r for r in m['rules']}
    print('C2N: %d of %d rules, cvd %.1f, glass floor %s, glassA %.2f' % (sum(not r['fails'] for r in m['rules']), len(m['rules']), m['cvd_min'], m['glass_floor'], c2n['t']['glassA']))
    print('C2N fit:', '; '.join('%s %s -> %s' % (e['tok'], str(e['was'])[:20], str(e['now'])[:20]) for e in c2n['fit']))
    print('L bg C2 %.3f -> C2N %.3f' % (oklch(by['C2']['t']['bg'])[0], oklch(c2n['t']['bg'])[0]))
    if bad: print('FAIL', bad); sys.exit(1)
    json.dump(dict(note='task TM1: the shipped colour sets (round 2 picks A1 B1 C2N D2 E2+E2L G2 H1 J2+J2D)', themes=out), open(os.path.join(HERE, 'themes.json'), 'w'), indent=1)
    os.makedirs(os.path.join(ROOT, 'themes'), exist_ok=True)
    for th in out:
        pair = th.get('pair'); fn = th['tm'] + ('' if not th.get('partner') else '-' + th['mode']) + '.tokens.json'
        json.dump(tokens_file(th['tm'], th, dict((p[1], p[2]) for p in PICKS)[th['id']], pair), open(os.path.join(ROOT, 'themes', fn), 'w'), indent=1)
    print('wrote tm/themes.json and themes/*.tokens.json: %d colour sets, all pass' % len(out))

if __name__ == '__main__':
    main()
