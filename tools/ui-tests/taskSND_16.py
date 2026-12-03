# for: task SND-16a
"""Task SND-16a (lane L): Saturate (new device) and Drive on the same worklet core.
Checks: every model's antiderivative matches its curve; the bands add back flat; ADAA and 2x give less aliasing than the plain shaper; Drive keeps the old level
(within 1 dB); the DC blocker holds under bias; every model is finite and bounded; the worklet equals the main-thread core; both devices open as cards and survive a save.
  python3 tools/ui-tests/taskSND_16.py [index.html]"""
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
INIT = "if(!sessionStorage.getItem('snd16')){sessionStorage.setItem('snd16','1');localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1}))}"
with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']); pg = b.new_page(viewport={'width': 1600, 'height': 1000}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.on('console', lambda m: errs.append('console: ' + m.text[:300]) if m.type == 'error' and 'fetching the script' not in m.text and 'Failed to load resource' not in m.text else None)
    pg.add_init_script(INIT)
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(body=SRC, content_type='text/html') if r.request.url.endswith('/') else r.fulfill(status=404, body='')))
    pg.goto('https://app.test/'); pg.wait_for_function('() => window.AudioLab && window.AudioLab.version', timeout=90000); pg.wait_for_timeout(2500)
    R = lambda c: pg.evaluate('c => AudioLab.run(c)', c); J = lambda c: json.loads(R('JSON.stringify(' + c + ')'))
    ok(tuple(map(int, R('VERSION').split('.'))) >= (0, 535), 'version 0.535 or later', R('VERSION'))
    ok(J("!!FXDEF.sat&&FXDEF.drive.p.tone[2]===20000&&FXDEF.drive.p.bias[2]===0&&mkFx('drive').p.tone===20000&&FXCAT.find(x=>x[0]==='Colour & distortion')[1].includes('sat')&&SNDS_MODELS.length===10"), 'Saturate exists in Colour & distortion with ten models; Drive has Tone and Bias')
    # antiderivatives
    ad = J("""(()=>{const C=SNDS_C,r=[];for(let m=0;m<10;m++){let worst=0,jump=0;for(let k=0;k<400;k++){const x=-6+k*12/399+.0123,h=1e-5,d=(C.FN[m][1](x+h)-C.FN[m][1](x-h))/(2*h),f=C.FN[m][0](x);
        if(m===8){const q=((x+1)%2+2)%2;if(Math.abs(q-1)<1e-3||Math.abs(q)<1e-3||Math.abs(q-2)<1e-3)continue}
        if(m===2||m===7||m===6){if(Math.abs(Math.abs(x)-1)<1e-3)continue}
        worst=Math.max(worst,Math.abs(d-f))}r.push(worst)}return r})()""")
    ok(max(ad) < 2e-4, 'every model: the antiderivative is the integral of its curve (worst gap %.1e)' % max(ad), ad)
    R("""window.__run=(o,inp,n,sr)=>{sr=sr||48000;const E=new (SNDS_C.Engine)(sr),P={};for(const d of SNDS_D)P[d[0]]=[d[1]];for(const q in o)P[q]=[o[q]];const L=new Float32Array(n),Rr=new Float32Array(n);for(let i=0;i<n;i++){L[i]=inp(i);Rr[i]=L[i]}
      const oL=new Float32Array(n),oR=new Float32Array(n);for(let i=0;i<n;i+=128){const m=Math.min(128,n-i);E.block(L.subarray(i,i+m),Rr.subarray(i,i+m),oL.subarray(i,i+m),oR.subarray(i,i+m),m,P)}return oL};0""")
    R("""window.__rms=(a,s,e)=>{let t=0;for(let i=s;i<e;i++)t+=a[i]*a[i];return Math.sqrt(t/(e-s))};0""")
    # flat split
    fl = J("""(()=>{const r=[];for(const f of [60,300,1000,4000,12000]){const n=48000,o=__run({nb:3,mix:0,hq:0},i=>.5*Math.sin(2*Math.PI*f*i/48000),n);r.push(20*Math.log10(__rms(o,24000,48000)/(.5/Math.SQRT2)))}return r})()""")
    ok(max(abs(x) for x in fl) < .15, 'three bands add back flat (mix 0, 60 Hz to 12 kHz, worst %.3f dB)' % max(abs(x) for x in fl), fl)
    # aliasing: a 3 kHz sine, energy that is not a harmonic
    al = J("""(()=>{const n=16384,f0=3137,sr=48000,k0=Math.round(f0*n/sr);const spec=o=>{const re=new Float64Array(n/2),im=new Float64Array(n/2);let tot=0,al=0;for(let k=1;k<n/2;k++){let a=0,b=0;const w=-2*Math.PI*k/n;for(let i=0;i<n;i+=1){}}return 0};
      const dft=(x)=>{const N=x.length,out=new Float64Array(N/2);const re=new Float64Array(N),im=new Float64Array(N);for(let i=0;i<N;i++){re[i]=x[i]*(.5-.5*Math.cos(2*Math.PI*i/N))}
        let j=0;for(let i=1;i<N;i++){let bit=N>>1;for(;j&bit;bit>>=1)j^=bit;j^=bit;if(i<j){const t=re[i];re[i]=re[j];re[j]=t}}
        for(let len=2;len<=N;len<<=1){const ang=-2*Math.PI/len;for(let i=0;i<N;i+=len)for(let k=0;k<len/2;k++){const wr=Math.cos(ang*k),wi=Math.sin(ang*k),a=i+k,b=i+k+len/2,xr=re[b]*wr-im[b]*wi,xi=re[b]*wi+im[b]*wr;re[b]=re[a]-xr;im[b]=im[a]-xi;re[a]+=xr;im[a]+=xi}}
        for(let k=0;k<N/2;k++)out[k]=re[k]*re[k]+im[k]*im[k];return out};
      const aliasDb=y=>{const p=dft(y.subarray(8192)),Nn=8192*2/2;const bins=p.length;let tot=0,al=0;const kb=f=>f*(2*bins)/sr;const hb=[];for(let h=1;h*f0<sr/2;h++)hb.push(kb(h*f0));for(let k=2;k<bins;k++){tot+=p[k];if(k*sr/(2*bins)>20000)continue;let near=false;for(const c of hb)if(Math.abs(k-c)<4){near=true;break}
        if(!near)al+=p[k]}return 10*Math.log10(al/tot)};
      const sig=i=>.8*Math.sin(2*Math.PI*f0*i/sr);const naive=new Float32Array(n);for(let i=0;i<n;i++)naive[i]=SNDS_C.shape(0,(.05+1.5*40)*sig(i))*SNDS_C.norm(0,.05+1.5*40);
      const lite=__run({nb:1,d1:40,m1:0,hq:0,mix:1},sig,n),hi=__run({nb:1,d1:40,m1:0,hq:1,mix:1},sig,n);return{naive:aliasDb(naive),lite:aliasDb(lite),hi:aliasDb(hi)}})()""")
    ok(al['lite'] < al['naive'] - 6 and al['hi'] < al['lite'] - 3, 'aliasing, 3.1 kHz sine into Tube drive 40: plain %.1f dB, ADAA %.1f dB, ADAA at 2x (Hi-Fi) %.1f dB' % (al['naive'], al['lite'], al['hi']), al)
    # Drive level against the old law
    lv = J("""(()=>{const r=[];for(const d of [10,30,60,100]){const n=48000,sig=i=>.3*Math.sin(2*Math.PI*220*i/48000)+.2*Math.sin(2*Math.PI*1000*i/48000);
      const k=d*1.5,old=new Float32Array(n);for(let i=0;i<n;i++){const x=Math.max(-1,Math.min(1,sig(i)));old[i]=(1+k)*x/(1+k*Math.abs(x))/(1+d/60)}
      const nw=__run({nb:1,d1:d,m1:3,hq:1,mix:1},sig,n);r.push(20*Math.log10(__rms(nw,12000,48000)/__rms(old,12000,48000)))}return r})()""")
    ok(max(abs(x) for x in lv) < 1, 'Drive (Rational, the old curve) keeps its level within 1 dB at drive 10, 30, 60, 100 (worst %.2f dB)' % max(abs(x) for x in lv), lv)
    # bias: the DC blocker
    dc = J("""(()=>{const n=96000,sig=i=>.4*Math.sin(2*Math.PI*200*i/48000),a=__run({nb:1,d1:30,m1:0,bias:.5,hq:1,mix:1},sig,n),b2=__run({nb:1,d1:30,m1:5,bias:0,hq:1,mix:1},sig,n);let sa=0,sb=0;for(let i=48000;i<n;i++){sa+=a[i];sb+=b2[i]}
      return{bias:Math.abs(sa/48000),diode:Math.abs(sb/48000),even:__rms(a,48000,n)}})()""")
    ok(dc['bias'] < .01 and dc['diode'] < .01 and dc['even'] > .1, 'Bias and the lopsided Diode curve leave no DC behind (mean %.4f and %.4f)' % (dc['bias'], dc['diode']), dc)
    # every model finite and bounded
    fb = J("""(()=>{let bad=0,pk=0;let s=5;const rnd=()=>{s=(Math.imul(s,1664525)+1013904223)>>>0;return s/4294967296*2-1};const inp=new Float32Array(24000).map(()=>rnd()*.9);for(let m=0;m<10;m++)for(const hq of [0,1]){const o=__run({nb:3,d1:100,d2:100,d3:100,m1:m,m2:m,m3:m,bias:.5,hq,mix:.7,tone:6000},i=>inp[i],24000);for(const v of o){if(!isFinite(v))bad++;pk=Math.max(pk,Math.abs(v))}}return{bad,pk}})()""")
    ok(fb['bad'] == 0 and fb['pk'] < 4, 'all ten models, both Hi-Fi settings, drive 100, bias, tone: finite and bounded (peak %.2f)' % fb['pk'], fb)
    # the worklet equals the main thread core
    R("window.__C=SNDS_C;window.__SD=SNDS_D;0")
    wk = pg.evaluate("""async () => {const sr=48000,n=48000,oc=new OfflineAudioContext(2,n,sr),X=mkFxNode(oc,'sat'),f=mkFx('sat');Object.assign(f.p,{m1:'tube',m2:'fuzz',m3:'fold',d1:30,d2:40,d3:20,bias:50,mix:80,out:-3,x1:150,x2:2500});Object.defineProperty(f.p,'_sq',{value:'clean',enumerable:false,writable:true,configurable:true});X.set(f.p);
      const bf=oc.createBuffer(2,n,sr),d=bf.getChannelData(0);let s=9;for(let i=0;i<n;i++){s=(Math.imul(s,1664525)+1013904223)>>>0;d[i]=Math.fround((s/4294967296*2-1)*.5)}bf.copyToChannel(d,1);const src=oc.createBufferSource();src.buffer=bf;src.connect(X.in);X.out.connect(oc.destination);src.start(0);
      await wlLoad(oc);const y=await oc.startRendering(),l=y.getChannelData(0);
      const E=new (__C.Engine)(sr),P={};for(const d2 of __SD)P[d2[0]]=[Math.fround(X.o[d2[0]])];const oL=new Float32Array(n),oR=new Float32Array(n);for(let i=0;i<n;i+=128){E.block(d.subarray(i,i+128),d.subarray(i,i+128),oL.subarray(i,i+128),oR.subarray(i,i+128),128,P)}
      let mx=0,same=0;for(let i=0;i<n;i++){mx=Math.max(mx,Math.abs(l[i]-oL[i]));if(l[i]===oL[i])same++}return{mx,same:same/n,rms:Math.sqrt(l.reduce((a,v)=>a+v*v,0)/n)}}""")
    ok(wk['mx'] < 1e-6 and wk['rms'] > .05, 'the worklet in a render equals the main-thread core (worst gap %.1e, %.0f %% of samples bit-equal)' % (wk['mx'], wk['same'] * 100), wk)
    # Drive node is the worklet and the cards open
    R("selT=S.tracks.find(t=>t.name==='Bass').id;window.__t16=curT();window.__fd=mkFx('drive');window.__fs=mkFx('sat');__fd.p.mode='fold';__fd.p.bias=20;__t16.fx.push(__fd,__fs);changed(true);renderFx();0"); pg.wait_for_timeout(1500)
    st = J("(()=>({cards:[__fd,__fs].map(f=>!!document.querySelector(`#fxin .dev[data-id='${f.id}']`)),sel:!!document.querySelector(`#fxin .dev[data-id='${__fd.id}'] select[data-x='mode']`),sat:document.querySelectorAll(`#fxin .dev[data-id='${__fs.id}'] select`).length,wl:(()=>{const oc=new OfflineAudioContext(2,100,48000),x=mkFxNode(oc,'drive');x.set(__fd.p);return !!x&&typeof x.set==='function'&&x.o&&x.o.nb===1})()}))()")
    ok(all(st['cards']) and st['sel'] and st['sat'] >= 3 and st['wl'], 'both devices open as cards (Drive: Model select; Saturate: three model selects); Drive is the new node', st)
    sv = J("(()=>{const f=JSON.parse(JSON.stringify(S)).tracks.find(t=>t.name==='Bass').fx;return[f.find(x=>x.type==='drive').p,f.find(x=>x.type==='sat').p]})()")
    ok(sv[0]['mode'] == 'fold' and sv[0]['bias'] == 20 and sv[1]['m2'] == 'tube' and sv[1]['d1'] == 20, 'the settings survive a save', sv)
    ok(not errs, 'no console errors', errs[:5])
    b.close()
print(f'{N[1]} of {N[0]} checks passed')
sys.exit(1 if FAIL else 0)
