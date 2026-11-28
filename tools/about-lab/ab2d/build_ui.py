"""Task AB2b (About, Design page, Interface section): packs the interface pictures (real old builds from git tags, today's build, and the
"before" screenshots the pick pages were made with) into ui.webp (cells 272 x 154) and adds "ui" to design.json. Run after build_design.py,
shoot_old.py and shoot_now.py:   python3 tools/about-lab/ab2d/build_ui.py"""
import os, json
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); DL = os.path.join(H, '..', '..', 'design-lab'); SH = os.path.join(H, 'shots')
CW, CH, COLS = 272, 154, 6
def fit(path, box=None, pad=False, contain=False):
    im = Image.open(path).convert('RGB')
    if box: im = im.crop(box)
    if contain:  # a tall card: whole, centred on the page colour
        sc = CH / im.height; im = im.resize((round(im.width * sc), CH), Image.LANCZOS); c = Image.new('RGB', (CW, CH), (10, 15, 24)); c.paste(im, ((CW - im.width) // 2, 0)); return c
    r = CW / CH
    if pad:  # a wide strip: centred on the page colour
        sc = CW / im.width; im = im.resize((CW, max(1, round(im.height * sc)))); c = Image.new('RGB', (CW, CH), (10, 15, 24)); c.paste(im, (0, (CH - im.height) // 2)); return c
    w, h = im.size
    if w / h > r: nw = round(h * r); im = im.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
    else: nh = round(w / r); im = im.crop((0, 0, w, nh))
    return im.resize((CW, CH), Image.LANCZOS)
P = lambda *a: os.path.join(*a)
T = []  # (key, id, name, file/box, pick, group)
def add(k, i, name, im, pk=0): T.append((k, i, name, im, pk))
R = []  # rounds: (label, date, note, picks line, [keys])
def rnd(label, date, note, picks, items):
    L = []
    for k, i, name, im, pk in items: add(k, i, name, im, pk); L.append(k)
    R.append((label, date, note, picks, L))
rnd('Builds', '23 to 28 Nov', 'The whole window in six real builds, from the first version of the interface to today', 'The real app of each version, opened with the same demo song. The look moved from flat panels to glass, display-first devices and the science drawings.', [
    ('b115', 'v0.115', 'Version 0.115, 23 November', fit(P(SH, 'v0.115.0.png')), 0), ('b130', 'v0.130', 'Version 0.130, 24 November', fit(P(SH, 'v0.130.0.png')), 0),
    ('b140', 'v0.140', 'Version 0.140, 24 November', fit(P(SH, 'v0.140.0.png')), 0), ('b158', 'v0.158', 'Version 0.158, 25 November', fit(P(SH, 'v0.158.0.png')), 0),
    ('b270', 'v0.270', 'Version 0.270, 27 November', fit(P(SH, 'v0.270.0.png')), 0), ('bnow', 'v0.320', 'Version 0.320, 28 November', fit(P(SH, 'now.png')), 1)])
BX = (430, 130, 850, 590)
rnd('Splash', '23 to 28 Nov', 'The loading splash itself, as the real builds showed it', 'AudioLab Studio with a particle logo, then AudioLab Pro with the atom and the loading bar, then the science drawings (the dipole field, the moons in resonance) behind it. The drawings that rotate on the splash and the start screen are in the section above.', [
    ('p115', 'v0.115', 'Splash of version 0.115', fit(P(SH, 'splash_v0.115.0.png'), BX, contain=True), 0), ('p130', 'v0.130', 'Splash of version 0.130', fit(P(SH, 'splash_v0.130.0.png'), BX, contain=True), 0),
    ('p158', 'v0.158', 'Splash of version 0.158', fit(P(SH, 'splash_v0.158.0.png'), BX, contain=True), 0), ('p270', 'v0.270', 'Splash of version 0.270', fit(P(SH, 'splash_v0.270.0.png'), BX, contain=True), 0),
    ('pnow', 'v0.320', 'Splash of version 0.320', fit(P(SH, 'splash_now.png'), BX, contain=True), 1)])
rnd('Look', '26 to 27 Nov', 'Design round 1 (the look), directions round 3 (scientific and beyond), the glass engine and the type scale', 'Round 1: A0 B0 C1 D3 E0 F4 G2 H0 (today’s colours, Inter on a strict scale, full glass, glass mixer strips, display-first devices). Round 3: DS7 Liquid glass science, G2 W3 L2 A2 M1 N2.', [
    ('l228', 'v0.228', 'Reference screenshot of v0.228, the build the design rounds started from', fit(P(DL, 'dr3', 'today-v0228.jpg')), 0), ('lnow', 'now', 'Today’s window', fit(P(SH, 'now_full.png')), 1)])
rnd('Arrange', '27 Nov', 'Design round 2 (arrangement, piano roll) and the lines round (DR6)', 'Round 2: A3 P3 B3 T2 | AW1 PK2 TM2. Lines: L5 R3 P1 S0 T2 Z2 (fine graticule lines, a ruler that shows more as you zoom).', [
    ('a1', 'v0.228', 'Arrangement before round 2 (v0.228)', fit(P(DL, 'page', 'today', 'arrangement_dark.jpg')), 0), ('a3', 'now', 'Arrangement today', fit(P(SH, 'now_arr.png')), 1),
    ('a2', 'v0.228', 'Piano roll before round 2 (v0.228)', fit(P(DL, 'page', 'today', 'pianoroll_dark.jpg')), 0), ('a4', 'now', 'Piano roll today', fit(P(SH, 'now_pr.png')), 1)])
rnd('Browser', '27 Nov', 'Design round 2: the instrument browser and the transport bar', 'Round 2 picks AW1 PK2 TM2 for the browser, presets and transport.', [
    ('c1', 'v0.228', 'Browser before round 2 (v0.228)', fit(P(DL, 'page', 'today', 'browser_dark.jpg')), 0), ('c3', 'now', 'Browser today', fit(P(SH, 'now_browser.png')), 1),
    ('c2', 'v0.228', 'Transport before round 2 (v0.228)', fit(P(DL, 'page', 'today', 'transport_dark.jpg'), (0, 0, 520, 74), pad=True), 0), ('c4', 'now', 'Transport today', fit(P(SH, 'now_transport.png'), (0, 0, 520, 74), pad=True), 1)])
rnd('Mixer', '27 Nov', 'Design round 4: meters, scopes and analyzers; the mixer and its devices', 'Round 4: M2 | L2 | S2 | O0 O1 O4 | G1 G3 G4 | E3 | V1 viridis | C1 | D1 (Flat bars faders, the half pan dial and the stereo fields stay; every read-out gets a unit).', [
    ('m1', 'v0.228', 'Mixer before round 4 (v0.228)', fit(P(DL, 'dr3', 'today', 'mixer_1280.png')), 0), ('m2', 'now', 'Mixer today', fit(P(SH, 'now_mixer.png')), 1)])
rnd('Menus', '27 Nov', 'Design round 5: menus, dialogs, tooltips and notifications', 'Round 5: R2 D3 T3 N1 X1 K1 (menus with a small header, dialogs in place, one tooltip style, one notification stack).', [
    ('o1', 'v0.228', 'Track menu before round 5 (v0.228)', fit(P(DL, 'dr5', 'today', '01-track-menu.jpg')), 0), 
    ('o3', 'now', 'Track menu today', fit(P(SH, 'now_menu.png'), (440, 300, 920, 570)), 1)])
rnd('Settings', '27 to 28 Nov', 'Settings round 1: one Settings window with pages and a search', 'Round 1 picks: Settings as a window with a left list of pages, a search, and a short line under every row.', [
    ('s1', 'v0.228', 'Settings before round 1 (v0.228)', fit(P(DL, 'dr5', 'today', '12-settings-keys.jpg')), 0), ('s2', 'now', 'Settings today', fit(P(SH, 'now_settings.png'), (560, 40, 1040, 310)), 1)])
sheet = Image.new('RGB', (CW * COLS, CH * ((len(T) + COLS - 1) // COLS)), (10, 15, 24))
for n, t in enumerate(T): sheet.paste(t[3], ((n % COLS) * CW, (n // COLS) * CH))
sheet.save(P(H, 'ui.webp'), quality=62, method=6); print('ui.webp', os.path.getsize(P(H, 'ui.webp')) // 1024, 'KB', len(T), 'tiles')
pos = {t[0]: n for n, t in enumerate(T)}; meta = {t[0]: t for t in T}
rounds = [[l, d, note, [[k, meta[k][1], meta[k][2], meta[k][4], 0] for k in L], pk] for l, d, note, pk, L in R]
tree = []
for l, d, note, pk, L in R:
    if l == 'Builds': tree += [[x, y, 1] for x, y in zip(L, L[1:])]
    else: tree += [[L[i], L[i + 1], 1] for i in range(0, len(L) - 1, 2)]  # each before tile leads to its picked, today's tile
d = json.load(open(P(H, 'design.json'), encoding='utf-8')); d['ui'] = {'cols': COLS, 'rounds': rounds, 'tree': tree}
json.dump(d, open(P(H, 'design.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
