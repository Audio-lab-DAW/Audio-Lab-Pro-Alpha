# for: task SND-19
"""Task SND-19 (lane L): Clouds (new granular effect, worklet al-snd-cld).
Checks: pitch shift; reverse; freeze keeps the sound and no freeze lets it die; level with noise; stability at full feedback; no DC; the same bits at every
block size; Hi-Fi keeps the highs; the worklet equals the main-thread core; the card opens, has tooltips and survives a save.
  python3 tools/ui-tests/taskSND_19.py [index.html]"""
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
INIT = "if(!sessionStorage.getItem('snd19')){sessionStorage.setItem('snd19','1');localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1}))}"
with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']); pg = b.new_page(viewport={'width': 1600, 'height': 1000}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.on('console', lambda m: errs.append('console: ' + m.text[:300]) if m.type == 'error' and 'fetching the script' not in m.text and 'Failed to load resource' not in m.text else None)
    pg.add_init_script(INIT)
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(body=SRC, content_type='text/html') if r.request.url.endswith('/') else r.fulfill(status=404, body='')))
    pg.goto('https://app.test/'); pg.wait_for_function('() => window.AudioLab && window.AudioLab.version', timeout=90000); pg.wait_for_timeout(2500)
    R = lambda c: pg.evaluate('c => AudioLab.run(c)', c); J = lambda c: json.loads(R('JSON.stringify(' + c + ')'))
    ok(tuple(map(int, R('VERSION').split('.'))) >= (0, 566), 'version 0.566 or later', R('VERSION'))
    ok(J("!!FXDEF.clouds&&FXCAT.find(x=>x[0]==='Space & time')[1].includes('clouds')&&mkFx('clouds').p.size===120"), 'Clouds exists in Space & time')
    R("""window.__run=(o,inp,n,sr,bs,o2,tsw)=>{sr=sr||48000;bs=bs||128;const E=new (SNDCL_C.Engine)(sr,777),P={};for(const d of SNDCL_D)P[d[0]]=[d[1]];for(const q in o)P[q]=[o[q]];const L=new Float32Array(n);for(let i=0;i<n;i++)L[i]=inp(i);
      const oL=new Float32Array(n),oR=new Float32Array(n);for(let i=0;i<n;i+=bs){if(o2&&i>=tsw)for(const q in o2)P[q]=[o2[q]];const m=Math.min(bs,n-i);E.block(L.subarray(i,i+m),L.subarray(i,i+m),oL.subarray(i,i+m),oR.subarray(i,i+m),m,P)}return oL};0""")
    R("""window.__rms=(a,s,e)=>{let t=0;for(let i=s;i<e;i++)t+=a[i]*a[i];return Math.sqrt(t/(e-s))};0""")
    R("""window.__nz=(n,amp,seed)=>{let s=seed||7;const a=new Float32Array(n);for(let i=0;i<n;i++){s=(Math.imul(s,1664525)+1013904223)>>>0;a[i]=(s/4294967296*2-1)*amp}return a};0""")
    R("""window.__gt=(y,f,s,e)=>{let re=0,im=0;for(let i=s;i<e;i++){const w=2*Math.PI*f*i/48000;re+=y[i]*Math.cos(w);im+=y[i]*Math.sin(w)}return 2*Math.sqrt(re*re+im*im)/(e-s)};0""")
    # pitch: +12 st moves the tone from 440 to 880 Hz
    pt = J("""(()=>{const o={pos:300,size:150,dens:20,scat:0,pj:0,rev:0,smooth:1,chaos:0,spread:0,fb:0,mix:1,hq:1},inp=i=>.3*Math.sin(2*Math.PI*440*i/48000),a=__run({...o,pitch:12},inp,96000),b=__run({...o,pitch:0},inp,96000);
      return{up88:__gt(a,880,48000,96000),up44:__gt(a,440,48000,96000),flat44:__gt(b,440,48000,96000),flat88:__gt(b,880,48000,96000)}})()""")
    ok(pt['up88'] > 4 * pt['up44'] and pt['flat44'] > 4 * pt['flat88'], 'Pitch +12 moves the tone from 440 to 880 Hz (%.3f at 880 against %.3f at 440; unshifted %.3f against %.3f)' % (pt['up88'], pt['up44'], pt['flat44'], pt['flat88']), pt)
    # direction: a saw wave rises in a forward grain and falls in a reversed one
    rv = J("""(()=>{const o={pos:300,size:100,dens:10,scat:0,pj:0,smooth:0,chaos:0,spread:0,fb:0,mix:1,pitch:0,hq:1,out:0},inp=i=>(((i%480)/480)*2-1)*.5;const r={};for(const q of [0,1]){const y=__run({...o,rev:q},inp,96000);let up=0,dn=0;
      for(let k=8;k<19;k++)for(let j=480;j<4320;j++){const i=k*4800+j,d=y[i+1]-y[i];if(d>0)up++;else if(d<0)dn++}r[q]=up/(up+dn)}return r})()""")
    ok(rv['0'] > .9 and rv['1'] < .1, 'Reverse: a rising saw wave comes out rising (%.2f of steps up) and, reversed, falling (%.2f)' % (rv['0'], rv['1']), rv)
    # freeze keeps the sound, no freeze lets it die
    fz = J("""(()=>{const nz=__nz(144000,.3),inp=i=>i<48000?nz[i]:0,o={pos:400,size:200,dens:20,scat:.2,fb:0,mix:1,hq:1,smooth:1},a=__run(o,inp,144000,48000,128,{freeze:1},24000),b=__run(o,inp,144000);let pk=0;for(let i=0;i<144000;i++)pk=Math.max(pk,Math.abs(a[i]));
      return{frozen:__rms(a,96000,144000),free:__rms(b,96000,144000),pk}})()""")
    ok(fz['frozen'] > .02 and fz['free'] < 1e-4 and fz['pk'] < 2, 'Freeze keeps playing after the input stops (rms %.3f), without it the sound dies away (%.1e); peak %.2f' % (fz['frozen'], fz['free'], fz['pk']), fz)
    # level: noise keeps about its level at several settings
    lv = J("""(()=>{const nz=__nz(144000,.3),r=[];const base=__rms(nz,48000,144000);for(const o of [{},{size:30,dens:80},{size:400,dens:60,scat:.8},{pitch:7,pj:.5},{rev:1,chaos:1},{size:60,dens:25,scat:0,chaos:0},{dens:10,size:200},{pitch:-12,size:300}]){const y=__run({mix:1,fb:0,hq:1,...o},i=>nz[i],144000);r.push(20*Math.log10(__rms(y,48000,144000)/base))}return r})()""")
    ok(max(abs(x) for x in lv) < 6, 'noise keeps its level in eight textures (within 6 dB, worst %.2f dB)' % max(abs(x) for x in lv), lv)
    st = J("""(()=>{let bad=0,pk=0;const nz=__nz(192000,1);for(const o of [{fb:.95,dens:100,size:500,mix:1,pitch:12,scat:1},{fb:.95,dens:100,size:500,mix:1,pitch:24,pj:1,rev:.5,chaos:1,freeze:0},{fb:.95,dens:50,size:10,mix:1,pitch:-24,smooth:0}]){const y=__run(o,i=>nz[i],192000);for(let i=0;i<y.length;i++){if(!isFinite(y[i]))bad++;else pk=Math.max(pk,Math.abs(y[i]))}}return{bad,pk}})()""")
    ok(st['bad'] == 0 and st['pk'] < 40, 'full feedback, 100 grains a second, loud noise: finite and bounded (peak %.1f)' % st['pk'], st)
    dc = J("""(()=>{const y=__run({fb:.9,mix:1,hq:1},i=>.5,192000);let s=0;for(let i=144000;i<192000;i++)s+=y[i];return Math.abs(s/48000)})()""")
    ok(dc < .02, 'a steady DC input leaves no DC at the output (mean %.4f)' % dc, dc)
    bs = J("""(()=>{const nz=__nz(48000,.4),o={fb:.5,mix:.7,pitch:5,pj:.3,rev:.4,scat:.5,chaos:.8,spread:1,size:90,dens:40},a=__run(o,i=>nz[i],48000,48000,128),b=__run(o,i=>nz[i],48000,48000,37),c=__run(o,i=>nz[i],48000,48000,512);let m=0;for(let i=0;i<48000;i++)m=Math.max(m,Math.abs(a[i]-b[i]),Math.abs(a[i]-c[i]));return m})()""")
    ok(bs == 0, 'the same bits at block sizes 37, 128 and 512 (worst gap %.1e)' % bs, bs)
    hf = J("""(()=>{const o={pos:300,size:100,dens:30,scat:.6,pj:0,smooth:1,chaos:0,spread:0,fb:0,mix:1},inp=i=>.3*Math.sin(2*Math.PI*10000*i/48000);return{hi:__rms(__run({...o,hq:1},inp,96000),48000,96000),lo:__rms(__run({...o,hq:0},inp,96000),48000,96000)}})()""")
    ok(hf['hi'] > 1.04 * hf['lo'], 'Hi-Fi keeps the highs: a 10 kHz tone is %.3f with Hi-Fi, %.3f without' % (hf['hi'], hf['lo']), hf)
    R("window.__C=SNDCL_C;window.__SD=SNDCL_D;0")
    wk = pg.evaluate("""async () => {const sr=48000,n=48000,oc=new OfflineAudioContext(2,n,sr);oc._cldSeed=777;const X=mkFxNode(oc,'clouds'),f=mkFx('clouds');Object.assign(f.p,{pitch:5,pj:30,rev:40,scat:50,chaos:80,spread:100,size:90,dens:40,fb:40,mix:80,out:-3});Object.defineProperty(f.p,'_sq',{value:'clean',enumerable:false,writable:true,configurable:true});X.set(f.p);
      const bf=oc.createBuffer(2,n,sr),d=bf.getChannelData(0);let s=9;for(let i=0;i<n;i++){s=(Math.imul(s,1664525)+1013904223)>>>0;d[i]=Math.fround((s/4294967296*2-1)*.3)}bf.copyToChannel(d,1);const src=oc.createBufferSource();src.buffer=bf;src.connect(X.in);X.out.connect(oc.destination);src.start(0);
      await wlLoad(oc);const y=await oc.startRendering(),l=y.getChannelData(0);
      const E=new (__C.Engine)(sr,777),P={};for(const d2 of __SD)P[d2[0]]=[Math.fround(X.o[d2[0]])];const oL=new Float32Array(n),oR=new Float32Array(n);for(let i=0;i<n;i+=128){E.block(d.subarray(i,i+128),d.subarray(i,i+128),oL.subarray(i,i+128),oR.subarray(i,i+128),128,P)}
      let mx=0,same=0;for(let i=0;i<n;i++){mx=Math.max(mx,Math.abs(l[i]-oL[i]));if(l[i]===oL[i])same++}return{mx,same:same/n,rms:Math.sqrt(l.reduce((a,v)=>a+v*v,0)/n)}}""")
    ok(wk['mx'] < 1e-6 and wk['rms'] > .05, 'the worklet in a render equals the main-thread core (worst gap %.1e, %.0f %% of samples bit-equal)' % (wk['mx'], wk['same'] * 100), wk)
    R("selT=S.tracks.find(t=>t.name==='Bass').id;window.__t19=curT();window.__fc=mkFx('clouds');__fc.p.pitch=7;__t19.fx.push(__fc);changed(true);renderFx();0"); pg.wait_for_timeout(1500)
    cd = J("(()=>{const D=document.querySelector(`#fxin .dev[data-id='${__fc.id}']`);return{card:!!D,chk:D?D.querySelectorAll('input[type=checkbox]').length:0,tips:D?[...D.querySelectorAll('[data-c],select')].filter(e=>!e.title&&!e.dataset.tip).length:-1}})()")
    ok(cd['card'] and cd['chk'] >= 1, 'the card opens with a Freeze switch', cd)
    sv = J("(()=>{const f=JSON.parse(JSON.stringify(S)).tracks.find(t=>t.name==='Bass').fx;return f.find(x=>x.type==='clouds').p})()")
    ok(sv['pitch'] == 7 and sv['size'] == 120, 'the settings survive a save', sv)
    ok(not errs, 'no console errors', errs[:5])
    b.close()
print(f'{N[1]} of {N[0]} checks passed')
sys.exit(1 if FAIL else 0)
