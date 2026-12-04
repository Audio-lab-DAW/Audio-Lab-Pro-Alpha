#!/usr/bin/env python3
"""Task FT-F17 (multi shaper): the worklet alone (bypass bit for bit, filter, pan, width, crush) and the device.
   python3 tools/ui-tests/taskFT_F17.py [index.html] [out dir]"""
# for: task FT-F17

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
 s.buffer=bf;SIDE_B0=0;const X=ftMsNode(c);X.set(o.p);s.connect(X.in);X.out.connect(c.destination);s.start(0);const b=await c.startRendering();return[Array.from(b.getChannelData(0)),Array.from(b.getChannelData(1))]}"""
def run(R,pg,p,l,r,n=48000,sr=48000):
    code="(%s)(%s)"%(DIRECT.replace('o.l(i)',l).replace('o.r(i)',r),json.dumps({'n':n,'sr':sr,'p':p}))
    R('window.__P=('+code+');0'); return pg.evaluate('()=>window.__P')
def rms(a): return (sum(x*x for x in a)/max(1,len(a)))**.5
with sync_playwright() as p:
    b, pg, logs, R = boot(p)
    v = R("VERSION"); ok(tuple(map(int, v.split('.'))) >= (0, 594), 'version 0.594 or later', v)
    ok(J(R, "!!FXDEF.ftms&&FXDEF.ftms.name==='Multi Shaper'&&FBG.some(g=>g[2].includes('ftms'))"), 'the Multi Shaper is a device in the Modulation group')
    ok(J(R, "Object.keys(FXPRE.ftms).length")>=10, 'presets', J(R,"Object.values(FXPRE.ftms).map(x=>x[0])"))
    ok(J(R, "S.tracks.every(t=>t.fx.every(f=>f.type!=='ftms'))"), 'older songs untouched')
    R("S.bpm=120;S.tempo=[];TMC=null")
    sine = "Math.sin(i*2*Math.PI*1234.567/48000)*.5"
    # 1) all curves off: bit for bit the input
    P0 = J(R, "Object.assign({},FXPRE.ftms.fup[1],{on_flt:false})")
    o = run(R,pg,P0,sine,sine); exp=[float(__import__('math').sin(i*2*__import__('math').pi*1000/48000)*.5) for i in range(2000)]
    import numpy as np
    ii=np.arange(48000); x=(np.sin(ii*2*np.pi*1234.567/48000)*.5).astype(np.float32)
    ok(np.array_equal(np.array(o[0],dtype=np.float32),x), 'every curve off: the sound passes bit for bit')
    # 2) filter sweep, 1 bar at 120 BPM = 2 s: first half second dark, then open; use 2 s
    n=96000; ii=np.arange(n)
    hi="Math.sin(i*2*Math.PI*8000/48000)*.5"
    P1 = J(R, "Object.assign({},FXPRE.ftms.fup[1],{soft:0})")
    o = np.array(run(R,pg,P1,hi,hi,n=n)[0])
    print([round(rms(o[k:k+4000]),3) for k in range(0,n,8000)]);a=rms(o[2000:6000]); z=rms(o[n-6000:n-2000])
    ok(a < .08 and z > .3, 'filter sweep up: 8 kHz is dull at the bar start (%.3f) and open at its end (%.3f)'%(a,z))
    # 3) pan: hard left at start
    P2 = J(R, "Object.assign({},FXPRE.ftms.ping[1],{soft:0})")
    o = run(R,pg,P2,sine,sine,n=48000)
    L=np.array(o[0]);Rr=np.array(o[1])
    ok(rms(L[100:3000])>.5*.7 and rms(Rr[100:3000])<.01, 'ping-pong: first half beat only in the left ear', (rms(L[100:3000]),rms(Rr[100:3000])))
    ok(rms(Rr[14000:22000])>.3 and rms(L[14000:22000])<.01, 'second half of the cycle only in the right ear')
    # 4) width 0 = mono
    P3 = J(R, "Object.assign({},FXPRE.ftms.mono[1],{soft:0})")
    o = run(R,pg,P3,sine,"-"+sine,n=48000)
    L=np.array(o[0]);Rr=np.array(o[1])
    ok(rms(L[100:2000])<.01, 'width at 0: a pure side signal vanishes', rms(L[100:2000]))
    # 5) crush: quantises
    P4 = J(R, "Object.assign({},FXPRE.ftms.clast[1],{soft:0})")
    o = np.array(run(R,pg,P4,sine,sine,n=96000)[0])
    seg=o[int(1.8*48000):int(1.95*48000)]; ok(len(np.unique(np.round(seg,6)))<80 and len(np.unique(np.round(o[1000:20000],6)))>300, 'crush: the last beat has few levels, the rest is clean', (len(np.unique(np.round(seg,6)))))
    # 6) UI: add to a track, edit, undo, save
    R("(()=>{const t=S.tracks[0];selT=t.id;t.fx.push(mkFx('ftms'));renderFx&&renderFx()})()")
    ok(J(R,"S.tracks[0].fx.some(f=>f.type==='ftms'&&f.p.pts_flt.length>=2)"), 'device made with its curves')
    R("(()=>{const f=S.tracks[0].fx.find(f=>f.type==='ftms');pushUndo();f.p.tg='pan';NACT.ftms.add(f)})()")
    ok(J(R,"S.tracks[0].fx.find(f=>f.type==='ftms').p.pts_pan.length")==3, 'Add point works on the chosen curve')
    R("undo()")
    ok(J(R,"S.tracks[0].fx.find(f=>f.type==='ftms').p.pts_pan.length")==2, 'one undo step')
    ok(J(R,"(()=>{const f=S.tracks[0].fx.find(f=>f.type==='ftms');return JSON.parse(JSON.stringify(f.p)).pts_flt.length===f.p.pts_flt.length})()"), 'saves as plain data')
    ok(not_logs if False else not logs, 'no console errors', logs[:3])
    b.close()
print('%d checks, %d failed'%(N[0],len(FAIL))); sys.exit(1 if FAIL else 0)
