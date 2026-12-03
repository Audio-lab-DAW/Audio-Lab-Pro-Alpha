# for: task SND-15
"""Task SND-15 (lane L): Space reverb Duck, synced pre-delay, Hi-Fi tail with early reflections; Convolution Reverb True stereo.
Off = the old graph (Classic, Duck 0, free pre-delay: no worklet made, the old impulse response); the Hi-Fi tail keeps the old energy; Duck lowers the reverb
under the dry sound; True stereo lets the left input reach the right output; settings survive a save.
  python3 tools/ui-tests/taskSND_15.py [index.html]"""
import sys, os, json
import sys as _ws_sys, os as _ws_os; _ws_sys.path.insert(0, _ws_os.path.join(_ws_os.path.dirname(_ws_os.path.abspath(__file__)), '../test-songs')); from alsong import alsong
from playwright.sync_api import sync_playwright
IDX = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
SRC = open(IDX, encoding='utf-8').read()
N = [0, 0]; FAIL = []
def ok(c, m, info=''):
    N[0] += 1
    if c: N[1] += 1; print('ok   ', m, info if info != '' else '')
    else: FAIL.append(m); print('FAIL ', m, info)
INIT = "if(!sessionStorage.getItem('snd15')){sessionStorage.setItem('snd15','1');localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1}))}"
with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']); pg = b.new_page(viewport={'width': 1600, 'height': 1000}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.on('console', lambda m: errs.append('console: ' + m.text[:300]) if m.type == 'error' and 'fetching the script' not in m.text and 'Failed to load resource' not in m.text else None)
    pg.add_init_script(INIT)
    pg.add_init_script("window.__dx={l:0,d:0};const _AWN=window.AudioWorkletNode;if(_AWN)window.AudioWorkletNode=class extends _AWN{constructor(c,n,o){super(c,n,o);if(n==='al-snd-dxl')window.__dx.l++;if(n==='al-snd-dxd')window.__dx.d++}}")
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(body=SRC, content_type='text/html') if r.request.url.endswith('/') else r.fulfill(status=404, body='')))
    pg.goto('https://app.test/'); pg.wait_for_function('() => window.AudioLab && window.AudioLab.version', timeout=90000); pg.wait_for_timeout(2500)
    R = lambda c: pg.evaluate('c => AudioLab.run(c)', c); J = lambda c: json.loads(R('JSON.stringify(' + c + ')'))
    ok(tuple(map(int, R('VERSION').split('.'))) >= (0, 531), 'version 0.531 or later', R('VERSION'))
    ok(J("!!FXDEF.reverb.p.duck&&FXDEF.reverb.p.duck[2]===0&&mkFx('reverb').p.duck===0&&FXSEL.conv.some(s=>s[0]==='ts')&&FXDEF.conv&&true"), 'new Duck knob (default 0) and the True stereo switch exist')
    # pre-delay
    pd = J("(()=>{S.bpm=120;const a=sndRvPre({predelay:15,psync:'free'}),b2=sndRvPre({predelay:15}),c2=sndRvPre({predelay:15,psync:'1/4'}),d=sndRvPre({predelay:15,psync:'1/8 dotted'});S.bpm=30;const e=sndRvPre({predelay:15,psync:'1/2'});return[a,b2,c2,d,e]})()")
    ok(abs(pd[0] - .015) < 1e-9 and abs(pd[1] - .015) < 1e-9 and abs(pd[2] - .5) < 1e-9 and abs(pd[3] - .375) < 1e-9 and pd[4] == 1, 'pre-delay: free = the knob, 1/4 at 120 BPM = 500 ms, 1/8 dotted = 375 ms, capped at 1 s', pd)
    # impulse response
    ir = J("""(()=>{const c=new OfflineAudioContext(2,48000,48000),sr=48000,en=(b,a,z)=>{let s=0;for(let k=0;k<2;k++){const d=b.getChannelData(k);for(let i=a;i<z;i++)s+=d[i]*d[i]}return s},o=irBuf(c,2.2,6000),h=sndRvIr(c,2.2,6000),h2=sndRvIr(c,2.2,6000);
      let same=true,fin=true,nan=0;for(let k=0;k<2;k++){const a=h.getChannelData(k),b2=h2.getChannelData(k);for(let i=0;i<a.length;i++){if(a[i]!==b2[i])same=false;if(!isFinite(a[i]))fin=false}}
      const T=o.length,first=Math.floor(sr*.001),mid=Math.floor(sr*.12);let pkE=0,pkT=0;for(let i=Math.floor(sr*.004);i<Math.floor(sr*.12);i++)pkE=Math.max(pkE,Math.abs(h.getChannelData(0)[i]));
      for(let i=Math.floor(sr*.5);i<Math.floor(sr*.6);i++)pkT=Math.max(pkT,Math.abs(h.getChannelData(0)[i]));
      return{len:[o.length,h.length],ratio:10*Math.log10(en(h,0,T)/en(o,0,T)),same,fin,buildup:en(h,0,first)/en(o,0,first),pkE,pkT}})()""")
    ok(ir['len'][0] == ir['len'][1] and ir['same'] and ir['fin'], 'the Hi-Fi tail has the old length, is finite and is the same every time', ir)
    ok(abs(ir['ratio']) < 2.5, 'the Hi-Fi tail keeps the old level (%.2f dB from the old one)' % ir['ratio'], ir['ratio'])
    ok(ir['buildup'] < .05, 'the tail builds up: the first millisecond holds a tiny part of the old energy (x%.3f)' % ir['buildup'], ir['buildup'])
    ok(ir['pkE'] > 3 * ir['pkT'], 'early reflections stand out of the tail (peak %.3f against %.3f later)' % (ir['pkE'], ir['pkT']), ir)
    R("""window.__e15=async(p,q,seed)=>{const sr=48000,n=sr*2,oc=new OfflineAudioContext(2,n,sr),X=mkFxNode(oc,'reverb'),f=mkFx('reverb');Object.assign(f.p,p);if(q)Object.defineProperty(f.p,'_sq',{value:q,enumerable:false,writable:true,configurable:true});f.p.mix=100;f.p.decay=1.2;X.set(f.p);
      const bf=oc.createBuffer(2,n,sr),d=bf.getChannelData(0);let s=77;for(let i=0;i<sr*.3;i++){s=(Math.imul(s,1664525)+1013904223)>>>0;d[i]=(s/4294967296*2-1)*.5}bf.copyToChannel(d,1);const src=oc.createBufferSource();src.buffer=bf;src.connect(X.in);X.out.connect(oc.destination);src.start(0);
      await wlLoad(oc);const y=await oc.startRendering(),l=y.getChannelData(0),w=new Float32Array(n);for(let i=0;i<n;i++)w[i]=l[i]-.5*d[i];return w};0""")
    R("""window.__lv=(w,a,z)=>{let s=0;for(let i=Math.floor(a*48000);i<Math.floor(z*48000);i++)s+=w[i]*w[i];return Math.sqrt(s/((z-a)*48000))};0""")
    res = pg.evaluate("""async () => {const nw0=window.__dx.l+window.__dx.d;const a=await __e15({},'classic'),a2=await __e15({predelay:15,psync:'free',duck:0},'classic'),nw1=window.__dx.l+window.__dx.d;let pk=0;for(let i=0;i<a.length;i++)pk=Math.max(pk,Math.abs(a[i]));const d=Math.abs(20*Math.log10(__lv(a2,.02,1.2)/__lv(a,.02,1.2)));
      const dk=await __e15({duck:100},'classic'),h=await __e15({},'clean'),ps=await __e15({psync:'1/8'},'classic');let dd=0;for(let i=0;i<a.length;i++)if(a[i]!==h[i])dd++;
      let fin=true,pkd=0;for(const q of [dk,h,ps])for(const v of q){if(!isFinite(v))fin=false;pkd=Math.max(pkd,Math.abs(v))}
      return{same:d,pk,workletsOff:nw1-nw0,duck:__lv(dk,.05,.28)/__lv(a,.05,.28),duckAfter:__lv(dk,.8,1.3)/__lv(a,.8,1.3),hifi:dd,fin,pkd,lvH:20*Math.log10(__lv(h,.02,1.2)/__lv(a,.02,1.2)),syncMoved:__lv(ps,.0,.2)/__lv(a,.0,.2)}}""")
    ok(res['same'] < 1.5 and res['pk'] > .05 and res['workletsOff'] == 0, 'Classic, Duck 0 and free pre-delay: the old graph at the old level (the old tail is random noise each time, so levels not bits), and no extra worklet is made', res)
    ok(res['duck'] < .6, 'Duck 100 %% lowers the reverb under the dry sound (x%.2f)' % res['duck'], res['duck'])
    ok(res['duckAfter'] > .75, 'and the reverb comes back after it (x%.2f)' % res['duckAfter'], res['duckAfter'])
    ok(res['hifi'] > 1000 and res['fin'] and res['pkd'] < 4 and abs(res['lvH']) < 4, 'Hi-Fi gives a different tail at about the same level (%.1f dB), finite' % res['lvH'], res)
    ok(res['syncMoved'] < .95, 'a synced pre-delay (1/8) moves the start of the reverb', res['syncMoved'])
    # true stereo
    ts = pg.evaluate("""async () => {const sr=48000,n=sr,run=async(on,ch4)=>{const oc=new OfflineAudioContext(2,n,sr),p=Object.assign(mkFx('conv').p,{mix:100,decay:.6,out:0,ts:on}),X=mkFxNode(oc,'conv');p.mix=100;X.set(p);
        const bf=oc.createBuffer(2,n,sr),d=bf.getChannelData(0);for(let i=0;i<2000;i++)d[i]=Math.sin(i*.31)*.5*(1-i/2000);const src=oc.createBufferSource();src.buffer=bf;src.connect(X.in);X.out.connect(oc.destination);src.start(0);const y=await oc.startRendering(),l=y.getChannelData(0),r=y.getChannelData(1);let sl=0,sr2=0;for(let i=4000;i<n;i++){sl+=l[i]*l[i];sr2+=r[i]*r[i]}return{l:Math.sqrt(sl),r:Math.sqrt(sr2)}};
      const off=await run(false),on=await run(true),c=new OfflineAudioContext(2,100,sr),b2=c.createBuffer(2,100,sr),b1=c.createBuffer(1,100,sr),b4=c.createBuffer(4,100,sr);
      return{off,on,n4:sndCvTs(c,b2,true).numberOfChannels,keep2:sndCvTs(c,b2,false).numberOfChannels,mono:sndCvTs(c,b1,true).numberOfChannels,four:sndCvTs(c,b4,true).numberOfChannels}}""")
    ok(ts['off']['l'] > 1e-3 and ts['off']['r'] < ts['off']['l'] * .02, 'True stereo off: a left-only input stays on the left', ts['off'])
    ok(ts['on']['r'] > ts['on']['l'] * .3 and ts['on']['l'] > 1e-3, 'True stereo on: the left input also feeds the right tail', ts['on'])
    ok(ts['n4'] == 4 and ts['keep2'] == 2 and ts['mono'] == 1 and ts['four'] == 4, 'a stereo response becomes four paths; mono and four-channel files are left alone', ts)
    # in the app: card, save
    R("selT=S.tracks.find(t=>t.name==='Bass').id;window.__t15=curT();window.__fr=mkFx('reverb');__fr.p.duck=35;__fr.p.psync='1/8';window.__fc=mkFx('conv');__fc.p.ts=true;__t15.fx.push(__fr,__fc);changed(true);renderFx();0"); pg.wait_for_timeout(1500)
    st = J("(()=>({n:window.__dx,cards:[__fr,__fc].map(f=>!!document.querySelector(`#fxin .dev[data-id='${f.id}']`)),sel:!!document.querySelector(`#fxin .dev[data-id='${__fr.id}'] select[data-x='psync']`),ts:!!document.querySelector(`#fxin .dev[data-id='${__fc.id}'] input[data-x='ts']`),nodes:[__fr,__fc].map(f=>!!NODES.get(__t15.id).fxm.get(f.id))}))()")
    ok(all(st['cards']) and all(st['nodes']) and st['sel'] and st['ts'], 'both devices open as cards with the new controls (Pre-delay sync, True stereo)', st)
    ok(st['n']['d'] >= 1, 'Duck up on a Space reverb on a track makes its processor', st['n'])
    sv = J("(()=>{const f=JSON.parse(JSON.stringify(S)).tracks.find(t=>t.name==='Bass').fx;return[f.find(x=>x.type==='reverb').p,f.find(x=>x.type==='conv').p]})()")
    ok(sv[0]['duck'] == 35 and sv[0]['psync'] == '1/8' and sv[1]['ts'] is True, 'the settings survive a save', sv)
    ok(not errs, 'no console errors', errs[:5])
    b.close()
print(f'{N[1]} of {N[0]} checks passed')
sys.exit(1 if FAIL else 0)
