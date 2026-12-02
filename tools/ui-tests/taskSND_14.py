# for: task SND-14
"""Task SND-14 (lane L): Echo and Timeless delay: diffusion in the loop, ducking, Timeless drive with ADAA at 2x (Hi-Fi) and Tape.
Core: everything off is an exact copy; diffusion keeps the energy and spreads an impulse; the Hi-Fi drive has the old small-signal gain and aliases less
than the plain curve; Tape keeps unit gain for small signals, removes DC, darkens; duck lowers the wet sound and lets go; extremes stay finite; the worklet
gives the same bits as the core. In the app: off = bit for bit the old graph (Echo, Timeless Hi-Fi off), the new knobs act, the devices survive a save.
  python3 tools/ui-tests/taskSND_14.py [index.html]"""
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
INIT = "if(!sessionStorage.getItem('snd14')){sessionStorage.setItem('snd14','1');localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1}))}"
CORE = """(()=>{const K=sndKitCore(),C=sndDxCore(K),sr=48000;
 const noise=(n,seed,amp)=>{const x=new Float32Array(n);let s=seed||7;for(let i=0;i<n;i++){s=(Math.imul(s,1664525)+1013904223)>>>0;x[i]=(s/4294967296*2-1)*(amp||.5)}return x};
 const mp=o=>{const d={diff:0,k:1,tape:0,hq:0},P={};for(const q in d)P[q]=new Float32Array([(o&&o[q]!==undefined)?o[q]:d[q]]);return P};
 const loop=(o,x,v)=>{const e=new C.Loop(sr,v||0),P=mp(o),y=new Float32Array(x.length);for(let b=0;b<x.length;b+=128){const m=Math.min(128,x.length-b),ol=new Float32Array(m);e.block(x.subarray(b,b+m),ol,m,P);y.set(ol,b)}return y};
 const rms=(y,a,b)=>{let s=0;for(let i=a;i<b;i++)s+=y[i]*y[i];return Math.sqrt(s/(b-a))};
 return{K,C,sr,noise,mp,loop,rms}})()"""
with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']); pg = b.new_page(viewport={'width': 1600, 'height': 1000}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.on('console', lambda m: errs.append('console: ' + m.text[:300]) if m.type == 'error' and 'fetching the script' not in m.text and 'Failed to load resource' not in m.text else None)
    pg.add_init_script(INIT)
    pg.add_init_script("window.__dx={l:0,d:0};const _AWN=window.AudioWorkletNode;if(_AWN)window.AudioWorkletNode=class extends _AWN{constructor(c,n,o){super(c,n,o);if(n==='al-snd-dxl')window.__dx.l++;if(n==='al-snd-dxd')window.__dx.d++}}")
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(body=SRC, content_type='text/html') if r.request.url.endswith('/') else r.fulfill(status=404, body='')))
    pg.goto('https://app.test/'); pg.wait_for_function('() => window.AudioLab && window.AudioLab.version', timeout=90000); pg.wait_for_timeout(2500)
    R = lambda c: pg.evaluate('c => AudioLab.run(c)', c); J = lambda c: json.loads(R('JSON.stringify(' + c + ')'))
    ok(tuple(map(int, R('VERSION').split('.'))) >= (0, 528), 'version 0.528 or later', R('VERSION'))
    ok(J("!!FXDEF.delay.p.diff&&!!FXDEF.delay.p.duck&&!!FXDEF.tdelay.p.tape&&!!FXDEF.tdelay.p.diff&&!!FXDEF.tdelay.p.duck&&FXDEF.tdelay.p.diff[2]===0&&FXDEF.tdelay.p.duck[2]===0&&FXDEF.tdelay.p.tape[2]===0"), 'new knobs Diffusion, Duck (both delays) and Tape (Timeless), all off by default')
    R("window.__T=" + CORE + ";0")
    z = J("""(()=>{const {loop,noise,sr}=__T,x=noise(sr);const y=loop({},x);let d=0;for(let i=0;i<x.length;i++)if(y[i]!==Math.fround(x[i]))d++;return d})()""")
    ok(z == 0, 'everything off is an exact copy', z)
    df = J("""(()=>{const {loop,noise,sr,rms}=__T,x=noise(sr*2,3,.5),y=loop({diff:1},x);      const e=new __T.C.Loop(sr,0),P=__T.mp({diff:1});for(let b=0;b<sr;b+=128){e.block(new Float32Array(128),new Float32Array(128),128,P)}const o=new Float32Array(24064),I=new Float32Array(24064);I[0]=1;for(let b=0;b<I.length;b+=128){const ol=new Float32Array(128);e.block(I.subarray(b,b+128),ol,128,P);o.set(ol,b)}
      let pk=0,en=0;for(const q of o){pk=Math.max(pk,Math.abs(q));en+=q*q}const n=Math.floor(sr*.03);let early=0;for(let i=0;i<n;i++)early+=o[i]*o[i];return{ratio:rms(y,sr/2,sr*2)/rms(x,sr/2,sr*2),pk,en,early:early/en}})()""")
    ok(abs(df['ratio'] - 1) < .08, 'Diffusion 100 %% keeps the level of noise (ratio %.3f)' % df['ratio'], df)
    ok(df['pk'] < .75 and df['en'] > .9 and df['en'] < 1.1, 'an impulse is spread out with its energy kept (peak %.2f, energy %.2f)' % (df['pk'], df['en']), df)
    hqk = J("""(()=>{const {loop,sr,rms}=__T,k=1+.35*6,n=sr,x=new Float32Array(n);for(let i=0;i<n;i++)x[i]=.001*Math.sin(2*Math.PI*441*i/sr);const y=loop({k,hq:1},x),g=rms(y,sr/2,n)/rms(x,sr/2,n),want=k/Math.tanh(k);return{g,want}})()""")
    ok(abs(hqk['g'] / hqk['want'] - 1) < .02, 'the Hi-Fi drive keeps the old small-signal gain k/tanh(k) (%.3f against %.3f)' % (hqk['g'], hqk['want']), hqk)
    al = J("""(()=>{const {loop,sr}=__T,M=4096,B=443,f0=sr*B/M,k=7,x=new Float32Array(M*2);for(let i=0;i<x.length;i++)x[i]=.9*Math.sin(2*Math.PI*f0*i/sr);
      const naive=new Float32Array(M),hi=loop({k,hq:1},x).subarray(M),tk=Math.tanh(k);for(let i=0;i<M;i++)naive[i]=Math.tanh(k*x[M+i])/tk;
      const alias=y=>{let tot=0,bad=0;for(let j=1;j<M/2;j++){let re=0,im=0;for(let i=0;i<M;i++){const p=2*Math.PI*j*i/M;re+=y[i]*Math.cos(p);im+=y[i]*Math.sin(p)}const e=re*re+im*im;tot+=e;if(!(j%B===0&&(j/B)%2===1))bad+=e}return 10*Math.log10(bad/tot+1e-30)};
      return{naive:alias(naive),hi:alias(hi)}})()""")
    ok(al['hi'] < al['naive'] - 6, 'the Hi-Fi drive aliases at least 6 dB less than the plain curve (%.1f dB against %.1f dB of the energy)' % (al['hi'], al['naive']), al)
    tp = J("""(()=>{const {loop,noise,sr,rms}=__T,n=sr*2,x=new Float32Array(n);for(let i=0;i<n;i++)x[i]=.01*Math.sin(2*Math.PI*200*i/sr);const y=loop({tape:1},x),small=rms(y,sr,n)/rms(x,sr,n);
      const l=new Float32Array(n);for(let i=0;i<n;i++)l[i]=.8*Math.sin(2*Math.PI*110*i/sr);const yl=loop({tape:1},l);let m=0;for(let i=sr;i<n;i++)m+=yl[i];m/=sr;
      const w=noise(n,9,.5),hf=y2=>{let s=0,c=0;for(let i=sr+1;i<n;i++){const d=y2[i]-y2[i-1];s+=d*d;c+=y2[i]*y2[i]}return s/c},t0=loop({tape:0},w),t1=loop({tape:1},w);return{small,dc:Math.abs(m),dark:10*Math.log10(hf(t1)/hf(t0))}})()""")
    ok(abs(tp['small'] - 1) < .05, 'Tape keeps unit gain for quiet sounds (%.3f)' % tp['small'], tp)
    ok(tp['dc'] < .01, 'Tape leaves no DC offset on a loud tone (%.4f)' % tp['dc'], tp)
    ok(tp['dark'] < -2, 'Tape darkens noise (%.1f dB less top end)' % tp['dark'], tp)
    ex = J("""(()=>{const {loop,noise,sr}=__T,out=[];for(const o of [{diff:1,tape:1,k:7,hq:1},{diff:1,tape:1,k:7,hq:0},{k:7,hq:1}]){const y=loop(o,noise(sr*3,5,1.5));let pk=0,fin=true;for(const q of y){if(!isFinite(q))fin=false;pk=Math.max(pk,Math.abs(q))}out.push({pk,fin})}return out})()""")
    ok(all(e['fin'] and e['pk'] < 3 for e in ex), 'extreme settings stay finite and bounded', ex)
    dk = J("""(()=>{const {C,sr,noise}=__T,e=new C.Duck(sr),x=noise(sr*3,3,.5),w=noise(sr*3,8,.5),out=new Float32Array(x.length);let P={duck:new Float32Array([1])};
      for(let b=0;b<x.length;b+=128){const key=b<sr*2?x.subarray(b,b+128):new Float32Array(128),ol=new Float32Array(128),or=new Float32Array(128);e.block(w.subarray(b,b+128),w.subarray(b,b+128),key,key,ol,or,128,P);out.set(ol,b)}
      const r=(a,c)=>{let s=0,q=0;for(let i=a;i<c;i++){s+=out[i]*out[i];q+=w[i]*w[i]}return Math.sqrt(s/q)};
      const e0=new C.Duck(sr),P0={duck:new Float32Array([0])};let diff=0;for(let b=0;b<sr;b+=128){const ol=new Float32Array(128),or=new Float32Array(128);e0.block(w.subarray(b,b+128),w.subarray(b,b+128),x.subarray(b,b+128),x.subarray(b,b+128),ol,or,128,P0);for(let i=0;i<128;i++)if(ol[i]!==w[b+i])diff++}
      return{during:r(sr/2,sr*2),after:r(Math.floor(sr*2.6),sr*3),diff}})()""")
    ok(dk['during'] < .4 and dk['after'] > .9 and dk['diff'] == 0, 'Duck 100 %% lowers the wet sound under a steady dry sound (x%.2f), lets go after it (x%.2f), 0 %% is exact' % (dk['during'], dk['after']), dk)
    R("""window.__w14=(async()=>{const sr=48000,n=128*120,x=new Float32Array(n),k2=new Float32Array(n);let s=4242;for(let k=0;k<n;k++){s=(Math.imul(s,1664525)+1013904223)>>>0;x[k]=(s/4294967296*2-1)*(k%6000<2000?.6:.05);k2[k]=k<5000?x[k]:0}
      const T=__T,res=[];for(const c of [{diff:.8,k:3.4,tape:.7,hq:1},{diff:.3,k:1,tape:0,hq:0},{diff:0,k:6,tape:0,hq:1}]){const oc=new OfflineAudioContext(1,n,sr);await wlLoad(oc);const bf=oc.createBuffer(1,n,sr);bf.copyToChannel(x,0);const src=oc.createBufferSource();src.buffer=bf;
        const nd=new AudioWorkletNode(oc,'al-snd-dxl',{numberOfInputs:1,numberOfOutputs:1,outputChannelCount:[1],channelCount:1,channelCountMode:'explicit',processorOptions:{v:1},parameterData:c});src.connect(nd);nd.connect(oc.destination);src.start(0);
        const y=(await oc.startRendering()).getChannelData(0),e=new T.C.Loop(sr,1),P=T.mp(c);let diff=0,pk=0;for(let b=0;b<n;b+=128){const ol=new Float32Array(128);e.block(x.subarray(b,b+128),ol,128,P);for(let i=0;i<128;i++){if(Math.fround(ol[i])!==y[b+i])diff++;pk=Math.max(pk,Math.abs(y[b+i]))}}res.push({diff,pk})}
      {const oc=new OfflineAudioContext(2,n,sr);await wlLoad(oc);const mk=(a)=>{const bf=oc.createBuffer(2,n,sr);bf.copyToChannel(a,0);bf.copyToChannel(a,1);const s2=oc.createBufferSource();s2.buffer=bf;return s2},sw=mk(x),sk=mk(k2);
        const nd=new AudioWorkletNode(oc,'al-snd-dxd',{numberOfInputs:2,numberOfOutputs:1,outputChannelCount:[2],channelCount:2,channelCountMode:'explicit',parameterData:{duck:.7}});sw.connect(nd,0,0);sk.connect(nd,0,1);nd.connect(oc.destination);sw.start(0);sk.start(0);
        const y=(await oc.startRendering()).getChannelData(0),e=new T.C.Duck(sr),P={duck:new Float32Array([.7])};let diff=0,pk=0;for(let b=0;b<n;b+=128){const ol=new Float32Array(128),or=new Float32Array(128);e.block(x.subarray(b,b+128),x.subarray(b,b+128),k2.subarray(b,b+128),k2.subarray(b,b+128),ol,or,128,P);for(let i=0;i<128;i++){if(Math.fround(ol[i])!==y[b+i])diff++;pk=Math.max(pk,Math.abs(y[b+i]))}}res.push({diff,pk})}
      return res})();0""")
    pg.wait_for_function('() => window.__w14 && window.__w14.then', timeout=5000)
    res = pg.evaluate("() => window.__w14")
    ok(all(r['diff'] == 0 and r['pk'] > 1e-3 for r in res), 'the worklets give the same bits as the core (three loop settings and the duck)', res)
    # in the app: whole devices on an offline context. Reference = the old wiring (the extras stubbed out).
    R("""window.__e14=async(type,p,ref)=>{const sr=48000,n=sr*2,oc=new OfflineAudioContext(2,n,sr),keep=sndDxAttach;if(ref)sndDxAttach=(c,o)=>({ready:false,cb:null,set(){},hq:()=>false});
      const X=mkFxNode(oc,type);sndDxAttach=keep;const q=mkFx(type);Object.assign(q.p,p.p||{});if(p.q)Object.defineProperty(q.p,'_sq',{value:p.q,enumerable:false,writable:true,configurable:true});q.p.sync='free';q.p.time=.12;q.p.mix=100;X.set(q.p);
      const bf=oc.createBuffer(2,n,sr),d=bf.getChannelData(0);let s=77;for(let i=0;i<sr/4;i++){s=(Math.imul(s,1664525)+1013904223)>>>0;d[i]=(s/4294967296*2-1)*.5}bf.copyToChannel(d,1);const src=oc.createBufferSource();src.buffer=bf;src.connect(X.in);X.out.connect(oc.destination);src.start(0);
      await wlLoad(oc);const y=await oc.startRendering();return[y.getChannelData(0),y.getChannelData(1)]};0""")
    R("window.__r14=async()=>{const o={};for(const t of ['delay','tdelay']){const a=await __e14(t,{q:'classic',p:{feedback:60}},true),b=await __e14(t,{q:'classic',p:{feedback:60}},false);let d=0,pk=0;for(let i=0;i<a[0].length;i++){if(a[0][i]!==b[0][i]||a[1][i]!==b[1][i])d++;pk=Math.max(pk,Math.abs(a[0][i]))}o[t]={d,pk}}return o};0")
    r0 = pg.evaluate("async () => await window.__r14()")
    ok(r0['delay']['d'] == 0 and r0['delay']['pk'] > .05, 'Echo delay with the new knobs off is bit for bit the old wiring', r0['delay'])
    ok(r0['tdelay']['d'] == 0 and r0['tdelay']['pk'] > .05, 'Timeless delay with Hi-Fi off and the new knobs off is bit for bit the old wiring', r0['tdelay'])
    kn = pg.evaluate("""async () => {const lev=(y,a,b)=>{let s=0;for(let i=a;i<b;i++)s+=y[i]*y[i];return Math.sqrt(s/(b-a))},out={};
      const base=await __e14('delay',{q:'classic',p:{feedback:60}}),dif=await __e14('delay',{q:'classic',p:{feedback:60,diff:100}});let pb=0,pd=0;for(let i=14400;i<base[0].length;i++){pb=Math.max(pb,Math.abs(base[0][i]));pd=Math.max(pd,Math.abs(dif[0][i]))}out.diffPk=[pb,pd];
      const t0=await __e14('tdelay',{q:'clean',p:{feedback:50,drive:60}}),t1=await __e14('tdelay',{q:'clean',p:{feedback:50,drive:60,tape:100}}),t2=await __e14('tdelay',{q:'classic',p:{feedback:50,drive:60}});let d=0,pk=0,fin=true;for(let i=0;i<t0[0].length;i++){if(t0[0][i]!==t2[0][i])d++;if(!isFinite(t1[0][i]))fin=false;pk=Math.max(pk,Math.abs(t1[0][i]))}out.hifi=d;out.tape=[lev(t0[0],20000,60000),lev(t1[0],20000,60000),pk,fin];
      const k0=await __e14('tdelay',{q:'clean',p:{feedback:50,duck:100}});out.duckLvl=lev(k0[0],14000,40000)/Math.max(1e-9,lev(t0[0],14000,40000));return out}""")
    ok(kn['diffPk'][1] < kn['diffPk'][0] * .92 and kn['diffPk'][1] > 0.02, 'Diffusion on the Echo delay lowers and smears the first repeats (peak %.3f against %.3f)' % (kn['diffPk'][1], kn['diffPk'][0]), kn['diffPk'])
    ok(kn['hifi'] > 1000, 'Timeless delay: Hi-Fi on computes the drive differently from Hi-Fi off', kn['hifi'])
    ok(kn['tape'][3] and kn['tape'][2] < 3 and kn['tape'][1] > 1e-4, 'Tape on the Timeless delay: finite, bounded and still audible', kn['tape'])
    ok(kn['duckLvl'] < .6, 'Duck on the Timeless delay lowers the repeats while the dry sound plays (x%.2f)' % kn['duckLvl'], kn['duckLvl'])
    R("selT=S.tracks.find(t=>t.name==='Bass').id;window.__t14=curT();window.__fd=mkFx('delay');window.__ft=mkFx('tdelay');__fd.p.diff=40;__fd.p.duck=30;__ft.p.diff=50;__ft.p.tape=60;__ft.p.duck=20;__t14.fx.push(__fd,__ft);changed(true);renderFx();0"); pg.wait_for_timeout(2500)
    st = J("(()=>({n:window.__dx,cards:[__fd,__ft].map(f=>!!document.querySelector(`#fxin .dev[data-id='${f.id}']`)),nodes:[__fd,__ft].map(f=>!!NODES.get(__t14.id).fxm.get(f.id))}))()")
    ok(st['n']['l'] >= 4 and st['n']['d'] >= 2 and all(st['cards']) and all(st['nodes']), 'both delays on a track make their processors and open as cards', st)
    ok(J("(()=>{const X=NODES.get(__t14.id).fxm.get(__ft.id),Y=NODES.get(__t14.id).fxm.get(__fd.id);return Math.abs(X.dx.P.diff-.5)<1e-9&&Math.abs(X.dx.P.tape-.6)<1e-9&&Math.abs(X.dx.P.duck-.2)<1e-9&&Math.abs(Y.dx.P.diff-.4)<1e-9&&Math.abs(Y.dx.P.duck-.3)<1e-9})()"), 'the knobs reach the processors')
    sv = J("(()=>{const f=JSON.parse(JSON.stringify(S)).tracks.find(t=>t.name==='Bass').fx;return[f.find(x=>x.type==='delay').p,f.find(x=>x.type==='tdelay').p]})()")
    ok(sv[0]['diff'] == 40 and sv[0]['duck'] == 30 and sv[1]['tape'] == 60 and sv[1]['diff'] == 50, 'the settings survive a save', sv)
    ok(not errs, 'no console errors', errs[:5])
    b.close()
print(f'{N[1]} of {N[0]} checks passed')
sys.exit(1 if FAIL else 0)
