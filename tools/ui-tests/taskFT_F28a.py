#!/usr/bin/env python3
# for: task FT-F28a
"""Task FT-F28a (lane I2): Mastering page, album sequence: songs from audio and from a tab's rendered mix, layout with pauses and
   crossfades, fades and curves, loudness and Match, playing, Undo and the .421 file. python3 tools/ui-tests/taskFT_F28a.py [index.html] [out dir]"""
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
    ok(R("typeof FT_HOOKS.album.open==='function'&&SCA.some(c=>c.id==='album.page')") is True, 'hook FT_HOOKS.album and command album.page')
    R("(()=>{if(play.on)stop();ensureCtx();delete S.alb})()")
    u0 = R("UNDO.length")
    R("(()=>{FT_HOOKS.album.open();FT_HOOKS.album.addBuf(" + SINE + "(3,.5,440),'Sine A');FT_HOOKS.album.addBuf(" + SINE + "(2,.1,220),'Sine B')})()")
    pg.wait_for_function("()=>AudioLab.run('S.alb.it.every(x=>x.lu!=null)')", timeout=20000)
    it = J("S.alb.it.map(x=>({n:x.n,len:x.len,gap:x.gap,lu:x.lu,pk:x.pk,buf:BUFS.has(x.buf)}))")
    ok(len(it) == 2 and it[0]['n'] == 'Sine A' and it[1]['gap'] == 2 and it[0]['buf'] and abs(it[0]['len'] - 3) < .01, 'two songs on the album, the second 2 s after the first', it)
    ok(abs(it[0]['pk'] + 6.02) < .05 and it[0]['lu'] is not None and it[1]['lu'] < it[0]['lu'] - 10, 'loudness and peak measured', it)
    ok(R("UNDO.length") == u0 + 2, 'each add is one undo step')
    lay = J("FT_HOOKS.album.layout().L.map(l=>[l.t0,l.t1])")
    ok(abs(lay[1][0] - 5) < 1e-6 and abs(lay[1][1] - 7) < 1e-6, 'layout: song 2 starts at 3 s + 2 s pause', lay)
    R("S.alb.it[1].gap=-1;S.alb.it[0].fo=1;S.alb.it[1].fi=1;changed(false)")
    lay = J("[FT_HOOKS.album.layout().L[1].t0,FT_HOOKS.album.layout().total]")
    ok(abs(lay[0] - 2) < 1e-6 and abs(lay[1] - 4) < 1e-6, 'a negative pause overlaps the song before (crossfade)', lay)
    ev = J("(()=>{const a=S.alb.it[0],b=S.alb.it[1];return[FT_HOOKS.album.env(a,3,2.5),FT_HOOKS.album.env(b,2,.5),FT_HOOKS.album.env(a,3,1),(b.fc='lin',FT_HOOKS.album.env(b,2,.5)),(b.fc='eq',0)]})()")
    ok(abs(ev[0] - 0.70710678) < 1e-6 and abs(ev[1] - 0.70710678) < 1e-6 and ev[2] == 1 and abs(ev[3] - .5) < 1e-9, 'smooth fades are equal power in the crossfade, straight is linear', ev)
    R("FT_HOOKS.album.state().tg=-14")
    R("ftF28Match()") if False else pg.click('.ft28 [data-a="match"]')
    g = J("S.alb.it.map(x=>[x.g,x.lu])")
    ok(all(abs(x[0] - max(-30, min(12, -14 - x[1]))) < .051 for x in g), 'Match sets each gain to meet the target', g)
    # playing
    ok(R("FT_HOOKS.album.play(0)") is True, 'Play starts the album')
    pg.wait_for_timeout(600)
    ps = R("FT_HOOKS.album.pos()")
    ok(R("FT_HOOKS.album.playing()") is True and ps > .2, 'the play head moves', ps)
    R("start()"); pg.wait_for_timeout(300)
    ok(R("FT_HOOKS.album.playing()") is False, 'playing the song stops the album')
    R("if(play.on)stop()"); pg.wait_for_timeout(150)
    ok(R("(()=>{FT_HOOKS.album.play(0);FT_HOOKS.album.stop();return !FT_HOOKS.album.playing()&&!FT_HOOKS.state})()") is True, 'Stop')
    # a song from a tab: this song's mix rendered
    R("(()=>{S.mfx=[];const t=mkTrack('audio',null,'Tone');S.tracks=[t];selT=t.id;const id=addBuf(" + SINE + "(2,.3,330));t.clips.push(mkClip({start:0,len:2*S.bpm/60,buf:id,dur:2,gain:0,fi:0,fo:0,name:'Tone'}));changed(true)})()")
    n0 = R("S.alb.it.length")
    R("(async()=>{await FT_HOOKS.album.addTab(PJ.cur)})()")
    pg.wait_for_function("()=>AudioLab.run('S.alb.it.length')>" + str(n0), timeout=120000)
    t = J("(()=>{const x=S.alb.it[S.alb.it.length-1];return{k:x.src.k,len:x.len,buf:BUFS.has(x.buf),end:secSpan(0,songEnd())}})()")
    ok(t['k'] == 'tab' and t['buf'] and t['len'] > t['end'] - .01 and t['len'] < t['end'] + 3.3, 'a song from a tab: its mix rendered (3 s tail, silence cut)', t)
    # Undo and the .421 file
    R("S.alb.it[0].n='First';S.alb.it[0].g=-3.5;changed(false)")
    rt = R("""(async()=>{const{blob}=await pfPack(curP());const K=await unpackProject(new File([blob],'R.421'));const a=K.project.alb,b=S.alb;
      if(!a)return 'no album';const ka=a.it.map(x=>[x.n,x.g,x.gap,x.fi,x.fo,x.fc,x.len]),kb=b.it.map(x=>[x.n,x.g,x.gap,x.fi,x.fo,x.fc,x.len]);
      const sv=(K.audio||K.bufs||null);return JSON.stringify(ka)===JSON.stringify(kb)?'same':JSON.stringify([ka,kb])})()""")
    ok(rt == 'same', 'the album saves and reopens in the .421 file', rt)
    ids = R("(()=>{const s=pfAudioIds(JSON.parse(JSON.stringify(S)));return S.alb.it.every(x=>s.has(x.buf))})()")
    ok(ids is True, 'the Save keeps every album song\'s audio')
    n1 = R("S.alb.it.length"); R("undo()")
    ok(R("S.alb.it.length") == n1 - 1, 'Undo takes the last added song away', n1)
    pg.wait_for_timeout(300)
    ok(R("document.querySelectorAll('.ft28 .ft28r').length") == n1 - 1, 'the window follows Undo')
    R("(()=>{S.alb.it[1].gap=1.5;S.alb.it[1].fi=.4;S.alb.it[0].fo=.8;changed(false);FT_HOOKS.album.state().sel=1})()"); pg.wait_for_timeout(300)
    pg.screenshot(path=os.path.join(OUT, 'ft_f28a_album.png'))
    pg.emulate_media(color_scheme='light'); R("(()=>{UI.tmFollow=true;tmApply('blueprint')})()"); pg.wait_for_timeout(500); R("ftF28Paint()") if False else R("FT_HOOKS.album.open()")
    pg.wait_for_timeout(300)
    pg.screenshot(path=os.path.join(OUT, 'ft_f28a_light.png'))
    ok(not logs, 'no console errors', logs)
    b.close()
print('%d/%d' % (N[0] - len(FAIL), N[0]))
sys.exit(1 if FAIL else 0)
