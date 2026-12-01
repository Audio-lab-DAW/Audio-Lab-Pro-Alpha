"""Task LT H22 R3 and R4 (lane J): input monitoring per track (Off / Auto / In, through the track's own path) and pre-roll before recording.
Headless Chromium with its fake microphone (a beep).
  python3 tools/ui-tests/taskLT_H22r3.py [index.html]"""
# for: task LT H22 R3 (lane J)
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
    R("""(async()=>{try{if(play.on)stop()}catch(e){}S.bpm=145;S.loop=false;UI.inMon=false;UI.countIn=false;const t=mkTrack('audio',null,'Audio 2');S.tracks.push(t);pos=0;changed(true);ensureCtx();syncGraph();
      await armTrack(t);const N=NODES.get(t.id);N.__a=ctx.createAnalyser();N.__a.fftSize=2048;N.pan.connect(N.__a);
      window.__lv=ms=>{const a=NODES.get(t.id).__a,b=new Float32Array(2048);let mx=0;return new Promise(res=>{const t0=performance.now(),iv=setInterval(()=>{a.getFloatTimeDomainData(b);for(const x of b)mx=Math.max(mx,Math.abs(x));if(performance.now()-t0>ms){clearInterval(iv);res(mx)}},20)})};return 1})()""")
    W(1200)
    T = "S.tracks.find(t=>t.name==='Audio 2')"
    LV = lambda: R("window.__lv(1300)")
    BT = "document.querySelector('#hdrin .hdr[data-id=\"'+%s.id+'\"] button.ltmon')" % T
    ok(R("!!%s&&%s.previousElementSibling.dataset.a==='arm'" % (BT, BT)), 'R3: the monitor button sits next to the arm button of the audio track')
    ok(R("ltMonMode(%s)" % T) == 'off' and LV() < 0.002, 'Off (default, Settings monitoring off): the input is not heard')
    R(BT + ".click()"); W(500)
    ok(R("%s.mon" % T) == 'auto' and R("%s.classList.contains('ltau')" % BT), 'a click: Auto, the button shows it')
    a1 = LV(); ok(a1 > 0.01, 'Auto, armed and stopped: the input is heard through the track (peak %.3f)' % a1)
    R("start()"); W(400); a2 = LV(); ok(a2 < 0.002, 'Auto on playback: the input is not heard (peak %.4f)' % a2)
    R("stop()"); W(300); R("$('#bRec').click()"); W(600); a3 = LV(); ok(a3 > 0.01, 'Auto while recording: heard (peak %.3f)' % a3)
    R("$('#bRec').click()"); W(1500)
    R(BT + ".click()"); W(300); R("(async()=>{await armTrack(%s);return 1})()" % T); W(1500)
    ok(R("%s.mon" % T) == 'in' and not R("%s.arm" % T), 'next click: In; the track is disarmed')
    a4 = LV(); R("start()"); W(300); a5 = LV(); R("stop()")
    ok(a4 > 0.01 and a5 > 0.01, 'In: heard unarmed, stopped (%.3f) and playing (%.3f)' % (a4, a5))
    ok(json.loads(R("JSON.stringify(JSON.parse(JSON.stringify(S)).tracks.find(t=>t.name==='Audio 2').mon)")) == 'in', 'the choice is saved with the song')
    R(BT + ".click()"); W(500); a6 = LV()
    ok(R("%s.mon" % T) == 'off' and a6 < 0.002 and R("LTM.n.size") == 0, 'next click: Off, silent, nothing left connected (%.4f)' % a6)
    ok(R("(()=>{const t=%s;return !ltMonOn(t)})()" % T), "an explicit Off does not keep the track awake (other lanes' checks ask ltMonOn)")
    # R4 pre-roll
    R("(async()=>{await armTrack(%s);return 1})()" % T); W(1200)
    R("UI.preRoll=1;pos=8;window.__b0=[];$('#bRec').click();window.__b0.push(play.b0,ltPreNow())"); W(300)
    pr = json.loads(R("JSON.stringify(window.__b0)")); ok(pr[0] == 4 and pr[1] is True, 'R4: 1 bar of pre-roll: playback starts at beat 4 for a record point at beat 8', pr)
    W(4500); R("$('#bRec').click()"); W(2000)
    c = json.loads(R("JSON.stringify(%s.clips.slice(-1).map(c=>({s:c.start,len:c.len})))" % T))
    ok(c and abs(c[0]['s'] - 8) < 1e-6 and 6 < c[0]['len'] < 12, 'the take starts at the record point', c)
    ok(R("pos") == 8, 'Stop after Record returns to the record point')
    R("$('#ltPrSeg [data-pr=\"2\"]').click()")
    ok(R("UI.preRoll") == 2 and R("$('#ltPrSeg [data-pr=\"2\"]').classList.contains('on')"), 'the metronome menu sets and shows the pre-roll')
    ok(not errs, 'no page errors', errs[:3])
    b.close()
print('%d/%d' % (N[1], N[0]))
sys.exit(1 if FAIL else 0)
