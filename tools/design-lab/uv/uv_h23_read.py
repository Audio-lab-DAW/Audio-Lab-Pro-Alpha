#!/usr/bin/env python3
"""Task UV H23 part 2: text readability at Glass transparency 100 % in every theme, on screen (not only the token check).
   For each theme colour set: Glass level Glass (or --level light), Glass transparency 100, the Fractals demo playing,
   Settings moved over the track headers, the devices and the transport. The text is measured against what is really behind
   it: a second screenshot with all text made transparent gives the background pixels; the contrast of the text colour against
   the 10 % worst background pixels of its box is reported (minimum, and how many texts fall under 4.5 and 3).
   python3 tools/design-lab/uv/uv_h23_read.py index.html [--level glass|light] [--shots DIR] [--only orbit/dark,...]
   Measured in the cloud (software WebGL), not on the Mac."""
import sys, os, json, argparse, io
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../test-songs')); from alsong import alsong
from playwright.sync_api import sync_playwright
from PIL import Image
ap = argparse.ArgumentParser(); ap.add_argument('index'); ap.add_argument('--level', default='glass'); ap.add_argument('--shots', default='')
ap.add_argument('--only', default=''); ap.add_argument('--trans', type=int, default=100); ap.add_argument('--v', action='store_true')
A = ap.parse_args(); SRC = open(A.index, encoding='utf-8').read()
ARGS = ["--autoplay-policy=no-user-gesture-required", "--enable-gpu-rasterization", "--ignore-gpu-blocklist", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"]
INIT = "if(!localStorage.getItem('audiolab-ui'))localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1,glassChecked:1,wsShow:false}))"
TEXTS = """()=>{const out=[];const areas={set:'#setBody',hdr:'#hdrcol',tr:'#tr',dev:'#fxin'};
 for(const [k,q] of Object.entries(areas)){const root=document.querySelector(q);if(!root)continue;
  const w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT);let n,c=0;while((n=w.nextNode())&&c<160){const t=n.textContent.trim();if(t.length<2)continue;const el=n.parentElement;
   if(!el||el.closest('canvas,svg,[hidden]'))continue;const cs=getComputedStyle(el);if(cs.visibility!=='visible'||+cs.opacity<.5)continue;
   const rg=document.createRange();rg.selectNodeContents(n);const r=rg.getBoundingClientRect();if(r.width<4||r.height<6||r.bottom<0||r.top>innerHeight||r.right<0||r.left>innerWidth)continue;
   const sh=document.querySelector('#set .sheet').getBoundingClientRect();const under=k!=='set'&&!(r.right<sh.left||r.left>sh.right||r.bottom<sh.top||r.top>sh.bottom);if(under)continue;
   const top=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2);if(!top||!(top===el||el.contains(top)||top.contains(el)))continue;
   out.push({a:k,t:t.slice(0,30),x:r.left,y:r.top,w:r.width,h:r.height,col:cs.color,fs:parseFloat(cs.fontSize),fw:+cs.fontWeight||400});c++}}return out}"""
def lin(v):
    v /= 255; return v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4
def lum(c): return .2126 * lin(c[0]) + .7152 * lin(c[1]) + .0722 * lin(c[2])
def cr(a, b): a, b = max(a, b), min(a, b); return (a + .05) / (b + .05)
def parse(c):
    c = c[c.index('(') + 1:-1].replace('/', ',').split(','); v = [float(x) for x in c[:3]]; return v, (float(c[3]) if len(c) > 3 else 1)
with sync_playwright() as p:
    b = p.chromium.launch(args=ARGS)
    sets = None; res = {}
    for scheme in ['dark', 'light']:
        ctx = b.new_context(viewport={'width': 2194, 'height': 1139}, device_scale_factor=1, color_scheme=scheme); pg = ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
        pg.route('https://app.test/**', alsong(lambda r: r.fulfill(status=200, content_type='text/html', body=SRC) if r.request.url.endswith('.html') else r.fulfill(status=404, body='')))
        pg.add_init_script(INIT); pg.goto('https://app.test/index.html'); pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version", timeout=120000); pg.wait_for_timeout(3000)
        R = lambda c: pg.evaluate("c=>AudioLab.run(c)", c)
        pg.evaluate("()=>{for(const i of['splash','liteNote','ws']){const s=document.getElementById(i);if(s)s.remove()}}")
        R("openDemoFractals()"); pg.wait_for_timeout(6000); pg.evaluate("()=>{for(const i of['liteNote','ws']){const s=document.getElementById(i);if(s)s.remove()}}")
        if sets is None: sets = json.loads(R("JSON.stringify(Object.keys(TM_THEMES).flatMap(id=>Object.keys(TM_THEMES[id].sets).map(m=>id+'/'+m)))"))
        R("pmSetOn(false);UI.trans=%d;UI.gl=Object.assign({},UI.gl||{},{lv:'%s'});gleApply();applyTrans();'ok'" % (A.trans, A.level)); pg.wait_for_timeout(800)
        R("$('#bPlay').click()"); pg.wait_for_timeout(1000)
        for s in sets:
            tid, m = s.split('/')
            if A.only and s not in A.only.split(','): continue
            # a theme with both halves follows the system scheme; a one-mode theme runs once (in the dark pass)
            two = R("(()=>{const t=TM_THEMES['%s'];return !!(t.sets.dark&&t.sets.light)})()" % tid)
            if two and m != scheme: continue
            if not two and scheme != 'dark': continue
            R("UI.tmFollow=true;tmApply('%s');'ok'" % tid); pg.wait_for_timeout(600)
            R("openSettings('glass');const sh=document.querySelector('#set .sheet');sh.style.position='fixed';sh.style.left='60px';sh.style.top='380px';sh.style.width='900px';sh.style.height='700px';sh.style.margin='0';'ok'")
            pg.wait_for_timeout(2200)
            T = pg.evaluate(TEXTS)
            pg.evaluate("()=>{const s=document.createElement('style');s.id='uvRdT';s.textContent='*{color:transparent!important;-webkit-text-fill-color:transparent!important;text-shadow:none!important;caret-color:transparent!important}';document.head.appendChild(s)}"); pg.wait_for_timeout(250)
            bg = Image.open(io.BytesIO(pg.screenshot())).convert('RGB')
            pg.evaluate("()=>document.getElementById('uvRdT').remove()"); pg.wait_for_timeout(250)
            if A.shots:
                os.makedirs(A.shots, exist_ok=True); pg.screenshot(path=os.path.join(A.shots, '%s_%s_%s.png' % (A.level, tid, m)))
            worst = []; per = {}
            for t in T:
                col, al = parse(t['col'])
                if al < .5: continue
                box = bg.crop((int(t['x']), int(t['y']), int(t['x'] + t['w']) + 1, int(t['y'] + t['h']) + 1)); px = list(box.get_flattened_data()) if hasattr(box,"get_flattened_data") else list(box.getdata())
                if not px: continue
                lt = lum(col); cs = sorted(cr(lt, lum(q)) for q in px); c10 = cs[len(cs) // 10]
                big = t['fs'] >= 18 or (t['fs'] >= 14 and t['fw'] >= 700); need = 3 if big else 4.5
                a = per.setdefault(t['a'], {'n': 0, 'u45': 0, 'u3': 0, 'min': 99, 'minT': ''})
                a['n'] += 1; a['u45'] += c10 < need; a['u3'] += c10 < 3
                if c10 < need and '--v' in sys.argv: print('   low', t['a'], repr(t['t']), t['col'], round(c10,2), int(t['x']), int(t['y']), t['fs'])
                if c10 < a['min']: a['min'] = round(c10, 2); a['minT'] = t['t']
            R("$('#set').hidden=true"); pg.wait_for_timeout(200)
            res[s] = per
            print('%-17s %s' % (s, '  '.join('%s: n %d, min %.2f (%s), <4.5 %d, <3 %d' % (k, v['n'], v['min'], v['minT'][:14], v['u45'], v['u3']) for k, v in per.items())), flush=True)
        if errs: print('errors:', errs[:3])
        ctx.close()
    b.close()
