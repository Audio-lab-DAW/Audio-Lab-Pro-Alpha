"""AudioLab app icon, round 9 (task IC13): every picture into renders/ and renders/manifest.json.
python3 render9.py   (about two minutes). First checks that the picks are untouched: e_scene9 with E6e-1's and
E6c-3's parameters equals round 8's pictures, and S3a equals round 8's, pixel for pixel."""
import os, sys, json
from multiprocessing import Pool
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'renders')
REC = dict(main='FG2', other='E6d-1', small='S3a')        # preselected on the page
STARS = ('F4', 'G2', 'FG2', 'S3a')
# the page's order: the pick and its flatter variations, E6c-3 and the grid variations, both, the picker icon
BIG = ['E6e-1', 'F1', 'F2', 'F3', 'F4', 'E6c-3', 'G1', 'G2', 'G3', 'G4', 'FG1', 'FG2', 'E6d-1']
REF = {'E6e-1': 'Your main pick, unchanged', 'E6c-3': 'Round 8, for its globe', 'E6d-1': 'Your picker icon, unchanged'}


def big(i):
    import designs9 as d
    B = os.path.join(OUT, 'big'); os.makedirs(B, exist_ok=True)
    d.render(i, 'P2', 1024).save(os.path.join(B, '%s-P2-1024.webp' % i), quality=90, method=6)
    d.render(i, 'P2', 512).save(os.path.join(B, '%s-P2-512.webp' % i), quality=90, method=6)
    for px in (128, 64):
        d.render(i, 'P2', px).save(os.path.join(B, '%s-P2-%d.png' % (i, px)), optimize=True)
    for px in (64, 32):
        d.render(i, 'P2', px, frame='mac').save(os.path.join(B, '%s-P2-mac-%d.png' % (i, px)), optimize=True)
    return i


def check():
    import designs9 as d, small9 as s
    sys.path.insert(0, os.path.join(HERE, '..', 'round8'))
    import small8 as s8
    for i in ('E6e-1', 'E6c-3'):
        a = np.asarray(d.render(i, 'P2', 256)); old = d.D6.DESIGNS[i]
        d.D6.DESIGNS[i] = dict(old, scene=d.e_scene9); b = np.asarray(d.render(i, 'P2', 256)); d.D6.DESIGNS[i] = old
        assert (a == b).all(), i + ' differs from round 8'
    for pt in s.PTS:
        assert (np.asarray(s.small('S3a', 'P2', pt)) == np.asarray(s8.small('S3a', 'P2', pt))).all(), 'S3a differs from round 8'
    print('picks unchanged')


def smalls():
    import small9 as s
    S = os.path.join(OUT, 'small'); os.makedirs(S, exist_ok=True)
    for i in s.ORDER:
        for pt in s.PTS:
            for sc in (1, 2):
                for fr in ('full', 'mac'):
                    s.small(i, 'P2', pt, sc, fr).save(os.path.join(S, '%s-P2-%d@%dx%s.png' % (i, pt, sc, '-mac' if fr == 'mac' else '')), optimize=True)


if __name__ == '__main__':
    import designs9 as d, small9 as s
    check()
    smalls()
    with Pool(2) as pool:
        for r in pool.imap_unordered(big, BIG):
            print(r, flush=True)
    def row(i):
        if i in REF:
            return dict(id=i, name=d.D8.LINES[i]['name'], line=REF[i], star=False, orig=True, group=i)
        return dict(d.LINES[i], star=i in STARS)
    man = dict(rec=REC, big=[row(i) for i in BIG],
               small=[dict(id=i, name=s.SMALL[i]['name'], line=s.SMALL[i]['line'], star=i in STARS, orig=s.SMALL[i].get('orig', False)) for i in s.ORDER])
    json.dump(man, open(os.path.join(OUT, 'manifest.json'), 'w'), indent=1)
