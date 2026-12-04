#!/usr/bin/env python3
# for: task FT-F22b
"""Task FT-F22b (lane I2): Spectral edits and render: Delete, Gain, Heal, Extract into new recordings, one Undo step each,
   the rest of the recording unchanged, the .421 round trip. python3 tools/ui-tests/taskFT_F22b.py [index.html] [out dir]"""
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
    AJ = lambda c: json.loads(R("(async()=>JSON.stringify(await " + c + "))()"))
    ok(R("typeof FT_HOOKS.spectral.edit==='function'&&['audio.spectralDelete','audio.spectralHeal','audio.spectralExtract'].every(i=>SCA.some(c=>c.id===i))") is True, 'hook FT_HOOKS.spectral.edit and the three commands')
    # 440 Hz + 3000 Hz for 3 s, and a click at 1.5 s
    R("""(()=>{if(play.on)stop();ensureCtx();S.mfx=[];const sr=ctx.sampleRate,n=3*sr,b=new AudioBuffer({numberOfChannels:2,length:n,sampleRate:sr});
      for(let c=0;c<2;c++){const d=b.getChannelData(c);for(let i=0;i<n;i++)d[i]=.4*Math.sin(2*Math.PI*440*i/sr)+.3*Math.sin(2*Math.PI*3000*i/sr);d[Math.round(1.5*sr)]+=.9}
      const t=mkTrack('audio',null,'Two tones');S.tracks=[t];selT=t.id;const id=addBuf(b);const c=mkClip({start:0,len:3*S.bpm/60,buf:id,dur:3,gain:0,fi:0,fo:0,name:'Tones'});t.clips.push(c);selC=c.id;window.__c=c.id;window.__b0=id;changed(true)})()""")
    pg.keyboard.press('Escape')
    R("FT_HOOKS.spectral.open()")
    pg.wait_for_function("()=>AudioLab.run('FT_HOOKS.spectral.ready()')", timeout=30000)
    GZ = "((x,f)=>{let re=0,im=0;const sr=ctx.sampleRate;for(let i=0;i<x.length;i++){re+=x[i]*Math.cos(2*Math.PI*f*i/sr);im+=x[i]*Math.sin(2*Math.PI*f*i/sr)}return 2*Math.hypot(re,im)/x.length})"
    CL = "(()=>findClip(window.__c).c)()"
    MEAS = "(()=>{const b=BUFS.get(findClip(window.__c).c.buf).buf,sr=b.sampleRate,g=" + GZ + ",x=b.getChannelData(%d).subarray(Math.round(.8*sr),Math.round(1.4*sr));return[g(x,440),g(x,3000)]})()"
    R("FT_HOOKS.spectral.setSel([{k:'r',op:'a',t0:.5,t1:2.5,f0:2400,f1:3800}])")
    u0 = R("UNDO.length")
    R("FT_HOOKS.spectral.state().el.querySelector('[data-e=\"del\"]').click()")
    st = J("(()=>{const c=" + CL + ";return{buf:c.buf,u:UNDO.length,old:BUFS.has(window.__b0)}})()")
    ok(st['buf'] != R("window.__b0") and st['u'] == u0 + 1 and st['old'], 'Delete renders a new recording, one Undo step, the old one kept', st)
    m = J(MEAS % 0); m1 = J(MEAS % 1)
    ok(abs(m[0] - .4) < .01 and m[1] < .004 and m1[1] < .004, 'Delete: 3 kHz gone inside the selection, 440 Hz stays (both channels)', [m, m1])
    eo = R("(()=>{const a=BUFS.get(window.__b0).buf,b=BUFS.get(findClip(window.__c).c.buf).buf;let e=0,f=0;for(let c=0;c<2;c++){const x=a.getChannelData(c),y=b.getChannelData(c);for(let i=0;i<Math.round(.3*a.sampleRate);i++)e=Math.max(e,Math.abs(x[i]-y[i]));for(let i=Math.round(2.75*a.sampleRate);i<a.length;i++)f=Math.max(f,Math.abs(x[i]-y[i]))}return Math.max(e,f)})()")
    ok(eo < 1e-5, 'outside the selection the recording is unchanged', eo)
    ok(R("BUFS.get(findClip(window.__c).c.buf).buf.length===BUFS.get(window.__b0).buf.length") is True, 'same length as the recording')
    R("FT_HOOKS.spectral.state().el.focus()"); pg.keyboard.press('Control+z')
    ok(R("findClip(window.__c).c.buf===window.__b0&&UNDO.length===" + str(u0)) is True, 'Ctrl+Z in the window right after takes the edit back')
    pg.wait_for_timeout(300); pg.wait_for_function("()=>AudioLab.run('FT_HOOKS.spectral.ready()')", timeout=30000)
    ok(R("FT_HOOKS.spectral.sel().length") == 1, 'the selection stays after the undo')
    # Gain -12 dB
    R("(()=>{const i=FT_HOOKS.spectral.state().el.querySelector('[data-a=\"gd\"]');i.value='-12';i.dispatchEvent(new Event('change',{bubbles:true}))})()")
    R("FT_HOOKS.spectral.state().el.querySelector('[data-e=\"gain\"]').click()")
    m = J(MEAS % 0)
    ok(abs(m[0] - .4) < .01 and abs(m[1] - .3 * 10 ** (-12 / 20)) < .006, 'Gain -12 dB on the 3 kHz selection', m)
    R("undo()"); pg.wait_for_timeout(200)
    ok(R("findClip(window.__c).c.buf===window.__b0") is True, 'Undo from the song takes the gain back')
    # Heal the click
    pg.wait_for_function("()=>AudioLab.run('FT_HOOKS.spectral.ready()')", timeout=30000)
    RES = "(()=>{const b=BUFS.get(findClip(window.__c).c.buf).buf,sr=b.sampleRate,x=b.getChannelData(0);let e=0;for(let i=Math.round(1.49*sr);i<Math.round(1.51*sr);i++){const t=.4*Math.sin(2*Math.PI*440*i/sr)+.3*Math.sin(2*Math.PI*3000*i/sr);e=Math.max(e,Math.abs(x[i]-t))}return e})()"
    r0 = R(RES)
    R("FT_HOOKS.spectral.setSel([{k:'t',op:'a',k:'r',t0:1.47,t1:1.53,f0:0,f1:24000}])")
    ok(R("FT_HOOKS.spectral.edit('heal')") is True, 'Heal runs')
    r1 = R(RES)
    ok(r0 > .8 and r1 < .2, 'Heal takes the click out (largest leftover around it)', [r0, r1])
    m = J(MEAS % 0)
    ok(abs(m[0] - .4) < .01 and abs(m[1] - .3) < .01, 'Heal leaves the tones outside the click', m)
    R("undo()"); pg.wait_for_timeout(200); pg.wait_for_function("()=>AudioLab.run('FT_HOOKS.spectral.ready()')", timeout=30000)
    # Extract
    R("FT_HOOKS.spectral.setSel([{k:'r',op:'a',t0:.5,t1:2.5,f0:2400,f1:3800}])")
    R("FT_HOOKS.spectral.state().el.querySelector('[data-e=\"ext\"]').click()")
    ex = J("""(()=>{const c=findClip(window.__c).c,t2=S.tracks[1],k=t2&&t2.clips[0],b=k&&BUFS.get(k.buf).buf,sr=b.sampleRate,g=""" + GZ + """;
      const x=b.getChannelData(0).subarray(Math.round(.8*sr),Math.round(1.4*sr));let z=0;for(let i=0;i<Math.round(.3*sr);i++)z=Math.max(z,Math.abs(b.getChannelData(0)[i]));
      return{n:S.tracks.length,kind:t2.kind,same:k.start===c.start&&k.off===c.off&&k.len===c.len,orig:c.buf===window.__b0,a:g(x,440),b:g(x,3000),z}})()""")
    ok(ex['n'] == 2 and ex['kind'] == 'audio' and ex['same'] and ex['orig'], 'Extract adds an audio track below, the clip lined up, the original untouched', ex)
    ok(ex['a'] < .004 and abs(ex['b'] - .3) < .01 and ex['z'] < 1e-6, 'the extracted recording holds only the selection', ex)
    pg.keyboard.press('Control+z')
    ok(R("S.tracks.length") == 1, 'Ctrl+Z takes the extract back')
    # Delete key, then the .421 round trip of the new recording
    R("FT_HOOKS.spectral.state().el.focus()"); pg.keyboard.press('Delete')
    ok(R("findClip(window.__c).c.buf!==window.__b0") is True, 'the Delete key deletes')
    pg.screenshot(path=os.path.join(OUT, 'ft_f22b_spectral.png'))
    rt = R("""(async()=>{const id=findClip(window.__c).c.buf,a=BUFS.get(id).buf.getChannelData(0).slice();const{blob}=await pfPack(curP());BUFS.delete(id);
      const K=await unpackProject(new File([blob],'R.421'));const c=K.project.tracks[0].clips[0];const E=BUFS.get(c.buf);if(!E)return 'missing';const y=E.buf.getChannelData(0);let e=0;for(let i=0;i<a.length;i++)e=Math.max(e,Math.abs(a[i]-y[i]));return c.buf===id?e:'id'})()""")
    ok(isinstance(rt, (int, float)) and rt < 1e-4, '.421 round trip: the edited recording saves and reopens', rt)
    pg.emulate_media(color_scheme='light'); R("(()=>{UI.tmFollow=true;tmApply('blueprint')})()"); pg.wait_for_timeout(500)
    R("(()=>{const F=FT_HOOKS.spectral.state();F.base=null;FT_HOOKS.spectral.setSel([{k:'r',op:'a',t0:.5,t1:2.5,f0:2400,f1:3800}])})()"); pg.wait_for_timeout(300)
    pg.screenshot(path=os.path.join(OUT, 'ft_f22b_light.png'))
    ok(not logs, 'no console errors', logs)
    b.close()
print('%d/%d' % (N[0] - len(FAIL), N[0]))
sys.exit(1 if FAIL else 0)
