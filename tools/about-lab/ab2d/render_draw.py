"""Task AB2 (About, Design page): renders every start screen / splash drawing of rounds 1 to 4 as a still card (577 x 294, the splash frame's
upper part) from the pick pages' own drawing code, and the four round 1 layouts (W1 to W4) from start.html. Writes PNGs to out/draw/.
    python3 tools/about-lab/ab2d/render_draw.py"""
import os, json
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); WS = os.path.join(HERE, '..', '..', 'design-lab', 'ws'); OUT = os.path.join(HERE, 'out', 'draw')
os.makedirs(OUT, exist_ok=True)
rd = lambda p: open(os.path.join(WS, p), encoding='utf-8').read()
parts = ['splbg.js', 'r2draw.js'] + ['round3/' + f for f in ['r3a_base.js', 'r3b_dipole.js', 'r3c_phase.js', 'r3d_fourier.js', 'r3e_new.js']] \
      + ['round4/' + f for f in ['r4a_base.js', 'r4b_dipole.js', 'r4c_phase.js', 'r4d_fourier.js', 'r4e_new.js']]
js = '\n;\n'.join(rd(p) for p in parts) + '\n;window.OLDFRAC=R4.FN.phFrac;window.OLDFRACP=R4.PAL.phFrac;\n' + rd('round5/r5_frac.js')
# (key, object, fn name, palette key)
JOBS = [('r1-' + k, 'SPLBG', k, k) for k in ['dipole', 'moons', 'harm', 'chart', 'spec']]
JOBS += [('r2-' + k, 'R2', k, k) for k in ['chladni', 'pend', 'twodip', 'interf', 'vdp', 'liss', 'trap', 'four']]
JOBS += [('r2-' + k, 'R2', k, 'dipole') for k in ['dipF1', 'dipF2', 'dipF3']]
JOBS += [('r3-' + k, 'R3', k, 'dip' if k.startswith('dip') else k) for k in ['dipP0', 'dipP1', 'dipP2', 'dipP3', 'dipP4', 'dipP5', 'phLor', 'phFlow', 'phPoin', 'phBif', 'fsAtom', 'fsStack', 'fsGibbs', 'fsUnc', 'drum', 'string', 'mach', 'hydro', 'chirp', 'light']]
JOBS += [('r4-' + k, 'R4', k, 'dip' if k.startswith('dip') else k) for k in ['dipP5', 'dipP3', 'dipP2', 'dipP4', 'phLor', 'phFlow', 'phPoin', 'OLD', 'fsWind', 'fsStack', 'fsGibbs', 'fsUnc', 'drum', 'string', 'mach', 'hydro', 'chirp', 'light', 'phFrac']]
PAGE = """<!doctype html><meta charset=utf-8><body style="margin:0;background:#000"><canvas id=c width=577 height=294></canvas><script>%s
window.draw=function(obj,k,pk){const O=window[obj];let fn,P;
 if(k==='OLD'){fn=window.OLDFRAC;P=window.OLDFRACP||R4.PAL.ph}else{fn=O.FN[k];P=O.PAL[pk]||(window.R2&&R2.PAL[pk])||SPLBG.PAL[pk]||SPLBG.PAL.dipole}
 if(!fn)return 'nofn';const cv=document.getElementById('c');if(k==='spec'){cv.width=220;cv.height=112}else{cv.width=577;cv.height=294}const c=cv.getContext('2d'),T=(O.STILL&&O.STILL[k])||40,d={ext:288.5},n=k==='phFrac'?900:k==='spec'?600:60;
 const bg=c.createRadialGradient(288.5,147,0,288.5,147,330);bg.addColorStop(0,P.g||'#0e1a34');bg.addColorStop(.7,P.bg||'#06080f');bg.addColorStop(1,P.e||'#040508');
 for(let i=0;i<n;i++){const t=k==='phFrac'?T:T-(n-1-i)/30;c.setTransform(1,0,0,1,0,0);c.fillStyle=bg;c.fillRect(0,0,577,294);c.save();if(k==='spec')fn(c,577,294,t,P,d);else fn(c,577,427,t,P,d);c.restore()}
 return 'ok'};</script>""" % js.replace('</script>', '<\\/script>')
with sync_playwright() as pw:
    b = pw.chromium.launch(); pg = b.new_page(viewport={'width': 577, 'height': 294}, device_scale_factor=1)
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.set_content(PAGE); pg.wait_for_timeout(300)
    for key, obj, k, pk in JOBS:
        r = pg.evaluate('([o,k,p])=>draw(o,k,p)', [obj, k, pk])
        if r != 'ok': print('!!', key, r); continue
        pg.locator('#c').screenshot(path=os.path.join(OUT, key + '.png'))
        if k == 'spec':
            from PIL import Image
            Image.open(os.path.join(OUT, key + '.png')).resize((577, 294), Image.BICUBIC).save(os.path.join(OUT, key + '.png'))
    # the four round 1 layouts, from the WS-0 pick page
    pg2 = b.new_page(viewport={'width': 1400, 'height': 900}, device_scale_factor=1)
    pg2.goto('file://' + os.path.abspath(os.path.join(WS, 'start.html'))); pg2.wait_for_timeout(1800)
    for i, el in enumerate(pg2.query_selector_all('.mkw')[:4]):
        el.scroll_into_view_if_needed(); pg2.wait_for_timeout(500); el.screenshot(path=os.path.join(OUT, 'r1-W%d.png' % (i + 1)))
    print('errors', errs)
