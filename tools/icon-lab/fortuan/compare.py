#!/usr/bin/env python3
"""Task RN: lays the vector (geom.py) over the user's picture at 1024 px and says how close it is.
   python3 tools/icon-lab/fortuan/compare.py [out dir]   (Pillow, numpy, rsvg-convert)"""
import os, subprocess, sys, io
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import geom
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'out')
os.makedirs(OUT, exist_ok=True)
ref = Image.open(os.path.join(ROOT, 'docs', 'brand', 'fortuan-app-icon.png')).convert('RGB')
# the picture's tile: x 22..162, y 23..163 (141 px), centred on the gold dot (92.23, 93.23)
X0, Y0, SIDE = 22, 23, 141
crop = ref.crop((X0 - 7, Y0 - 7, X0 + SIDE + 7, Y0 + SIDE + 7))   # a margin of the picture's background around the tile
N = 1024
big = np.asarray(crop.resize((N, N), Image.BICUBIC)).astype(float)
k = N / (SIDE + 14)
S = SIDE * k
code = geom.svg(N, S=S, cx=(7 + 70.23 + 0.5) * k, cy=(7 + 70.23 + 0.5) * k, bg='#0f1224')
png = subprocess.run(['rsvg-convert', '-w', str(N), '-h', str(N)], input=code.encode(), stdout=subprocess.PIPE, check=True).stdout
mine = np.asarray(Image.open(io.BytesIO(png)).convert('RGB')).astype(float)
d = np.abs(big - mine).mean(axis=2)
white = lambda a: a.sum(axis=2) > 600
gold = lambda a: (a[..., 0] > 150) & (a[..., 2] < 140)
def iou(f):
    A, B = f(big), f(mine); return (A & B).sum() / max(1, (A | B).sum())
res = dict(mean_diff=d.mean(), p95=np.percentile(d, 95), within_8=(d <= 8).mean(), white_iou=iou(white), gold_iou=iou(gold))
over = (0.5 * big + 0.5 * mine).astype(np.uint8)
Image.fromarray(over).save(os.path.join(OUT, 'overlay-1024.png'))
Image.fromarray(np.clip(d * 4, 0, 255).astype(np.uint8)).save(os.path.join(OUT, 'difference-1024.png'))
print('vector against the picture at 1024 px: mean difference %.2f of 255, 95th percentile %.1f, %.1f %% of pixels within 8, white shapes overlap %.1f %%, gold dot %.1f %%'
      % (res['mean_diff'], res['p95'], 100 * res['within_8'], 100 * res['white_iou'], 100 * res['gold_iou']))
