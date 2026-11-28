#!/usr/bin/env python3
"""Release gate step f) Themes (task TM2, lane S). Opens the index.html under test, runs the app's own tmContrast over every
colour set of every theme and exits 1 when a rule fails that is not in tools/release-gate/themes-baseline.json.
  python3 tools/release-gate/themes_gate.py [index.html] [--write-baseline]"""
import json, os, sys
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
args = [a for a in sys.argv[1:] if not a.startswith('--')]
PATH = args[0] if args else os.path.join(ROOT, 'index.html')
BASE = os.path.join(HERE, 'themes-baseline.json')
SRC = open(PATH, encoding='utf-8').read()
INIT = "localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1,wsShow:false}))"
JS = """()=>AudioLab.run(`(()=>{const o={};for(const id of Object.keys(TM_THEMES))for(const m of Object.keys(TM_THEMES[id].sets)){const r=tmContrast(tmTokens(id,m));o[id+'/'+m]={n:r.n,fails:r.fails.map(f=>f.rule+'|'+f.tok+'|'+f.surf)}}return o})()`)"""
def measure():
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={'width': 1600, 'height': 900}); pg.add_init_script(INIT)
        def serve(r):
            u = r.request.url.split('?')[0]
            if u.endswith('/') or u.endswith('index.html'): return r.fulfill(body=SRC, content_type='text/html')
            f = os.path.join(ROOT, u.split('https://app.test/', 1)[1])
            r.fulfill(path=f) if os.path.isfile(f) else r.fulfill(status=404, body='')
        pg.route('https://app.test/**', serve); pg.goto('https://app.test/')
        pg.wait_for_function('() => window.AudioLab && window.AudioLab.version', timeout=60000)
        out = pg.evaluate(JS); b.close(); return out
def main():
    res = measure()
    if '--write-baseline' in sys.argv:
        json.dump({k: v['fails'] for k, v in res.items() if v['fails']}, open(BASE, 'w'), indent=1); print('baseline written'); return 0
    base = json.load(open(BASE)) if os.path.exists(BASE) else {}
    bad = []
    for k, v in res.items():
        new = [f for f in v['fails'] if f not in base.get(k, [])]
        print('%-18s %d of %d rules ok%s' % (k, v['n'] - len(v['fails']), v['n'], '' if not v['fails'] else ' (%d known, %d new)' % (len(v['fails']) - len(new), len(new))))
        bad += [k + ': ' + f for f in new]
    print('themes gate:', 'PASS, %d colour sets' % len(res) if not bad else 'FAIL ' + '; '.join(bad)); return 1 if bad else 0
sys.exit(main())
