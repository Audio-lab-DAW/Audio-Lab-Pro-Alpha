"""Task AB2 (About, Design page): gathers every app icon design of rounds 1 to 9 and every splash / start screen drawing of rounds 1 to 4,
packs them into two small WebP sprites and writes the page's data (design.json). Run render_draw.py first (the drawings).
    python3 tools/about-lab/ab2d/build_design.py
Writes icons.webp (cells 80 x 80: big designs at 80, small icons at 64 in the cell's top left), draws.webp (cells 176 x 90) and design.json."""
import os, re, json, glob
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
IL = os.path.join(ROOT, 'tools', 'icon-lab'); DOCS = os.path.join(ROOT, 'docs')

def names(doc):
    out = {}
    for ln in open(os.path.join(DOCS, doc), encoding='utf-8'):
        m = re.match(r'^\| *([A-Z][A-Za-z0-9-]*)(?: ★)? *\| *([^|]+?) *\|(?: *([^|]+?) *\|)?', ln)
        if not m or m.group(1) in out: continue
        n = m.group(2)
        if m.group(3) and re.fullmatch(r'[A-Z][A-Za-z0-9]{0,3}(, [A-Z][A-Za-z0-9]{0,3})*', n): n = m.group(3)
        n = re.split(r'[:;(]', n)[0].strip()
        if len(n) > 44: n = n[:44].rsplit(' ', 1)[0] + '…'
        out[m.group(1)] = n[:1].upper() + n[1:]
    return out

def find(rdir, did, small=False):
    pats = ([f'{did}-P2-32@2x.png', f'{did}-P2-64-at32.png', f'{did}-P*-32@2x.png', f'{did}-P*-64-at32.png'] if small
            else [f'{did}-P2-128.png', f'{did}-P*-128.png'])
    for p in pats:
        L = sorted(glob.glob(os.path.join(IL, rdir, 'renders*', '**', p), recursive=True))
        if L: return L[0]
    raise SystemExit('missing ' + rdir + ' ' + did)

ICON_ROUNDS = []  # (round label, date, [(key, id, name, file, small, pick)])
pk = json.load(open(os.path.join(ROOT, 'desktop', 'icon-assets', 'picker', 'icons.json')))
r1 = [('r1-w7', 'W7', 'Ocean Yellow, zoomed and tilted (shortcut)', os.path.join(ROOT, 'desktop', 'icon-assets', 'shortcut', 'shortcut-L.png'), 0, 1)]
for g in pk['groups'][1:]:
    for i in g['icons']:
        r1.append(('r1-' + i['id'], i.get('design_code', '') or i['id'], i['name'], os.path.join(ROOT, 'desktop', 'icon-assets', 'picker', 'thumb', i['id'] + '.png'), 0, 1 if i['id'] == 'ocean-yellow' else 0))
r1.insert(0, r1.pop([k for k, x in enumerate(r1) if x[0] == 'r1-ocean-yellow'][0]))
ICON_ROUNDS.append(('1', 'to 26 Nov', 'The first picker: the atom in fifty looks; Ocean Yellow, then its W7 crop', r1))

def rnd(label, date, note, rdir, doc, big, small, picks, extra=None):
    nm = names(doc); nm.update(extra or {}); L = []
    for d in big: L.append((f'r{label}-{d}', d, nm.get(d, d), find(rdir if not isinstance(d, tuple) else d[1], d), 0, int(d in picks)))
    for d in small: L.append((f'r{label}-s-{d}', d, nm.get(d, d), find(rdir, d, True), 1, int(d in picks)))
    ICON_ROUNDS.append((label, date, note, L))

rnd('2', '27 Nov', 'Science style: the splash’s drawings in the tile', 'round2', 'app-icon-round-2.md', [f'I{i}' for i in range(15)], [], {'I7', 'I4', 'I5', 'I12'})
rnd('3', '27 Nov', 'The dipole field, centred on the nucleus', 'round3', 'app-icon-round-3.md', [f'J{i}' for i in range(1, 12)], [], {'J3', 'J4', 'J6', 'J8', 'J9', 'J10'})
rnd('4', '27 Nov', 'J3 and J4 refined, and the small J9', 'round4', 'app-icon-round-4.md', ['K1', 'K2', 'K3', 'K4', 'K5', 'M1', 'M2', 'M3', 'M4', 'M5', 'H1', 'H2'], ['S1', 'S2', 'S3', 'S4'], {'K5', 'M3', 'M5', 'S1'})
# round 5: 5, 5b (tapered), 5c (the Earth and the Moon), 5s (small icons)
n5 = names('app-icon-round-5.md'); n5.update(names('app-icon-round-5c.md')); n5.update(names('app-icon-small-sizes.md'))
L = []
for d in ['K5a', 'K5b', 'K5c', 'K5d', 'K5e', 'K5f', 'M5a', 'M5b', 'M5c', 'M5d', 'M5e', 'M5f', 'K5a-T1', 'K5a-T2', 'K5a-T3', 'K5a-T4', 'M5d-T1', 'M5d-T2', 'M5d-T3']:
    L.append(('r5-' + d, d, n5.get(d, d), find('round5', d), 0, int(d in {'K5a', 'M5d'})))
for d in ['E%d' % i for i in range(1, 9)]: L.append(('r5-' + d, d, n5.get(d, d), find('round5c', d), 0, 0))
for d in ['KS1', 'KS2', 'KS3', 'KS4', 'KS5', 'MS1', 'MS2', 'MS3', 'MS4', 'MS5']: L.append(('r5-s-' + d, d, n5.get(d, d), find('round5', d, True), 1, int(d == 'MS2')))
for d in ['ES1', 'ES2', 'ES3', 'ES4']: L.append(('r5-s-' + d, d, n5.get(d, d), find('round5c', d, True), 1, 0))
for d in ['MS2a', 'MS2b', 'MS2c', 'MS2d', 'MC1', 'MC2', 'MC3']: L.append(('r5-s-' + d, d, n5.get(d, d), find('round5s', d, True), 1, 0))
ICON_ROUNDS.append(('5', '28 Nov', 'Depth, then tapered rings, the Earth and the Moon, and the small sizes', L))
rnd('6', '28 Nov', 'K5a and the Earth and Moon, drawn anew', 'round6', 'app-icon-round-6.md', ['K6a', 'K6b', 'K6c', 'K6d', 'E6a', 'E6b', 'E6c', 'E6d', 'E6e'], ['KS6', 'KS7', 'KS8', 'ES5', 'ES6', 'ES7'], {'E6c', 'E6d', 'E6e', 'KS8'})
rnd('7', '28 Nov', 'New shapes: the belts, the Moon, the field', 'round7', 'app-icon-round-7.md', ['G%d' % i for i in range(1, 8)], ['S1', 'S2', 'S3', 'S4'], {'S3'})
rnd('8', '28 Nov', 'Close to E6c, E6d and E6e', 'round8', 'app-icon-round-8.md', ['E6c-1', 'E6c-2', 'E6c-3', 'E6d-1', 'E6d-2', 'E6d-3', 'E6e-1', 'E6e-2', 'E6e-3'], ['S3a', 'S3b', 'S3c', 'S3d'], {'E6c-3', 'E6d-1', 'E6e-1', 'S3a'})
rnd('9', '28 Nov', 'E6e-1 flatter, and with the globe grid: the final icon', 'round9', 'app-icon-round-9.md', ['F1', 'F2', 'F3', 'F4', 'FG1', 'FG2', 'G1', 'G2', 'G3', 'G4'], ['S3e', 'S3f'], {'G3'})

# the family tree: [from, to, main] (main = the picked lineage, amber; the rest faded)
ICON_TREE = [['r1-ocean-yellow', 'r2-I7', 1], ['r2-I7', 'r3-J3', 1], ['r3-J3', 'r4-K5', 1], ['r3-J3', 'r4-M5', 1], ['r4-K5', 'r5-K5a', 1], ['r4-M5', 'r5-M5d', 1],
             ['r5-K5a', 'r6-E6e', 1], ['r5-M5d', 'r6-E6e', 1], ['r6-E6e', 'r8-E6e-1', 1], ['r8-E6e-1', 'r9-G3', 1],
             ['r1-ocean-yellow', 'r1-w7', 0], ['r1-w7', 'r2-I5', 0], ['r2-I5', 'r3-J9', 0], ['r3-J3', 'r3-J4', 0], ['r4-M5', 'r4-M3', 0],
             ['r5-M5d', 'r6-E6c', 0], ['r5-M5d', 'r6-E6d', 0], ['r6-E6c', 'r8-E6c-3', 0], ['r6-E6d', 'r8-E6d-1', 0], ['r8-E6c-3', 'r9-G3', 0],
             ['r4-s-S1', 'r5-s-MS2', 0], ['r5-s-MS2', 'r6-s-KS8', 0], ['r6-s-KS8', 'r7-s-S3', 0], ['r7-s-S3', 'r8-s-S3a', 0]]

# drawings: (key, file, id, name, pick, final)
D = lambda k, i, n, p=0, f=0: ('d-' + k, k + '.png', i, n, p, f)
DRAW_ROUNDS = [
 ('1', '27 Nov', 'The loading splash and four start screen layouts', [
   D('r1-dipole', 'S1', 'Dipole field', 1), D('r1-moons', 'S2', 'Moons in resonance', 1, 1), D('r1-harm', 'S3', 'Harmonograph'), D('r1-chart', 'S4', 'Orbit chart'), D('r1-spec', 'S5', 'Spectrogram'),
   D('r1-W1', 'W1', 'Card over the drawing', 1, 1), D('r1-W2', 'W2', 'Drawing in a side panel'), D('r1-W3', 'W3', 'Search first, drawing behind'), D('r1-W4', 'W4', 'Dashboard with tabs')]),
 ('2', '28 Nov', 'More drawings for the random set, and the dipole’s particles', [
   D('r2-chladni', 'R1', 'Chladni plate'), D('r2-pend', 'R2', 'Pendulum wave'), D('r2-twodip', 'R3', 'Two magnets'), D('r2-interf', 'R4', 'Wave interference', 1, 1), D('r2-vdp', 'R5', 'Phase portrait', 1),
   D('r2-liss', 'R6', 'Lissajous figure', 1, 1), D('r2-trap', 'R7', 'TRAPPIST-1', 1, 1), D('r2-four', 'R8', 'Fourier series', 1),
   D('r2-dipF1', 'F1', 'Field flow, closed loops', 1), D('r2-dipF2', 'F2', 'Field flow, even'), D('r2-dipF3', 'F3', 'Trapped particles')]),
 ('3', '28 Nov', 'Particles, phase, Fourier and six new drawings', [
   D('r3-dipP0', 'P0', 'Dipole, plain dots'), D('r3-dipP1', 'P1', 'Gyrating charges'), D('r3-dipP2', 'P2', 'Field strength as density', 1), D('r3-dipP3', 'P3', 'Energy', 1), D('r3-dipP4', 'P4', 'Radiation belt', 1), D('r3-dipP5', 'P5', 'Aurora at the poles', 1),
   D('r3-phLor', 'PH1', 'Lorenz attractor', 1), D('r3-phFlow', 'PH2', 'Flow onto the limit cycle', 1), D('r3-phPoin', 'PH3', 'Poincaré section', 1), D('r3-phBif', 'PH4', 'Road to chaos'),
   D('r3-fsAtom', 'FS1', 'Circles draw the atom'), D('r3-fsStack', 'FS2', 'One sound, two views', 1), D('r3-fsGibbs', 'FS3', 'Gibbs effect', 1), D('r3-fsUnc', 'FS4', 'Short in time, wide in frequency', 1),
   D('r3-drum', 'N1', 'Drum head', 1, 1), D('r3-string', 'N2', 'Plucked string', 1, 1), D('r3-mach', 'N3', 'Mach cone', 1), D('r3-hydro', 'N4', 'Hydrogen atom', 1, 1), D('r3-chirp', 'N5', 'Gravitational wave', 1), D('r3-light', 'N6', 'Light wave', 1)]),
 ('4', '28 Nov', 'The final set, with a Mandelbrot zoom', [
   D('r4-dipP5', 'P5', 'Dipole, aurora pulse', 0, 1), D('r4-dipP3', 'P3', 'Dipole, energy', 0, 1), D('r4-dipP2', 'P2', 'Dipole, field strength', 0, 1), D('r4-dipP4', 'P4', 'Dipole, radiation belt', 0, 1),
   D('r4-phLor', 'PH1', 'Lorenz attractor', 0, 1), D('r4-phFlow', 'PH2', 'Flow onto the limit cycle', 0, 1), D('r4-phPoin', 'PH3', 'Poincaré section', 0, 1), D('r4-OLD', 'PH4', 'Fractal road to chaos'), D('r4-phFrac', 'PH4', 'Mandelbrot zoom', 0, 1),
   D('r4-fsWind', 'FS1', 'Winding a wave', 0, 1), D('r4-fsStack', 'FS2', 'One sound, two views', 0, 1), D('r4-fsGibbs', 'FS3', 'Gibbs effect', 0, 1), D('r4-fsUnc', 'FS4', 'Short in time, wide in frequency', 0, 1),
   D('r4-drum', 'N1', 'Drum head', 0, 1), D('r4-string', 'N2', 'Plucked string', 0, 1), D('r4-mach', 'N3', 'Mach cone', 0, 1), D('r4-hydro', 'N4', 'Hydrogen atom', 0, 1), D('r4-chirp', 'N5', 'Gravitational wave', 0, 1), D('r4-light', 'N6', 'Light wave', 0, 1)])]
DRAW_TREE = [['d-r1-dipole', 'd-r2-dipF1', 1], ['d-r2-dipF1', 'd-r3-dipP5', 1], ['d-r2-dipF1', 'd-r3-dipP3', 1], ['d-r2-dipF1', 'd-r3-dipP2', 1], ['d-r2-dipF1', 'd-r3-dipP4', 1],
             ['d-r3-dipP5', 'd-r4-dipP5', 1], ['d-r3-dipP3', 'd-r4-dipP3', 1], ['d-r3-dipP2', 'd-r4-dipP2', 1], ['d-r3-dipP4', 'd-r4-dipP4', 1],
             ['d-r2-vdp', 'd-r3-phFlow', 0], ['d-r3-phBif', 'd-r4-OLD', 0], ['d-r4-OLD', 'd-r4-phFrac', 0],
             ['d-r2-four', 'd-r3-fsStack', 0], ['d-r3-fsAtom', 'd-r4-fsWind', 0],
             ['d-r3-drum', 'd-r4-drum', 0]]

# --- sprites
COLS = 16; cells = [t for r in ICON_ROUNDS for t in r[3]]
sp = Image.new('RGBA', (COLS * 80, ((len(cells) + COLS - 1) // COLS) * 80), (0, 0, 0, 0)); idx = {}
for n, (key, did, nm, f, small, p) in enumerate(cells):
    im = Image.open(f).convert('RGBA'); s = 64 if small else 80
    if im.size != (s, s): im = im.resize((s, s), Image.LANCZOS)
    sp.paste(im, ((n % COLS) * 80, (n // COLS) * 80)); idx[key] = n
sp.save(os.path.join(HERE, 'icons.webp'), 'WEBP', quality=72, method=6)
DC = 8; dcells = [t for r in DRAW_ROUNDS for t in r[3]]
ds = Image.new('RGB', (DC * 176, ((len(dcells) + DC - 1) // DC) * 90))
for n, (key, f, *_r) in enumerate(dcells):
    im = Image.open(os.path.join(HERE, 'out', 'draw', f)).convert('RGB'); w, h = im.size
    if f.startswith('r1-W'): im = im.resize((176, 90), Image.LANCZOS)   # the layouts: the whole window
    else: cw, ch = 404, 206; im = im.crop(((w - cw) // 2, (h - ch) // 2, (w + cw) // 2, (h + ch) // 2)).resize((176, 90), Image.LANCZOS)
    ds.paste(im, ((n % DC) * 176, (n // DC) * 90))
ds.save(os.path.join(HERE, 'draws.webp'), 'WEBP', quality=80, method=6)
data = {'ic': {'cols': COLS, 'rounds': [[r[0], r[1], r[2], [[k, i, nm, sm, p] for (k, i, nm, f, sm, p) in r[3]]] for r in ICON_ROUNDS], 'tree': ICON_TREE},
        'dr': {'cols': DC, 'rounds': [[r[0], r[1], r[2], [[k, i, nm, p, fi] for (k, f, i, nm, p, fi) in r[3]]] for r in DRAW_ROUNDS], 'tree': DRAW_TREE}}
keys = {t[0] for r in data['ic']['rounds'] for t in r[3]} | {t[0] for r in data['dr']['rounds'] for t in r[3]}
for a, b, _ in ICON_TREE + DRAW_TREE: assert a in keys and b in keys, (a, b)
json.dump(data, open(os.path.join(HERE, 'design.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('icons', len(cells), 'big', sum(1 for c in cells if not c[4]), 'small', sum(1 for c in cells if c[4]), 'picks', sum(c[5] for c in cells), os.path.getsize(os.path.join(HERE, 'icons.webp')))
print('drawings', len(dcells), os.path.getsize(os.path.join(HERE, 'draws.webp')), 'json', os.path.getsize(os.path.join(HERE, 'design.json')))
