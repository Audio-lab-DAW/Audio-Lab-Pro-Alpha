"""Task LT H26 (lane J): two buffers, switched by what you do. A small song plays while a fake computer keyboard plays on the selected track:
the engine stays at the Playing buffer with no restart, the other tracks play from render-ahead windows, the played track goes live at once
(its window fades out at the hand-over) and back to the playback path after its quiet time; Settings rows and the latency line; Dark and
Light screenshots of the rows. Measured in headless Chromium in the cloud, not on the Mac.
  python3 tools/ui-tests/taskLT_H26.py [index.html]"""
# for: task LT H26 (lane J)
import sys, os, json
from playwright.sync_api import sync_playwright
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
IDX = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'index.html')
OUT = sys.argv[2] if len(sys.argv) > 2 else '.'
N = [0, 0]; FAIL = []
def ok(c, m, info=''):
    N[0] += 1
    if c: N[1] += 1; print('ok   ', m, info)
    else: FAIL.append(m); print('FAIL ', m, info)
src = open(IDX, encoding='utf-8').read()
with sync_playwright() as p:
    b = p.chromium.launch(args=["--autoplay-policy=no-user-gesture-required"])
    cx = b.new_context(viewport={"width": 1600, "height": 900})
    pg = cx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
    pg.route("https://app.test/**", lambda r: r.fulfill(body=src, content_type="text/html"))
    pg.goto("https://app.test/"); pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version", timeout=60000); pg.wait_for_timeout(3000)
    R = lambda c: pg.evaluate("c=>AudioLab.run(c)", c)
    W = lambda ms: pg.wait_for_timeout(ms)
    print('version', R("VERSION"))
    r = json.loads(R("""(async()=>{const w=ms=>new Promise(r=>setTimeout(r,ms));try{if(play.on)stop()}catch(e){}S.loop=false;S.bpm=128;UI.ltRa=false;UI.ltPlayBuf=null;UI.lat4=1;
      S.tracks.length=0;const mk=(pre,nm,notes)=>{const t=mkTrack('inst',pre,nm);t.clips=[{id:'c'+nm,start:0,len:64,off:0,name:nm,notes}];S.tracks.push(t);return t};
      const n=[];for(let i=0;i<64;i+=.5)n.push({p:36+(i*7%12),s:i,l:.25,v:.8});const A=mk('acid','Played',[{p:60,s:60,l:1,v:.8}]),B=mk('bass','Song',n);
      selT=A.id;UI.kbPiano=true;pos=0;changed(true);ensureCtx();await ctx.resume();syncGraph();
      window.__rs=0;{const _r=restartAudio;restartAudio=function(){window.__rs++;return _r.apply(this,arguments)}}
      const NA=NODES.get(A.id);NA.__a=ctx.createAnalyser();NA.__a.fftSize=2048;NA.vol.connect(NA.__a);
      window.__lv=ms=>{const N=NODES.get(A.id);if(!N.__a){N.__a=ctx.createAnalyser();N.__a.fftSize=2048;N.vol.connect(N.__a)}const a=N.__a,b=new Float32Array(2048);let mx=0;return new Promise(res=>{const t0=performance.now(),iv=setInterval(()=>{a.getFloatTimeDomainData(b);for(const x of b)mx=Math.max(mx,Math.abs(x));if(performance.now()-t0>ms){clearInterval(iv);res(mx)}},15)})};
      ltSoon(10);await w(1800);return JSON.stringify({A:A.id,B:B.id,s:LT_HOOKS.twoBuf()})})()"""))
    A, B, s = r['A'], r['B'], r['s']
    ok(s['cur'] == 'play' and s['playBuf'] == 128 and s['auto'], 'stopped with the keyboard on: the engine runs at the Playing buffer (Auto, 128)', s)
    R("window.__rs=0;start();0"); W(6500)
    s = json.loads(R("JSON.stringify(Object.assign(LT_HOOKS.twoBuf(),{ra:LT_HOOKS.renderAhead()}))"))
    ok(s['cur'] == 'play' and s['forced'] and s['ra']['active'], 'Play keeps the Playing buffer and turns render ahead on by itself (Render ahead setting off)', {k: s[k] for k in ('cur', 'forced')})
    ok(B in s['ra']['tracks'], 'the song track plays from render-ahead windows (the playback path)', s['ra']['tracks'])
    ok(A in s['ra']['tracks'], 'the selected track, not played yet, is rendered ahead too', s['ra']['tracks'])
    # the fake keyboard: Z held 400 ms
    pg.keyboard.down('z'); W(30)
    k = json.loads(R("JSON.stringify({live:!LT_HOOKS.renderAhead().tracks.includes('%s'),g:NODES.get('%s').ut.out.gain.value,back:LT2.back})" % (A, A)))
    lv = R("window.__lv(300)"); pg.keyboard.up('z')
    ok(k['live'] and k['back'] >= 1, 'a key: the played track leaves the playback path at once, no restart', k)
    ok(k['g'] > 0.5 and lv > 0.01, 'the played note sounds through the live path (gain %.2f, peak %.3f)' % (k['g'], lv))
    ok(B in json.loads(R("JSON.stringify(LT_HOOKS.renderAhead().tracks)")), 'the song track stays on the playback path while the key plays')
    R("LT2.QUIET=1500;0"); W(9000)
    ok(A in json.loads(R("JSON.stringify(LT_HOOKS.renderAhead().tracks)")), 'after its quiet time the played track goes back to the playback path')
    fade = json.loads(R("JSON.stringify({f:LT2.fades,g:NODES.get('%s').ltRa.gain.value})" % A))
    ok(fade['f'] >= 1 and fade['g'] == 1, "the played track's window ended with its own 12 ms fade (no hard cut); the shared window gain is untouched", fade)
    s = json.loads(R("JSON.stringify(LT_HOOKS.twoBuf())"))
    ok(R("window.__rs") == 0, 'no engine restart during playback', R("window.__rs"))
    ln = R("ltTwoLine()"); ok(ln.startswith('Live ') and 'rendered ahead' in ln, 'the latency line while playing', ln)
    R("stop();0"); W(800)
    ln2 = R("ltTwoLine()"); ok(ln2.startswith('Live ') and ' · Song ' in ln2 and ' ms' in ln2, 'the latency line when stopped', ln2)
    # Auto steps: dropouts at the Playing buffer, never a restart while playing
    r = json.loads(R("""(async()=>{const w=ms=>new Promise(r=>setTimeout(r,ms));window.__rs=0;start();await w(1300);LT.tot=-5;await w(1200);const mid=window.__rs;stop();await w(1600);
      return JSON.stringify({mid,pbA:LT2.pbA,want:ltPB(),runs:LT2.runsLast,line:ltTwoLine()})})()"""))
    ok(r['mid'] == 0 and r['runs'] >= 1, 'dropouts at the Playing buffer while playing: counted, no restart while playing', r)
    ok(r['pbA'] == 256 and r['want'] == 256, 'Auto: at Stop the Playing buffer goes up to 256', r)
    ok('ran out' in r['line'], 'the line names the run-out', r['line'])
    R("LT2.pbA=128;LT2.heavyA=false;LT.heavy=false;0")
    # old keys keep working
    r = json.loads(R("""(()=>{const o=[UI.ltPlayBuf,UI.buf];UI.ltPlayBuf=256;const a=ltPB();UI.ltPlayBuf=0;const b=ltPB();UI.ltPlayBuf=128;const c=ltPB();UI.ltPlayBuf=o[0];return JSON.stringify({a,b,c})})()"""))
    ok(r == {'a': 256, 'b': 0, 'c': 128}, 'old values of UI.ltPlayBuf (128, 256, 0 = Off) still work', r)
    # Settings rows (task LT H26 settings: the v0.455 card; each row once; the line under Live buffer)
    R("(async()=>{openSettings&&openSettings('audio')})()"); W(1500)
    r = json.loads(R("""(()=>{const $=id=>document.getElementById(id),p=$('ltPbSel'),b=$('bufSel'),ln=$('ltTwoLine'),card=b.closest('.sbox')||b.closest('.cprow').parentElement;
      const names=[...card.querySelectorAll('.cprow>span')].map(x=>x.textContent.trim());
      const r={names,pk:!!$('ltPkSel'),under:!!ln&&ln.previousElementSibling===p.closest('.cprow'),inCard:!!ln&&card.contains(ln),shown:!!ln&&!!ln.offsetParent,text:ln?ln.textContent:'',
      auto:p.value,stt:STX.has('playbackBuf'),ms:($('ltPbMs')||{}).textContent||''};
      b.value='512';b.dispatchEvent(new Event('change'));r.buf=UI.buf;b.value='-1';b.dispatchEvent(new Event('change'));r.back=UI.buf;return JSON.stringify(r)})()"""))
    for nm in ('Song buffer', 'Dual buffer', 'Live buffer', 'Dual Path Latency'):
        ok(r['names'].count(nm) == 1, 'the row "%s" shows once' % nm, r['names'])
    ok(not r['pk'] and not r['stt'] and not any('Playback buffer' in x or 'Playing buffer' in x for x in r['names']), 'no second Playback buffer row (Song buffer is that setting)', r['names'])
    ok(r['under'] and r['inCard'] and r['shown'] and r['text'].startswith('Live ') and ' · Song ' in r['text'], 'the delay line sits under Live buffer, in the card, in its words', r['text'])
    ok(r['auto'] == '-1' and r['buf'] == 512 and r['back'] == -1 and r['ms'].endswith('ms'), 'Live buffer defaults to Auto; Song buffer still sets the song buffer', r)
    R("document.getElementById('set').hidden=true;0")
    # the line updates while a key plays over a running song
    R("start();0"); W(3000); l1 = R("document.getElementById('ltTwoLine').textContent")
    pg.keyboard.down('x'); W(1500); pg.keyboard.up('x')
    R("(async()=>{openSettings&&openSettings('audio')})()"); W(1600)
    l2 = R("document.getElementById('ltTwoLine').textContent"); R("stop();0")
    ok(l2.startswith('Live ') and 'rendered ahead' in l2, 'the line while a key plays over the running song', l2)
    W(2500)
    R("(async()=>{const w=ms=>new Promise(r=>setTimeout(r,ms));openSettings&&openSettings('audio');await w(300);const c=document.getElementById('cpBtn');if(c&&c.getAttribute('aria-expanded')!=='true')c.click()})()")
    W(1200)
    try:
        el = pg.query_selector('#ltTwoLine'); el.scroll_into_view_if_needed(); W(1200)
        bx = el.bounding_box(); cl = {'x': max(0, bx['x'] - 300), 'y': max(0, bx['y'] - 150), 'width': 820, 'height': 320}
        pg.screenshot(path=os.path.join(OUT, 'ltH26_rows_dark.png'), clip=cl)
        R("UI.lite=true;applyLite();0"); W(1200); pg.screenshot(path=os.path.join(OUT, 'ltH26_rows_light.png'), clip=cl); R("UI.lite=false;applyLite();0")
        ok(bx['width'] > 40, 'the rows are visible in Settings, Audio', bx)
    except Exception as e:
        ok(False, 'the rows are visible in Settings, Audio', e)
    ok(not errs, 'no page errors', errs[:3])
    b.close()
print('%d/%d' % (N[1], N[0]))
sys.exit(1 if FAIL else 0)
