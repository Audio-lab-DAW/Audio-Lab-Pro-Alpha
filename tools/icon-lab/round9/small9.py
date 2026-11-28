"""AudioLab app icon, round 9 (task IC13): the user's small pick S3a (round 8) and two companions that match the
new big ones: S3e with a flatter orbit (for the flatter field, F) and S3f with the globe grid on the Earth (for G).

This is small8.py's drawing line for line (itself small7's S3) with one addition, the grid. S3a paints round 8's
exact pixels (render9.py checks it). Pixel fitting is small7's: whole-pixel diameters, centres on a pixel centre or
corner, widths in pixels, a pixel of ground round the Moon, 2x is its point size's drawing.

small(id, pid, pt, scale=1, frame='full'|'mac') -> PIL RGBA of pt * scale pixels; ids S3a, S3e, S3f
"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'round7'))
from r7 import hexc, mix, norm, planet, squircle_f, to_img, F
from designs7 import PAL, LIGHT, WHITE
from small7 import PTS, INSET, BASE, fit_c, seg_dist

# near, far: the two halves' width (x); open: the ellipse's short axis over its long one;
# grid: the Earth's equator and central meridian, one point wide, on whole pixels (strength 0..1)
S3A = dict(near=1.3, far=1.15)
SMALL = {
    'S3a': dict(name='Heavier line', line='Your pick, unchanged', orig=True, V=dict(S3A)),
    'S3e': dict(name='Flatter orbit', line='Flatter orbit, for F', V=dict(S3A, open=0.22)),
    'S3f': dict(name='Globe grid', line='Grid on the Earth, for G', V=dict(S3A, grid=0.62)),
}
ORDER = ['S3a', 'S3e', 'S3f']


def small_rgba(id, pid, pt, scale=1, frame='full', ss=None):
    V = SMALL[id]['V']
    P = PAL[pid]; b = BASE[pt]
    px = pt * scale
    ss = ss or (12 if px <= 32 else 8)
    ins = INSET[pt] if frame == 'mac' else 0
    T = pt - 2 * ins; f = T / float(pt)
    N = px * ss
    v = (np.arange(N, dtype=F) + 0.5) / (ss * scale)           # sample centres in 1x pixels
    X, Y = np.meshgrid(v, v)
    ed = max(5, int(round(b['ed'] * f)))
    md = max(3, int(round(b['md'] * f))) + V.get('moon', {}).get(pt, 0)
    E = np.array([ins + fit_c(b['ec'][0] * f, ed), ins + fit_c(b['ec'][1] * f, ed)])
    M = np.array([ins + fit_c(b['mc'][0] * f, md), ins + fit_c(b['mc'][1] * f, md)])
    er, mr = ed / 2.0, md / 2.0
    lw = max(1.0, b['lw'] * (0.5 + 0.5 * f)) * (1.0 if scale == 1 else 0.875)
    q = norm(np.append(M - E, 0))[:2]; perp = np.array([-q[1], q[0]])
    if perp[1] < 0:
        perp = -perp
    dEM = float(np.hypot(*(M - E)))
    dark = P['dark']
    earth, moon = hexc(P['earth']), hexc(P['moon'])
    bg0, bg1 = hexc(P['bg'][0]), hexc(P['bg'][1])

    tx, ty = (X - ins) / T, (Y - ins) / T
    t = np.clip((0.35 * tx + ty) / (0.35 * 0.35 + 1.0), 0, 1)[..., None]
    img = mix(bg0, bg1, t).astype(F)
    if P['cglow']:
        d = np.hypot(X - E[0], Y - E[1]) / T
        img = mix(img, hexc(P['cglow']), (0.16 * np.clip(1 - d / 0.8, 0, 1))[..., None])

    def over(rgb, a):
        nonlocal img
        img = img + (rgb - img) * np.clip(a, 0, 1)[..., None]

    def glow(c, r0, r1, rgb, op):
        d = np.maximum(np.hypot(X - c[0], Y - c[1]), r0)
        tt = np.clip((d - r0) / (r1 - r0), 0, 1)
        over(rgb, op * (1 - tt) ** 2.0)

    gk = (1.0 if dark else 0.45) * V.get('glow', 1.0)
    gr = V.get('reach', 1.0)
    glow(E, er, er * (1 + 1.25 * gr), mix(earth, WHITE, 0.12), 0.52 * gk)
    glow(M, mr, mr * (1 + 1.3 * gr), moon, 0.45 * gk)

    dM = np.hypot(X - M[0], Y - M[1])
    clear_m = dM > mr + (0.9 if pt < 24 else 1.1)              # a pixel of ground round the Moon
    front = []

    def stroke(pts, w, rgb, a=1.0, mask=None, lay=None):
        D, U = seg_dist(X, Y, pts)
        c = (D < w / 2).astype(F) * a
        if mask is not None:
            c = c * mask
        if lay is None:
            over(rgb, c)
        else:
            lay.append((rgb, c))

    th = np.radians(np.linspace(0, 360, 181))
    a_, b_ = dEM, dEM * V.get('open', 0.30)
    ell = E + np.outer(a_ * np.cos(th), q) + np.outer(b_ * np.sin(th), perp)
    orb = hexc(P['orbit'])
    stroke(ell[90:], max(1.0, lw * 0.72 * V.get('far', 1.0)), mix(orb, bg0, 0.42), mask=clear_m)        # the far half
    stroke(ell[:91], lw * V.get('near', 1.0), mix(orb, WHITE, 0.25) if dark else orb, mask=clear_m, lay=front)

    def ball(c, rr, col, night, hi):
        nx = (X - c[0]) / rr; ny = (Y - c[1]) / rr
        d2 = nx * nx + ny * ny
        nz = np.sqrt(np.clip(1 - d2, 0, 1))
        sh = planet(col, night, LIGHT, hi=hi, amb=0.42, limb=0.22, term=0.2)
        over(sh(nx, ny, nz), (d2 < 1).astype(F))
    ball(E, er, earth, hexc(P['night']), 0.5 if dark else 0.3)
    if V.get('grid'):
        # round 9: the globe grid at this size is two lines, each exactly one point wide and on whole pixels
        inE = ((X - E[0]) ** 2 + (Y - E[1]) ** 2 < er * er).astype(F)
        gc = mix(earth, hexc(P['night']), 0.75)
        fx, fy = np.floor(E[0]), np.floor(E[1])
        over(gc, ((Y >= fy) & (Y < fy + 1)) * inE * V['grid'])
        over(gc, ((X >= fx) & (X < fx + 1)) * inE * V['grid'] * 0.8)
    for rgb, c in front:
        over(rgb, c)
    ball(M, mr, moon, hexc(P['mnight']), 0.5 if dark else 0.3)

    sq = squircle_f(tx * 1024, ty * 1024)
    edge_px = (1 - sq) * T / 2.0
    rim = (edge_px < 1.0 / scale) & (sq < 1)
    over(hexc('#7AA8FF') if dark else hexc(P['line']), rim.astype(F) * (0.34 if dark else 0.22))
    if pt >= 24:
        over(WHITE, rim.astype(F) * np.clip(1 - ty / 0.3, 0, 1) * 0.35)
    m = (sq < 1).astype(F)
    rgb = img.reshape(px, ss, px, ss, 3).mean(axis=(1, 3))
    al = m.reshape(px, ss, px, ss).mean(axis=(1, 3))
    return rgb, al


def small(id, pid, pt, scale=1, frame='full'):
    rgb, al = small_rgba(id, pid, pt, scale, frame)
    return to_img(rgb, al, dither=False)


if __name__ == '__main__':
    # a contact sheet: magnified, and at 100 % on dark and light.  python3 small9.py out.png
    from PIL import Image
    out = sys.argv[1]
    Z = 6; RH = 32 * Z + 50
    W = Image.new('RGB', (4 * (32 * Z + 12) * 2 + 20, len(ORDER) * RH), (30, 31, 36))
    for r, i in enumerate(ORDER):
        if r % 2:
            W.paste((221, 227, 236), (0, r * RH, W.size[0], (r + 1) * RH))
        x = 6
        for sc in (1, 2):
            for pt in PTS:
                im = small(i, 'P2', pt, sc)
                z = Z if sc == 1 else Z // 2
                bigim = im.resize((pt * sc * z, pt * sc * z), Image.NEAREST)
                W.paste(bigim, (x, r * RH + 4), bigim)
                W.paste(im, (x, r * RH + 32 * Z + 10), im)
                x += 32 * Z + 12
    W.save(out)
