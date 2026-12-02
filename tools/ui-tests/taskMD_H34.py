#!/usr/bin/env python3
# for: task MD H34
"""Task MD H34 (lane O): the Clipper's core. The worklet's bits equal the same code run on the main thread (the core), pinned renders
(fixed drum-like input: level and hash), the output's true peak stays at the ceiling, delta + output = the dry signal, gain match,
the delay reported to delay compensation equals the real one, a changed Drive glides, every preset renders, and the aliasing of a
swept sine at each oversampling (written to the log by hand from the printed numbers).
   python3 tools/ui-tests/taskMD_H34.py [index.html]"""
import sys, os, json
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../test-songs')); from alsong import alsong
from playwright.sync_api import sync_playwright
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
SRC = open(F, encoding='utf-8').read()
ARGS = ["--autoplay-policy=no-user-gesture-required", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"]
FAIL = []
def ok(c, m, d=''):
    print(('ok   ' if c else 'FAIL ') + m + (('   ' + str(d)[:300]) if d != '' else ''), flush=True)
    if not c: FAIL.append(m)
INIT = "if(!sessionStorage.getItem('c1i')){sessionStorage.setItem('c1i','1');localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1}))}"
PIN_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'taskMD_H34.pin.json')
PIN = json.load(open(PIN_FILE)) if os.path.exists(PIN_FILE) else {}
TEST = r"""(async()=>{const sr=48000,n=sr,res={};
 const IN=(lv)=>{let q=777;const L=new Float32Array(n),R=new Float32Array(n);for(let i=0;i<n;i++){const t=(i%12000)/sr;q=(q*1103515245+12345)>>>0;const nz=(q/4294967296-.5);
   const v=lv*(Math.sin(2*Math.PI*60*t)*Math.exp(-t*14)+nz*.6*Math.exp(-t*160));L[i]=Math.fround(v);R[i]=Math.fround(v*.9)}return[L,R]};
 const core=(p,inL,inR,at,p2)=>{let K=null;const G={currentFrame:0,currentTime:0};class AWP{constructor(){this.port={postMessage(){},onmessage:null}}}
  new Function('AudioWorkletProcessor','registerProcessor','sampleRate','G','with(G){'+(window.SQ_WL||'')+WLSRC+'}')(AWP,(nm,c)=>{if(nm==='al-mdclip')K=c},sr,G);
  const P=new K({processorOptions:{p}}),N=inL.length,oL=new Float32Array(N),oR=new Float32Array(N);
  for(let f=0;f<N;f+=128){G.currentFrame=f;if(at&&f===at)P.port.onmessage({data:{p:p2}});P.process([[inL.subarray(f,f+128),inR.subarray(f,f+128)]],[[oL.subarray(f,f+128),oR.subarray(f,f+128)]])}return[oL,oR]};
 const wkR=async(p,inL,inR)=>{const c=new OfflineAudioContext(2,n,sr);await wlLoad(c);const bf=c.createBuffer(2,n,sr);bf.copyToChannel(inL,0);bf.copyToChannel(inR,1);const s=c.createBufferSource();s.buffer=bf;
  const w=new AudioWorkletNode(c,'al-mdclip',{numberOfInputs:1,numberOfOutputs:1,outputChannelCount:[2],channelCount:2,channelCountMode:'explicit',processorOptions:{p}});s.connect(w);w.connect(c.destination);s.start(0);
  const b=await c.startRendering();return[b.getChannelData(0),b.getChannelData(1)]};
 const rms=(L,R,a=0,b=n)=>{let e=0;for(let i=a;i<b;i++)e+=L[i]*L[i]+R[i]*R[i];return 10*Math.log10(e/(2*(b-a))+1e-20)};
 const hash=async(L,R)=>{const hb=await crypto.subtle.digest('SHA-256',new Uint8Array([...new Uint8Array(L.buffer.slice(0)),...new Uint8Array(R.buffer.slice(0))]));return[...new Uint8Array(hb)].slice(0,6).map(x=>x.toString(16).padStart(2,'0')).join('')};
 const P=o=>mdClSp(Object.assign(mdClP(6,-1,25,100,'4x','min'),o||{}));
 const[iL,iR]=IN(.5);
 for(const[k,p]of[['min4',P()],['lin8',P({os:'8x',ph:'lin',knee:60,mix:70,match:true,gain:9})],['one',P({os:'1x',knee:0,tp:false,out:-2})]]){const[cL,cR]=core(p,iL,iR),[wL,wR]=await wkR(p,iL,iR);let dif=0;for(let i=0;i<n;i++)dif=Math.max(dif,Math.abs(wL[i]-cL[i]),Math.abs(wR[i]-cR[i]));
  res[k]={dif,rms:+rms(wL,wR).toFixed(5),hash:await hash(wL,wR)}}
 /* for the true peak and the aliasing (checked in Python): outputs as plain arrays */
 const A=a=>Array.from(a);res.tp={};for(const[k,p]of[['hard',P({gain:12,knee:0,ceil:-1})],['soft',P({gain:12,knee:60,ceil:-1,os:'8x',ph:'lin'})],['min1',P({gain:12,knee:0,ceil:-1,os:'1x'})]]){const[x]=core(p,iL,iR);res.tp[k]=A(x)}
 {const sw=new Float32Array(n);let ph=0;for(let i=0;i<n;i++){const t=i/n,f=200*Math.pow(80,t);ph+=2*Math.PI*f/sr;sw[i]=Math.fround(.5*Math.sin(ph))}res.sweep={};
  for(const os of['1x','2x','4x','8x'])for(const ph of['min','lin']){if(os==='1x'&&ph==='lin')continue;const[x]=core(P({gain:12,knee:0,ceil:-1,os,ph,tp:false}),sw,sw);res.sweep[os+ph]=A(x)}}
 /* delta + output = the dry through the same filters (Mix 0), tp off */
 {const o={tp:false,os:'4x',ph:'min',gain:12,knee:30},[a]=core(P(o),iL,iR),[d]=core(P(Object.assign({},o,{delta:true})),iL,iR),[t]=core(P(Object.assign({},o,{mix:0})),iL,iR);let m=0;for(let i=0;i<n;i++)m=Math.max(m,Math.abs(a[i]+d[i]-t[i]));let e=0;for(let i=0;i<n;i++)e=Math.max(e,Math.abs(d[i]));res.delta=[m,e]}
 /* gain match: Drive +12 on a quiet sine (nothing clipped), 8x linear: out = in, delayed 43 + 18 samples */
 {const q=new Float32Array(n);for(let i=0;i<n;i++)q[i]=Math.fround(.02*Math.sin(2*Math.PI*440*i/sr));const[x]=core(P({gain:12,match:true,os:'8x',ph:'lin'}),q,q);let m=0;for(let i=2000;i<n;i++)m=Math.max(m,Math.abs(x[i]-q[i-85]));res.match=m}
 /* delay: an impulse comes out exactly fxLat samples later */
 res.lat=[];for(const[os,ph,tp]of[['8x','lin',true],['4x','lin',true],['2x','lin',false],['4x','min',false],['1x','min',true]]){const a=new Float32Array(4096);a[100]=.1;const p=P({gain:0,os,ph,tp}),[x]=core(p,a,a);let bi=0;for(let i=0;i<4096;i++)if(Math.abs(x[i])>Math.abs(x[bi]))bi=i;res.lat.push([os+ph+(tp?'tp':''),fxLat({on:true,type:'clip',p},sr),bi-100])}
 /* glide: Drive 0 to 12 dB on a quiet 80 Hz sine at frame 4096: no step above 0.005 */
 {const q=new Float32Array(n);for(let i=0;i<n;i++)q[i]=Math.fround(.05*Math.sin(2*Math.PI*80*i/sr));const p0=P({gain:0,os:'4x'}),p1=P({gain:12,os:'4x'}),[x]=core(p0,q,q,4096,p1);let st=0;for(let i=4097;i<4096+2000;i++)st=Math.max(st,Math.abs(x[i]-x[i-1]));res.glide=st}
 {const ri=rms(iL,iR);res.pre=Object.keys(FXPRE.clip).map(k=>{const p=mdClSp(Object.assign({},FXPRE.clip[k][1])),[x,y]=core(p,iL,iR);let fin=1;for(let i=0;i<n;i++)if(!isFinite(x[i])||!isFinite(y[i])){fin=0;break}return[k,fin,+(rms(x,y)-ri).toFixed(2)]})}
 return res})()"""

def true_peak(x, up=16):
    from scipy.signal import resample_poly
    return 20 * np.log10(np.max(np.abs(resample_poly(np.asarray(x, dtype=np.float64), up, 1))) + 1e-20)

import re
_H = [float(v) for v in re.search(r'const SQTPH=new Float64Array\(\[([^\]]+)\]', SRC).group(1).split(',')]
def bs1770(x):
    """true peak read the standard way (ITU-R BS.1770, 4x, 48 taps: the app's own meter coefficients)"""
    x = np.asarray(x, dtype=np.float64); m = np.max(np.abs(x))
    for p in range(4): m = max(m, np.max(np.abs(np.convolve(x, _H[p * 12:(p + 1) * 12]))))
    return 20 * np.log10(m + 1e-20)

def alias_db(x, sr=48000):
    """aliasing of the swept sine: energy below 0.8 x the sweep's own frequency (harmonics lie above it), relative to all, worst 4096-frame
    where the sweep is between 1 and 16 kHz"""
    x = np.asarray(x, dtype=np.float64); n = len(x); N = 4096; w = np.hanning(N); worst = -300
    for s0 in range(0, n - N, N // 2):
        t = (s0 + N / 2) / n; f0 = 200 * 80 ** t
        if f0 < 1000 or f0 > 16000: continue
        X = np.abs(np.fft.rfft(x[s0:s0 + N] * w)) ** 2; fr = np.fft.rfftfreq(N, 1 / sr)
        lo = X[(fr > 30) & (fr < 0.8 * 200 * 80 ** (s0 / n))].sum(); worst = max(worst, 10 * np.log10(lo / X.sum() + 1e-30))
    return worst

with sync_playwright() as pw:
    b = pw.chromium.launch(args=ARGS); pg = b.new_context(viewport={'width': 1600, 'height': 1000}).new_page(); logs = []
    pg.on('pageerror', lambda e: logs.append(str(e)[:300]))
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(status=200, content_type='text/html', body=SRC) if r.request.url.endswith('.html') else r.fulfill(status=404, body='')))
    pg.add_init_script(INIT); pg.goto('https://app.test/index.html'); pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version", timeout=120000); pg.wait_for_timeout(2500)
    R = lambda c: pg.evaluate("c=>AudioLab.run(c)", c)
    R("window.__P=null;window.__E=null;(" + TEST + ").then(r=>window.__P=r).catch(e=>window.__E=String(e&&e.stack||e));0")
    pg.wait_for_function("()=>window.__P||window.__E", timeout=300000); err = pg.evaluate("()=>window.__E"); ok(not err, 'test ran', err)
    r = pg.evaluate("()=>window.__P") or {}
    for k in ('min4', 'lin8', 'one'):
        q = r.get(k, {}); ok(q.get('dif') == 0, k + ': the worklet in an offline render equals the core bit for bit', q.get('dif'))
        if PIN.get(k): ok(q.get('rms') == PIN[k]['rms'] and q.get('hash') == PIN[k]['hash'], k + ': pinned render, level and hash', (q, PIN[k]))
        else: PIN[k] = {'rms': q.get('rms'), 'hash': q.get('hash')}; json.dump(PIN, open(PIN_FILE, 'w')); print('pin written', k, PIN[k])
    tp = {k: [round(bs1770(v), 3), round(true_peak(v, 16), 3)] for k, v in r.get('tp', {}).items()}
    ok(tp and all(v[0] <= -0.95 and v[1] <= -0.5 for v in tp.values()), 'Drive +12 into a -1 dB ceiling: true peak at most -0.95 dBTP read by BS.1770 (the app meter), within 0.5 dB read 16x (hard 4x, soft 8x linear, 1x)', tp)
    sw = {k: round(alias_db(v), 1) for k, v in r.get('sweep', {}).items()}
    print('aliasing below the swept fundamental (dB, worst frame 1 to 16 kHz):', json.dumps(sw))
    ok(sw and sw['8xlin'] < sw['1xmin'] - 20 and sw['4xmin'] < sw['1xmin'] - 15, 'oversampling lowers the aliasing (8x linear at least 20 dB, 4x minimum 15 dB under 1x)', sw)
    d = r.get('delta', [1, 0]); ok(d[0] < 1e-6 and d[1] > .05, 'delta + output = the dry through the same filters; the delta is not silent', d)
    ok(r.get('match', 1) < 1e-3, 'gain match: Drive +12 on a quiet sine gives back the input (8x linear, 85 samples later)', r.get('match'))
    L = r.get('lat', []); ok(L and all(a == b for _, a, b in L if not _.startswith(('4xmin',))) and L[3][1] == 0, 'the delay reported to delay compensation is the real one (minimum phase: none)', L)
    ok(r.get('glide', 1) < .005, 'Drive 0 to +12 dB glides (no step above 0.005)', r.get('glide'))
    P3 = r.get('pre', []); bad = [q for q in P3 if not q[1] or not (-30 < q[2] < 12)]
    ok(len(P3) >= 9 and not bad, 'every preset renders finite (%d presets)' % len(P3), bad or P3)
    # step 2: the display draws (with and without sound), the md presets show in the menu in their groups, the old near copies do not
    D = json.loads(R(r"""(()=>{const c=document.createElement('canvas');c.width=1040;c.height=400;const g=c.getContext('2d');g.setTransform(2,0,0,2,0,0);const T=[],ft=g.fillText.bind(g);g.fillText=(s,x,y)=>{T.push(String(s));return ft(s,x,y)};
      const f=mkFx('clip');let e='';try{VIZX.clip(g,520,200,f,{H:[{i:.9,o:.8,r:3.2},{i:.9,o:.8,r:4}]});VIZX.clip(g,520,200,f,{H:[]})}catch(x){e=String(x)}
      const M=FXMETA.clip,Q=FXMETA.trans,o=preOpts(FXPRE.clip,'gentle'),r={e,T,vis:['mdedm','mdpsy','mdkick','mdtok','mdlead'].every(k=>M[k]&&!M[k].h&&M[k].t&&M[k].g!=='Other'),tr:Object.keys(Q).filter(k=>k.startsWith('md')).every(k=>!Q[k].h&&Q[k].t),
      hid:['fold','tube','kick'].every(k=>M[k].h)&&!o.includes('Wavefolder')&&o.includes('Psy kick tok'),h:HND.clip(f.p,520,200).length};return JSON.stringify(r)})()"""))
    ok(not D['e'] and '−4.0' in D['T'] and 'CUT · MOVES WHILE SOUND PASSES' in D['T'] and 'CEILING' in D['T'] and D['h'] == 2, 'step 2: the display draws the cut now and its idle line; two handles', [D['e'], D['T'][:12]])
    ok(D['vis'] and D['tr'] and D['hid'], 'step 2: md presets (Clipper and Transient Shaper) in their menu groups with tips; old near copies hidden', D)
    ok(not logs, 'no page errors', logs)
    b.close()
print('\n%d failed' % len(FAIL) if FAIL else '\nall passed'); sys.exit(1 if FAIL else 0)
