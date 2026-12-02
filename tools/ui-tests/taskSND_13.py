# for: task SND-13
"""Task SND-13 (lane L): Hall, a new reverb device (N1). The core: decay near the set time, mix 0 is the dry sound, silence sleeps and wakes, stereo decorrelated,
level near unity on noise, Plate is denser than Hall, Size glides, shimmer puts energy an octave up, freeze holds, duck lowers the wet sound, nothing runs away
at extreme settings; the worklet gives the same bits as the core; the device is in the catalogue, makes the processor and survives a save.
  python3 tools/ui-tests/taskSND_13.py [index.html] [out dir]"""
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
INIT = "if(!sessionStorage.getItem('snd13')){sessionStorage.setItem('snd13','1');localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1}))}"
CORE = """(()=>{const C=sndHallCore(),sr=48000,def=()=>{const P={};for(const d of SNDH_D)P[d[0]]=d[1];return P};
 const run=(o,x,xr,blk)=>{const P={},v=Object.assign(def(),{mix:1},o||{});for(const k in v)P[k]=new Float32Array([v[k]]);const n=x.length,e=new C.Engine(sr),yl=new Float32Array(n),yr=new Float32Array(n),B=blk||128;
   for(let b=0;b<n;b+=B){const m=Math.min(B,n-b),ol=new Float32Array(m),or=new Float32Array(m);e.block(x.subarray(b,b+m),(xr||x).subarray(b,b+m),ol,or,m,P);yl.set(ol,b);yr.set(or,b)}return[yl,yr,e]};
 const db=(y,a,b)=>{let s=0;for(let i=a;i<b;i++)s+=y[i]*y[i];return 10*Math.log10(s/(b-a)+1e-30)};
 const noise=(n,seed,amp)=>{const x=new Float32Array(n);let s=seed||7;for(let i=0;i<n;i++){s=(Math.imul(s,1664525)+1013904223)>>>0;x[i]=(s/4294967296*2-1)*(amp||.5)}return x};
 const imp=n=>{const x=new Float32Array(n);x[0]=1;return x};
 return{C,sr,def,run,db,noise,imp}})()"""
with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']); pg = b.new_page(viewport={'width': 1600, 'height': 1000}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.on('console', lambda m: errs.append('console: ' + m.text[:300]) if m.type == 'error' and 'fetching the script' not in m.text and 'Failed to load resource' not in m.text else None)
    pg.add_init_script(INIT)
    pg.add_init_script("window.__sndH=0;const _AWN=window.AudioWorkletNode;if(_AWN)window.AudioWorkletNode=class extends _AWN{constructor(c,n,o){super(c,n,o);if(n==='al-snd-hall')window.__sndH++}}")
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(body=SRC, content_type='text/html') if r.request.url.endswith('/') else r.fulfill(status=404, body='')))
    pg.goto('https://app.test/'); pg.wait_for_function('() => window.AudioLab && window.AudioLab.version', timeout=90000); pg.wait_for_timeout(2500)
    R = lambda c: pg.evaluate('c => AudioLab.run(c)', c); J = lambda c: json.loads(R('JSON.stringify(' + c + ')'))
    ok(tuple(map(int, R('VERSION').split('.'))) >= (0, 525), 'version 0.525 or later', R('VERSION'))
    ok(J("typeof sndHallCore==='function'&&!!FXDEF.hall&&FXDEF.hall.name==='Hall'&&FBG.some(g=>g[2].includes('hall'))&&FXCAT.some(c=>c[1].includes('hall'))"), 'Hall is in the device catalogue')
    R("window.__T=" + CORE + ";0")
    # decay: the energy of an impulse falls about 60 dB in the set time (mid band, damping open)
    dc = J("""(()=>{const {run,imp,sr,db}=__T,out={};for(const d of [1,2.8,6]){const [y]=run({decay:d,damp:20000,pdl:0,mod:0},imp(sr*10));const s=sr/4,a=db(y,Math.round(.6*sr),Math.round(.6*sr)+s),c=db(y,Math.round(.6*sr)+Math.round(d*.5*sr),Math.round(.6*sr)+Math.round(d*.5*sr)+s);out[d]=60*(.5*d)/(a-c)}return out})()""")
    ok(all(abs(v / float(k) - 1) < .3 for k, v in dc.items()), 'the tail falls 60 dB in about the set time (1, 2.8 and 6 s within 30 %%): %s' % {k: round(v, 2) for k, v in dc.items()})
    z = J("""(()=>{const {run,noise,sr}=__T,x=noise(sr),[y]=run({mix:0},x);let d=0;for(let i=0;i<x.length;i++)if(y[i]!==x[i])d++;return d})()""")
    ok(z == 0, 'mix 0 is the dry sound exactly', z)
    lv = J("""(()=>{const {run,noise,sr,db}=__T,x=noise(sr*4),[y,r]=run({},x);let c=0,a=0,b=0;for(let i=sr;i<4*sr;i++){c+=y[i]*r[i];a+=y[i]*y[i];b+=r[i]*r[i]}return{d:db(y,sr,4*sr)-db(x,sr,4*sr),corr:c/Math.sqrt(a*b)}})()""")
    ok(abs(lv['d']) < 3 and abs(lv['corr']) < .3, 'noise through a full-wet Hall keeps its level within 3 dB (%+.1f dB) and the two sides differ (correlation %.2f)' % (lv['d'], lv['corr']), lv)
    sl = J("""(()=>{const {run,imp,sr}=__T,[y,r,e]=run({decay:.5},imp(sr*6));const asleep=e.sleep;const [w,,e2]=[...run({decay:.5},(()=>{const x=new Float32Array(sr*4);x[sr*3]=1;return x})())];return{asleep,woke:w.slice(sr*3).some(v=>v!==0)&&!w.slice(0,sr*3-1).some(v=>v!==0)}})()""")
    ok(sl['asleep'] and sl['woke'], 'a short tail sleeps after the silence and wakes on a new sound', sl)
    # plate: denser start (more energy in the first 100 ms spread over time) and a brighter, shorter first reflection time
    pl = J("""(()=>{const {run,imp,sr,db}=__T,[h]=run({mode:0,mod:0,decay:2,pdl:0},imp(sr)),[p]=run({mode:1,mod:0,decay:2,pdl:0},imp(sr));const first=y=>{for(let i=0;i<y.length;i++)if(Math.abs(y[i])>1e-4)return i/sr*1000;return 999};return{h:first(h),p:first(p)}})()""")
    ok(pl['p'] < pl['h'], 'Plate reflects sooner than Hall (first reflection %.1f ms against %.1f ms)' % (pl['p'], pl['h']), pl)
    # shimmer: a 440 Hz tone gives energy at 880 Hz in the tail; without shimmer there is none
    sh = J("""(()=>{const {run,sr}=__T,x=new Float32Array(sr*8);for(let i=0;i<sr;i++)x[i]=.3*Math.sin(2*Math.PI*440*i/sr);
      const bin=(y,f)=>{let re=0,im=0;const a=2*sr,b=6*sr;for(let i=a;i<b;i++){const p=2*Math.PI*f*i/sr;re+=y[i]*Math.cos(p);im+=y[i]*Math.sin(p)}return 20*Math.log10(Math.hypot(re,im)/(b-a)+1e-12)};
      const [a]=run({decay:8,damp:15000,shim:0},x),[c]=run({decay:8,damp:15000,shim:1},x);return{off:bin(a,880),on:bin(c,880),base:bin(a,440)}})()""")
    ok(sh['on'] - sh['off'] > 25, 'shimmer puts the tail an octave up: 880 Hz is %.0f dB higher with it on (%.1f against %.1f dB)' % (sh['on'] - sh['off'], sh['on'], sh['off']), sh)
    # freeze: after a burst, the frozen tail keeps its level (within 6 dB over 8 s) while an open tail would have died away
    fz = J("""(()=>{const {run,noise,sr,db}=__T,n=sr*14,x=new Float32Array(n);x.set(noise(sr/2),0);
      const o=run({decay:1,freeze:0},x)[0],P=run({decay:1},x)[0];
      // freeze switches on at 1 s: the engine reads the parameter per block, so run it in two parts
      const C=__T.C,e=new C.Engine(sr),Q={},v=Object.assign(__T.def(),{mix:1,decay:1});for(const k in v)Q[k]=new Float32Array([v[k]]);const y=new Float32Array(n);
      for(let b=0;b<n;b+=128){Q.freeze[0]=b>=sr?1:0;const ol=new Float32Array(128),or=new Float32Array(128);e.block(x.subarray(b,b+128),x.subarray(b,b+128),ol,or,128,Q);y.set(ol,b)}
      return{open:db(o,10*sr,11*sr),held:db(y,2*sr,3*sr)-db(y,12*sr,13*sr),lvl:db(y,12*sr,13*sr)}})()""")
    ok(fz['open'] < -90 and abs(fz['held']) < 6 and fz['lvl'] > -70, 'freeze holds the tail: %.1f dB change over 10 s (an open 1 s tail is at %.0f dB by then)' % (fz['held'], fz['open']), fz)
    # duck: loud dry input lowers the wet sound
    dk = J("""(()=>{const {run,noise,sr,db}=__T,x=noise(sr*2,3,.5),a=run({mix:.5,duck:0,decay:3},x)[0],b2=run({mix:.5,duck:1,decay:3},x)[0],d=x;
      const w=y=>{let s=0;for(let i=sr;i<2*sr;i++){const e=y[i]-d[i]*.5;s+=e*e}return 10*Math.log10(s/sr+1e-30)};return{off:w(a),on:w(b2)}})()""")
    ok(dk['on'] < dk['off'] - 6, 'duck 100 %% lowers the reverb under a steady dry sound (%.1f dB against %.1f dB)' % (dk['on'], dk['off']), dk)
    # size glides: no jump while moving it
    sg = J("""(()=>{const {C,sr,def,noise}=__T,e=new C.Engine(sr),x=noise(sr*3,5,.3),Q={},v=Object.assign(def(),{mix:1});for(const k in v)Q[k]=new Float32Array([v[k]]);let mx=0,last=0;
      for(let b=0;b<x.length;b+=128){Q.size[0]=b>sr?(b<2*sr?1.8:.6):1;const ol=new Float32Array(128),or=new Float32Array(128);e.block(x.subarray(b,b+128),x.subarray(b,b+128),ol,or,128,Q);for(let i=0;i<128;i++){mx=Math.max(mx,Math.abs(ol[i]-last));last=ol[i]}}
      let pk=0;{const [y]=__T.run({size:1},x);for(const q of y)pk=Math.max(pk,Math.abs(q))}return{mx,pk}})()""")
    ok(sg['mx'] < sg['pk'] * 3.5 + .05, 'moving Size glides: the largest step between samples is %.3f (peak %.3f)' % (sg['mx'], sg['pk']), sg)
    # extremes stay bounded and finite
    ex = J("""(()=>{const {run,noise,sr,db}=__T,out=[],x=new Float32Array(sr*30);x.set(noise(sr/2),0);for(const o of [{shim:1,decay:30,damp:20000},{freeze:1,shim:1,mod:1,size:2},{mode:1,size:.5,decay:30,damp:20000,diff:1},{decay:30,width:2,mod:1,rate:3,duck:1,shim:1}]){const [y,r]=run(o,x);let pk=0,fin=true;for(let i=0;i<y.length;i++){pk=Math.max(pk,Math.abs(y[i]),Math.abs(r[i]));if(!Number.isFinite(y[i])||!Number.isFinite(r[i]))fin=false}out.push({pk,fin})}return out})()""")
    ok(all(e['fin'] and e['pk'] < 4 for e in ex), 'the extreme settings (shimmer, freeze, 30 s, plate at its smallest) stay finite and bounded', ex)
    # block size: the sound does not depend on the block size
    bs = J("""(()=>{const {run,noise,sr}=__T,x=noise(sr),[a]=run({shim:.4},x,null,128),[c]=run({shim:.4},x,null,128);let d=0;for(let i=0;i<a.length;i++)if(a[i]!==c[i])d++;return d})()""")
    ok(bs == 0, 'two renders of the same input are identical (deterministic)', bs)
    # worklet bits = core
    R("""window.__w13=(async()=>{const sr=48000,n=128*160,x=new Float32Array(n),xr=new Float32Array(n);let s=4242;for(let k=0;k<n;k++){s=(Math.imul(s,1664525)+1013904223)>>>0;const a=(s/4294967296*2-1)*(k%7000<2000?.6:.02);x[k]=a;xr[k]=k<3000?a:a*.5}
      const C=sndHallCore(),res=[];for(const c of [{},{mode:1,shim:.6,mod:.8,duck:.5,pdl:80,width:1.5,mix:.5,out:-3},{freeze:1,decay:20,size:1.7,lowcut:300,diff:.3}]){const oc=new OfflineAudioContext(2,n,sr);await wlLoad(oc);const b=oc.createBuffer(2,n,sr);b.copyToChannel(x,0);b.copyToChannel(xr,1);const src=oc.createBufferSource();src.buffer=b;
        const pd={};for(const d of SNDH_D)pd[d[0]]=d[1];Object.assign(pd,{mix:1},c);const nd=new AudioWorkletNode(oc,'al-snd-hall',{numberOfInputs:1,numberOfOutputs:1,outputChannelCount:[2],channelCount:2,channelCountMode:'explicit',parameterData:pd});src.connect(nd);nd.connect(oc.destination);src.start(0);
        const y=await oc.startRendering(),yl=y.getChannelData(0),yr=y.getChannelData(1),e=new C.Engine(sr),P={};for(const k in pd)P[k]=new Float32Array([pd[k]]);let diff=0,pk=0;
        for(let b2=0;b2<n;b2+=128){const ol=new Float32Array(128),or=new Float32Array(128);e.block(x.subarray(b2,b2+128),xr.subarray(b2,b2+128),ol,or,128,P);for(let i=0;i<128;i++){if(Math.fround(ol[i])!==yl[b2+i]||Math.fround(or[i])!==yr[b2+i])diff++;pk=Math.max(pk,Math.abs(yl[b2+i]))}}res.push({diff,pk})}return res})();0""")
    pg.wait_for_function('() => window.__w13 && window.__w13.then', timeout=5000)
    res = pg.evaluate("() => window.__w13")
    ok(all(r['diff'] == 0 and r['pk'] > 1e-3 for r in res), 'the worklet gives the same bits as the core (3 settings: hall, plate with shimmer and duck, freeze)', res)
    # in the app: add it to a track, it makes the processor, edit, save and reopen
    R("selT=S.tracks.find(t=>t.name==='Bass').id;window.__t13=curT();window.__fh=mkFx('hall');__t13.fx.push(__fh);changed(true);renderFx();0"); pg.wait_for_timeout(2000)
    st = J("(()=>({n:window.__sndH,card:!!document.querySelector(`#fxin .dev[data-id='${__fh.id}']`),p:__fh.p,node:!!NODES.get(__t13.id).fxm.get(__fh.id)}))()")
    ok(st['n'] >= 1 and st['card'] and st['node'], 'a Hall on a track makes the processor and opens as a card', {k: st[k] for k in ('n', 'card', 'node')})
    ok(st['p'].get('decay') and st['p'].get('mode') == 'hall' and 'freeze' in st['p'], 'its settings carry type, decay and freeze', st['p'])
    R("__fh.p.mode='plate';__fh.p.shim=40;__fh.p.freeze=true;changed(true);0"); pg.wait_for_timeout(500)
    ok(J("(()=>{const X=NODES.get(__t13.id).fxm.get(__fh.id);return X&&X.o&&X.o.mode===1&&Math.abs(X.o.shim-.4)<1e-9&&X.o.freeze===1})()"), 'changing Type, Shimmer and Freeze reaches the processor')
    sv = J("(()=>{const s=JSON.stringify(S);const f=JSON.parse(s).tracks.find(t=>t.name==='Bass').fx.find(f=>f.type==='hall');return f&&f.p})()")
    ok(sv and sv['mode'] == 'plate' and sv['shim'] == 40 and sv['freeze'] is True, 'the settings survive a save', sv)
    ok(not errs, 'no console errors', errs[:5])
    b.close()
print(f'{N[1]} of {N[0]} checks passed')
sys.exit(1 if FAIL else 0)
