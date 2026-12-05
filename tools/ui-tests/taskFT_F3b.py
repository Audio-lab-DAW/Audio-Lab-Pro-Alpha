#!/usr/bin/env python3
"""Task FT-F3b (lane I2): the S-curve shape: a middle point, slow start then fast start; selected segments, S4 range fades, the .421 file.
   python3 tools/ui-tests/taskFT_F3b.py [index.html] [out dir]"""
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

import json
# for: task FT-F3b
with sync_playwright() as p:
    b, pg, logs, R = boot(p)
    setup = """(()=>{const t=S.tracks.find(x=>x.kind!=='group'&&x.kind!=='return')||S.tracks[0],id='t:'+t.id+':vol';S.pauto=S.pauto||{};S.pauto[id]=[{b:0,v:.2},{b:8,v:.8},{b:16,v:.3}];t.lanes=['p:'+id];
      V.th=Math.max(V.th,90);V.x=0;V.ppb=Math.max(V.ppb,24);layoutRows();V.y=Math.max(0,TRY[S.tracks.indexOf(t)]-40);clampV();layoutRows();renderHeaders();dirty=true;window.__id=id;return id})()"""
    R(setup); pg.wait_for_timeout(400)
    ok(J(R, "FT_HOOKS.curveShapes.shapes.some(s=>s.k==='s'&&s.n==='S-curve')"), 'the S-curve is among the shapes')
    pt = J(R, "(()=>{const id=window.__id,b=4,v=envAt(S.pauto[id],b,.5),r=arr.getBoundingClientRect(),z=ZOOM;let k=null;for(let y=AY;y<r.height/z;y+=1){const L=laneAt(X0+(b-V.x)*V.ppb,y);if(L&&L.k==='p:'+id){k=L;break}}return {cx:r.left+z*(X0+(b-V.x)*V.ppb),cy:r.top+z*(k.top+3+(1-v)*(LH-6))}})()")
    pg.mouse.click(pt['cx'], pt['cy'], button='right'); pg.wait_for_timeout(300)
    u0 = J(R, "UNDO.length")
    pg.evaluate("()=>{const e=[...document.querySelectorAll('#ctxm *')].find(e=>e.children.length<=2&&/S-curve/.test(e.textContent));e.click()}"); pg.wait_for_timeout(200)
    L = J(R, "S.pauto[window.__id]")
    ok(len(L) == 4 and abs(L[1]['b']-4) < 1e-9 and abs(L[1]['v']-.5) < 1e-9, 'a point goes in the middle of the segment', L)
    ok(L[0].get('c') == 0.5 and L[1].get('c') == -0.5, 'slow start then fast start', [q.get('c') for q in L])
    ok(J(R, "UNDO.length") == u0+1, 'one undo step')
    v1, v4, v7 = J(R, "[1,4,7].map(b=>envAt(S.pauto[window.__id],b,.5))")
    ok(v1 < .2+.6/8 and abs(v4-.5) < 1e-9 and v7 > .2+.6*7/8, 'slow at the start, halfway in the middle, settled near the end', (v1, v4, v7))
    ok(J(R, "(()=>{const L=S.pauto[window.__id];let p=-1;for(let b=0;b<=8;b+=.25){const v=envAt(L,b,.5);if(v<p-1e-9)return false;p=v}return true})()"), 'the line only rises')
    R("undo()"); ok(len(J(R, "S.pauto[window.__id]")) == 3 and not J(R, "S.pauto[window.__id][0].c||0"), 'undo brings the straight line back')
    # selected segments: each gets its own middle point
    R("(()=>{const L=S.pauto[window.__id];PSEL.id=window.__id;PSEL.ids=null;PSEL.set=new Set(L);FT_HOOKS.curveShapes.apply(window.__id,L[0],'s',true)})()")
    ok(J(R, "S.pauto[window.__id].map(q=>q.b)") == [0, 4, 8, 12, 16], 'two selected segments both become S-curves', J(R, "S.pauto[window.__id].map(q=>q.b)"))
    ok(J(R, "PSEL.set.size") == 5, 'the new middle points join the selection')
    # S4 range fade with the S shape
    R("(()=>{S.pauto[window.__id]=[{b:0,v:.5},{b:32,v:.5}];FTS4.shape='s';FT_HOOKS.rangeDraw.draw(window.__id,{a:8,b:16},'in')})()")
    L = J(R, "S.pauto[window.__id].filter(q=>q.b>=8&&q.b<=16)")
    ok([q['b'] for q in L] == [8, 12, 16] and L[0].get('c') == .5 and L[1].get('c') == -.5, 'a range fade in the S shape gets its middle point', L)
    R("FTS4.shape='lin'")
    # the .421 file keeps it
    rt = R("""(async()=>{const{blob}=await pfPack(curP());const u=await unpackProject(new File([blob],'x.421'));return JSON.stringify((u.project.pauto||{})[window.__id])})()""")
    ok(json.loads(rt) == J(R, "S.pauto[window.__id]"), 'the .421 file keeps the points and their curves')
    ok(not logs, 'no console errors', logs)
    b.close()
print('%d checks, %d failed' % (N[0], len(FAIL))); sys.exit(1 if FAIL else 0)
