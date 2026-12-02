#!/usr/bin/env python3
"""Task UV H28 part 2: the ruler, section names, loop range, Master lane and the Map behind floating glass.
   Screenshots at 2194x1139 at 1.75x, Glass level Glass, Glass transparency --trans (default 100), dark or light scheme, Fractals.
   Settings is moved over the ruler and sections (with a loop on), over the Master lane (scrolled into view) and over the Map footer.
   python3 tools/design-lab/uv/uv_h28b_shots.py index.html OUTDIR [--trans 100] [--scheme dark|light] [--play] [--theme ID]
   Measured in the cloud (software WebGL), not on the Mac."""
import sys, os, argparse
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../test-songs')); from alsong import alsong
from playwright.sync_api import sync_playwright
ap = argparse.ArgumentParser(); ap.add_argument('index'); ap.add_argument('out'); ap.add_argument('--trans', type=int, default=100)
ap.add_argument('--scheme', default='dark'); ap.add_argument('--play', action='store_true'); ap.add_argument('--dsf', type=float, default=1.75); ap.add_argument('--theme', default='')
A = ap.parse_args(); SRC = open(A.index, encoding='utf-8').read(); os.makedirs(A.out, exist_ok=True)
ARGS = ["--autoplay-policy=no-user-gesture-required", "--enable-gpu-rasterization", "--ignore-gpu-blocklist", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"]
INIT = "if(!localStorage.getItem('audiolab-ui'))localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1,glassChecked:1,wsShow:false}))"
with sync_playwright() as p:
    b = p.chromium.launch(args=ARGS); ctx = b.new_context(viewport={'width': 2194, 'height': 1139}, device_scale_factor=A.dsf, color_scheme=A.scheme); pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(status=200, content_type='text/html', body=SRC) if r.request.url.endswith('.html') else r.fulfill(status=404, body='')))
    pg.add_init_script(INIT); pg.goto('https://app.test/index.html'); pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version", timeout=120000); pg.wait_for_timeout(3000)
    R = lambda c: pg.evaluate("c=>AudioLab.run(c)", c)
    pg.evaluate("()=>{for(const i of['splash','liteNote','ws']){const s=document.getElementById(i);if(s)s.remove()}}")
    R("openDemoFractals()"); pg.wait_for_timeout(6000); pg.evaluate("()=>{for(const i of['liteNote','ws']){const s=document.getElementById(i);if(s)s.remove()}}")
    if A.theme: R("try{tmApply('%s')}catch(e){};'ok'" % A.theme)
    R("pmSetOn(false);UI.trans=%d;UI.gl=Object.assign({},UI.gl||{},{lv:'glass'});gleApply();applyTrans();'ok'" % A.trans); pg.wait_for_timeout(800)
    print('setup', R("V.th=60;V.ppb=Math.max(V.ppb,10);V.x=0;V.y=0;S.loop=true;S.loopRange={a:16,b:48};layoutRows();changed(false);dirty=true;JSON.stringify({AY,TY,TOTH,secs:(S.sections||[]).length,loop:loopShow&&loopShow()})"))
    pg.wait_for_timeout(800)
    if A.play: R("$('#bPlay').click()"); pg.wait_for_timeout(1500)
    pg.screenshot(path=os.path.join(A.out, 'a_nowin.png'))
    R("openSettings('glass');const sh=document.querySelector('#set .sheet');sh.style.position='fixed';sh.style.left='520px';sh.style.top='14px';sh.style.width='900px';sh.style.height='300px';sh.style.margin='0';'ok'")
    pg.wait_for_timeout(2500); pg.screenshot(path=os.path.join(A.out, 'b_ruler.png'))
    R("V.y=Math.max(0,TOTH+MSY0-laneH*.5);dirty=true;'ok'"); pg.wait_for_timeout(600)
    R("const sh=document.querySelector('#set .sheet');sh.style.top=Math.round((arr.getBoundingClientRect().top/ZOOM)+(AY+TOTH+MSY0-V.y)-80)+'px';sh.style.height='260px';'ok'")
    pg.wait_for_timeout(2500); pg.screenshot(path=os.path.join(A.out, 'c_master.png'))
    R("const sh=document.querySelector('#set .sheet'),m=document.getElementById('mapw').getBoundingClientRect();sh.style.top=Math.round(m.top/ZOOM+8)+'px';sh.style.left='1560px';sh.style.width='700px';sh.style.height='280px';'ok'")
    pg.wait_for_timeout(2500); pg.screenshot(path=os.path.join(A.out, 'd_map.png'))
    info = R("JSON.stringify({body:document.body.className,scene:(GLF.LL&&GLF.LL.clips.length)||0,flats:GLF.L.filter(Boolean).map(L=>[...L.flats.keys()].join(' ')),disp:(GLF.disp||[]).map(d=>(d.cv.id||d.cv.className)+':'+Math.round(d.a)),uvp:UV_HOOKS.paintStats&&UV_HOOKS.paintStats(),uvx:typeof UVX!=='undefined'?UVX.n:null,uvr:typeof UVR!=='undefined'?UVR.n:null})")
    print(info); print('errors:', errs[:5]); b.close()
