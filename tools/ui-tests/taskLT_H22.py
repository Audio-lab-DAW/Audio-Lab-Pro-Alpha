"""Task LT H22 part 2 and picks R6, R7, R8 (lane J): audio recording goes on until Stop and is drawn while it records; problems are
counted on the Record button and named at Stop (R7); a take past the song end on an empty track (R6); 32-bit float at the engine rate (R8).
Headless Chromium with its fake microphone (a beep). 145 BPM, loop on bars 1 to 5, an armed audio track, as the user had it.
  python3 tools/ui-tests/taskLT_H22.py [index.html]"""
# for: task LT H22 (lane J)
# for: task LT H22 R7 (lane J)
import sys, os, json
from playwright.sync_api import sync_playwright
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
IDX = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'index.html')
N = [0, 0]; FAIL = []
def ok(c, m, info=''):
    N[0] += 1
    if c: N[1] += 1; print('ok   ', m, info)
    else: FAIL.append(m); print('FAIL ', m, info)
src = open(IDX, encoding='utf-8').read()
with sync_playwright() as p:
    b = p.chromium.launch(args=["--autoplay-policy=no-user-gesture-required", "--use-fake-device-for-media-stream", "--use-fake-ui-for-media-stream"])
    cx = b.new_context(viewport={"width": 1600, "height": 900}, permissions=["microphone"])
    pg = cx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
    pg.route("https://app.test/**", lambda r: r.fulfill(body=src, content_type="text/html"))
    pg.goto("https://app.test/"); pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version", timeout=60000); pg.wait_for_timeout(3000)
    R = lambda c: pg.evaluate("c=>AudioLab.run(c)", c)
    W = lambda ms: pg.wait_for_timeout(ms)
    R("""(async()=>{try{if(play.on)stop()}catch(e){}S.bpm=145;const t=mkTrack('audio',null,'Audio 2');S.tracks.push(t);S.loopRange={a:0,b:16};S.loop=true;pos=0;UI.countIn=false;changed(true);
      window.__st=0;window.__toast=[];const _t=toast;toast=function(m){window.__toast.push(String(m));return _t.apply(this,arguments)};const _s=stop;stop=function(){if(REC.on)window.__st++;return _s.apply(this,arguments)};await armTrack(t);return 1})()""")
    W(1200)
    T = "S.tracks.find(t=>t.name==='Audio 2')"
    # 1. loop recording through dropouts and two restarts: it must go on until Stop
    R("UI.buf=-1;V.ppb=3;$('#bRec').click()")
    W(1500); g1 = json.loads(R("JSON.stringify({bins:LTR.bins,on:REC.on})"))
    W(1000); g2 = json.loads(R("JSON.stringify({bins:LTR.bins,on:REC.on})"))
    ok(g2['bins'] > g1['bins'] > 0, 'the take is drawn while it records (waveform columns %d then %d)' % (g1['bins'], g2['bins']))
    R("for(let i=0;i<4;i++)DBUF.ev.push(performance.now());CPU.dropT=performance.now();CPU.drop+=3")  # dropouts as the auto buffer sees them
    W(1200); R("restartAudio(true)")                                                       # an automatic restart: waits for Stop
    W(800); R("wdRecover('test freeze','restart')")                                         # a frozen engine: restarts, the take goes on
    W(10000)
    st = json.loads(R("JSON.stringify({on:REC.on,play:play.on,stops:window.__st,segs:LTR.takes[0]&&LTR.takes[0].segs.length,frames:LTR.frames,full:LTR.full,b:+curDisp().toFixed(2),defer:LTR.defer})"))
    print(json.dumps(st))
    ok(st['on'] and st['play'] and st['stops'] == 0, 'recording still on after 14 s, dropouts and two restarts (no stop of the take)')
    ok(st['defer'] >= 1 and st['segs'] == 2, 'the automatic restart waited, the frozen-engine restart joined a second piece', st)
    ok(st['full'] < st['frames'], 'while recording the arrangement repaints only when the take grew (%d of %d frames)' % (st['full'], st['frames']))
    R("%s._mic.getAudioTracks()[0].dispatchEvent(new Event('mute'))" % T); W(600)   # the system mutes the input for a moment
    bd = json.loads(R("JSON.stringify({n:+(($('#ltRecN')||{}).textContent||0),vis:!!($('#ltRecN')&&!$('#ltRecN').hidden),on:REC.on})"))
    ok(bd['vis'] and bd['n'] >= 6 and bd['on'], 'R7: the red count on the Record button shows the problems, the take goes on', bd)
    R("$('#bRec').click()"); W(2500)
    msg = R("window.__toast.filter(m=>/^Recorded|Nothing/.test(m)).pop()||''"); print(msg)
    ok(all(w in msg for w in ('dropouts (', 'input was lost once (Audio 2 muted by the system)', 'restarted once', 'waited for Stop')), 'R7: the message at Stop names the dropouts, the lost input and the restarts')
    ok(R("!!$('#ltRecN').hidden"), 'R7: the count goes away at Stop')
    c = json.loads(R("JSON.stringify(%s.clips.map(c=>({s:c.start,len:c.len,off:c.off,dur:BUFS.get(c.buf).buf.duration,ch:BUFS.get(c.buf).buf.numberOfChannels,pass:c.ltPass})))" % T))
    print(json.dumps(c))
    ok(len(c) == 1, 'one take', len(c))
    if c:
        x = c[0]; spb = 60 / 145.0
        ok(abs(x['s']) < 1e-6 and abs(x['len'] - 16) < 1e-6, 'the clip covers the loop (bars 1 to 5)', x)
        ok(x['dur'] > 10, 'the whole recording is kept in the take (%.1f s)' % x['dur'])
        ok(x['pass'] >= 1 and abs(x['off'] - (16 + (x['pass'] - 1) * 16)) < 1e-6 and x['off'] + 16 <= x['dur'] / spb + 1e-6, 'the clip plays the last full pass', x)
    # 2. without the loop: one take from the start, as long as the recording
    R("S.loop=false;pos=0;changed(false)"); W(300)
    R("$('#bRec').click()"); W(6000); R("$('#bRec').click()"); W(2000)
    c = json.loads(R("JSON.stringify(%s.clips.slice(1).map(c=>({s:c.start,len:c.len,off:c.off,dur:BUFS.get(c.buf).buf.duration})))" % T))
    print(json.dumps(c))
    ok(len(c) == 1 and c[0]['s'] == 0 and abs(c[0]['len'] - c[0]['dur'] * 145 / 60) < 0.05 and 5 < c[0]['dur'] < 7.5, 'no loop: one take from the start beat, its length is the recording', c)
    # 3. the take has sound (the fake microphone beeps)
    pk = R("(()=>{const c=%s.clips[1],d=BUFS.get(c.buf).buf.getChannelData(0);let m=0;for(const v of d)m=Math.max(m,Math.abs(v));return m})()" % T)
    ok(pk > 0.01, 'the take holds the input (peak %.3f)' % pk)
    ok(R("(()=>{const c=%s.clips[1],b=BUFS.get(c.buf).buf,d=b.getChannelData(0);return b.sampleRate===ctx.sampleRate&&d instanceof Float32Array})()" % T), 'R8: the take is 32-bit float at the engine (project) rate, not 16-bit steps')
    # 4. R6: past the song end on an empty track: the take goes on, the song grows
    R("(async()=>{%s.arm=false;const t=mkTrack('audio',null,'Audio 3');S.tracks.push(t);changed(true);await armTrack(t);return 1})()" % T); W(1200)
    e0 = R("mapSongEnd()"); R("S.loop=false;pos=mapSongEnd()+8;changed(false)"); W(300)
    R("$('#bRec').click()"); W(4000); R("$('#bRec').click()"); W(2000)
    c6 = json.loads(R("JSON.stringify(S.tracks.find(t=>t.name==='Audio 3').clips.map(c=>({s:c.start,len:c.len})))"))
    e1 = R("mapSongEnd()"); print(e0, e1, json.dumps(c6), R("window.__toast.slice(-3).join(' | ')"))
    ok(len(c6) == 1 and c6[0]['s'] == e0 + 8 and c6[0]['len'] > 6 and e1 > e0 + 14, 'R6: recording past the song end on an empty track: one take there, the song grew (%s to %s beats)' % (e0, e1))
    ok(not errs, 'no page errors', errs[:3])
    b.close()
print('%d/%d' % (N[1], N[0]))
sys.exit(1 if FAIL else 0)
