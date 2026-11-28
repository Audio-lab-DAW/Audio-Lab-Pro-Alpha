#!/usr/bin/env python3
"""Task IC14: the user's final icon picks (28 Nov 2026, 21:07 Brussels): 'Round 9 picks: main G3 | picker E6d-1 | small S3a', changed at 21:14 Brussels to S3e.
IC6's pipeline (ic6/ship6.py) with round 9's Python renderers in place of the SVG ones:
  main     G3 in P2 (round9/designs9.py: E6e-1 with E6c-3's globe grid and both axes); 40 px and up its own drawing
  small    S3e (round9/small9.py: S3a with a flatter orbit): 32 px and below, pixel-fitted per point size at 1x and 2x
  picker   group "Dipole field" gains Earth and Moon (G3, the default), Magnetosphere (E6d-1) and Globe and Axes (E6c-3), small versions S3e at 16
           and 32 and their own drawing at 48; the 32 icons the user removed in round 5 leave the list ("hidden" in
           icons.json, files kept, so a user who has one chosen keeps it); J3 and every other kept icon stay.
Writes: desktop/icon-assets/icon.icns, icon.ico, icon.png, dock-icon.png, web-*.png; desktop/build/icon.*; desktop/dock-icon.png;
  favicon-16/32/48.png, apple-touch-icon.png, icon-192.png, icon-512.png (website and PWA);
  desktop/icon-assets/picker/{earth-moon,magnetosphere}.png, thumb/, small/, icons.json;
  desktop/icon-assets/mac-icon/AppIcon.icon (via mac-icon/make_icon.py; Assets.car is compiled on the macOS runner).
Run: python3 tools/icon-lab/ic14/ship14.py   (numpy, scipy, Pillow; about four minutes)"""
import io, json, os, shutil, struct, subprocess, sys
from multiprocessing import Pool
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
D = os.path.join(ROOT, 'desktop'); IA = os.path.join(D, 'icon-assets'); PK = os.path.join(IA, 'picker')
OUT = os.path.join(HERE, 'out'); PNG = os.path.join(OUT, 'png')
sys.path.insert(0, os.path.join(HERE, '..', 'round9'))

MAIN, OTHER, SMALL = 'G3', 'E6d-1', 'S3e'   # S3a until the user's change at 21:14 Brussels (docs/app-icon-round-9.md, the end)
NEW = [dict(id='earth-moon', name='Earth and Moon', design=MAIN, default=True),
       dict(id='magnetosphere', name='Magnetosphere', design=OTHER),
       dict(id='globe-axes', name='Globe and Axes', design='E6c-3')]   # added by the user at 21:08 (docs/app-icon-round-9.md, the end)
# docs/app-icon-round-5.md, the end: the user's picker removals (28 Nov 2026, 01:27 Brussels)
REMOVED = ('field-orbits field-edge field-depth-paper porthole-field ink-electric charcoal-ember golden-recursion twelvefold '
           'lotus-orbits rose-curves spirograph frosted-spirograph neon-spirograph kaleido-tunnel menger-core nested-gyroscope '
           'newton-atom electric-seahorse dendrite phyllotaxis-core four-rings deco-medallion manhattan-blueprint concentric-stripes '
           'synthwave home-computer pastel-tech laser-grid dalton-1808 dalton-single thomson-1904 rutherford-1911').split()

# name -> (kind, design, px, frame)
JOBS = {}
for z in (1024, 512, 256, 128, 96, 64, 48, 40): JOBS['g3-full-%d' % z] = ('big', MAIN, z, 'full')
for z in (1024, 512, 256, 128): JOBS['g3-mac-%d' % z] = ('big', MAIN, z, 'mac')
JOBS['g3-layer-1024'] = ('layer', MAIN, 1024, 'full')
for o in NEW:
    JOBS['opt-%s-512' % o['id']] = ('big', o['design'], 512, 'mac')
    JOBS['opt-%s-thumb' % o['id']] = ('big', o['design'], 128, 'full')
    JOBS['opt-%s-s48' % o['id']] = ('big', o['design'], 48, 'full')


def job(name):
    kind, des, px, fr = JOBS[name]
    import designs9 as d
    out = os.path.join(PNG, name + '.png')
    if kind == 'layer':
        # full bleed, square: the picture's colours everywhere (macOS cuts the squircle itself), as IC4's layer
        rgb, _ = d.D8.D6.render_rgba(des, 'P2', px, 'full')
        from r6 import to_img
        im = to_img(rgb, None)
    else:
        im = d.render(des, 'P2', px, frame=fr)
    im.save(out, optimize=True)
    return name


def smalls():
    import small9 as s
    r = {}
    for pt in (16, 20, 24, 32):
        for sc in (1, 2):
            for fr in ('full', 'mac'):
                n = 'sm-%s-%d%s' % (fr, pt, 'x2' if sc == 2 else '')
                s.small(SMALL, 'P2', pt, sc, fr).save(os.path.join(PNG, n + '.png'), optimize=True); r[n] = 1
    return r


if __name__ == '__main__':
    shutil.rmtree(OUT, ignore_errors=True); os.makedirs(PNG)
    old = {k: subprocess.run(['git', '-C', ROOT, 'show', '%s:desktop/build/icon.%s' % (os.environ.get('IC14_OLD', '3be4924'), k)], stdout=subprocess.PIPE, check=True).stdout for k in ('ico', 'icns')}
    smalls()
    with Pool(int(os.environ.get('IC14_PROCS', '3'))) as pool:
        for n in pool.imap_unordered(job, sorted(JOBS, key=lambda k: -JOBS[k][2])):
            print(n, flush=True)
    F = lambda n: os.path.join(PNG, n + '.png')
    def raw(n):
        return open(F(n), 'rb').read()
    def sized(n, px):
        d = raw(n); assert Image.open(io.BytesIO(d)).size == (px, px), (n, px); return d

    # ---- icon.icns: 16 and 32 pt at 1x and 2x S3e (each 2x drawn for its point size), 128 pt and up G3 on the Apple grid
    plan = [('icp4', 16, 'sm-mac-16'), ('ic11', 32, 'sm-mac-16x2'), ('icp5', 32, 'sm-mac-32'), ('ic12', 64, 'sm-mac-32x2'),
            ('ic07', 128, 'g3-mac-128'), ('ic13', 256, 'g3-mac-256'), ('ic08', 256, 'g3-mac-256'), ('ic14', 512, 'g3-mac-512'),
            ('ic09', 512, 'g3-mac-512'), ('ic10', 1024, 'g3-mac-1024')]
    ch = b''
    for t, px, n in plan:
        d = sized(n, px); ch += t.encode() + struct.pack('>I', len(d) + 8) + d
    open(os.path.join(IA, 'icon.icns'), 'wb').write(b'icns' + struct.pack('>I', len(ch) + 8) + ch)

    # ---- icon.ico: edge to edge; 32 px and below S3e, 40 px and up G3's own drawing
    def full(px):
        return 'sm-full-%d' % px if px <= 32 else 'g3-full-%d' % px
    sizes = (16, 20, 24, 32, 40, 48, 64, 96, 128, 256)
    imgs = [sized(full(s), s) for s in sizes]
    hdr = struct.pack('<HHH', 0, 1, len(sizes)); off = 6 + 16 * len(sizes); ent = b''
    for s, d in zip(sizes, imgs):
        ent += struct.pack('<BBBBHHII', s % 256, s % 256, 0, 0, 1, 32, len(d), off); off += len(d)
    open(os.path.join(IA, 'icon.ico'), 'wb').write(hdr + ent + b''.join(imgs))

    shutil.copy(F('g3-mac-1024'), os.path.join(IA, 'icon.png'))
    shutil.copy(F('g3-mac-1024'), os.path.join(IA, 'dock-icon.png'))
    for f in ('icon.icns', 'icon.ico', 'icon.png'): shutil.copy(os.path.join(IA, f), os.path.join(D, 'build', f))
    shutil.copy(F('g3-mac-1024'), os.path.join(D, 'dock-icon.png'))

    # ---- website and PWA: 16 and 32 S3e, 48 and up G3 (edge to edge, as before)
    def resized(n, px):
        im = Image.open(F(n)).convert('RGBA').resize((px, px), Image.LANCZOS); b = io.BytesIO(); im.save(b, 'PNG', optimize=True); return b.getvalue()
    web = {16: raw('sm-full-16'), 32: raw('sm-full-32'), 48: raw('g3-full-48'), 180: resized('g3-full-256', 180),
           192: resized('g3-full-256', 192), 512: raw('g3-full-512')}
    for px, d in web.items(): open(os.path.join(IA, 'web-%d.png' % px), 'wb').write(d)
    for name, px in [('favicon-16.png', 16), ('favicon-32.png', 32), ('favicon-48.png', 48), ('apple-touch-icon.png', 180), ('icon-192.png', 192), ('icon-512.png', 512)]:
        open(os.path.join(ROOT, name), 'wb').write(web[px])

    # ---- the picker
    for o in NEW:
        i = o['id']
        shutil.copy(F('opt-%s-512' % i), os.path.join(PK, i + '.png'))
        shutil.copy(F('opt-%s-thumb' % i), os.path.join(PK, 'thumb', i + '.png'))
        shutil.copy(F('sm-full-16'), os.path.join(PK, 'small', '%s-16.png' % i))
        shutil.copy(F('sm-full-32'), os.path.join(PK, 'small', '%s-32.png' % i))
        shutil.copy(F('opt-%s-s48' % i), os.path.join(PK, 'small', '%s-48.png' % i))
    jp = os.path.join(PK, 'icons.json'); J = json.load(open(jp))
    hidden = {ic['id']: ic for ic in J.get('hidden', [])}
    groups = []
    for g in J['groups']:
        keep = []
        for ic in g['icons']:
            if ic['id'] in REMOVED: hidden[ic['id']] = dict(ic, group=g['key'], removed='round 5')
            elif ic['id'] not in [o['id'] for o in NEW]: keep.append(ic)
        if g['key'] == 'dipole':
            keep = [{'id': o['id'], 'name': o['name'], 'file': o['id'] + '.png',
                     'small': {str(z): 'small/%s-%d.png' % (o['id'], z) for z in (16, 32, 48)},
                     'design_code': '%s P2, small %s' % (o['design'], SMALL), 'added': 'IC14'} for o in NEW] + keep
        if keep: groups.append(dict(g, icons=keep))
    assert len(hidden) == len(REMOVED), (len(hidden), len(REMOVED))
    J['groups'] = groups
    J['hidden'] = [hidden[k] for k in REMOVED]
    J['default'] = 'earth-moon'
    J['previous_default'] = 'ocean-yellow'
    for ic in [ic for g in groups for ic in g['icons']] + J['hidden']:
        for f in [ic['file'], 'thumb/' + ic['id'] + '.png'] + list((ic.get('small') or {}).values()):
            assert os.path.exists(os.path.join(PK, f)), f
    json.dump(J, open(jp, 'w'), indent=1); open(jp, 'a').write('\n')
    print('picker:', sum(len(g['icons']) for g in groups), 'icons shown,', len(J['hidden']), 'hidden, default', J['default'])

    # ---- Icon Composer document (fill #132044 for default, dark and tinted: Dark stays navy)
    subprocess.run([sys.executable, os.path.join(IA, 'mac-icon', 'make_icon.py'), F('g3-layer-1024')], check=True)

    # ---- comparison sheets for the log
    def ico_sizes(b):
        n = struct.unpack('<H', b[4:6])[0]; r = {}
        for k in range(n):
            w, h, _, _, _, _, ln, of = struct.unpack('<BBBBHHII', b[6 + 16 * k: 22 + 16 * k]); r[w or 256] = Image.open(io.BytesIO(b[of:of + ln])).convert('RGBA')
        return r
    def icns_parts(b):
        r = {}; p = 8
        while p < len(b):
            t = b[p:p + 4].decode('latin1'); ln = struct.unpack('>I', b[p + 4:p + 8])[0]
            try: r[t] = Image.open(io.BytesIO(b[p + 8:p + ln])).convert('RGBA')
            except Exception: pass
            p += ln
        return r
    def sheet(pairs, out, k=8, bg=(46, 48, 56)):
        W = sum(im.size[0] * k + 24 for _, im in pairs) + 24; H = max(im.size[1] * k for _, im in pairs) + 120
        s = Image.new('RGBA', (W, H), bg + (255,)); d = ImageDraw.Draw(s); x = 24
        for lab, im in pairs:
            big = im.resize((im.size[0] * k, im.size[1] * k), Image.NEAREST); s.alpha_composite(big, (x, 16))
            s.alpha_composite(im, (x, 28 + big.size[1])); d.text((x, H - 40), lab, fill=(220, 222, 230)); x += big.size[0] + 24
        s.save(out)
    oi, ni = ico_sizes(old['ico']), ico_sizes(open(os.path.join(IA, 'icon.ico'), 'rb').read())
    on, nn = icns_parts(old['icns']), icns_parts(open(os.path.join(IA, 'icon.icns'), 'rb').read())
    sheet([('old 32 (ico)', oi[32]), ('new 32', ni[32]), ('old 16', oi[16]), ('new 16', ni[16])], os.path.join(OUT, 'compare-win-1x.png'))
    sheet([('old 32 (icns)', on['icp5']), ('new 32', nn['icp5']), ('old 16', on['icp4']), ('new 16', nn['icp4'])], os.path.join(OUT, 'compare-mac-1x.png'))
    sheet([('old 32@2x', on['ic12']), ('new 32@2x', nn['ic12']), ('old 16@2x', on['ic11']), ('new 16@2x', nn['ic11'])], os.path.join(OUT, 'compare-mac-2x.png'), k=4)
    ladder = [(str(s), ni[s]) for s in (256, 128, 96, 64, 48, 40, 32, 24, 20, 16)]
    lw = sum(im.size[0] + 16 for _, im in ladder) + 16; L = Image.new('RGBA', (lw, 300), (46, 48, 56, 255)); d = ImageDraw.Draw(L); x = 16
    for lab, im in ladder: L.alpha_composite(im, (x, 16)); d.text((x, 280), lab, fill=(220, 222, 230)); x += im.size[0] + 16
    L.save(os.path.join(OUT, 'ladder-ico.png'))
    print('written; sheets in', OUT)
