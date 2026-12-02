#!/usr/bin/env python3
# for: task MD H32
"""Task MD H32 (lane O): the Volume Shaper's additions. Lengths 1/16 to 4 bars, the worklet's bits equal the same code run on the main
thread (the core), a pinned render (fixed input, level and hash), a changed setting glides over 6 ms and then matches a fresh device
bit for bit, unchanged settings keep every bit, snap inside short cycles, presets without product names.
   python3 tools/ui-tests/taskMD_H32.py [index.html]"""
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
# the pinned render: preset 'Kick duck 1/4' at 145 BPM, 48 kHz, 1 s of the fixed input below (task MD H32, measured in the cloud)
PIN = {'rms': None, 'hash': None}
PIN_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'taskMD_H32.pin.json')
if os.path.exists(PIN_FILE): PIN = json.load(open(PIN_FILE))
CORE = r"""(o)=>{/* runs the worklet's own source on the main thread: the core */
 let K=null;const G={currentFrame:0,currentTime:0};
 class AWP{constructor(){this.port={postMessage(){},onmessage:null}}}
 new Function('AudioWorkletProcessor','registerProcessor','sampleRate','G','with(G){'+FTVS_WL+'}')(AWP,(n,c)=>{K=c},o.sr,G);
 const P=new K({processorOptions:{p:o.p,tm:o.tm,a:{t:0,b:0,on:1}}}),L=o.inL,R=o.inR,N=L.length,oL=new Float32Array(N),oR=new Float32Array(N);
 for(let f=0;f<N;f+=128){G.currentFrame=f;G.currentTime=f/o.sr;if(o.at&&f===o.at)P.apply({p:o.p2});const a=L.subarray(f,f+128),b=R.subarray(f,f+128),x=oL.subarray(f,f+128),y=oR.subarray(f,f+128);P.process([[a,b]],[[x,y]])}
 return[oL,oR]}"""
INPUT = r"""(n,sr)=>{let s=12345;const L=new Float32Array(n),R=new Float32Array(n);for(let i=0;i<n;i++){s=(s*1103515245+12345)>>>0;const nz=(s/4294967296-.5)*.2;L[i]=Math.fround(.5*Math.sin(2*Math.PI*55*i/sr)+nz);R[i]=Math.fround(.5*Math.sin(2*Math.PI*55.5*i/sr)-nz)}return[L,R]}"""
TEST = r"""(async()=>{const sr=48000,n=sr,res={};const[inL,inR]=(%INPUT%)(n,sr);S.bpm=145;S.tempo=[];TMC=null;
 const p=ftVsP(Object.assign({},FXPRE.ftvs.k4[1]),sr),tm=[{b:0,s:0,bpm:145,ramp:0}];
 const core=(%CORE%);const[cL,cR]=core({sr,p,tm,inL,inR});
 const c=new OfflineAudioContext(2,n,sr);await ftVsLoad(c);const bf=c.createBuffer(2,n,sr);bf.copyToChannel(inL,0);bf.copyToChannel(inR,1);const s=c.createBufferSource();s.buffer=bf;
 const w=new AudioWorkletNode(c,'al-ftvs',{numberOfInputs:2,numberOfOutputs:1,outputChannelCount:[2],channelCount:2,channelCountMode:'explicit',processorOptions:{p,tm,a:{t:0,b:0,on:1}}});s.connect(w,0,0);w.connect(c.destination);s.start(0);
 const b=await c.startRendering(),wL=b.getChannelData(0),wR=b.getChannelData(1);let dif=0;for(let i=0;i<n;i++){dif=Math.max(dif,Math.abs(wL[i]-cL[i]),Math.abs(wR[i]-cR[i]))}res.dif=dif;
 let e=0;for(let i=0;i<n;i++)e+=wL[i]*wL[i]+wR[i]*wR[i];res.rms=+(10*Math.log10(e/(2*n)+1e-20)).toFixed(5);
 const hb=await crypto.subtle.digest('SHA-256',new Uint8Array([...new Uint8Array(wL.buffer),...new Uint8Array(wR.buffer)]));res.hash=[...new Uint8Array(hb)].slice(0,6).map(x=>x.toString(16).padStart(2,'0')).join('');
 /* glide: Smooth 0, depth 100 -> 30 at frame 4096 (inside the dip): steps stay small, and after the glide the output equals a device made with depth 30 */
 const p0=ftVsP(Object.assign({},FXPRE.ftvs.k4[1],{soft:0}),sr),p1=ftVsP(Object.assign({},FXPRE.ftvs.k4[1],{soft:0,depth:30}),sr),one=new Float32Array(n).fill(.5);
 const[gL]=core({sr,p:p0,tm,inL:one,inR:one,at:4096,p2:p1}),[fL]=core({sr,p:p1,tm,inL:one,inR:one});let st=0;for(let i=4097;i<4096+400;i++)st=Math.max(st,Math.abs(gL[i]-gL[i-1]));res.step=st;
 let after=0;for(let i=4096+320;i<n;i++)after=Math.max(after,Math.abs(gL[i]-fL[i]));res.after=after;
 const[hL]=core({sr,p:p0,tm,inL:one,inR:one}),[jL]=core({sr,p:p0,tm,inL:one,inR:one,at:4096,p2:JSON.parse(JSON.stringify(p0))});let same=0;for(let i=0;i<n;i++)same=Math.max(same,Math.abs(hL[i]-jL[i]));res.same=same;
 /* the old behaviour for scale: depth jumps in one sample */
 res.jumpOld=Math.abs(gL[4095]-fL[4096]);res.pre=Math.abs(gL[4095]-gL[4094]);
 return res})()"""
with sync_playwright() as pw:
    b = pw.chromium.launch(args=ARGS); pg = b.new_context(viewport={'width': 1600, 'height': 1000}).new_page(); logs = []
    pg.on('pageerror', lambda e: logs.append(str(e)[:300]))
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(status=200, content_type='text/html', body=SRC) if r.request.url.endswith('.html') else r.fulfill(status=404, body='')))
    pg.add_init_script(INIT); pg.goto('https://app.test/index.html'); pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version", timeout=120000); pg.wait_for_timeout(2500)
    R = lambda c: pg.evaluate("c=>AudioLab.run(c)", c)
    J = lambda c: json.loads(R("JSON.stringify(" + c + ")"))
    cyc = J("FXSEL.ftvs.find(s=>s[0]==='cyc')[2].map(x=>x[0])")
    ok(cyc == ['1/16', '1/8', '1/4', '1/2', '1', '2', '4'], 'Length offers 1/16 note to 4 bars', cyc)
    ok(J("[ftVsBeats({cyc:'1/16'}),ftVsBeats({cyc:'4'}),ftVsBeats({cyc:'1/4'})]") == [.25, 16, 1], 'cycle lengths in beats')
    names = J("Object.values(FXPRE.ftvs).map(x=>x[0])")
    ok(not any(('Kickstart' in x or 'LFOTool' in x) for x in names) and sum(1 for x in names if x.startswith('Psytrance and EDM|')) == 6, 'six psytrance and EDM presets, no product names', names)
    R("window.__P=" + TEST.replace('%INPUT%', INPUT).replace('%CORE%', CORE) + ";0"); r = pg.evaluate("()=>window.__P")
    ok(r['dif'] == 0, 'the worklet in an offline render equals the core bit for bit', r['dif'])
    if PIN.get('hash'):
        ok(r['rms'] == PIN['rms'] and r['hash'] == PIN['hash'], 'pinned render: level and hash', (r['rms'], r['hash'], PIN))
    else:
        json.dump({'rms': r['rms'], 'hash': r['hash']}, open(PIN_FILE, 'w')); print('pin written', r['rms'], r['hash'])
    ok(r['jumpOld'] > .1 and r['step'] < .02 and r['step'] < r['jumpOld'] / 8, 'depth 100 to 30 inside a dip: no step larger than 0.02 (without the glide it jumps at once)', (r['step'], r['jumpOld'], r['pre']))
    ok(r['after'] == 0, 'after the 6 ms glide the output equals a device made with the new depth, bit for bit', r['after'])
    ok(r['same'] == 0, 'the same settings sent again change nothing, bit for bit', r['same'])
    sn = J("(()=>{const p=Object.assign({},FXPRE.ftvs.md16[1]);p.pts=p.pts.map(q=>Object.assign({},q));const o=HND.ftvs(p,560,200);const H=o.find(h=>h.l==='Point 2');H.drag(8+544*.3,100);return [p.pts[1].x,mdShStep(p)]})()")
    ok(abs(sn[0] / sn[1] - round(sn[0] / sn[1])) < 1e-6 and sn[1] == .125, 'snap inside a 1/16 cycle: points land on eighths of the cycle', sn)
    ok(not logs, 'no page errors', logs)
    b.close()
print('\n%d failed' % len(FAIL) if FAIL else '\nall passed'); sys.exit(1 if FAIL else 0)
