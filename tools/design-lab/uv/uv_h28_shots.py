#!/usr/bin/env python3
"""Task UV H28: what shows through the glass. Screenshots at 2194x1139 at 1.75x, Glass level Glass (or --light), Glass transparency
   --trans (default 100), dark or light colour scheme, the Fractals demo with one automation lane open and clip automation folded
   (hairlines over clips), Settings moved over clips with notes, an audio clip and the automation, and over the device chain.
   Prints the glass engine's scene size and the painted copies' numbers.
   python3 tools/design-lab/uv/uv_h28_shots.py index.html OUTDIR [--trans 100] [--light] [--scheme dark|light] [--play]
   Measured in the cloud (software WebGL), not on the Mac."""
import sys, os, json, argparse
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../test-songs')); from alsong import alsong
from playwright.sync_api import sync_playwright
ap = argparse.ArgumentParser(); ap.add_argument('index'); ap.add_argument('out'); ap.add_argument('--trans', type=int, default=100)
ap.add_argument('--light', action='store_true'); ap.add_argument('--scheme', default='dark'); ap.add_argument('--play', action='store_true'); ap.add_argument('--dsf', type=float, default=1.75)
A = ap.parse_args(); SRC = open(A.index, encoding='utf-8').read(); os.makedirs(A.out, exist_ok=True)
ARGS = ["--autoplay-policy=no-user-gesture-required", "--enable-gpu-rasterization", "--ignore-gpu-blocklist", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"]
INIT = "if(!localStorage.getItem('audiolab-ui'))localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1,glassChecked:1,wsShow:false}))"
SETUP = """(()=>{const T=S.tracks;let ti=-1,ai=-1,hi=-1;T.forEach((t,i)=>{if(ti<0&&t.clips.some(c=>c.notes&&c.notes.length))ti=i;else if(ai<0&&t.clips.some(c=>!c.notes))ai=i});
 for(let i=0;i<T.length;i++)if(i!==ti&&i!==ai&&T[i].clips.length){hi=i;break}
 const env=c=>{c.env=c.env||{};c.env.vol=[{b:0,v:.2},{b:c.len*.3,v:.9},{b:c.len*.6,v:.4},{b:c.len,v:.8}];c.envOff=c.envOff||{}};
 if(hi>=0){for(const c of T[hi].clips)env(c);T[hi].lanes=[]}
 if(ai>=0){for(const c of T[ai].clips)env(c);T[ai].lanes=['vol']}
 V.th=96;V.ppb=Math.max(V.ppb,14);V.x=16;V.y=0;layoutRows();renderHeaders();changed(false);dirty=true;return JSON.stringify({ti,ai,hi,n:T.length})})()"""
with sync_playwright() as p:
    b = p.chromium.launch(args=ARGS); ctx = b.new_context(viewport={'width': 2194, 'height': 1139}, device_scale_factor=A.dsf, color_scheme=A.scheme); pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(status=200, content_type='text/html', body=SRC) if r.request.url.endswith('.html') else r.fulfill(status=404, body='')))
    pg.add_init_script(INIT); pg.goto('https://app.test/index.html'); pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version", timeout=120000); pg.wait_for_timeout(3000)
    R = lambda c: pg.evaluate("c=>AudioLab.run(c)", c)
    pg.evaluate("()=>{for(const i of['splash','liteNote','ws']){const s=document.getElementById(i);if(s)s.remove()}}")
    R("openDemoFractals()"); pg.wait_for_timeout(6000); pg.evaluate("()=>{for(const i of['liteNote','ws']){const s=document.getElementById(i);if(s)s.remove()}}")
    R("pmSetOn(false);UI.trans=%d;UI.gl=Object.assign({},UI.gl||{},{lv:'%s'});gleApply();applyTrans();'ok'" % (A.trans, 'light' if A.light else 'glass')); pg.wait_for_timeout(800)
    print('setup', R(SETUP)); pg.wait_for_timeout(800)
    if A.play: R("$('#bPlay').click()"); pg.wait_for_timeout(1500)
    pg.screenshot(path=os.path.join(A.out, 'a_nowin.png'))
    # Settings over the arrangement (clips, notes, audio, automation lane, hairlines)
    R("openSettings('glass');const sh=document.querySelector('#set .sheet');sh.style.position='fixed';sh.style.left='520px';sh.style.top='170px';sh.style.width='900px';sh.style.height='520px';sh.style.margin='0';'ok'")
    pg.wait_for_timeout(2500); pg.screenshot(path=os.path.join(A.out, 'b_set_arr.png'))
    # Settings over the device chain and the transport
    R("const sh=document.querySelector('#set .sheet');sh.style.top='640px';sh.style.left='300px';sh.style.height='480px';'ok'")
    pg.wait_for_timeout(2500); pg.screenshot(path=os.path.join(A.out, 'c_set_dev.png'))
    info = R("JSON.stringify({body:document.body.className,lv:typeof fxLevel==='function'?fxLevel():'',scene:(GLF.LL&&GLF.LL.clips.length)||0,layers:GLF.L.filter(Boolean).length,flats:GLF.L.filter(Boolean).map(L=>L.flats.size),disp:(GLF.disp||[]).map(d=>d.k+':'+Math.round(d.a)),uvp:UV_HOOKS.paintStats&&UV_HOOKS.paintStats(),uvx:typeof UVX!=='undefined'?UVX.n:null})")
    print(info); print('errors:', errs[:5]); b.close()
