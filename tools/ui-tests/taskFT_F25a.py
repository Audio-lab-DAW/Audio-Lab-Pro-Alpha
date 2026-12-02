#!/usr/bin/env python3
"""Task FT-F25a (Reference A/B, part 1): loudness measure (EBU 997 Hz check, gating), the match within 0.2 LU, up to eight references, the flip key,
the same song position or the cue, a cross-fade without a click, the mix untouched until a reference exists.
   python3 tools/ui-tests/taskFT_F25a.py [index.html] [out dir]"""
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


# for: task FT-F25a
import math
JS_BUF = """(sec,sr,f)=>{const n=Math.round(sec*sr),b=new AudioBuffer({length:n,numberOfChannels:2,sampleRate:sr});for(let c=0;c<2;c++){const x=b.getChannelData(c);for(let i=0;i<n;i++)x[i]=f(i/sr,c)}return b}"""
with sync_playwright() as p:
    b, pg, logs, R = boot(p, dsf=1.75)
    pg.set_viewport_size({'width': 2194, 'height': 1139}); pg.wait_for_timeout(500)
    v = R("VERSION"); ok(tuple(map(int, v.split('.'))) >= (0, 510), 'version 0.510 or later', v)
    ok(J(R, "SCA.some(a=>a.id==='ref.flip'&&a.d==='Shift+X')&&SCA.some(a=>a.id==='ref.panel')"), 'commands ref.flip and ref.panel')
    ok(J(R, "typeof FT_HOOKS.reference.flip==='function'"), 'hook FT_HOOKS.reference')
    ok(J(R, "!FTR.mixG&&FTR.slots.length===0"), 'no reference: the audio graph is untouched')
    R("window.mk=" + JS_BUF)
    # EBU Tech 3341 check: 997 Hz sine, -23 dBFS peak in both channels reads -23.0 LUFS
    L = J(R, "(async()=>{const b=mk(8,48000,(t)=>Math.pow(10,-23/20)*Math.sin(2*Math.PI*997*t));return await ftrLufs(b)})()") if False else R("(async()=>{const b=mk(8,48000,(t)=>Math.pow(10,-23/20)*Math.sin(2*Math.PI*997*t));return await ftrLufs(b)})()")
    ok(abs(L + 23.0) <= .2, '997 Hz at -23 dBFS reads -23.0 LUFS within 0.2', L)
    # gating: 6 s loud then 6 s of silence and 3 s 40 dB lower: the quiet parts do not count
    L2 = R("(async()=>{const b=mk(15,48000,(t)=>(t<6?Math.pow(10,-20/20):t<12?0:Math.pow(10,-60/20))*Math.sin(2*Math.PI*997*t));return await ftrLufs(b)})()")
    ok(abs(L2 + 20.0) <= .2, 'gating leaves out silence and a part 40 dB lower', L2)
    # the match: three references at very different levels, target -9: after the gain each measures -9 within 0.2
    R("FTR.target='b'")
    res = R("""(async()=>{const out=[];for(const d of[-30,-18,-6]){const s=FT_HOOKS.reference.addBuf(mk(60,44100,(t,c)=>Math.pow(10,d/20)*Math.sin(2*Math.PI*(220+c*3)*t)+Math.pow(10,(d-8)/20)*Math.sin(2*Math.PI*3100*t)),'Level '+d);await s.p;
      const i=FTR.slots.indexOf(s),g=FT_HOOKS.reference.gainDb(i),b=s.buf,o=new AudioBuffer({length:b.length,numberOfChannels:2,sampleRate:b.sampleRate});for(let c=0;c<2;c++){const x=b.getChannelData(c),y=o.getChannelData(c);for(let k=0;k<x.length;k++)y[k]=x[k]*Math.pow(10,g/20)}out.push([d,s.lufs,g,await ftrLufs(o)])}return out})()""")
    ok(all(abs(r[3] + 9) <= .2 for r in res), 'three references at -30, -18 and -6 dB all match -9 LUFS within 0.2 LU', res)
    ok(J(R, "FTR.slots.length")==3, 'three references in the list')
    # eight is the most
    R("for(let i=0;i<7;i++)FT_HOOKS.reference.addBuf(mk(1,44100,()=>0),'Extra'+i)")
    ok(J(R, "FTR.slots.length")==8, 'eight references at most', J(R, "FTR.slots.length"))
    R("FTR.slots.splice(3,5);FTR.slots.forEach(s=>s.lufs=s.lufs)")
    # the panel
    R("ftrOpen()"); pg.wait_for_timeout(400)
    ok(J(R, "document.querySelectorAll('.ftrr[class*=ftrr]').length")>=3, 'the panel lists the references')
    pg.screenshot(path=os.path.join(OUT, 'ftF25a_dark.png'))
    # playback: flip at the same position, then at the cue
    R("pos=8*4;start()"); pg.wait_for_timeout(1500)
    pg.keyboard.press('Shift+X'); pg.wait_for_timeout(600)
    ok(J(R, "FTR.act")==0, 'Shift+X flips to the first reference', J(R, "FTR.act"))
    ok(J(R, "!!FTR.mixG"), 'the graph is wired once a reference is used')
    ok(J(R, "!!FTR.src&&FTR.si===0"), 'the reference plays while the song plays')
    ok(J(R, "Math.abs(FTR.off-curDisp()*60/S.bpm)<4"), 'it started at the song position (seconds)', R("[FTR.off,curDisp()*60/S.bpm]"))
    ok(J(R, "FTR.mixG.gain.value<.02&&FTR.refG.gain.value>.98"), 'the mix is out and the reference is in after the fade', R("[FTR.mixG.gain.value,FTR.refG.gain.value]"))
    pg.keyboard.press('Shift+X'); pg.wait_for_timeout(600)
    ok(J(R, "FTR.act===-1&&FTR.mixG.gain.value>.98&&FTR.refG.gain.value<.02"), 'Shift+X again returns to the mix')
    ok(J(R, "!FTR.src"), 'the reference source is stopped after the fade')
    R("FTR.slots[0].at='cue';FTR.slots[0].cue=2.5"); R("ftrSel(0)"); pg.wait_for_timeout(500)
    ok(abs(J(R, "FTR.off") - 2.5) < .01, 'at its own cue the reference starts at the cue', J(R, "FTR.off"))
    # no click: tap the reference path, flip in and out around a steady tone
    R("""ftrSel(-1);FTR.slots[0].at='pos';FTR.slots[0].buf=mk(60,48000,(t)=>.5*Math.sin(2*Math.PI*200*t));FTR.slots[0].lufs=-6;FTR.target='b'""")
    R("""(async()=>{window.__cl=[];const code='registerProcessor("tap",class extends AudioWorkletProcessor{process(i){const x=i[0][0];if(x&&x.length)this.port.postMessage(x.slice());return true}})';
      await ctx.audioWorklet.addModule(URL.createObjectURL(new Blob([code],{type:'text/javascript'})));const n=new AudioWorkletNode(ctx,'tap',{numberOfOutputs:1,outputChannelCount:[1]});let last=0;n.port.onmessage=e=>{for(const y of e.data){window.__cl.push(Math.abs(y-last));last=y}};FTR.refG.connect(n);n.connect(ctx.destination)})()""")
    pg.wait_for_timeout(300); R("window.__cl.length=0"); R("ftrSel(0)"); pg.wait_for_timeout(500); R("ftrSel(-1)"); pg.wait_for_timeout(500)
    mx = R("[window.__cl.length,Math.max(0,...window.__cl)]")
    ok(mx[0] > 20000 and mx[1] < .03, 'the flip in and out is a fade: largest step between samples %.4f (a sine of that level steps up to 0.013)' % mx[1], mx)
    # the old single-reference door still works
    R("refRemove()"); ok(J(R, "FTR.slots.length")==2, 'refRemove removes one reference from the list')
    R("stop()")
    # Light
    li = R("(()=>{const l=(window.TM_HOOKS&&TM_HOOKS.list?TM_HOOKS.list():[]).find(x=>x.modes&&x.modes.includes('light')&&x.id!==document.documentElement.dataset.theme);if(!l)return '';tmApply(l.id);return l.id})()")
    pg.wait_for_timeout(2000); R("ftrOpen()"); R("ftrPaint()"); pg.wait_for_timeout(800); pg.screenshot(path=os.path.join(OUT, 'ftF25a_light.png'))
    logs=[l for l in logs if 'ScriptProcessor' not in l and '404' not in l]
    ok(not logs, 'no console errors', logs[:3])
    b.close()
print('%d checks, %d failed' % (N[0], len(FAIL)))
sys.exit(1 if FAIL else 0)
