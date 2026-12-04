#!/usr/bin/env python3
# for: task FT-F22a
"""Task FT-F22a (lane I2): Spectral editor, view and selection: STFT round trip, analysis of an audio clip, rect, time, frequency,
   harmonics and brush masks, Hear selection and Hear without, the song unchanged. python3 tools/ui-tests/taskFT_F22a.py [index.html] [out dir]"""
import sys, os, json
import sys as _ws_sys, os as _ws_os; _ws_sys.path.insert(0, _ws_os.path.join(_ws_os.path.dirname(_ws_os.path.abspath(__file__)), '../test-songs')); from alsong import alsong  # task WS-F: the test songs
from playwright.sync_api import sync_playwright
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
OUT = sys.argv[2] if len(sys.argv) > 2 else '.'
os.makedirs(OUT, exist_ok=True)
SRC = open(F, encoding='utf-8').read()
ARGS = ["--autoplay-policy=no-user-gesture-required", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"]
FAIL = []; N = [0]
def ok(c, m, d=''):
    N[0] += 1; print(('ok   ' if c else 'FAIL ') + m + (('   ' + str(d)[:300]) if d != '' else ''), flush=True)
    if not c: FAIL.append(m)
INIT = "if(!sessionStorage.getItem('c1i')){sessionStorage.setItem('c1i','1');localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1}))}"
SINE = "((sec,a,f)=>{const sr=ctx.sampleRate,n=Math.round(sec*sr),b=new AudioBuffer({numberOfChannels:2,length:n,sampleRate:sr});for(let c=0;c<2;c++){const d=b.getChannelData(c);for(let i=0;i<n;i++)d[i]=a*Math.sin(2*Math.PI*f*i/sr)}return b})"

with sync_playwright() as p:
    b = p.chromium.launch(args=ARGS)
    pg = b.new_context(viewport={'width': 2194, 'height': 1139}, device_scale_factor=1.75).new_page(); logs = []
    def con(m):
        if (m.type == 'error' and 'fetching the script' not in m.text and 'Failed to load resource' not in m.text) or (m.type == 'warning' and 'nominal range' not in m.text and 'GPU stall' not in m.text and 'willReadFrequently' not in m.text): logs.append(m.type + ': ' + m.text[:200])
    pg.on('console', con); pg.on('pageerror', lambda e: logs.append('pageerror: ' + str(e)[:300]))
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(status=200, content_type='text/html', body=SRC) if r.request.url.endswith('.html') else r.fulfill(status=404, body='')))
    pg.add_init_script(INIT)
    pg.goto('https://app.test/index.html'); pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version", timeout=120000); pg.wait_for_timeout(3500)
    pg.evaluate("()=>{for(const i of['splash','liteNote']){const s=document.getElementById(i);if(s)s.remove()}}")
    R = lambda c: pg.evaluate("c=>AudioLab.run(c)", c)
    J = lambda c: json.loads(R("JSON.stringify(" + c + ")"))
    ok(R("typeof FT_HOOKS.spectral.open==='function'&&SCA.some(c=>c.id==='audio.spectral')") is True, 'hook FT_HOOKS.spectral and command audio.spectral')
    # exact reconstruction
    rt = J("""(()=>{const H=FT_HOOKS.spectral,x=new Float32Array(30011);let s=7;for(let i=0;i<x.length;i++){s=(s*1103515245+12345)%2147483648;x[i]=s/2147483648-.5}
      const r=[];for(const N of[1024,2048,8192]){const y=H.istft(H.stft(x,N,N/4));let e=0;for(let i=0;i<x.length;i++)e=Math.max(e,Math.abs(x[i]-y[i]));r.push(e)}return r})()""")
    ok(all(e < 2e-6 for e in rt), 'STFT then inverse gives the signal back (1024, 2048, 8192)', rt)
    # an audio clip: 440 Hz + 3000 Hz, 3 s
    R("""(()=>{if(play.on)stop();ensureCtx();S.mfx=[];const sr=ctx.sampleRate,n=3*sr,b=new AudioBuffer({numberOfChannels:2,length:n,sampleRate:sr});
      for(let c=0;c<2;c++){const d=b.getChannelData(c);for(let i=0;i<n;i++)d[i]=.4*Math.sin(2*Math.PI*440*i/sr)+.3*Math.sin(2*Math.PI*3000*i/sr)}
      const t=mkTrack('audio',null,'Two tones');S.tracks=[t];selT=t.id;const id=addBuf(b);const c=mkClip({start:0,len:3*S.bpm/60,buf:id,dur:3,gain:0,fi:0,fo:0,name:'Tones'});t.clips.push(c);selC=c.id;changed(true)})()""")
    snap = R("JSON.stringify(S.tracks)"); u0 = R("UNDO.length")
    pg.keyboard.press('Escape')
    R("FT_HOOKS.spectral.open()")
    pg.wait_for_function("()=>AudioLab.run('FT_HOOKS.spectral.ready()')", timeout=30000)
    st = J("(()=>{const F=FT_HOOKS.spectral.state();return{d:F.r1-F.r0,n:F.A.N,nF:F.A.nF,vis:!F.el.hidden}})()")
    ok(st['vis'] and abs(st['d'] - 3) < .01 and st['n'] == 2048, 'the window shows the clip, analysed at 2048 points', st)
    pk = J("""(()=>{const A=FT_HOOKS.spectral.state().A,k=Math.floor(A.nF/2),o=k*A.nb,bin=f=>Math.round(f*A.N/A.sr);const m=f=>Math.max(A.mag[o+bin(f)-1],A.mag[o+bin(f)],A.mag[o+bin(f)+1])/2-124;return[m(440),m(3000),m(10000)]})()""")
    ok(-4 < pk[0] - 20*__import__('math').log10(.4) < .6 and -4 < pk[1] - 20*__import__('math').log10(.3) < .6 and pk[2] < -80, 'the two tones read at their levels (full-scale sine = 0 dB), nothing at 10 kHz', pk)
    # drag a rectangle around 3 kHz with the mouse
    box = J("(()=>{const r=FT_HOOKS.spectral.state().cv.getBoundingClientRect();return{x:r.left,y:r.top,w:r.width,h:r.height}})()")
    G = lambda t, f: J("(()=>{const G=ftF22Geo();return[G.r.left+G.X(%f)*G.z,G.r.top+G.Y(%f)*G.z]})()" % (t, f))
    a = G(.5, 2400); z = G(2.5, 3800)
    pg.mouse.move(a[0], a[1]); pg.mouse.down(); pg.mouse.move((a[0]+z[0])/2, (a[1]+z[1])/2, steps=4); pg.mouse.move(z[0], z[1], steps=4); pg.mouse.up()
    sel = J("FT_HOOKS.spectral.sel()")
    ok(len(sel) == 1 and sel[0]['k'] == 'r' and abs(sel[0]['t0'] - .5) < .05 and abs(sel[0]['f1'] - 3800) < 120, 'dragging makes a rectangle in seconds and Hz', sel)
    GZ = "((x,f)=>{let re=0,im=0;const sr=ctx.sampleRate;for(let i=0;i<x.length;i++){re+=x[i]*Math.cos(2*Math.PI*f*i/sr);im+=x[i]*Math.sin(2*Math.PI*f*i/sr)}return 2*Math.hypot(re,im)/x.length})"
    kp = J("(()=>{const R=FT_HOOKS.spectral.process('keep'),sr=R.sr,x=R.F[0].subarray(Math.round((0.8*sr))-R.a,Math.round(2.2*sr)-R.a);const g=" + GZ + ";return[g(x,440),g(x,3000)]})()")
    ok(kp[0] < .004 and abs(kp[1] - .3) < .01, 'keep: only the 3 kHz tone inside the selection', kp)
    ct = J("(()=>{const R=FT_HOOKS.spectral.process('cut'),sr=R.sr,x=R.F[1].subarray(Math.round((0.8*sr))-R.a,Math.round(2.2*sr)-R.a);const g=" + GZ + ";return[g(x,440),g(x,3000)]})()")
    ok(abs(ct[0] - .4) < .01 and ct[1] < .004, 'cut: the 440 Hz tone stays, 3 kHz is gone', ct)
    # time, frequency and harmonics, add and take away
    m = J("""(()=>{const H=FT_HOOKS.spectral,T=[.2,1,2.9],F=[100,440,880,1320,3000];
      const a=Array.from(H.maskGrid(T,F,[{k:'h',op:'a',t0:.5,t1:2,f0:400,f1:480,n:3}]));
      const b=Array.from(H.maskGrid(T,F,[{k:'r',op:'a',t0:0,t1:3,f0:0,f1:24000},{k:'r',op:'s',t0:.9,t1:1.1,f0:0,f1:24000}]));
      const c=Array.from(H.maskGrid(T,F,[{k:'b',op:'a',lg:1,rt:.2,rf:.25,pts:[[1,440]]}]));return[a,b,c]})()""")
    ok(m[0] == [0,0,0,0,0, 0,1,1,1,0, 0,0,0,0,0], 'harmonics: the band and its overtones, only inside the time range', m[0])
    ok(m[1] == [1,1,1,1,1, 0,0,0,0,0, 1,1,1,1,1], 'Alt takes a time range away from Select all', m[1])
    ok(m[2] == [0,0,0,0,0, 0,1,0,0,0, 0,0,0,0,0], 'brush: an ellipse of time and octaves', m[2])
    pg.keyboard.press('Shift+Alt') if False else None
    info = R("FT_HOOKS.spectral.state().el.querySelector('[data-a=\"info\"]').textContent")
    lv = float(info.split('level ')[1].split(' dB')[0]) if 'level ' in info else 99
    ok('Selection' in info and abs(lv - 20*__import__('math').log10(.3)) < 1.0, 'the selection read-out (level of the 3 kHz tone)', info)
    R("FT_HOOKS.spectral.state().tool='h';FT_HOOKS.spectral.state().hn=4")
    a = G(1.0, 400); z = G(2.0, 480)
    pg.keyboard.down('Shift'); pg.mouse.move(a[0], a[1]); pg.mouse.down(); pg.mouse.move(z[0], z[1], steps=5); pg.mouse.up(); pg.keyboard.up('Shift')
    sel = J("FT_HOOKS.spectral.sel().map(s=>[s.k,s.op,s.n||0])")
    ok(sel == [['r','a',0],['h','a',4]], 'Shift adds a Harmonics shape to the selection', sel)
    info = R("FT_HOOKS.spectral.state().el.querySelector('[data-a=\"info\"]').textContent")
    ok('Selection' in info and '400 Hz' in info, 'the read-out follows the added shape', info)
    pg.keyboard.press('Control+z')
    ok(R("FT_HOOKS.spectral.sel().length") == 1, 'Ctrl+Z in the window takes the last stroke back')
    ok(R("FT_HOOKS.spectral.hear('keep')") is True, 'Hear selection plays')
    pg.wait_for_timeout(400)
    ok(R("!!FT_HOOKS.spectral.state().pl&&FT_HOOKS.spectral.state().pl.k==='keep'") is True, 'it is playing')
    pg.wait_for_timeout(250)
    pg.screenshot(path=os.path.join(OUT, 'ft_f22a_spectral.png'))
    R("FT_HOOKS.spectral.stop()")
    ok(R("JSON.stringify(S.tracks)") == snap and R("UNDO.length") == u0, 'the song and Undo are untouched (part 1 changes nothing)')
    # idle: nothing draws
    R("window.__d22=0;{const _d=ftF22Draw;ftF22Draw=function(){window.__d22++;return _d.apply(this,arguments)}}")
    pg.wait_for_timeout(1200)
    ok(R("window.__d22") == 0, 'nothing draws while idle')
    pg.keyboard.press('Escape'); pg.keyboard.press('Escape')
    ok(R("FT_HOOKS.spectral.state().el.hidden") is True, 'Esc clears, then closes')
    R("FT_HOOKS.spectral.open()"); pg.wait_for_timeout(300)
    pg.emulate_media(color_scheme='light'); R("(()=>{UI.tmFollow=true;tmApply('blueprint')})()"); pg.wait_for_timeout(500)
    R("(()=>{const F=FT_HOOKS.spectral.state();F.base=null;FT_HOOKS.spectral.setSel([{k:'r',op:'a',t0:.5,t1:2.5,f0:2400,f1:3800}])})()"); pg.wait_for_timeout(300)
    pg.screenshot(path=os.path.join(OUT, 'ft_f22a_light.png'))
    ok(not logs, 'no console errors', logs)
    b.close()
print('%d/%d' % (N[0] - len(FAIL), N[0]))
sys.exit(1 if FAIL else 0)
