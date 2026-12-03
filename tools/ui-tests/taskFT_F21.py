#!/usr/bin/env python3
# for: task FT-F21
"""Task FT-F21 (FX throws): hold Throw, the send goes up and back, one undo step, written as a send lane, rendered in an export.
   python3 tools/ui-tests/taskFT_F21.py [index.html] [out dir]"""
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
    R("(()=>{retNew();})()")
    info = R("""(()=>{const rt=S.tracks.filter(t=>t.kind==='return').pop();const t=S.tracks.find(t=>t.kind!=='return'&&t.kind!=='group');selT=t.id;t.sends={};
      t.clips.length=0;if(t.kind==='inst')t.clips.push(mkClip({start:0,len:8,name:'T',notes:Array.from({length:32},(_,i)=>({p:48,s:i*.25,l:.2,v:110}))}));return{rid:rt.id,tid:t.id,n:S.tracks.length}})()""")
    rid, tid = info['rid'], info['tid']
    ok(R("typeof FT_HOOKS.throwFx==='object'&&typeof ftTDown==='function'"), 'hook and functions exist')
    ok(R("paEnum().some(e=>e.id==='t:%s:sd-%s')" % (tid, rid)), 'send is an automation target')
    ok(R("paOwner('t:%s:sd-%s')===trkById('%s')" % (tid, rid, tid)), 'owner of the send lane is the source track')
    # stopped: hold and release, send goes up and returns, no lane written
    n0 = R("undoSnap&&UNDO.length")
    ok(R("ftTDown('%s')" % rid), 'throw down')
    ok(abs(R("S.tracks.find(t=>t.id==='%s').sends['%s']" % (tid, rid)) - 0.8) < 1e-6, 'send at the throw level while held')
    R("ftTUp()")
    ok(R("(S.tracks.find(t=>t.id==='%s').sends||{})['%s']||0" % (tid, rid)) == 0, 'send back to 0 on release')
    ok(R("!(S.pauto&&S.pauto['t:%s:sd-%s'])" % (tid, rid)), 'stopped: nothing written')
    ok(R("UNDO.length")==n0+1, 'one undo step', R("UNDO.length")-n0)
    R("undo()")
    # playing: written
    R("start()"); pg.wait_for_timeout(700)
    R("ftTDown('%s')" % rid); pg.wait_for_timeout(900); R("ftTUp()"); pg.wait_for_timeout(200)
    pts = R("(S.pauto['t:%s:sd-%s']||[]).map(q=>[+q.b.toFixed(3),+q.v.toFixed(3)])" % (tid, rid))
    ok(len(pts) == 4 and pts[1][1] > 0.3 and pts[0][1] == 0 and pts[3][1] == 0 and pts[2][1] == pts[1][1], 'written as a step up and down', pts)
    ok(R("S.tracks.find(t=>t.id==='%s').lanes.includes('p:t:%s:sd-%s')" % (tid, tid, rid)), 'lane shown on the track')
    R("stop()")
    # mixer button
    R("openMixer()"); pg.wait_for_timeout(600)
    ok(pg.locator('.ftth').count() >= 1, 'Throw button on the return strip', pg.locator('.ftth').count())
    pg.locator('.ftth').last.dispatch_event('pointerdown', {'button': 0}); pg.wait_for_timeout(150)
    ok(R("!!FT_HOOKS.throwFx.active()"), 'pointer down throws'); pg.locator('.ftth').last.dispatch_event('pointerup', {'button': 0}); pg.wait_for_timeout(100)
    ok(R("!FT_HOOKS.throwFx.active()"), 'pointer up lets go')
    # export: the send adds sound only inside the throw (difference between a render with the lane and one without)
    res = R("""(async()=>{const t=S.tracks.find(t=>t.id==='%s');S.pauto={};t.sends={};const r=S.tracks.find(t=>t.id==='%s');t.vol=1;S.master=1;
      const rd=async()=>{const bf=await renderMix(48000,0,4,0,false,null,false);return bf.getChannelData(0).slice()};
      const A=await rd();S.pauto['t:%s:sd-%s']=[{b:0,v:0},{b:0.02,v:0},{b:1,v:0},{b:1.02,v:.9},{b:3,v:.9},{b:3.02,v:0}];const B=await rd();
      const spb=Math.floor(60/S.bpm*48000);const rms=(a,z)=>{let s=0;const i0=Math.floor(a*spb),i1=Math.floor(z*spb);for(let i=i0;i<i1;i++){const d=B[i]-A[i];s+=d*d}return Math.sqrt(s/Math.max(1,i1-i0))};
      let ea=0,eb=0;for(let i=0;i<A.length;i++){ea+=A[i]*A[i];eb+=B[i]*B[i]}return{a:rms(.1,.9),b:rms(1.3,2.8),c:rms(3.3,3.9),ret:r.fx.length,ea:Math.sqrt(ea/A.length),eb:Math.sqrt(eb/B.length),sel:t.kind,nc:t.clips.length,mute:t.mute,keys:Object.keys(S.pauto).length}})()""" % (tid, rid, tid, rid))
    ok(res['b'] > 1e-4 and res['a'] < res['b'] * 0.02 and res['c'] < res['b'] * 0.02, 'export plays the send lane (extra sound only inside the throw)', res)
    ok(not [l for l in logs if 'pageerror' in l], 'no page errors', logs[:3])
    b.close()
print('%d checks, %d failed' % (N[0], len(FAIL)))
sys.exit(1 if FAIL else 0)
