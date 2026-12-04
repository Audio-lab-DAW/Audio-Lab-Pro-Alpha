#!/usr/bin/env python3
"""Task FT-F19 (step fx): the worklet alone (bypass bit for bit, filter, pan, width, crush) and the device.
   python3 tools/ui-tests/taskFT_F19.py [index.html] [out dir]"""
# for: task FT-F19

import sys, os, json
import sys as _ws_sys, os as _ws_os; _ws_sys.path.insert(0, _ws_os.path.join(_ws_os.path.dirname(_ws_os.path.abspath(__file__)), '../test-songs')); from alsong import alsong  # task WS-F: the test songs
from playwright.sync_api import sync_playwright
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
OUT = sys.argv[2] if len(sys.argv) > 2 else '.'
os.makedirs(OUT, exist_ok=True)
SRC = open(F, encoding='utf-8').read()
ARGS = ["--autoplay-policy=no-user-gesture-required", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"]
FAIL = []; N = [0]
def ok(c, m, d=''):
    N[0] += 1; print(('ok   ' if c else 'FAIL ') + m + (('   ' + str(d)[:300]) if d != '' else ''), flush=True)
    if not c: FAIL.append(m)
# the fake MIDI system: FAKEMIDI.plug(name), .unplug(name), .msg(name,[bytes]); every byte AudioLab sends lands in FAKEMIDI.sent
FAKE = r"""(()=>{const F=window.FAKEMIDI={sent:[],asked:[],refuse:!!window.__refuseSysex,acc:null};
 const acc={inputs:new Map(),outputs:new Map(),onstatechange:null,sysexEnabled:false};F.acc=acc;
 const fire=p=>{if(acc.onstatechange)acc.onstatechange({port:p})};
 F.plug=(name,man,outName)=>{/* from v0.261 (task HF1) a control surface works only once the user turned it on in Controllers: these tests turn every fake device on */try{AudioLab.run('UI.ctlOn=Object.assign({},UI.ctlOn||{},{'+JSON.stringify(name)+':1})')}catch(e){}const id='in-'+name,oid='out-'+name;const i={id,name,manufacturer:man||'Fake',type:'input',state:'connected',onmidimessage:null};
   const o={id:oid,name:outName||name,manufacturer:man||'Fake',type:'output',state:'connected',send(d){F.sent.push({port:o.name,data:Array.from(d),t:performance.now()})}};
   acc.inputs.set(id,i);acc.outputs.set(oid,o);fire(i)};
 F.unplug=name=>{const i=acc.inputs.get('in-'+name),o=acc.outputs.get('out-'+name);if(i){i.state='disconnected';acc.inputs.delete(i.id)}if(o){o.state='disconnected';acc.outputs.delete(o.id)}fire(i)};
 F.msg=(name,b)=>{const i=acc.inputs.get('in-'+name);if(i&&i.onmidimessage)i.onmidimessage({data:new Uint8Array(b)})};
 Object.defineProperty(navigator,'requestMIDIAccess',{configurable:true,value:o=>{F.asked.push(!!(o&&o.sysex));if(o&&o.sysex&&F.refuse)return Promise.reject(new DOMException('SysEx refused','NotAllowedError'));acc.sysexEnabled=!!(o&&o.sysex);return Promise.resolve(acc)}})})()"""
INIT = "if(!sessionStorage.getItem('c1i')){sessionStorage.setItem('c1i','1');localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1}))}"

def boot(p, refuse=False, dsf=1):
    b = p.chromium.launch(args=ARGS)
    ctx = b.new_context(viewport={'width': 1600, 'height': 1000}, device_scale_factor=dsf); pg = ctx.new_page(); logs = []
    def con(m):
        if (m.type == 'error' and 'fetching the script' not in m.text) or (m.type == 'warning' and 'nominal range' not in m.text and 'GPU stall' not in m.text and 'willReadFrequently' not in m.text): logs.append(m.type + ': ' + m.text[:200])
    pg.on('console', con); pg.on('pageerror', lambda e: logs.append('pageerror: ' + str(e)[:300]))
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(status=200, content_type='text/html', body=SRC) if r.request.url.endswith('.html') else r.fulfill(status=404, body='')))
    pg.add_init_script(INIT + (';window.__refuseSysex=1;' if refuse else ';') + FAKE)
    pg.goto('https://app.test/index.html'); pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version", timeout=120000); pg.wait_for_timeout(3500)
    pg.evaluate("()=>{for(const i of['splash','liteNote']){const s=document.getElementById(i);if(s)s.remove()}}")
    R = lambda c: pg.evaluate("c=>AudioLab.run(c)", c)
    return b, pg, logs, R
J = lambda R, c: json.loads(R("JSON.stringify(" + c + ")"))


import struct
HEAD_DONE=1
DIRECT = """async o=>{const c=new OfflineAudioContext(2,o.n,o.sr);const s=c.createBufferSource(),bf=c.createBuffer(2,o.n,o.sr);for(let i=0;i<o.n;i++){bf.getChannelData(0)[i]=o.l(i);bf.getChannelData(1)[i]=o.r(i)}
 s.buffer=bf;SIDE_B0=0;const X=ftSfNode(c);X.set(o.p);s.connect(X.in);X.out.connect(c.destination);s.start(0);const b=await c.startRendering();return[Array.from(b.getChannelData(0)),Array.from(b.getChannelData(1))]}"""
def run(R,pg,p,l,r,n=48000,sr=48000):
    code="(%s)(%s)"%(DIRECT.replace('o.l(i)',l).replace('o.r(i)',r),json.dumps({'n':n,'sr':sr,'p':p}))
    R('window.__P=('+code+');0'); return pg.evaluate('()=>window.__P')
def rms(a): return (sum(x*x for x in a)/max(1,len(a)))**.5
with sync_playwright() as p:
    b, pg, logs, R = boot(p)
    import numpy as np
    v = R("VERSION"); ok(tuple(map(int, v.split('.'))) >= (0, 599), 'version 0.599 or later', v)
    ok(J(R, "!!FXDEF.ftsf&&FXDEF.ftsf.name==='Step FX'&&FBG.some(g=>g[2].includes('ftsf'))"), 'Step FX is a device in the Modulation group')
    ok(J(R, "Object.keys(FXPRE.ftsf).length")>=10, 'presets')
    ok(J(R, "S.tracks.every(t=>t.fx.every(f=>f.type!=='ftsf'))"), 'older songs untouched')
    R("S.bpm=120;S.tempo=[];TMC=null")
    n=96000; ii=np.arange(n); ramp="(i%96000)/96000"; sine="Math.sin(i*2*Math.PI*1234.567/48000)*.5"
    def pat(d):
        S=[{'t':0,'a':.6} for _ in range(16)]
        for k,(t,a) in d.items(): S[k]={'t':t,'a':a}
        return {'div':'16','mix':100,'steps':S}
    x=(np.sin(ii*2*np.pi*1234.567/48000)*.5).astype(np.float32)
    o=run(R,pg,pat({}),sine,sine,n=n); ok(np.array_equal(np.array(o[0],dtype=np.float32),x),'all steps empty: bit for bit')
    o=np.array(run(R,pg,pat({0:(3,1.0)}),sine,sine,n=n)[0])
    ok(rms(o[3000:5500])<.02 and rms(o[7000:11000])>.3,'gate: the end of step 1 is cut, step 2 is clean',(rms(o[3000:5500]),rms(o[7000:11000])))
    o=np.array(run(R,pg,pat({4:(4,.9)}),sine,sine,n=n)[0])
    ok(len(np.unique(np.round(o[26000:29000],6)))<60 and len(np.unique(np.round(o[32000:35000],6)))>200,'crush: step 5 has few levels, step 6 is clean')
    ir=np.arange(n)%96000/96000.
    o=np.array(run(R,pg,pat({2:(2,1.0)}),ramp,ramp,n=n)[0])
    ok(o[13000]>o[16000] and abs(o[13000]-ir[12000-1-1000])<2e-3,'reverse: step 3 plays the audio before it backwards',(o[13000],o[16000],ir[10999]))
    o=np.array(run(R,pg,pat({1:(1,.5)}),ramp,ramp,n=n)[0])
    ok(abs(o[9000]-ir[6000])<2e-3 and abs(o[10600]-ir[6100])<2e-3,'stutter: the first quarter of step 2 repeats',(o[9000],ir[6000],o[10600],ir[6100]))
    R("(()=>{const t=S.tracks[0];selT=t.id;t.fx.push(mkFx('ftsf'));renderFx&&renderFx()})()")
    ok(J(R,"S.tracks[0].fx.some(f=>f.type==='ftsf'&&f.p.steps.length===16)"),'device made with 16 steps')
    R("(()=>{const f=S.tracks[0].fx.find(f=>f.type==='ftsf');pushUndo();NACT.ftsf.clr(f)})()")
    ok(J(R,"S.tracks[0].fx.find(f=>f.type==='ftsf').p.steps.every(s=>!s.t)"),'Clear empties the row')
    R("undo()")
    ok(J(R,"S.tracks[0].fx.find(f=>f.type==='ftsf').p.steps.some(s=>s.t)"),'undo brings the pattern back')
    ok(J(R,"(()=>{const f=S.tracks[0].fx.find(f=>f.type==='ftsf');return JSON.parse(JSON.stringify(f.p)).steps.length===16})()"),'saves as plain data')
    ok(not logs,'no console errors',logs[:3])
    b.close()
print('%d checks, %d failed'%(N[0],len(FAIL))); sys.exit(1 if FAIL else 0)
