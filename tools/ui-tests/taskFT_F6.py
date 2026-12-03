#!/usr/bin/env python3
# for: task FT-F6
"""Task FT-F6 (crossfades and glue for audio clips).
   python3 tools/ui-tests/taskFT_F6.py [index.html] [out dir]"""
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

with sync_playwright() as p:
    b, pg, logs, R = boot(p)
    R("""(()=>{const t=S.tracks.find(t=>t.kind==='audio');S.tracks.forEach(q=>q.clips.length=0);
      const mk=(n)=>{const sr=ctx.sampleRate,B=ctx.createBuffer(2,sr*4,sr);for(let c=0;c<2;c++){const d=B.getChannelData(c);for(let i=0;i<d.length;i++)d[i]=.5*Math.sin(i*.05*(n+1))}return addBuf(B)};
      const bpm=S.bpm,sb=4*bpm/60;/* 4 s of sound in beats */
      const a=mkClip({start:0,len:2,name:'A',buf:mk(0),dur:4,gain:0,fi:0,fo:0}),b=mkClip({start:2.5,len:2,name:'B',buf:mk(1),dur:4,gain:0,fi:0,fo:0,off:1});
      t.clips.push(a,b);window.__t=t.id;window.__a=a.id;window.__b=b.id;dirty=true})()""")
    r = R("(()=>{const f=findClip(__a),g=findClip(__b);const u=UNDO.length;const x=FT_HOOKS.crossfade.make(__t,__a,__b,'power');return{ok:x.ok,a:[f.c.start,f.c.len,f.c.fo,f.c.foc],b:[g.c.start,g.c.off,g.c.fi,g.c.fic],u:UNDO.length-u}})()")
    ok(r['ok'] and r['u'] == 1, 'crossfade across a gap is one undo step', r)
    ok(abs(r['a'][0] + r['a'][1] - (r['b'][0])) > 0.01 and r['a'][2] > 0.01 and abs(r['a'][2] - r['b'][2]) < 1e-3, 'clips overlap and both fades have the overlap length', r)
    ok(r['a'][3] == .5 and r['b'][3] == .5, 'equal power shape')
    R("undo()"); pg.wait_for_timeout(100)
    r = R("(()=>{const f=findClip(__a).c;return[f.len,f.fo||0]})()")
    ok(r[0] == 2 and r[1] == 0, 'undo restores the clip', r)
    ok(R("FT_HOOKS.crossfade.next(__t,__a)") == R("__b"), 'next clip found')
    ok(R("(()=>{const x=FT_HOOKS.crossfade.make(__t,__a,__b,'linear');return x.ok&&findClip(__a).c.foc===0})()"), 'linear shape')
    n = R("S.tracks.find(t=>t.id===__t).clips.length")
    ok(R("FT_HOOKS.crossfade.glue(__t,[__a,__b])") is not None, 'glue runs')
    for _ in range(120):
        if R("!FTX6_BUSY&&S.tracks.find(t=>t.id===__t).clips.length===1"): break
        pg.wait_for_timeout(500)
    g = R("(()=>{const c=S.tracks.find(t=>t.id===__t).clips[0];const B=BUFS.get(c.buf).buf;let pk=0;const d=B.getChannelData(0);for(let i=0;i<d.length;i++)pk=Math.max(pk,Math.abs(d[i]));return{n:c.name,start:c.start,len:c.len,dur:B.duration,pk}})()")
    ok(n == 2 and g['n'].endswith('(glued)') and g['start'] == 0 and g['pk'] > .1 and g['pk'] < 1.01, 'two clips glued into one with sound', g)
    R("undo()"); pg.wait_for_timeout(200)
    ok(R("S.tracks.find(t=>t.id===__t).clips.length") == 2, 'one undo splits them again')
    ok(not logs, 'no page errors', logs)
    b.close()
print('%d checks, %d failed' % (N[0], len(FAIL))); sys.exit(1 if FAIL else 0)
