#!/usr/bin/env python3
# for: task MD H33
"""Task MD H33 (lane O): the transient shaper's new core. The worklet's bits equal the same code run on the main thread (the core),
pinned renders (fixed drum-like input: level and hash) for full range and for three bands, Attack raises the hits and Sustain the tails
at any level (level independent), the bands add up flat when nothing is shaped, the look-ahead is reported as latency and the output
waits exactly that long, a changed Attack glides, the soft clip never passes 0 dBFS.
   python3 tools/ui-tests/taskMD_H33.py [index.html]"""
import sys, os, json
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
PIN_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'taskMD_H33.pin.json')
PIN = json.load(open(PIN_FILE)) if os.path.exists(PIN_FILE) else {}
TEST = r"""(async()=>{const sr=48000,n=sr,res={};
 /* the input: a hit every 250 ms (a 60 Hz body with a fast decay, a noisy click), at a given level */
 const IN=(lv)=>{let q=777;const L=new Float32Array(n),R=new Float32Array(n);for(let i=0;i<n;i++){const t=(i%12000)/sr;q=(q*1103515245+12345)>>>0;const nz=(q/4294967296-.5);
   const v=lv*(Math.sin(2*Math.PI*60*t)*Math.exp(-t*14)+nz*.6*Math.exp(-t*160));L[i]=Math.fround(v);R[i]=Math.fround(v*.9)}return[L,R]};
 const core=(p,inL,inR,at,p2)=>{let K=null;const G={currentFrame:0,currentTime:0};class AWP{constructor(){this.port={postMessage(){},onmessage:null}}}
  new Function('AudioWorkletProcessor','registerProcessor','sampleRate','G','with(G){'+WLSRC+'}')(AWP,(nm,c)=>{if(nm==='al-trans')K=c},sr,G);
  const P=new K({processorOptions:{p}}),N=inL.length,oL=new Float32Array(N),oR=new Float32Array(N);
  for(let f=0;f<N;f+=128){G.currentFrame=f;if(at&&f===at)P.port.onmessage({data:{p:p2}});P.process([[inL.subarray(f,f+128),inR.subarray(f,f+128)]],[[oL.subarray(f,f+128),oR.subarray(f,f+128)]])}return[oL,oR]};
 const wkR=async(p,inL,inR)=>{const c=new OfflineAudioContext(2,n,sr);await wlLoad(c);const bf=c.createBuffer(2,n,sr);bf.copyToChannel(inL,0);bf.copyToChannel(inR,1);const s=c.createBufferSource();s.buffer=bf;
  const w=new AudioWorkletNode(c,'al-trans',{numberOfInputs:1,numberOfOutputs:1,outputChannelCount:[2],channelCount:2,channelCountMode:'explicit',processorOptions:{p}});s.connect(w);w.connect(c.destination);s.start(0);
  const b=await c.startRendering();return[b.getChannelData(0),b.getChannelData(1)]};
 const rms=(L,R,a=0,b=n)=>{let e=0;for(let i=a;i<b;i++)e+=L[i]*L[i]+R[i]*R[i];return 10*Math.log10(e/(2*(b-a))+1e-20)};
 const hash=async(L,R)=>{const hb=await crypto.subtle.digest('SHA-256',new Uint8Array([...new Uint8Array(L.buffer.slice(0)),...new Uint8Array(R.buffer.slice(0))]));return[...new Uint8Array(hb)].slice(0,6).map(x=>x.toString(16).padStart(2,'0')).join('')};
 const P=o=>mdTrSp(Object.assign({},FXPRE.trans.punch[1],o||{}));
 const[iL,iR]=IN(.5);
 /* worklet equals core, full range and bands */
 for(const[k,p]of[['full',P()],['bands',P({bands:true,bl:false,focus:'mid',clip:true,out:6,mix:70})]]){const[cL,cR]=core(p,iL,iR),[wL,wR]=await wkR(p,iL,iR);let dif=0;for(let i=0;i<n;i++)dif=Math.max(dif,Math.abs(wL[i]-cL[i]),Math.abs(wR[i]-cR[i]));
  res[k]={dif,rms:+rms(wL,wR).toFixed(5),hash:await hash(wL,wR)}}
 /* level independence: Attack +60 raises the first 6 ms of a hit by the same dB at -6 and at -36 dBFS */
 const hitGain=(lv,o)=>{const[a,b]=IN(lv),[x,y]=core(P(Object.assign({look:0,mix:100,out:0},o)),a,b),[u,v]=core(P(Object.assign({look:0,mix:100,out:0,attack:0,sustain:0},{})),a,b);
   return[rms(x,y,12000,12000+288)-rms(u,v,12000,12000+288),rms(x,y,12000+4800,12000+9600)-rms(u,v,12000+4800,12000+9600)]};
 res.lvA=[hitGain(.5,{attack:60,sustain:0}),hitGain(.016,{attack:60,sustain:0})];res.lvS=[hitGain(.5,{attack:0,sustain:60}),hitGain(.016,{attack:0,sustain:60})];
 /* bands with nothing shaped add up flat: an impulse's spectrum stays within 0.05 dB */
 {const N2=8192,a=new Float32Array(N2);a[0]=1;const p=P({attack:0,sustain:0,bands:true,look:0});let K=null;const G={currentFrame:0};class AWP{constructor(){this.port={postMessage(){}}}}
  new Function('AudioWorkletProcessor','registerProcessor','sampleRate','G','with(G){'+WLSRC+'}')(AWP,(nm,c)=>{if(nm==='al-trans')K=c},sr,G);const Pr=new K({processorOptions:{p}}),o=new Float32Array(N2),o2=new Float32Array(N2);
  for(let f=0;f<N2;f+=128)Pr.process([[a.subarray(f,f+128),a.subarray(f,f+128)]],[[o.subarray(f,f+128),o2.subarray(f,f+128)]]);let mx=0;
  for(const hz of[40,100,150,300,1000,2500,5000,12000]){let re=0,im=0;for(let i=0;i<N2;i++){re+=o[i]*Math.cos(2*Math.PI*hz*i/sr);im-=o[i]*Math.sin(2*Math.PI*hz*i/sr)}mx=Math.max(mx,Math.abs(10*Math.log10(re*re+im*im)))}res.flat=mx}
 /* look-ahead: 2 ms = 96 samples reported and waited (Attack 0, Sustain 0: the output is the input, 96 samples later) */
 {const p=P({attack:0,sustain:0,look:2}),[x]=core(p,iL,iR);let d=0;for(let i=96;i<n;i++)d=Math.max(d,Math.abs(x[i]-iL[i-96]));res.lat=[fxLat({on:true,type:'trans',p:{look:2}},48000),fxLat({on:true,type:'trans',p:{look:0}},48000),d]}
 /* glide: Attack 0 to 100 on a steady tone at frame 4096: no step above 0.02; same settings again change nothing */
 {const one=new Float32Array(n),two=new Float32Array(n);for(let i=0;i<n;i++){one[i]=Math.fround(.5*Math.sin(2*Math.PI*80*i/sr)*(i%6000<300?1:.3));two[i]=one[i]}
  const p0=P({look:0,attack:0}),p1=P({look:0,attack:100}),[gL]=core(p0,one,two,4096,p1),[hL]=core(p0,one,two),[jL]=core(p0,one,two,4096,JSON.parse(JSON.stringify(p0)));
  let st=0;for(let i=4097;i<4096+600;i++)st=Math.max(st,Math.abs(gL[i]-gL[i-1]));let same=0;for(let i=0;i<n;i++)same=Math.max(same,Math.abs(hL[i]-jL[i]));res.glide=[st,same]}
 /* soft clip: +12 dB into it never passes 0 dBFS */
 {const[x,y]=core(P({clip:true,out:12,look:0}),iL,iR);let m=0;for(let i=0;i<n;i++)m=Math.max(m,Math.abs(x[i]),Math.abs(y[i]));res.clipPk=m}
 /* step 3: every preset of the device renders finite, and within -40..+3 dB of the input (the core, -15 dBFS hits) */
 {const ri=rms(iL,iR);res.pre=Object.keys(FXPRE.trans).map(k=>{const p=mdTrSp(Object.assign({},FXPRE.trans[k][1])),[x,y]=core(p,iL,iR);let fin=1;for(let i=0;i<n;i++)if(!isFinite(x[i])||!isFinite(y[i])){fin=0;break}return[k,fin,+(rms(x,y)-ri).toFixed(2)]})}
 return res})()"""
with sync_playwright() as pw:
    b = pw.chromium.launch(args=ARGS); pg = b.new_context(viewport={'width': 1600, 'height': 1000}).new_page(); logs = []
    pg.on('pageerror', lambda e: logs.append(str(e)[:300]))
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(status=200, content_type='text/html', body=SRC) if r.request.url.endswith('.html') else r.fulfill(status=404, body='')))
    pg.add_init_script(INIT); pg.goto('https://app.test/index.html'); pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version", timeout=120000); pg.wait_for_timeout(2500)
    R = lambda c: pg.evaluate("c=>AudioLab.run(c)", c)
    R("window.__P=null;window.__E=null;(" + TEST + ").then(r=>window.__P=r).catch(e=>window.__E=String(e&&e.stack||e));0")
    pg.wait_for_function("()=>window.__P||window.__E", timeout=180000); err = pg.evaluate("()=>window.__E"); ok(not err, 'test ran', err)
    r = pg.evaluate("()=>window.__P") or {}
    print(json.dumps(r))
    for k in ('full', 'bands'):
        q = r.get(k, {}); ok(q.get('dif') == 0, k + ': the worklet in an offline render equals the core bit for bit', q.get('dif'))
        if PIN.get(k): ok(q.get('rms') == PIN[k]['rms'] and q.get('hash') == PIN[k]['hash'], k + ': pinned render, level and hash', (q, PIN[k]))
        else: PIN[k] = {'rms': q.get('rms'), 'hash': q.get('hash')}; json.dump(PIN, open(PIN_FILE, 'w')); print('pin written', k, PIN[k])
    a, s = r.get('lvA', [[0, 0], [0, 0]]), r.get('lvS', [[0, 0], [0, 0]])
    ok(a[0][0] > 2 and abs(a[0][0] - a[1][0]) < .5, 'Attack +60 raises the start of a hit by the same dB at -6 and -36 dBFS', a)
    ok(s[0][1] > 1 and abs(s[0][1] - s[1][1]) < .5, 'Sustain +60 raises the tail by the same dB at -6 and -36 dBFS', s)
    ok(r.get('flat', 9) < .05, 'three bands with nothing shaped add up flat (within 0.05 dB, 40 Hz to 12 kHz)', r.get('flat'))
    ok(r.get('lat', [0])[:2] == [96, 0] and r['lat'][2] < 1e-6, 'look-ahead 2 ms: 96 samples reported to delay compensation, the output waits exactly that', r.get('lat'))
    g = r.get('glide', [1, 1]); ok(g[0] < .02 and g[1] == 0, 'Attack 0 to 100 glides (no step above 0.02); the same settings again change nothing', g)
    ok(r.get('clipPk', 2) <= 1, 'soft clip: +12 dB in, never above 0 dBFS', r.get('clipPk'))
    P3 = r.get('pre', []); bad = [q for q in P3 if not q[1] or not (-40 < q[2] < 3)]
    ok(len(P3) >= 27 and not bad, 'every preset renders finite and within -40..+3 dB of the input (%d presets)' % len(P3), bad or [q for q in P3 if q[0].startswith('md')])
    ok(not logs, 'no page errors', logs)
    b.close()
print('\n%d failed' % len(FAIL) if FAIL else '\nall passed'); sys.exit(1 if FAIL else 0)
