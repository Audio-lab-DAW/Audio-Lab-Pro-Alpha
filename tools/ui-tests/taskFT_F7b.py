#!/usr/bin/env python3
# for: task FT-F7b
"""Task FT-F7b (lane I2): recording over earlier clips keeps them as take lanes (notes and audio), comp, undo, save, overdub mode.
   python3 tools/ui-tests/taskFT_F7b.py [index.html] [out dir]"""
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
    ok(R("typeof FT_HOOKS.takes.overRecord") == 'function', 'hook FT_HOOKS.takes.overRecord')
    R("""(()=>{if(play.on)stop();S.tracks=S.tracks.filter(t=>t.kind!=='inst'&&t.kind!=='audio');S.bpm=240;const t=mkTrack('inst','keys','Keys');t.arm=true;S.tracks.push(t);
      t.clips.push(mkClip({start:0,len:8,name:'Old',notes:[{id:rid(),p:60,s:1,l:.5,v:.8},{id:rid(),p:64,s:5,l:.5,v:.8}]}));
      S.loop=false;UI.recOff=0;UI.countIn=0;UI.metro=false;UI.ftF7ov=false;CPU.pdc=0;window.__t=t;pos=0;changed(true)})()""")
    def rec(pitch):
        R("pos=0;recStart()")
        for _ in range(300):
            if R("play.on&&!play.counting&&curDisp()>1&&curDisp()<2"): break
            pg.wait_for_timeout(10)
        R("noteOn(%d,.8,'k%d')" % (pitch, pitch)); pg.wait_for_timeout(150); R("noteOff('k%d')" % pitch); pg.wait_for_timeout(150); R("stop()"); pg.wait_for_timeout(600)
    u0 = R("UNDO.length")
    rec(62)
    tk = J("(()=>{const T=__t.tk;return T&&{ftB:T.ftB,a:T.a,L:T.L,P:T.P.map(p=>({k:p.k,x0:p.x0,x1:p.x1,ps:p.cl.flatMap(c=>(c.notes||[]).filter(n=>n.s>=c.off&&n.s<c.off+c.len).map(n=>n.p))})),comp:T.comp}})()")
    ok(tk and tk['ftB'] == 1 and tk['a'] == 0 and tk['L'] == 4 and [x['ps'] for x in tk['P']] == [[60], [62]], 'recording over a MIDI clip: the old part is Take 1, the new recording Take 2', tk)
    cl = J("__t.clips.slice().sort((a,b)=>a.start-b.start).map(c=>({s:c.start,l:c.len,tk:!!c.ltTk,ps:(c.notes||[]).filter(n=>n.s>=c.off&&n.s<c.off+c.len).map(n=>n.p)}))")
    ok(len(cl) == 2 and cl[0]['tk'] and cl[0]['ps'] == [62] and cl[1]['s'] == 4 and cl[1]['ps'] == [64] and not cl[1]['tk'], 'the new take plays, the old clip after the take stays as it was', cl)
    ok(R("__t.lanes.filter(k=>/^tk:/.test(k)).length") == 2, 'two take lane rows under the track')
    ok(R("UNDO.length") == u0 + 1, 'one undo step for the recording')
    R("ltTkUse(__t,1)")
    ok(J("__t.clips.filter(c=>c.ltTk).flatMap(c=>c.notes.filter(n=>n.s>=c.off&&n.s<c.off+c.len).map(n=>n.p))") == [60], 'clicking Take 1 brings the old notes back')
    R("undo()"); pg.wait_for_timeout(200); R("__t=S.tracks.find(x=>String(x.id)===String(__t.id))")
    ok(J("__t.clips.filter(c=>c.ltTk).flatMap(c=>c.notes.filter(n=>n.s>=c.off&&n.s<c.off+c.len).map(n=>n.p))") == [62], 'Undo brings back the new take')
    rec(67)
    ok(J("__t.tk.P.length") == 3 and J("__t.clips.filter(c=>c.ltTk).length") == 1 and J("__t.clips.length") == 2, 'recording again over the same range adds Take 3', J("__t.tk.P.length"))
    rt = R("""(async()=>{const{blob}=await pfPack(curP());const K=await unpackProject(new File([blob],'R.421'));const t=K.project.tracks.find(x=>String(x.id)===String(__t.id));
      return t&&t.tk&&t.tk.ftB&&t.tk.P.length===3&&t.tk.P[0].cl[0].notes.length===__t.tk.P[0].cl[0].notes.length&&t.lanes.filter(k=>/^tk:/.test(k)).length===3?'same':JSON.stringify(t&&t.tk)})()""")
    ok(rt == 'same', 'the takes save and reopen in the .421 file', rt)
    # audio: a recording over an audio clip (the clips a recording adds are looked at after recStop, whichever engine recorded)
    R("""(()=>{ensureCtx();const sr=ctx.sampleRate,n=sr*4,buf=ctx.createBuffer(1,n,sr),d=buf.getChannelData(0);for(let i=0;i<n;i++)d[i]=.3*Math.sin(i*.05);const id=addBuf(buf);
      const t=mkTrack('audio',null,'Vox');S.tracks.push(t);t.clips.push(mkClip({start:0,len:16,name:'Vox 1',buf:id,dur:4,gain:0,fi:0,fo:0}));window.__a=t;window.__ab=id;
      const snap=new Map(S.tracks.map(x=>[x.id,new Set(x.clips.map(c=>c.id))]));pushUndo();t.clips.push(mkClip({start:4,len:8,name:'Vox take',buf:id,dur:4,gain:0,fi:0,fo:0,off:2}));
      window.__d=ftF7bAfter(snap);renderHeaders();changed(true)})()""")
    a = J("(()=>({n:__d.length,P:__a.tk&&__a.tk.P.map(p=>p.cl.map(c=>[c.start,c.len,c.off])),cl:__a.clips.slice().sort((x,y)=>x.start-y.start).map(c=>[c.start,c.len,c.off||0,!!c.ltTk])}))()")
    ok(a['n'] == 1 and a['P'] == [[[0, 8, 4]], [[0, 8, 2]]] and a['cl'] == [[0, 4, 0, False], [4, 8, 2, True], [12, 4, 12, False]], 'recording over an audio clip: the old audio under it is Take 1, its offset kept', a)
    R("ltTkUse(__a,1,0,4)")
    a = J("__a.clips.filter(c=>c.ltTk).sort((x,y)=>x.start-y.start).map(c=>[c.start,c.len,c.off,c.ltPass,+(c.fi||0).toFixed(3),+(c.fo||0).toFixed(3)])")
    ok(a == [[4, 4, 4, 1, 0, 0.015], [8, 4, 6, 2, 0.015, 0]], 'comping half of Take 1: two pieces with short fades at the join', a)
    pg.wait_for_timeout(300); pg.screenshot(path=os.path.join(OUT, 'ft_f7b_lanes.png'))
    pg.emulate_media(color_scheme='light'); R("(()=>{UI.tmFollow=true;tmApply('blueprint')})()"); pg.wait_for_timeout(500)
    pg.screenshot(path=os.path.join(OUT, 'ft_f7b_light.png'))
    # overdub mode for notes: no takes; an empty track: unchanged
    R("""(()=>{const t=mkTrack('inst','keys','Keys 2');S.tracks.forEach(x=>x.arm=false);t.arm=true;S.tracks.push(t);t.clips.push(mkClip({start:0,len:8,name:'Old',notes:[{id:rid(),p:60,s:1,l:.5,v:.8}]}));window.__t=t;UI.ftF7ov=true})()""")
    rec(62)
    ok(R("!__t.tk&&__t.clips.length===2") == True, 'overdub mode: notes recorded over a clip stay layered, no takes')
    R("UI.ftF7ov=false;__t.clips=[]"); rec(62)
    ok(R("!__t.tk&&__t.clips.length===1&&!__t.clips[0].ltTk") == True, 'recording on an empty stretch: one plain clip as before')
    ok(not logs, 'no console errors', logs)
    b.close()
print('FAILED' if FAIL else 'all %d ok' % N[0]); sys.exit(1 if FAIL else 0)
