#!/usr/bin/env python3
# for: task SND-11
"""Task SND-11 (lane L): Venom modulation: 16 matrix slots, Env 3 and 4, Env 1 as a source, MSEG, audio-rate FM between the oscillators.
python3 tools/ui-tests/taskSND_11.py [index.html]   (prints the fingerprints; PIN = the render of a patch with the old 8 slots, from v0.516)"""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../test-songs')); from alsong import alsong
from playwright.sync_api import sync_playwright
A = [a for a in sys.argv[1:] if not a.startswith('--')]
NEW = A[0] if A else os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../index.html')
PIN = {'old8': 3525496250}
N = [0, 0]; FAIL = []
def ok(c, m, info=''):
    N[0] += 1
    if c: N[1] += 1; print('ok   ', m, info)
    else: FAIL.append(m); print('FAIL ', m, info)
JS = """async()=>{const sr=44100,out={};
const rend=async(ov,note,len)=>{const I={preset:'venom',...vnParams({}),...ov};const oc=new OfflineAudioContext(2,Math.round(sr*len),sr);await wlLoad(oc);PVCH=null;vnPlay(oc,I,oc.destination,note,0,len-.3,.9);const r=await oc.startRendering();return[r.getChannelData(0).slice(),r.getChannelData(1).slice()]};
const rms=(x,a,b)=>{let s=0;a=Math.floor(a*sr);b=Math.floor(b*sr);for(let i=a;i<b;i++)s+=x[i]*x[i];return Math.sqrt(s/(b-a))};
const db=x=>20*Math.log10(Math.max(1e-9,x));
const fp=x=>{let h=2166136261>>>0;const u=new Uint32Array(new Float32Array(x).buffer);for(let i=0;i<u.length;i++)h=(Math.imul(h^u[i],16777619))>>>0;return h};
const fin=a=>a[0].every(Number.isFinite)&&a[1].every(Number.isFinite);
const base={aw:0,ap:.4,aun:3,aud:.3,bl:0,al:.8,fo:1,ft:0,fc:900,fr:.3,dt:0,s1:1,a1:.003,vol:.5,cm:0,mono:0,ms:[1,0,0,0,0,0,0,0],mt:[1,0,0,0,0,0,0,0],ma:[.4,0,0,0,0,0,0,0]};
const z16=()=>[0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0];
const r0=await rend(base,45,1.4);out.old8={fp:fp(r0[0]),fin:fin(r0),rms:db(rms(r0[0],.2,1))};
const slot=(i,s,t,a,ov)=>{const ms=z16(),mt=z16(),ma=z16();ms[i]=s;mt[i]=t;ma[i]=a;return{...base,ms,mt,ma,...ov}};
const none=await rend(slot(0,0,0,0),45,1.4);out.none={fp:fp(none[0])};
const e3=await rend(slot(8,11,1,.8,{d3:.25,s3:0}),45,1.4);out.e3={fin:fin(e3),d:fp(e3[0])!==out.none.fp,rms:db(rms(e3[0],.05,.3))};
const e4=await rend(slot(15,12,1,.8,{d4:.25,s4:0}),45,1.4);out.e4={fin:fin(e4),d:fp(e4[0])!==out.none.fp,rms:db(rms(e4[0],.05,.3))};
const e1=await rend(slot(9,10,1,.6,{a1:.4}),45,1.4);out.e1={fin:fin(e1),d:fp(e1[0])!==out.none.fp};
const mg=await rend(slot(10,13,1,.8,{mgt:.5,mg:[0,0,0,.1,1,0,1,0,0]}),45,1.6);out.mg={fin:fin(mg),d:fp(mg[0])!==out.none.fp};
const mgA=await rend(slot(10,13,1,.8,{mgt:.4,mg:[0,0,0,.1,1,0,1,0,0],mgl:0}),45,1.6),mgB=await rend(slot(10,13,1,.8,{mgt:.4,mg:[0,0,0,.1,1,0,1,0,0],mgl:1}),45,1.6);
/* after the length the one-shot sits at its last value, the loop sweeps again: the late part differs */
let md=0;for(let i=Math.floor(1*sr);i<Math.floor(1.3*sr);i++)md=Math.max(md,Math.abs(mgA[0][i]-mgB[0][i]));out.mgl={d:md};
const fa=await rend({...base,ms:z16(),mt:z16(),ma:z16(),bl:.6,bw:3,fma:.5},45,1.4),f0=await rend({...base,ms:z16(),mt:z16(),ma:z16(),bl:.6,bw:3},45,1.4);out.fma={fin:fin(fa),d:fp(fa[0])!==fp(f0[0]),rms:db(rms(fa[0],.2,1))-db(rms(f0[0],.2,1))};
const fb=await rend({...base,ms:z16(),mt:z16(),ma:z16(),bl:.6,bw:3,fmb:.5},45,1.4);out.fmb={fin:fin(fb),d:fp(fb[0])!==fp(f0[0])};
const fm=await rend(slot(0,3,19,.7,{bl:.6,bw:3}),45,1.4);out.fmm={fin:fin(fm),d:fp(fm[0])!==fp(f0[0])};
return out}"""
def run(path):
    SRC = open(path, encoding='utf-8').read()
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--autoplay-policy=no-user-gesture-required"]); pg = b.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        pg.route('https://app.test/**', alsong(lambda r: r.fulfill(status=200, content_type='text/html', body=SRC) if r.request.url.endswith('.html') else r.fulfill(status=404, body='')))
        pg.add_init_script("localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1}))")
        pg.goto('https://app.test/index.html'); pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version", timeout=120000); pg.wait_for_timeout(1500)
        pg.evaluate("c=>AudioLab.run(c)", "(" + JS + ")().then(r=>{window.__r=JSON.stringify(r)}).catch(e=>{window.__r=JSON.stringify({err:String(e)})})"); pg.wait_for_function("()=>window.__r", timeout=300000)
        R = json.loads(pg.evaluate("()=>window.__r")); b.close(); return R, errs
R, errs = run(NEW); print(json.dumps(R)[:1500])
ok('err' not in R, 'ran', R.get('err', ''))
if 'err' not in R:
    if PIN['old8']: ok(R['old8']['fp'] == PIN['old8'], 'a patch with the old 8 slots renders bit for bit as before (pin)', str(R['old8']['fp']))
    ok(R['old8']['fin'], 'old-style patch is finite')
    ok(R['e3']['fin'] and R['e3']['d'], 'Env 3 to Cutoff (slot 9) changes the sound')
    ok(R['e4']['fin'] and R['e4']['d'], 'Env 4 to Cutoff (slot 16) changes the sound')
    ok(R['e1']['fin'] and R['e1']['d'], 'Env 1 as a source changes the sound')
    ok(R['mg']['fin'] and R['mg']['d'], 'MSEG to Cutoff changes the sound')
    ok(R['mgl']['d'] > .01, 'MSEG loop keeps sweeping after its length, the one shot does not', '%.3f' % R['mgl']['d'])
    ok(R['fma']['fin'] and R['fma']['d'] and abs(R['fma']['rms']) < 12, 'FM from B into A changes the sound, level stays sane', '%.1f dB' % R['fma']['rms'])
    ok(R['fmb']['fin'] and R['fmb']['d'], 'FM from A into B changes the sound')
    ok(R['fmm']['fin'] and R['fmm']['d'], 'the A FM target (Env 2 to A FM) works')
ok(not errs, 'no page errors', str(errs[:2]))
print('%d/%d' % (N[1], N[0])); sys.exit(0 if not FAIL else 1)
