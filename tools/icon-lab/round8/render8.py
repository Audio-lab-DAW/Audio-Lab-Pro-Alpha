"""AudioLab app icon, round 8 (task IC12): every picture into renders/ and renders/manifest.json.
python3 render8.py [ids]   (about three minutes on two cores). First checks that the originals are untouched:
E6c, E6d, E6e here equal round 6's own scenes, and S3 equals round 7's, pixel for pixel."""
import os, sys, json
from multiprocessing import Pool
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'renders')
REC = dict(main='E6e-1', other='E6d-1', small='S3a')      # the starred designs, preselected on the page


def big(i):
    import designs8 as d
    B = os.path.join(OUT, 'big'); os.makedirs(B, exist_ok=True)
    im = d.render(i, 'P2', 1024)
    im.save(os.path.join(B, '%s-P2-1024.webp' % i), quality=90, method=6)
    d.render(i, 'P2', 512).save(os.path.join(B, '%s-P2-512.webp' % i), quality=90, method=6)
    for px in (128, 64):
        d.render(i, 'P2', px).save(os.path.join(B, '%s-P2-%d.png' % (i, px)), optimize=True)
    for px in (64, 32):
        d.render(i, 'P2', px, frame='mac').save(os.path.join(B, '%s-P2-mac-%d.png' % (i, px)), optimize=True)
    return i


def check():
    import designs8 as d, small8 as s, small7 as s7
    for i in ('E6c', 'E6d', 'E6e'):
        a = np.asarray(d.render(i, 'P2', 256)); new = d.D6.DESIGNS[i]
        d.D6.DESIGNS[i] = d.ORIG6[i]; b = np.asarray(d.render(i, 'P2', 256)); d.D6.DESIGNS[i] = new
        assert (a == b).all(), i + ' differs from round 6'
    for pt in s.PTS:
        assert (np.asarray(s.small('S3', 'P2', pt)) == np.asarray(s7.small('S3', 'P2', pt))).all(), 'S3 differs from round 7'
    print('originals unchanged')


def smalls():
    import small8 as s
    S = os.path.join(OUT, 'small'); os.makedirs(S, exist_ok=True)
    for i in s.ORDER:
        for pt in s.PTS:
            for sc in (1, 2):
                for fr in ('full', 'mac'):
                    s.small(i, 'P2', pt, sc, fr).save(os.path.join(S, '%s-P2-%d@%dx%s.png' % (i, pt, sc, '-mac' if fr == 'mac' else '')), optimize=True)


if __name__ == '__main__':
    import designs8 as d, small8 as s
    ids = sys.argv[1].split(',') if len(sys.argv) > 1 else d.ORDER
    check()
    smalls()
    with Pool(2) as pool:
        for r in pool.imap_unordered(big, ids):
            print(r, flush=True)
    star = lambda i: i in REC.values()
    man = dict(rec=REC,
               big=[dict(d.LINES[i], star=star(i)) for i in d.ORDER],
               small=[dict(id=i, name=s.SMALL[i]['name'], line=s.SMALL[i]['line'], star=star(i), orig=s.SMALL[i].get('orig', False)) for i in s.ORDER])
    json.dump(man, open(os.path.join(OUT, 'manifest.json'), 'w'), indent=1)
