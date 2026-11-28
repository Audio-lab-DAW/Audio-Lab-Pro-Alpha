"""AudioLab app icon, round 8 (task IC12): close variations of the user's round 6 picks E6c, E6d and E6e.

The user (28 Nov, 20:33): stay with the older picks, "make some variations that are much closer", no blurred rings.
So nothing here is new drawing: round 6's renderer (r6.py), palette, light, glass and compositor are imported
unchanged, and the two scene functions below are round 6's e_scene and mag_scene, copied line for line with a few
more parameters whose defaults are round 6's numbers (graticule and axis weights, the orbit's taper and far dimming,
the dotted ecliptic on or off, the field-line lists, a solid magnetopause, the night side's darkness). With an
empty parameter set they paint the same pixels as round 6 (checked by render8.py: E6c, E6d, E6e equal round 6's).

Every line and band is a hard-edged tube or hairline; there is no belt, halo ring or blurred band. The only soft
things are the ones E6 already had: the glow under the Earth and the tile's own shadow and sheen.

render(id, pid, px, frame='full'|'mac') -> PIL image (RGBA); ids E6c, E6c-1..3, E6d, E6d-1..3, E6e, E6e-1..3
"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'round6'))
import designs6 as D6
from designs6 import (Scene, PAL, WHITE, BOOST, LIGHT, SUN, rot, dipole_line, circle3, dashed, set_glow,
                      field_line_from, shue, render)
from r6 import hexc, mix, norm, smooth, lit_ball, planet, tube_mat, F


def e_scene8(cv, cvb, P, L, p):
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
    if p.get('globe') and L == 3:
        rax = M @ rot('z', -p.get('axisGap', 9.2)) @ np.array([0, -1.0, 0])     # the rotation axis, 9.2 degrees from the magnetic one
        a1 = norm(np.cross(rax, [0.3, 0.2, 1.0])); a2 = np.cross(rax, a1)
        gcolr = mix(nuc, sh_, 0.55)
        for lat in (-66.6, -23.4, 0, 23.4, 66.6):
            la = np.radians(lat)
            pts = circle3(c - rax * (-np.sin(la)) * Re * 1.0, Re * np.cos(la) * 1.004, a1, a2, n=181)
            cv.tube(pts, (1.1 if lat else 1.7) * gw, lambda nx, ny, nz, u: np.broadcast_to(gcolr, nx.shape + (3,)), alpha=min(1.0, (0.5 if lat else 0.7) * ga), zbias=1.0)
        mer = lambda lo: circle3(c, Re * 1.004, rax, np.cos(np.radians(lo)) * a1 + np.sin(np.radians(lo)) * a2, n=181)
        for lo in (0, 30, 60, 90, 120, 150):
            cv.tube(mer(lo), 1.0 * gw, lambda nx, ny, nz, u: np.broadcast_to(gcolr, nx.shape + (3,)), alpha=min(1.0, 0.4 * ga), zbias=1.0)
    if p.get('axes'):
        mag = M @ np.array([0, -1.0, 0])
        rax = M @ rot('z', -p.get('axisGap', 9.2)) @ np.array([0, -1.0, 0])
        w_ax = (5.0 if L == 3 else 12.0) * axw
        axc = hexc(P['ring'])
        for sg in (1, -1):
            cv.flat(np.array([c + sg * mag * Re * 0.98, c + sg * mag * Re * (2.75 if L == 3 else 2.2)]), w_ax, mix(nuc, WHITE if P['dark'] else sh_, 0.25), 0.95)
            if L == 3:
                dashed(cv, np.array([c + sg * rax * Re * 0.98, c + sg * rax * Re * 2.75]), 4.0 * axw, axc, 0.8, 16 * axw, 11 * axw)
        if L == 3:
            # the arc between the two axes, at 2.3 Earth radii
            g = np.radians(np.linspace(0, p.get('axisGap', 9.2), 12))
            arc = np.stack([M @ rot('z', -np.degrees(a)) @ np.array([0, -1.0, 0]) for a in g]) * Re * 2.45 + c
            cv.flat(arc, 3.4 * axw, axc, 0.9)
    elif L == 3 and p.get('stubs', True):
        mag = M @ np.array([0, -1.0, 0])
        for sg in (1, -1):
            cv.flat(np.array([c + sg * mag * (Re + 4), c + sg * mag * (Re + 58)]), 4.4, det, 0.6)

    # the bold lines: tubes, both sides of the meridian plane (phi0: the right side comes toward you)
    mat = tube_mat(lit, shd, Lt, spec=p.get('spec', 0.0), wrap=p.get('wrap', 0.5), edge=p.get('edge', 0.0), edgecol=shd)
    planes = p.get('planes', (phi0, phi0 + 180.0))
    for i, Lq in enumerate(bold):
        for ph_ in planes:
            pts, th = dipole_line(Lq, ph_, Re * 0.9, M=M, c=c)
            cv.tube(pts, bw[i] / 2, mat, alpha=dim(pts[:, 2]), taper=taper)
    for (Lq, ph_, wq) in (p.get('cage', ()) if L == 3 else ()):
        pts, th = dipole_line(Lq * k, ph_, Re * 0.9, M=M, c=c)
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
            pts, th = dipole_line(Lq, ph_, Re + 4, n=260, M=M, c=c)
            d = np.linalg.norm(pts - c, axis=1)
            zr = Lq * abs(np.sin(np.radians(phi0))) + 1e-6
            a = fop * (1 - 0.35 * t_) * (0.3 + 0.7 * smooth(Re, Re + 90 * k, d)) * mix(0.55, 1.0, smooth(-0.8, 0.4, pts[:, 2] / zr))
            cv.flat(pts, fw, det, a, taper=lambda z, zr=zr: 1.0 + 0.4 * np.clip(z / zr, -1.1, 1.1))
    for (Lq, ph_) in (p.get('fineCage', ()) if L == 3 else ()):
        pts, th = dipole_line(Lq * k, ph_, Re + 4, n=220, M=M, c=c)
        d = np.linalg.norm(pts - c, axis=1)
        cv.flat(pts, fw * 0.9, det, 0.42 * (0.3 + 0.7 * smooth(Re, Re + 90 * k, d)))

    cv.sphere(mp, mr, m_mat, noknock=True)
    if p.get('elGlow') and L >= 2:
        S.extra_glows.append((mp, mr, mr * 2.4, el, 0.3))
    S.shadow = p.get('shadow', 0.6)
    return S


def mag_scene8(cv, cvb, P, L, p):
    S = Scene(); S.knock_px = 0
    nuc, el, det, sh_ = hexc(P['nuc']), hexc(P['el']), hexc(P['det']), hexc(P['shade'])
    lit, shd = hexc(P['ring_lit']), hexc(P['ring_sh'])
    c = np.array([p.get('cx', 446.0), 512.0, 0.0])
    Re0 = p.get('Re', 54.0)
    Re = Re0 * (1 if L == 3 else 1.3)
    d_mp = 1.0
    lean = p.get('lean', 9.2)
    psi = p.get('psi', 20.0)                 # the day side turned toward you by psi
    M = rot('y', -psi) @ rot('z', lean)      # (x_sun, z_north) -> picture
    cv.cam = (512.0, 512.0, p.get('cam', 2400.0))
    sun = norm(rot('y', -psi) @ np.array([-1.0, 0.0, 0.0]))

    def to3(xz):
        # x toward the Sun = picture left; z north = picture up
        q = np.stack([-xz[:, 0] * Re0, -xz[:, 1] * Re0, np.zeros(len(xz))], axis=1)
        return q @ M.T + c
    zref = 6.0 * Re0 * np.sin(np.radians(psi))
    kt = 0.45
    taper = lambda z: 1.0 + kt * np.clip(z / zref, -1.3, 1.1)
    far = P['far'] if L == 3 else min(0.8, P['far'] + 0.22)
    dim = lambda z: mix(far, 1.0, smooth(-1.6, 0.2, z / zref))

    mr = p.get('moonR', 27.0) * (1 if L == 3 else 1.35)
    mp = to3(np.array([[-p.get('moonX', 9.4), p.get('moonZ', 0.0)]]))[0]
    cv.knock(mp, mr + 18, zmargin=1e9)
    gcol = mix(nuc, WHITE, 0.1) if P['glow'] else nuc
    S.glow = (c[0], c[1], Re, Re * 2.8, gcol, (0.3 if P['dark'] else 0.16))
    set_glow(cv, S.glow, 0.0)
    night = mix(nuc, sh_, p.get('night', 0.74))
    cv.sphere(c, Re * p.get('earthK', 1.0), planet(nuc, night, sun, hi=0.5, rimcol=mix(nuc, WHITE, 0.2)), persp=False)

    mat = tube_mat(lit, shd, sun, wrap=0.45)
    if L == 3:
        bold = p.get('boldL', [(58.0, 1, 15), (66.0, 1, 13.5), (72.5, 1, 12), (58.0, -1, 15), (64.0, -1, 13.5), (68.0, -1, 12)])
        fine = p.get('fineL', [(76.5, 1), (82, 1), (85, 1), (88.5, 1), (70.0, -1), (72.0, -1), (75, -1), (80, -1), (85, -1)])
        fw, fop = 4.4 * BOOST[0] * p.get('fineW', 1.0), p.get('fop', 0.62)
        bold = [(a_, b_, c_ * BOOST[0]) for (a_, b_, c_) in bold]
    else:
        bold = [(62.0, 1, 27), (71.0, 1, 23), (60.0, -1, 27), (67.5, -1, 23)]
        fine = [(82, 1), (72.0, -1), (80, -1)]
        fw, fop = 11.0, 0.62
    def inside(xz):
        # a line ends where it would leave the magnetopause
        r = np.hypot(xz[:, 0], xz[:, 1]); th = np.arctan2(xz[:, 1], xz[:, 0])
        out = r > 7.15 * (2 / (1 + np.cos(th) + 1e-9)) ** 0.58 * 0.985
        return xz[:np.argmax(out)] if out.any() else xz
    for hemi in (1, -1):
        for (lat, side, w) in bold:
            xz = field_line_from(lat, side, d_mp)
            xz = xz * np.array([1, hemi])
            if hemi == -1 and xz[-1, 0] ** 2 + xz[-1, 1] ** 2 < 1.0:
                continue                      # a closed line was already drawn whole from the north
            pts = to3(xz)
            cv.tube(pts, w / 2, mat, alpha=dim(pts[:, 2]), taper=taper)
        for (lat, side) in fine:
            xz = field_line_from(lat, side, d_mp) * np.array([1, hemi])
            if hemi == -1 and xz[-1, 0] ** 2 + xz[-1, 1] ** 2 < 1.0:
                continue
            xz = inside(xz)
            if len(xz) < 3:
                continue
            pts = to3(xz)
            dd = np.linalg.norm(pts - c, axis=1)
            a = fop * (0.3 + 0.7 * smooth(Re, Re + 70, dd)) * mix(0.6, 1.0, smooth(-1.6, 0.3, pts[:, 2] / zref))
            cv.flat(pts, fw, det, a, taper=lambda z: 1.0 + 0.35 * np.clip(z / zref, -1.3, 1.1))
    # the magnetopause (Shue et al. 1997), dashed; and the solar wind as three short hairlines
    sx, sz = shue(7.15, 0.58)
    pts = to3(np.stack([sx, sz], axis=1))
    mpc = mix(det, WHITE if P['dark'] else sh_, 0.25)
    if p.get('mpSolid'):
        cv.flat(pts, (5.0 if L == 3 else 11.0) * p.get('mpW', 1.0), mpc, 0.8)
    else:
        dashed(cv, pts, (5.0 if L == 3 else 11.0) * p.get('mpW', 1.0), mpc, 0.8, 26 if L == 3 else 40, 16 if L == 3 else 30)
    cv.sphere(mp, mr, planet(el, mix(el, sh_, 0.8), sun, hi=0.5), noknock=True)
    S.shadow = 0.5
    return S


# ---------- the designs: the three originals, and three close variations of each ----------
ORDER = []
LINES = {}
ORIG6 = {i: D6.DESIGNS[i] for i in ('E6c', 'E6d', 'E6e')}      # round 6's own entries, for the equality check


def design(id, name, line, scene, p, star=False, orig=False):
    """registered in round 6's table, so designs6.render (glass, shadow, Apple grid) paints them"""
    D6.DESIGNS[id] = dict(id=id, fam='E', name=name, short=line, note=line, scene=scene, p=p, star=star)
    ORDER.append(id)
    LINES[id] = dict(id=id, name=name, line=line, star=star, orig=orig, group=id[:3])


E6C = dict(globe=True, axes=True, lean=12.0, stubs=False)
E6E_ORBIT = dict(R=5.25, at=38.0, view=15.0, w=15.0)
E6E = dict(sun=SUN, wrap=0.3, bold=(236, 360), bw=(17, 15), fine=(300, 445, 640, 880, 1200), orbit=E6E_ORBIT,
           bold2=(236, 380), bw2=(29, 26), lean=12.0, tip=10.0)

design('E6c', 'Two axes, the globe', 'Your pick, unchanged', e_scene8, dict(E6C), orig=True)
design('E6c-1', 'Heavier globe and axes', 'Heavier graticule, axes and lines', e_scene8,
       dict(E6C, gratW=1.7, gratA=1.35, axW=1.5, bw=(20, 18, 15), fineW=1.15))
design('E6c-2', 'Moon further out', 'Smaller Moon on the outer line', e_scene8,
       dict(E6C, moonLine=2, moonTh=57.0, moonR=31.0))
design('E6c-3', 'Day and night', 'Sunlit: a day and night side', e_scene8,
       dict(E6C, sun=SUN, wrap=0.3, night=0.62))

design('E6d', 'The magnetosphere', 'Your pick, unchanged', mag_scene8, dict(), orig=True)
design('E6d-1', 'Fewer lines, heavier', 'Fewer field lines, each heavier', mag_scene8,
       dict(boldL=[(58.0, 1, 18), (66.0, 1, 16), (72.5, 1, 14.5), (58.0, -1, 18), (64.0, -1, 16), (68.0, -1, 14.5)],
            fineL=[(76.5, 1), (85, 1), (72.0, -1), (80, -1)], fineW=1.3, fop=0.7, mpW=1.2))
design('E6d-2', 'Closer', 'Closer: bigger Earth and Moon', mag_scene8,
       dict(Re=58.0, cx=440.0, moonX=9.3, moonR=32.0))
design('E6d-3', 'Solid magnetopause', 'Solid magnetopause, lighter night side', mag_scene8,
       dict(mpSolid=True, mpW=1.1, night=0.5, moonR=31.0))

design('E6e', 'The Moon on its orbit', 'Your pick, unchanged', e_scene8, dict(E6E), orig=True)
design('E6e-1', 'Orbit opened up', 'Orbit tilted more, heavier ring', e_scene8,
       dict(E6E, orbit=dict(E6E_ORBIT, view=22.0, w=19.0, far=0.72)))
design('E6e-2', 'Bigger Moon in front', 'Bigger Moon, further to the front', e_scene8,
       dict(E6E, moonR=44.0, moonHalo=False, orbit=dict(E6E_ORBIT, at=62.0)))
design('E6e-3', 'Cleaner', 'Fewer lines, no dotted ecliptic', e_scene8,
       dict(E6E, fine=(300, 640, 1200), orbit=dict(E6E_ORBIT, ecl=False, kt=0.35, far=0.7, w=16.0)))


if __name__ == '__main__':
    # a contact sheet: python3 designs8.py out.png [px] [ids]
    from PIL import Image
    out = sys.argv[1]; px = int(sys.argv[2]) if len(sys.argv) > 2 else 512
    ids = sys.argv[3].split(',') if len(sys.argv) > 3 else ORDER
    cols = 4
    W = Image.new('RGB', (px * cols, px * ((len(ids) + cols - 1) // cols)), (40, 42, 50))
    for k, i in enumerate(ids):
        im = render(i, 'P2', px)
        W.paste(im, ((k % cols) * px, (k // cols) * px), im)
    W.save(out)
