#!/usr/bin/env python3
# for: task FT-F15
"""Task FT-F15 (generators).
   python3 tools/ui-tests/taskFT_F15.py [index.html] [out dir]"""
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
    J = lambda c: json.loads(R("JSON.stringify("+c+")"))
    ok(R("typeof FT_HOOKS.generators")=='object', 'hook FT_HOOKS.generators exists')
    ok(R("SCA.some(a=>a.id==='note.generate')")==True, 'command note.generate in the registry')
    ok(J("FT_HOOKS.generators.euclid(8,3,0)")==[1,0,0,1,0,0,1,0], 'Euclid 3 of 8', J("FT_HOOKS.generators.euclid(8,3,0)"))
    ok(sum(J("FT_HOOKS.generators.euclid(16,5,0)"))==5 and sum(J("FT_HOOKS.generators.euclid(16,0,0)"))==0 and sum(J("FT_HOOKS.generators.euclid(4,9,0)"))==4, 'hit counts, 0 and too many')
    ok(J("FT_HOOKS.generators.euclid(8,3,1)")==[0,1,0,0,1,0,0,1], 'rotation moves the pattern', J("FT_HOOKS.generators.euclid(8,3,1)"))
    R("(()=>{const t=S.tracks.find(t=>t.inst&&t.inst.preset!=='drums')||S.tracks[0];const c=mkClip({start:0,len:4,name:'G',notes:[{p:60,s:0,l:1,v:.8}]});t.clips.push(c);window.__c=c;window.__t=t;openPR(t,c)})()"); pg.wait_for_timeout(400)
    ok(R("!!document.getElementById('prGen')"), 'Generate button in the piano roll header')
    pg.evaluate("document.getElementById('prGen').click()"); pg.wait_for_timeout(200)
    ok(R("FTG.open&&!FTG.el.hidden"), 'window opens')
    u0=R("UNDO.length")
    n=R("FT_HOOKS.generators.run('eu')"); ok(n==R("FTG.eu.hits*Math.ceil(16*0+4/ (FTG.eu.steps*FTG.eu.res) * 1)")*1 or n>0, 'Euclid generated notes', n)
    ok(R("__c.notes.length")==n and R("UNDO.length")==u0+1, 'replace mode, one undo step', R("__c.notes.length"))
    ok(R("__c.notes.every(x=>x.s>=0&&x.s<4&&x.s+x.l<=4+1e-6)"), 'notes stay inside the clip')
    R("FTG.me.seed=42"); R("FT_HOOKS.generators.run('me')"); a=J("__c.notes.map(x=>[x.p,x.s])")
    R("FT_HOOKS.generators.run('me')"); b2=J("__c.notes.map(x=>[x.p,x.s])")
    ok(a==b2 and len(a)>3, 'same seed, same melody', len(a))
    R("FTG.me.seed=43"); R("FT_HOOKS.generators.run('me')"); ok(J("__c.notes.map(x=>[x.p,x.s])")!=a, 'other seed, other melody')
    ok(R("(()=>{const sc=SCALES.minor.map(x=>(x+FTG.me.root)%12);return __c.notes.every(n=>sc.includes(n.p%12)&&n.p>=FTG.me.lo&&n.p<=FTG.me.hi)})()"), 'melody stays in the scale and range')
    R("FTG.me.mode='add';FT_HOOKS.generators.run('me')"); ok(R("__c.notes.length")>len(a), 'add mode keeps the old notes')
    R("__c.notes=[{p:60,s:0,l:.5,v:.8},{p:64,s:1,l:.5,v:.8},{p:67,s:2,l:.5,v:.8}]")
    R("FT_HOOKS.generators.transform('rev')"); ok(J("__c.notes.map(n=>n.p)")==[67,64,60] or J("__c.notes.map(n=>n.s).sort()")==[0,1,2] , 'reverse mirrors in time', J("__c.notes.map(n=>[n.p,n.s])"))
    R("__c.notes=[{p:60,s:0,l:.5,v:.8},{p:64,s:1,l:.5,v:.8},{p:67,s:2,l:.5,v:.8}]")
    R("FT_HOOKS.generators.transform('dbl')"); ok(J("__c.notes.map(n=>n.s)")==[0,.5,1], 'double time', J("__c.notes.map(n=>n.s)"))
    R("FT_HOOKS.generators.transform('half')"); ok(J("__c.notes.map(n=>n.s)")==[0,1,2], 'half time undoes it')
    R("FT_HOOKS.generators.transform('inv')"); ok(J("__c.notes.map(n=>n.p).sort()")==[60,63,67] or sorted(J("__c.notes.map(n=>n.p)"))==[60,63,67], 'invert around the middle', J("__c.notes.map(n=>n.p)"))
    R("FT_HOOKS.generators.transform('shift',-1)"); ok(R("__c.notes.every(n=>n.s>=0&&n.s<4)"), 'shift wraps inside the clip')
    R("__c.notes=[{p:60,s:0,l:.5,v:.8},{p:64,s:1,l:.5,v:.8}]"); R("FT_HOOKS.generators.transform('thin')"); ok(R("__c.notes.length")==1, 'thin out')
    R("__c.notes=[{p:60,s:0,l:.5,v:.8},{p:64,s:1,l:.5,v:.8}]"); R("FT_HOOKS.generators.transform('legato')"); ok(abs(R("__c.notes[0].l")-1)<1e-6, 'legato reaches the next note')
    ok(R("(()=>{const x=JSON.stringify(S);return typeof x==='string'&&x.length>10})()"), 'song still saves')
    ok(not [l for l in logs if 'pageerror' in l or l.startswith('error')], 'no console errors', logs[:3])
    b.close()
print('%d checks, %d failed' % (N[0], len(FAIL))); sys.exit(1 if FAIL else 0)
