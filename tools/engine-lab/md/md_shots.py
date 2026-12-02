#!/usr/bin/env python3
"""Task MD: screenshots of one device panel at the user's size (2194x1139 at 1.75x), dark (glass) and Light mode, Fractals open.
   python3 tools/engine-lab/md/md_shots.py index.html OUTDIR TYPE PRESET [--play]
   Measured in the cloud (software WebGL), not on the Mac."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../test-songs')); from alsong import alsong
from playwright.sync_api import sync_playwright
IDX, OUT, TYPE, PRE = sys.argv[1:5]; PLAY = '--play' in sys.argv; TRK = os.environ.get('MD_TRACK', 'bass')
SRC = open(IDX, encoding='utf-8').read(); os.makedirs(OUT, exist_ok=True)
ARGS = ["--autoplay-policy=no-user-gesture-required", "--enable-gpu-rasterization", "--ignore-gpu-blocklist", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"]
INIT = "if(!localStorage.getItem('audiolab-ui'))localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1,glassChecked:1,wsShow:false}))"
with sync_playwright() as p:
    b = p.chromium.launch(args=ARGS)
    for mode in ('dark', 'light'):
        ctx = b.new_context(viewport={'width': 2194, 'height': 1139}, device_scale_factor=1.75); pg = ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
        pg.route('https://app.test/**', alsong(lambda r: r.fulfill(status=200, content_type='text/html', body=SRC) if r.request.url.endswith('.html') else r.fulfill(status=404, body='')))
        pg.add_init_script(INIT); pg.goto('https://app.test/index.html'); pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version", timeout=120000); pg.wait_for_timeout(3000)
        R = lambda c: pg.evaluate("c=>AudioLab.run(c)", c)
        R("openDemoFractals()"); pg.wait_for_timeout(6000); pg.evaluate("()=>{for(const i of['splash','liteNote','ws']){const s=document.getElementById(i);if(s)s.remove()}}")
        if mode == 'light': R("UI.lite=true;UI.liteMan=true;saveUI();applyLite();'ok'"); pg.wait_for_timeout(800)
        fid = R("(()=>{const t=S.tracks.find(t=>new RegExp('"+TRK+"','i').test(t.name))||S.tracks[0];const f=mkFx('%s');const P=FXPRE['%s']&&FXPRE['%s']['%s'];if(P){Object.assign(f.p,JSON.parse(JSON.stringify(P[1])));f.p.pre='%s'}t.fx.push(f);selectTrack(t.id);changed(true);renderFx();return f.id})()" % (TYPE, TYPE, TYPE, PRE, PRE))
        pg.wait_for_timeout(1500)
        if PLAY: R("$('#bPlay').click()"); pg.wait_for_timeout(2500)
        if os.environ.get('MD_FAKE') and TYPE == 'clip':  # a still of the moving picture: a kick every 250 ms cut by up to 6 dB (only for the picture)
            R("(()=>{const fid='"+fid+"';const t=curT(),f=t.fx.find(q=>q.id===fid),X=vizInst(f);if(!X)return;const H=[];for(let k=0;k<260;k++){const ph=(k%23)/23,e=Math.exp(-ph*9),i=1.6*e+.05;H.push({i,o:Math.min(i,.97),r:Math.max(0,20*Math.log10(i/.97))})}X.H=H;X.onmsg=()=>{};return 1})()")
            pg.wait_for_timeout(300)
        elif os.environ.get('MD_FAKE'):  # a still of the moving picture: 260 blocks of a hit every 250 ms through the device's own law (only for the picture)
            R("(()=>{const fid='"+fid+"';const t=curT(),f=t.fx.find(q=>q.id===fid),X=vizInst(f);if(!X)return;const sr=48000,B=512,H=[];let fa=0,s=0,g=1;for(let k=0;k<260;k++){let pf=0,dm=-99,lo=9,hi=0;for(let i=0;i<B;i++){const n=(k*B+i)%12000,tt=n/sr,a=.5*(tt<.002?tt/.002:Math.exp(-(tt-.002)*12)),q=a;fa+=(q>fa?1-Math.exp(-1/38):1-Math.exp(-1/960))*(q-fa);s+=(q>s?1-Math.exp(-1/576):1-Math.exp(-1/6720))*(q-s);const d=20*Math.log10(Math.max(1e-9,fa))-20*Math.log10(Math.max(1e-9,s)),gg=Math.pow(10,(d>0?.6*d*.9:.1*d*.5)/20);g+=(gg-g)*.03;if(fa>pf)pf=fa;if(d>dm)dm=d;if(g<lo)lo=g;if(g>hi)hi=g}H.push({f:fa,s,g,lo,hi,pf,dm})}X.H=H;return 1})()")
            pg.wait_for_timeout(300)
        R("document.querySelector('.dev[data-id=\"%s\"]').scrollIntoView();'ok'" % fid); pg.wait_for_timeout(800)
        el = pg.locator('.dev[data-id="%s"]' % fid)
        el.screenshot(path=os.path.join(OUT, '%s_%s_%s.png' % (TYPE, PRE, mode)))
        el.hover(); pg.wait_for_timeout(900); el.screenshot(path=os.path.join(OUT, '%s_%s_%s_hover.png' % (TYPE, PRE, mode)))
        print(mode, 'errors:', errs[:5]); ctx.close()
    b.close()
