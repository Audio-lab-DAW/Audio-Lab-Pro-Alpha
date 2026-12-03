# for: task SND-17b
"""Task SND-17b: FM6, the six-operator FM instrument. python3 tools/ui-tests/taskSND_17b.py [index.html] [--hash]"""
import sys, os, json, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../test-songs')); from alsong import alsong
from playwright.sync_api import sync_playwright
args = sys.argv[1:]
SRC = open(next((a for a in args if a.endswith('.html')), os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../index.html')), encoding='utf-8').read()
N = [0, 0]; FAIL = []
def ok(c, m, info=''):
    N[0] += 1
    if c: N[1] += 1; print('ok   ', m, info)
    else: FAIL.append(m); print('FAIL ', m, info)
JS = """async(o)=>{const sr=48000,_ps=pvSend;pvSend=(st,m)=>_ps(st,m&&m.P?{...m,sw:1}:m);
 const t=mkTrack('inst','fm6','T','#8af'),I=t.inst;Object.assign(I,fm6Params(o.pre||'init'));I.space=0;for(const k in(o.set||{}))I[k]=o.set[k];I.quality=o.hq?'clean':'classic';
 const oc=new OfflineAudioContext(2,sr,sr);await wlLoad(oc);const ch={triv:1,dest:oc.destination};
 fm6Play(oc,I,ch,o.note||60,0,o.dur||.7,o.vel||1,0,1);const r=await oc.startRendering();pvSend=_ps;const y=r.getChannelData(0),z=r.getChannelData(1);
 let h=0,fin=true,rms=0,pk=0,rz=0;for(let i=0;i<y.length;i++){if(!isFinite(y[i])||!isFinite(z[i]))fin=false;rms+=y[i]*y[i];rz+=z[i]*z[i];pk=Math.max(pk,Math.abs(y[i]),Math.abs(z[i]));h=(Math.imul(h^Math.round(y[i]*1e6),16777619))>>>0}
 const f0=440*Math.pow(2,((o.note||60)-69)/12),M=16384,x=new Float64Array(M);for(let i=0;i<M;i++)x[i]=y[8000+i]*(.5-.5*Math.cos(2*Math.PI*i/M));
 let tot=0,off=0;for(let k=1;k<M/2;k+=4){const w=2*Math.PI*k/M,c=2*Math.cos(w);let s1=0,s2=0;for(let i=0;i<M;i++){const s=x[i]+c*s1-s2;s2=s1;s1=s}const pw=s1*s1+s2*s2-c*s1*s2,fr=k*sr/M,hr=fr/f0,d=Math.abs(hr-Math.round(hr))*f0;tot+=pw;if(d>60)off+=pw}
 let late=0;for(let i=Math.floor(sr*.9);i<sr;i++)late+=y[i]*y[i];
 return{fin,rms:Math.sqrt(rms/y.length),rmsR:Math.sqrt(rz/y.length),pk,hash:h,alias:off/Math.max(tot,1e-12),late:Math.sqrt(late/(sr*.1))}}"""
with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']); pg = b.new_page(viewport={'width': 1400, 'height': 900}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(status=200, content_type='text/html', body=SRC) if r.request.url.endswith('.html') else r.fulfill(status=404, body='')))
    pg.add_init_script("localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1}))")
    pg.goto('https://app.test/index.html'); pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version", timeout=120000); pg.wait_for_timeout(2000)
    def run(**o):
        pg.evaluate("()=>{window.__r=null}")
        pg.evaluate("c=>AudioLab.run(c)", "(%s)(%s).then(r=>{window.__r=JSON.stringify(r)}).catch(e=>{window.__r=JSON.stringify({err:String(e)})})" % (JS, json.dumps(o)))
        pg.wait_for_function("()=>window.__r", timeout=300000); return json.loads(pg.evaluate("()=>window.__r"))
    pres = pg.evaluate("()=>AudioLab.run('Object.keys(FM6PRE)')")
    ok(len(pres) >= 15, 'the instrument has its presets', pres)
    res = {}
    for k in pres:
        a = run(pre=k, note=60 if k not in ('fmbass', 'slap') else 48); res[k] = a
        ok('err' not in a and a['fin'] and .02 < a['rms'] < .45 and a['pk'] < 1.0, 'preset %s sounds, finite, sensible level' % k, (round(a.get('rms', 0), 4), round(a.get('pk', 0), 3)))
    if '--hash' in args:
        print(json.dumps({k: [round(v['rms'], 5), v['hash']] for k, v in res.items()})); b.close(); sys.exit(0)
    d = run(pre='init'); ok(d['alias'] < 1e-6, 'Init is a clean sine (nothing off the harmonics)', d['alias'])
    e = run(pre='init', set={'l2': 60}); ok(e['hash'] != d['hash'] and e['fin'], 'raising Operator 2 changes the sound (FM starts)')
    alg = {a: run(pre='init', set={'alg': a, 'l1': 80, 'l2': 70, 'l3': 70, 'l4': 60, 'l5': 50, 'l6': 40, 'r2': 2, 'r3': 3, 'r4': 1.5, 'r5': 2.5, 'r6': 1}) for a in range(8)}
    ok(len({v['hash'] for v in alg.values()}) == 8 and all(v['fin'] for v in alg.values()), 'the eight algorithms sound different and stay finite')
    f = run(pre='init', set={'alg': 5, 'l1': 0, 'l6': 70, 'fb': 80}); g = run(pre='init', set={'alg': 5, 'l1': 0, 'l6': 70, 'fb': 0})
    ok(f['fin'] and f['hash'] != g['hash'] and f['rms'] > .01, 'Feedback on Operator 6 changes the sound and stays stable', (f['rms'], g['rms']))
    og = run(pre='organ', dur=1.5); ok(og['late'] > .02 and res['bell']['late'] < og['late'], 'a held organ note keeps sounding, the bell dies away', (og['late'], res['bell']['late']))
    ok(abs(res['ep']['rms'] - res['ep']['rmsR']) / res['ep']['rms'] > .01, 'the stereo width puts different signals left and right', (res['ep']['rms'], res['ep']['rmsR']))
    HP = {'alg': 0, 'l1': 100, 'l2': 70, 'ei': 0, 'sus': 1, 'att': .005}
    a0 = run(pre='init', set=HP, note=100); a1 = run(pre='init', set=HP, note=100, hq=1)
    ok(a1['fin'] and a1['hash'] != a0['hash'] and abs(20 * math.log10(a1['rms'] / a0['rms'])) < 6, 'Hi-Fi keeps the level within 6 dB', (a0['rms'], a1['rms']))
    ok(a1['alias'] < a0['alias'] * .95, 'Hi-Fi aliases less at a high note with high levels', (a0['alias'], a1['alias']))
    v1 = run(pre='ep', vel=1); v2 = run(pre='ep', vel=.3); ok(v1['rms'] > v2['rms'] * 1.5, 'a softer key is quieter', (v1['rms'], v2['rms']))
    # the device in the panel
    pg.evaluate('r => AudioLab.build(r)', {'tracks': [{'name': 'F', 'preset': 'fm6', 'clips': []}]}); pg.wait_for_timeout(500)
    r = json.loads(pg.evaluate("()=>AudioLab.run(\"JSON.stringify({cv:!!fxin.querySelector('canvas[data-k=fm6_main]'),tabs:fxin.querySelectorAll('[data-f6b]').length,kn:fxin.querySelectorAll('.kn').length,dev:!!fxin.querySelector('.dev.idev.dvf')})\")"))
    ok(r['dev'] and r['cv'] and r['tabs'] == 5 and r['kn'] == 6, 'the device shows the picture, five tabs and six knobs', r)
    ok(not errs, 'no page errors', errs); b.close()
print('%d of %d' % (N[1], N[0])); sys.exit(0 if N[1] == N[0] else 1)
