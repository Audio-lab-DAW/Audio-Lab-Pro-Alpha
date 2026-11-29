"""Task SQ4 (sound quality, lane N): the Limiter style "True peak 4x" (Q13), the export safety limiter at -1 dBTP (Q14), the report (Q15).
# for: task SQ4
Checks: a hot pluck (a master Limiter +24 dB in, ceiling -1) rendered offline with the old Transparent style and with True peak 4x: the new style's
true peak (BS.1770, 4x) at or under the ceiling + 0.02 dB, the old one above it; fxLat reports look-ahead + 18 samples for the new style;
postProc with the safety limiter on a hot buffer: true peak <= -1.0 dBTP, no clipped samples, the report text and one notification;
the same buffer under -1 dBTP passes bit for bit; 20 s of playback with the new style and no page errors.
  python3 tools/ui-tests/taskSQ4.py [index.html]"""
import sys, os, json
import sys as _ws_sys, os as _ws_os; _ws_sys.path.insert(0, _ws_os.path.join(_ws_os.path.dirname(_ws_os.path.abspath(__file__)), '../test-songs')); from alsong import alsong
from playwright.sync_api import sync_playwright
f = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
src = open(f, encoding='utf-8').read()
REC = {'bpm': 140, 'tracks': [{'name': 'P', 'preset': 'pluck', 'clips': [{'start': 0, 'len': 8, 'notes': [{'p': 52 + (i % 5) * 3, 's': i * .5, 'l': .4, 'v': 1} for i in range(16)]}]}]}
ok = True
def chk(c, m):
    global ok
    print(('PASS ' if c else 'FAIL ') + m); ok = ok and c
with sync_playwright() as p:
    b = p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']); pg = b.new_page(viewport={'width': 1800, 'height': 1000}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(status=200, content_type='text/html', body=src.encode()) if r.request.url.endswith('.html') else r.fulfill(status=404, body=b'')))
    pg.add_init_script("if(!localStorage.getItem('audiolab-ui'))localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1}))")
    pg.goto('https://app.test/index.html'); pg.wait_for_function('() => window.AudioLab && window.AudioLab.version', timeout=60000); pg.wait_for_timeout(3000)
    pg.evaluate('r => AudioLab.build(r)', REC); pg.wait_for_timeout(1200)
    R = lambda c: pg.evaluate('c => AudioLab.run(c)', c)
    pg.evaluate("""()=>AudioLab.run(`(async()=>{S.mfx=S.mfx||[];const f=mkFx('limit');f.on=true;S.mfx.push(f);const res={};for(const st of ['transparent','tp4']){Object.assign(f.p,{gain:24,ceil:-1,rel:120,look:2,out:0,style:st,tp:true});changed(true);
      const b=await renderMix(48000,0,8,0,false,null,false),r=sqTpScan([b.getChannelData(0),b.getChannelData(1)]);res[st]=20*Math.log10(r.tp)}window.__sq4=res})();1`)""")
    pg.wait_for_function('() => window.__sq4', timeout=120000); r = pg.evaluate('() => window.__sq4'); print(r)
    chk(-1.1 <= r['tp4'] <= -0.98, 'True peak 4x holds the ceiling: %.3f dBTP' % r['tp4'])
    chk(r['transparent'] > r['tp4'], 'the old style reads higher: %.3f dBTP' % r['transparent'])
    chk(R("fxLat({on:true,type:'limit',p:{style:'tp4',look:2}},48000)") == 96 + 18, 'latency look-ahead + 18')
    x = json.loads(R("""(()=>{const sr=48000,n=sr*2,c=new OfflineAudioContext(2,n,sr),mk=a=>{const B=c.createBuffer(2,n,sr);for(let ch=0;ch<2;ch++){const d=B.getChannelData(ch);for(let i=0;i<n;i++)d[i]=a*Math.sin(2*Math.PI*11999*i/sr+.7+ch)}return B};
      const N=[],o=OV_HOOKS.notify;OV_HOOKS.notify=m=>N.push(m.text);const hot=postProc(mk(1.6),24,'off','off',true),t1=sqExReport(false),r1=sqTpScan(hot.ch);
      const q=mk(.5),cool=postProc(q,32,'off','off',true),t2=sqExReport(false);let same=true;for(let i=0;i<n;i++)if(cool.ch[0][i]!==q.getChannelData(0)[i]){same=false;break}OV_HOOKS.notify=o;
      return JSON.stringify({tp:20*Math.log10(r1.tp),clip:r1.clip,t1,t2,N,same})})()"""))
    print(x)
    chk(x['tp'] <= -1.0 and x['clip'] == 0, 'export safety limiter: %.3f dBTP, no clipped samples' % x['tp'])
    chk('caught the peaks' in x['t1'] and 'did not touch' in x['t2'] and len(x['N']) == 2, 'report text and notifications')
    chk(x['same'], 'an export under -1 dBTP passes bit for bit')
    R("(()=>{const f=S.mfx.find(q=>q.type==='limit');Object.assign(f.p,{gain:24,style:'tp4'});changed(true);S.loop=true;toggle();return 1})()"); pg.wait_for_timeout(20000)
    R("(()=>{toggle();return 1})()")
    chk(not errs, 'no page errors while playing: %s' % errs[:3])
    b.close()
print('ALL PASS' if ok else 'SOME FAILED'); sys.exit(0 if ok else 1)
