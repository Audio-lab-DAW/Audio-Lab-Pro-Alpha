# for: task SND-17a
"""Task SND-17a: Vector FM and Orbit Feedback knob and Hi-Fi 2x pair. python3 tools/ui-tests/taskSND_17a.py [index.html] [--hash]"""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../test-songs')); from alsong import alsong
from playwright.sync_api import sync_playwright
args = sys.argv[1:]
SRC = open(next((a for a in args if a.endswith('.html')), os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../index.html')), encoding='utf-8').read()
PIN0 = {'vfm': 0.20326748, 'orb': 0.21045707}  # level of the render with Feedback 0 and Hi-Fi off, taken before this step
N = [0, 0]; FAIL = []
def ok(c, m, info=''):
    N[0] += 1
    if c: N[1] += 1; print('ok   ', m, info)
    else: FAIL.append(m); print('FAIL ', m, info)
JS = """async(eng,fb,hq,p)=>{const sr=48000,E={vfm:{P:VFMP,X:VFMS,play:vfmPlay},orb:{P:ORBP,X:ORBS,play:orbPlay}}[eng];
 const _ps=pvSend;pvSend=(st,m)=>_ps(st,m&&m.P?{...m,sw:1}:m);
 const t=mkTrack('inst',eng,'T','#8af'),I=t.inst;I.space=0;I.ft='';I.rat=1;I.rn=1;I.idx=p.idx;I.seed=3;if(fb)I.fb=fb;I.quality=hq?'clean':'classic';I.ei=0;I.spd=0;I.att=.005;I.sus=1;
 const oc=new OfflineAudioContext(1,sr,sr);await wlLoad(oc);const ch={triv:1,dest:oc.destination};
 E.play(oc,I,ch,p.note,0,.9,1,0,1);const r=await oc.startRendering();pvSend=_ps;const y=r.getChannelData(0);
 let h=0,fin=true,rms=0;for(let i=0;i<y.length;i++){if(!isFinite(y[i]))fin=false;rms+=y[i]*y[i];h=(Math.imul(h^Math.round(y[i]*1e6),16777619))>>>0}
 /* energy away from the harmonics of the played note: aliasing */
 const f0=440*Math.pow(2,(p.note-69)/12),N=16384,x=new Float64Array(N);for(let i=0;i<N;i++)x[i]=y[8000+i]*(.5-.5*Math.cos(2*Math.PI*i/N));
 let tot=0,off=0;for(let k=1;k<N/2;k++){let re=0,im=0;/* naive DFT is too slow: use a Goertzel on a 2 Hz grid every 8th bin */if(k%4)continue;const w=2*Math.PI*k/N,c=2*Math.cos(w);let s1=0,s2=0;for(let i=0;i<N;i++){const s=x[i]+c*s1-s2;s2=s1;s1=s}const pw=s1*s1+s2*s2-c*s1*s2;const fr=k*sr/N,hr=fr/f0,d=Math.abs(hr-Math.round(hr))*f0;tot+=pw;if(d>60)off+=pw}
 return{fin,rms:Math.sqrt(rms/y.length),hash:h,alias:off/Math.max(tot,1e-12)}}"""
with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']); pg = b.new_page(viewport={'width': 1200, 'height': 800}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(status=200, content_type='text/html', body=SRC) if r.request.url.endswith('.html') else r.fulfill(status=404, body='')))
    pg.add_init_script("localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1}))")
    pg.goto('https://app.test/index.html'); pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version", timeout=120000); pg.wait_for_timeout(2000)
    def run(e, fb, hq, idx=10, note=100):
        pg.evaluate("()=>{window.__r=null}")
        pg.evaluate("c=>AudioLab.run(c)", "(%s)(%s,%s,%s,%s).then(r=>{window.__r=JSON.stringify(r)}).catch(e=>{window.__r=JSON.stringify({err:String(e)})})" % (JS, json.dumps(e), fb, hq, json.dumps({'idx': idx, 'note': note})))
        pg.wait_for_function("()=>window.__r", timeout=300000); return json.loads(pg.evaluate("()=>window.__r"))
    for e in ('vfm', 'orb'):
        a = run(e, 0, 0); print(e, 'plain', a)
        if '--hash' in args: continue
        ok('err' not in a and a['fin'] and a['rms'] > .01, e + ': plain note sounds', a)
        ok(abs(a['rms'] / PIN0[e] - 1) < 2e-4, e + ': Feedback 0 and Hi-Fi off sounds as before this step (level; renders vary a little between runs)', a['rms'])
        f = run(e, 60, 0); ok(f['fin'] and f['hash'] != a['hash'] and f['rms'] > .01, e + ': Feedback changes the sound and stays stable', f)
        h = run(e, 0, 1); ok(h['fin'] and h['hash'] != a['hash'] and abs(20 * __import__('math').log10(h['rms'] / a['rms'])) < 6, e + ': Hi-Fi keeps the level within 6 dB (the aliased part goes)', (h['rms'], a['rms']))
        ok(h['alias'] < a['alias'] * .95, e + ': Hi-Fi aliases less at high index', (a['alias'], h['alias']))
    ok(not errs, 'no page errors', errs); b.close()
if '--hash' not in args: print('%d of %d' % (N[1], N[0])); sys.exit(0 if N[1] == N[0] else 1)
