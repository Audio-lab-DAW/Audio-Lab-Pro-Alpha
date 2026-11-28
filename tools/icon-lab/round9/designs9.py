"""AudioLab app icon, round 9 (task IC13): the user's main pick E6e-1 with a flatter magnetic field, with E6c-3's
globe grid on the Earth, and with both.

The user (28 Nov, 20:54): "For E6e-1, let's have some flatter variations where the magnetic field is more flat.
And let's have some variations that look like the centre of E6c-3, where you have the grid over the Earth."

Nothing is redrawn: round 6's renderer, palette, light and compositor come in through round 8 (designs8.py), and
e_scene9 below is round 8's e_scene8 line for line with five more parameters, whose defaults paint e_scene8's
pixels (render9.py checks E6e-1 and E6c-3 against round 8):
  flat      dict(f, r0, wide): the field lines' height above the Moon's orbit plane times f (see squash)
  grat2     a short heavy grid below 128 px (round 6 dropped the grid there); gratBoost, lats, lons
  axLen     the two axes' length in Earth radii (2.75)
  stubLen   the pole ticks' length (58)
Every line is a hard-edged tube or hairline: no belt, no soft or glowing ring.

render(id, pid, px, frame='full'|'mac') -> PIL image (RGBA); ids F1..F4, G1..G4, FG1, FG2 and round 8's ids
"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'round8'))
import designs8 as D8
from designs8 import (D6, Scene, PAL, WHITE, BOOST, LIGHT, SUN, rot, dipole_line, circle3, dashed, set_glow, render,
                      hexc, mix, norm, smooth, lit_ball, planet, tube_mat, F, E6E, E6E_ORBIT)


def e_scene9(cv, cvb, P, L, p):
    gw, ga, axw = p.get('gratW', 1.0), p.get('gratA', 1.0), p.get('axW', 1.0)   # round 8: graticule and axis weights
    S = Scene(); S.knock_px = 0
    k = 0.86
    c = np.array(p.get('c', (512.0, 512.0)) + (0.0,))
    nuc, el, det, sh_ = hexc(P['nuc']), hexc(P['el']), hexc(P['det']), hexc(P['shade'])
    lit, shd = hexc(P['ring_lit']), hexc(P['ring_sh'])
    Re = p.get('Re', 88.0 * k) * (1 if L == 3 else 1.09)
    mr = p.get('moonR', 42.0 * k) * (1 if L == 3 else p.get('moon2', 1.13))
    lean, tip, phi0 = p.get('lean', 12.0), p.get('tip', 12.0), p.get('phi', 28.0)
    M = rot('z', lean) @ rot('x', -tip)            # magnetic frame -> picture: north leans right and tips toward you
    D = p.get('cam', 2400.0)
    # round 9: the field flattened toward the Moon's orbit plane. Every field-line point keeps its place in the
    # plane and its height above it is multiplied by g: g = f everywhere (r0 None), or g = 1 at the Earth falling
    # to f beyond about r0 Earth radii (a dipole near the Earth, stretched flat further out, as in a magnetodisc).
    fl = p.get('flat')
    if fl:
        o_ = p['orbit']
        nrm = rot('x', -o_.get('view', 16.0)) @ rot('z', o_.get('incl', 5.1)) @ np.array([0, -1.0, 0])

    def squash(pts):
        if not fl:
            return pts
        q = pts - c; h = q @ nrm; d = np.linalg.norm(q, axis=1)
        t_ = 1.0 if not fl.get('r0') else 1.0 - np.exp(-(d / (fl['r0'] * Re)) ** 2)
        g = 1.0 + (fl['f'] - 1.0) * t_
        wd = 1.0 + (fl.get('wide', 1.0) - 1.0) * t_
        inp = q - np.outer(h, nrm)
        return c + inp * np.reshape(wd, (-1, 1)) + np.outer(g * h, nrm)
    cv.cam = (c[0], c[1], D)
    sun = p.get('sun')                              # None: K5a's soft light from the top left
    Lt = sun if sun else LIGHT
    if L == 3:
        bold = [v * k for v in p.get('bold', (236, 360, 520))]; bw = [v * k for v in p.get('bw', (18, 16, 13))]
        fine = [v * k for v in p.get('fine', (300, 445, 640, 880, 1200))]; fw = 4.4 * BOOST[0] * p.get('fineW', 1.0); fop = p.get('fop', 0.6)
        bw = [v * BOOST[0] for v in bw]
    else:
        bold = [v * k for v in p.get('bold2', (236, 380, 540))]; bw = [v * k for v in p.get('bw2', (30, 27, 24))]
        fine = [v * k for v in p.get('fine2', (820,))]; fw = 11.0; fop = 0.62
    zref = bold[-1] * abs(np.sin(np.radians(phi0))) + 1e-6
    kt = p.get('kt', 0.5) * (1 if L == 3 else 0.8)
    taper = lambda z: 1.0 + kt * np.clip(z / zref, -1.15, 1.15)
    far = P['far'] if L == 3 else min(0.8, P['far'] + 0.22)
    dim = lambda z: mix(far, 1.0, smooth(-0.9, 0.25, z / zref))

    # the Moon: on the middle bold line, on the near side
    mi = min(p.get('moonLine', 1), len(bold) - 1)
    mth = np.radians(p.get('moonTh', 60.0))
    r = bold[mi] * np.sin(mth) ** 2
    ph = np.radians(phi0)
    mp = M @ np.array([r * np.sin(mth) * np.cos(ph), -r * np.cos(mth), r * np.sin(mth) * np.sin(ph)]) + c
    if p.get('orbit'):
        o = p['orbit']
        Mo = rot('x', -o.get('view', 16.0)) @ rot('z', o.get('incl', 5.1))
        ou = Mo @ np.array([1.0, 0, 0]); ov = Mo @ np.array([0, 0, 1.0])
        Ro = o['R'] * Re
        ta = np.radians(o.get('at', 35.0))
        mp = c + Ro * (np.cos(ta) * ou + np.sin(ta) * ov)
    cv.knock(mp, mr + (22 if L == 3 else 26) * k, zmargin=1e9 if p.get('moonHalo', True) else mr)

    gcol = mix(nuc, WHITE, 0.1) if P['glow'] else nuc
    gop = (0.36 if P['dark'] else 0.2) * p.get('glowOp', 1.0)
    S.glow = (c[0], c[1], Re, Re * (p.get('glowR', 3.0) if L == 3 else 2.3), gcol, gop)
    set_glow(cv, S.glow, 0.0)

    # the Earth first (so the hairlines know what is in front of them)
    if sun:
        night = mix(nuc, sh_, p.get('night', 0.74))
        e_mat = planet(nuc, night, sun, hi=0.5, rimcol=mix(nuc, WHITE, 0.2))
        m_mat = planet(el, mix(el, sh_, 0.8), sun, hi=0.5)
    else:
        e_mat = lit_ball(nuc, sh_, LIGHT, hi=0.58)
        m_mat = lit_ball(el, sh_, LIGHT, hi=0.55)
    cv.sphere(c, Re, e_mat, persp=False)

    # graticule and axes (the globe): parallels round the rotation axis, on the sphere's surface
    if p.get('globe') and (L == 3 or p.get('grat2')):
        g2 = L != 3                                  # round 9: below 128 px a short, heavy grid instead of none
        gw = gw * (p['grat2'] if g2 else BOOST[0] ** p.get('gratBoost', 0.0))
        rax = M @ rot('z', -p.get('axisGap', 9.2)) @ np.array([0, -1.0, 0])     # the rotation axis, 9.2 degrees from the magnetic one
        a1 = norm(np.cross(rax, [0.3, 0.2, 1.0])); a2 = np.cross(rax, a1)
        gcolr = mix(nuc, sh_, 0.55)
        for lat in ((-38.0, 0, 38.0) if g2 else p.get('lats', (-66.6, -23.4, 0, 23.4, 66.6))):
            la = np.radians(lat)
            pts = circle3(c - rax * (-np.sin(la)) * Re * 1.0, Re * np.cos(la) * 1.004, a1, a2, n=181)
            cv.tube(pts, (1.1 if lat else 1.7) * gw, lambda nx, ny, nz, u: np.broadcast_to(gcolr, nx.shape + (3,)), alpha=min(1.0, (0.5 if lat else 0.7) * ga), zbias=1.0)
        mer = lambda lo: circle3(c, Re * 1.004, rax, np.cos(np.radians(lo)) * a1 + np.sin(np.radians(lo)) * a2, n=181)
        for lo in ((0, 60, 120) if g2 else p.get('lons', (0, 30, 60, 90, 120, 150))):
            cv.tube(mer(lo), 1.0 * gw, lambda nx, ny, nz, u: np.broadcast_to(gcolr, nx.shape + (3,)), alpha=min(1.0, 0.4 * ga), zbias=1.0)
    if p.get('axes'):
        mag = M @ np.array([0, -1.0, 0])
        rax = M @ rot('z', -p.get('axisGap', 9.2)) @ np.array([0, -1.0, 0])
        w_ax = (5.0 if L == 3 else 12.0) * axw
        axc = hexc(P['ring'])
        for sg in (1, -1):
            cv.flat(np.array([c + sg * mag * Re * 0.98, c + sg * mag * Re * (p.get('axLen', 2.75) if L == 3 else 2.2)]), w_ax, mix(nuc, WHITE if P['dark'] else sh_, 0.25), 0.95)
            if L == 3:
                dashed(cv, np.array([c + sg * rax * Re * 0.98, c + sg * rax * Re * p.get('axLen', 2.75)]), 4.0 * axw, axc, 0.8, 16 * axw, 11 * axw)
        if L == 3:
            # the arc between the two axes, at 2.3 Earth radii
            g = np.radians(np.linspace(0, p.get('axisGap', 9.2), 12))
            arc = np.stack([M @ rot('z', -np.degrees(a)) @ np.array([0, -1.0, 0]) for a in g]) * Re * (p.get('axLen', 2.75) - 0.3) + c
            cv.flat(arc, 3.4 * axw, axc, 0.9)
    elif L == 3 and p.get('stubs', True):
        mag = M @ np.array([0, -1.0, 0])
        for sg in (1, -1):
            cv.flat(np.array([c + sg * mag * (Re + 4), c + sg * mag * (Re + p.get('stubLen', 58))]), 4.4, det, 0.6)

    # the bold lines: tubes, both sides of the meridian plane (phi0: the right side comes toward you)
    mat = tube_mat(lit, shd, Lt, spec=p.get('spec', 0.0), wrap=p.get('wrap', 0.5), edge=p.get('edge', 0.0), edgecol=shd)
    planes = p.get('planes', (phi0, phi0 + 180.0))
    for i, Lq in enumerate(bold):
        for ph_ in planes:
            pts, th = dipole_line(Lq, ph_, Re * 0.9, M=M, c=c); pts = squash(pts)
            cv.tube(pts, bw[i] / 2, mat, alpha=dim(pts[:, 2]), taper=taper)
    for (Lq, ph_, wq) in (p.get('cage', ()) if L == 3 else ()):
        pts, th = dipole_line(Lq * k, ph_, Re * 0.9, M=M, c=c); pts = squash(pts)
        cv.tube(pts, wq * k / 2, mat, alpha=dim(pts[:, 2]) * 0.9, taper=taper)

    # the Moon's orbit as a tube (E6e): a circle inclined 5.1 degrees to the ecliptic
    if p.get('orbit'):
        o = p['orbit']
        pts = circle3(c, Ro, ou, ov)
        zo = Ro * np.sin(np.radians(o.get('view', 16.0)))
        omat = tube_mat(mix(el, WHITE, 0.25 if P['dark'] else 0.0), mix(el, sh_, 0.45), Lt, wrap=0.5)
        wo = o.get('w', 15.0) * (1 if L == 3 else 1.9)
        okt = o.get('kt', 0.5)
        cv.tube(pts, wo / 2, omat, alpha=mix(o.get('far', far), 1.0, smooth(-0.9, 0.3, pts[:, 2] / zo)),
                taper=lambda z: 1.0 + okt * np.clip(z / zo, -1.1, 1.1))
        if L == 3 and o.get('ecl', True):
            ue = rot('x', -o.get('view', 16.0)) @ np.array([1.0, 0, 0]); ve = rot('x', -o.get('view', 16.0)) @ np.array([0, 0, 1.0])
            dashed(cv, circle3(c, Ro, ue, ve), 3.2, det, 0.55, 5, 13)     # the ecliptic, dotted

    # the fine lines: hairlines in the same planes, out past the tile edge; dimmer and thinner with distance
    for i, Lq in enumerate(fine):
        t_ = i / (len(fine) - 1) if len(fine) > 1 else 0
        for ph_ in planes:
            pts, th = dipole_line(Lq, ph_, Re + 4, n=260, M=M, c=c); pts = squash(pts)
            d = np.linalg.norm(pts - c, axis=1)
            zr = Lq * abs(np.sin(np.radians(phi0))) + 1e-6
            a = fop * (1 - 0.35 * t_) * (0.3 + 0.7 * smooth(Re, Re + 90 * k, d)) * mix(0.55, 1.0, smooth(-0.8, 0.4, pts[:, 2] / zr))
            cv.flat(pts, fw, det, a, taper=lambda z, zr=zr: 1.0 + 0.4 * np.clip(z / zr, -1.1, 1.1))
    for (Lq, ph_) in (p.get('fineCage', ()) if L == 3 else ()):
        pts, th = dipole_line(Lq * k, ph_, Re + 4, n=220, M=M, c=c); pts = squash(pts)
        d = np.linalg.norm(pts - c, axis=1)
        cv.flat(pts, fw * 0.9, det, 0.42 * (0.3 + 0.7 * smooth(Re, Re + 90 * k, d)))

    cv.sphere(mp, mr, m_mat, noknock=True)
    if p.get('elGlow') and L >= 2:
        S.extra_glows.append((mp, mr, mr * 2.4, el, 0.3))
    S.shadow = p.get('shadow', 0.6)
    return S


# ---------- the designs ----------
ORDER = []
LINES = {}
E6E1 = dict(E6E, orbit=dict(E6E_ORBIT, view=22.0, w=19.0, far=0.72))        # round 8's E6e-1, the user's main pick
GRID = dict(globe=True, night=0.62)                                           # E6c-3's globe: its graticule and day and night


def design(id, name, line, p, star=False, group='F'):
    D6.DESIGNS[id] = dict(id=id, fam='E', name=name, short=line, note=line, scene=e_scene9, p=p, star=star)
    ORDER.append(id)
    LINES[id] = dict(id=id, name=name, line=line, star=star, orig=False, group=group)


design('F1', 'A little flatter', 'Field a little flatter', dict(E6E1, flat=dict(f=0.8)))
design('F2', 'Flatter', 'Field flatter', dict(E6E1, flat=dict(f=0.64)))
design('F3', 'Half height', 'Field half as tall', dict(E6E1, flat=dict(f=0.5)))
design('F4', 'Stretched disc', 'Flat disc, dipole at Earth', dict(E6E1, flat=dict(f=0.4, r0=3.0, wide=1.1)))
design('G1', 'Globe grid', "E6c-3's grid on the Earth", dict(E6E1, **GRID), group='G')
design('G2', 'Heavier grid', 'Heavier grid, fewer lines', dict(E6E1, **GRID, gratW=1.7, gratA=1.3, gratBoost=2.0, grat2=6.0,
       lats=(-50.0, 0, 50.0), lons=(0, 45, 90, 135)), group='G')
design('G3', 'Grid and axes', 'Grid and both axes', dict(E6E1, **GRID, axes=True, axLen=1.85), group='G')
design('G4', 'Bigger globe', 'Bigger Earth with the grid', dict(E6E1, **GRID, Re=88.0, gratW=1.25, gratBoost=1.0, grat2=5.0,
       orbit=dict(E6E1['orbit'], R=5.25 * 75.68 / 88.0)), group='G')
design('FG1', 'Flatter, grid', 'Flatter field, globe grid', dict(E6E1, **GRID, flat=dict(f=0.64)), group='FG')
design('FG2', 'Disc, heavy grid', 'Flat disc, heavier grid', dict(E6E1, **GRID, flat=dict(f=0.4, r0=3.0, wide=1.1), gratW=1.7, gratA=1.3,
       gratBoost=2.0, grat2=6.0, lats=(-50.0, 0, 50.0), lons=(0, 45, 90, 135)), group='FG')


if __name__ == '__main__':
    # a contact sheet: python3 designs9.py out.png [px] [ids] [cols]
    from PIL import Image
    out = sys.argv[1]; px = int(sys.argv[2]) if len(sys.argv) > 2 else 512
    ids = sys.argv[3].split(',') if len(sys.argv) > 3 else ORDER
    cols = int(sys.argv[4]) if len(sys.argv) > 4 else 4
    W = Image.new('RGB', (px * cols, px * ((len(ids) + cols - 1) // cols)), (40, 42, 50))
    for k, i in enumerate(ids):
        im = render(i, 'P2', px)
        W.paste(im, ((k % cols) * px, (k // cols) * px), im)
    W.save(out)
