"""SND-3: re-measure the level trims (FXLV) of the OTT and Multiband presets with the new engine and write them into index.html.
Same rule as tools/engine-tests/fx_trims.py (a preset more than 1 dB from the dry level gets a trim, to 0.5 dB; air and gentle of OTT are demo keys: left alone),
measured on a synthetic mix (drum presets on a drum loop), RMS change over 2 s after a 1 s start. Run twice: the second run changes nothing.
  python3 tools/engine-lab/snd/snd3_trims.py [index.html] [--write]"""
import sys, os, json, re
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../test-songs'))
from alsong import alsong
from playwright.sync_api import sync_playwright
P = next((a for a in sys.argv[1:] if not a.startswith('--')), 'index.html'); SRC = open(P, encoding='utf-8').read()
JS = """window.__lv=(async()=>{const sr=48000,n=sr*3,sg={drum:new Float32Array(n),mix:new Float32Array(n)};let s=5;
for(let i=0;i<n;i++){s=(Math.imul(s,1664525)+1013904223)>>>0;const r=s/4294967296*2-1,t=(i%12000)/sr,env=Math.exp(-t*18);sg.drum[i]=r*0.9*env+0.5*Math.sin(2*Math.PI*60*i/sr)*Math.exp(-t*7);
 sg.mix[i]=0.3*r*(0.5+0.5*Math.sin(i*0.0003))+0.2*Math.sin(2*Math.PI*80*i/sr)+0.1*Math.sin(2*Math.PI*1000*i/sr)}
const run=async(kind,pre,x)=>{const oc=new OfflineAudioContext(2,n,sr);await wlLoad(oc);const b=oc.createBuffer(2,n,sr);b.copyToChannel(x,0);b.copyToChannel(x,1);const src=oc.createBufferSource();src.buffer=b;const X=mkFxNode(oc,kind);X.set(pre);src.connect(X.in);X.out.connect(oc.destination);src.start(0);
await Promise.all((oc._pre||[]).map(f=>f()));const y=(await oc.startRendering()).getChannelData(0);let r=0,rx=0;for(let i=sr;i<n;i++){r+=y[i]*y[i];rx+=x[i]*x[i]}return 10*Math.log10(r/(n-sr)+1e-20)-10*Math.log10(rx/(n-sr))};
const o={ott:{},mband:{}};for(const [t,k2] of [['ott','ott'],['mband','mband']]){for(const k of Object.keys(FXPRE[t])){if(k.startsWith('_'))continue;const p=mkFx(t).p;Object.assign(p,FXPRE[t][k][1]);o[t][k]=await run(t,p,/drum|kick|snare|hat/i.test(k)?sg.drum:sg.mix)}}
return {o,old:FXLV}})();0"""
with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']); pg = b.new_page()
    pg.add_init_script("localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1}))")
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(body=SRC, content_type='text/html') if r.request.url.endswith('/') else r.fulfill(status=404, body='')))
    pg.goto('https://app.test/'); pg.wait_for_function('() => window.AudioLab && window.AudioLab.version', timeout=90000); pg.wait_for_timeout(2000)
    pg.evaluate('c=>AudioLab.run(c)', JS); pg.wait_for_function('() => window.__lv && window.__lv.then', timeout=5000)
    R = pg.evaluate('()=>window.__lv'); b.close()
KEEP = {'ott': {'air', 'gentle'}}; FIRST = {'ott': 'classic', 'mband': 'glue'}
new = {}
for t in ('ott', 'mband'):
    for k, d in R['o'][t].items():
        old = R['old'].get(t, {}).get(k, 0.0)
        if k in KEEP.get(t, ()): tr = old
        elif FIRST[t] == k and abs(d) <= 6 and not old: continue
        elif abs(d) <= 1.0: tr = old
        else: tr = old - round(d * 2) / 2
        if abs(tr) >= .25: new.setdefault(t, {})[k] = tr
worst = {t: max(abs(d) for k, d in R['o'][t].items()) for t in R['o']}
print('worst level change now', worst, 'old trims', {t: len(v) for t, v in R['old'].items() if t in ('ott', 'mband')}, 'new', {t: len(v) for t, v in new.items()})
if '--write' in sys.argv:
    L = SRC.split('\n'); i = next(j for j, l in enumerate(L) if l.startswith('FXLV={')); cur = json.loads(L[i][5:].rstrip(';'))
    for t in ('ott', 'mband'): cur[t] = new.get(t, {})
    L[i] = 'FXLV=' + json.dumps(cur, separators=(',', ':')) + ';'; open(P, 'w', encoding='utf-8').write('\n'.join(L)); print('written')
