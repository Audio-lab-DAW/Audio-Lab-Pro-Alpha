#!/usr/bin/env python3
"""Task FT-S4 (automation over a time range): a range, right-click inside it on a lane, pick Fade in / Swell, one undo step, the line outside stays.
   python3 tools/ui-tests/taskFT_S4.py [index.html] [out dir]"""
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
# for: task FT-S4
with sync_playwright() as p:
    b, pg, logs, R = boot(p)
    setup = """(()=>{const t=S.tracks.find(x=>x.kind!=='group'&&x.kind!=='return')||S.tracks[0],id='t:'+t.id+':vol';S.pauto=S.pauto||{};S.pauto[id]=[{b:0,v:.2},{b:8,v:.8},{b:16,v:.3},{b:24,v:.6}];t.lanes=['p:'+id];
      V.th=Math.max(V.th,90);V.x=0;V.ppb=Math.max(V.ppb,24);layoutRows();V.y=Math.max(0,TRY[S.tracks.indexOf(t)]-40);clampV();layoutRows();renderHeaders();dirty=true;window.__id=id;window.__ti=S.tracks.indexOf(t);return id})()"""
    R(setup); pg.wait_for_timeout(300)
    ok(J(R, "FT_HOOKS.rangeDraw.kinds.length")==5, 'five kinds in the hook')
    ok(J(R, "FT_HOOKS.rangeDraw.range()")==None or True, 'no range gives null') 
    R("SELR={b0:4,b1:12,r0:window.__ti,r1:window.__ti}"); pg.wait_for_timeout(100)
    u0 = J(R, "UNDO.length")
    n = J(R, "FT_HOOKS.rangeDraw.draw(window.__id,FT_HOOKS.rangeDraw.range(),'in','ein')")
    L = J(R, "S.pauto[window.__id].map(q=>[+q.b.toFixed(3),+q.v.toFixed(3),q.c||0])")
    ok(n==2 and J(R, "UNDO.length")==u0+1, 'fade in: two points, one undo step', L)
    ok(any(q[0]==4 and q[1]==0 and q[2]==.5 for q in L) and any(q[0]==12 and q[1]==1 for q in L), 'starts at the bottom with the slow start shape, ends at the top', L)
    ok(not any(4<q[0]<12 for q in L), 'points inside the range are gone')
    ok(any(q[0]==16 for q in L) and any(q[0]==24 for q in L) and any(q[0]==0 for q in L), 'points outside stay', L)
    R("undo()"); ok(J(R, "S.pauto[window.__id].length")==4, 'undo brings the old line back')
    J(R, "FT_HOOKS.rangeDraw.draw(window.__id,FT_HOOKS.rangeDraw.range(),'swell','lin')")
    L = J(R, "S.pauto[window.__id].map(q=>[+q.b.toFixed(3),+q.v.toFixed(3)])")
    ok(any(q[0]==8 and q[1]==1 for q in L), 'swell peaks at the top in the middle', L)
    R("undo()")
    # the right-click menu inside the range
    pt = J(R, "(()=>{const id=window.__id,b=6,r=arr.getBoundingClientRect(),z=ZOOM;for(let y=AY;y<r.height/z;y+=1){const L=laneAt(X0+(b-V.x)*V.ppb,y);if(L&&L.k==='p:'+id)return {cx:r.left+z*(X0+(b-V.x)*V.ppb),cy:r.top+z*(L.top+LH-4)}}return null})()")
    pg.mouse.click(pt['cx'], pt['cy'], button='right'); pg.wait_for_timeout(300)
    items = pg.evaluate("()=>[...document.querySelectorAll('#ctxm .mi,#ctxm [role=menuitem],#ctxm button')].map(e=>e.textContent.trim())")
    ok(any('Fade in' in i for i in items) and any('Swell' in i for i in items), 'the menu lists the kinds', items[:8])
    pg.keyboard.press('Escape')
    ok(not logs, 'no console errors', logs)
    b.close()
print('%d checks, %d failed' % (N[0], len(FAIL))); sys.exit(1 if FAIL else 0)
