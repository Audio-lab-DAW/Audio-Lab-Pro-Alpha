#!/usr/bin/env python3
# for: task FT-F12
"""Task FT-F15 (chord track).
   python3 tools/ui-tests/taskFT_F12.py [index.html] [out dir]"""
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
    ok(R("typeof FT_HOOKS.chords")=='object', 'hook FT_HOOKS.chords exists')
    ok(R("SCA.some(a=>a.id==='chord.track')")==True, 'command chord.track in the registry')
    ok(J("FT_HOOKS.chords.degree({root:9,scale:'minor'},1,false)")=={'r':9,'q':'min'}, 'i in A minor is Am', J("FT_HOOKS.chords.degree({root:9,scale:'minor'},1,false)"))
    ok(J("FT_HOOKS.chords.degree({root:0,scale:'major'},5,false)")=={'r':7,'q':'maj'}, 'V in C major is G')
    ok(J("FT_HOOKS.chords.degree({root:0,scale:'major'},7,false)")=={'r':11,'q':'dim'}, 'vii in C major is diminished')
    ok(J("FT_HOOKS.chords.degree({root:0,scale:'major'},5,true)")['q']=='dom7' and J("FT_HOOKS.chords.degree({root:0,scale:'major'},1,true)")['q']=='maj7', 'sevenths: V7 and Imaj7')
    R("S.prKey={root:0,scale:'major'}")
    u0=R("UNDO.length"); ch=J("FT_HOOKS.chords.fill('pop',4,false,1)")
    ok(len(ch)==4 and [c['r'] for c in ch]==[0,7,9,5] and [c['q'] for c in ch]==['maj','maj','min','maj'], 'pop progression in C: C G Am F', [(c['r'],c['q']) for c in ch])
    ok(R("UNDO.length")==u0+1, 'fill is one undo step')
    ok(R("FT_HOOKS.chords.at(0).name")=='C' and R("FT_HOOKS.chords.at(4.5).name")=='G' and R("FT_HOOKS.chords.at(99)")==None, 'chord at a beat')
    ok(R("JSON.parse(JSON.stringify(S)).chords.length")==4, 'chords are saved with the song')
    pg.evaluate("FT_HOOKS.chords.open()"); pg.wait_for_timeout(200)
    ok(R("!FTC.el.hidden && FTC.el.querySelectorAll('.cell').length")==4, 'window shows four chord cells')
    pg.evaluate("document.querySelectorAll('.ftc .cell')[2].click()"); pg.wait_for_timeout(100)
    pg.select_option('.ftc [data-a=q]', 'dom7'); pg.wait_for_timeout(100)
    ok(R("S.chords[2].q")=='dom7' and R("S.chords[0].q")=='maj', 'edit the selected chord only')
    R("S.chords[2].q='min'")
    n0=R("S.tracks.length"); t=R("FT_HOOKS.chords.toTrack('block')&&1")
    ok(R("S.tracks.length")==n0+1 and R("S.tracks[S.tracks.length-1].clips[0].notes.length")==12, 'New chord track: 12 notes for 4 triads')
    ok(R("(()=>{const c=S.tracks[S.tracks.length-1].clips[0];return c.start===0&&c.len>=16&&c.notes.every(n=>n.s>=0&&n.s+n.l<=c.len+1e-6)})()"), 'clip covers the progression, notes inside')
    R("FT_HOOKS.chords.toTrack('bass')"); ok(R("S.tracks[S.tracks.length-1].clips[0].notes.length")==4, 'bass track: one root per chord')
    R("(()=>{const t=S.tracks.find(t=>t.inst&&t.inst.preset!=='drums')||S.tracks[0];const c=mkClip({start:0,len:8,name:'G',notes:[]});t.clips.push(c);window.__c=c;openPR(t,c)})()"); pg.wait_for_timeout(300)
    u1=R("UNDO.length"); n=R("FT_HOOKS.chords.toClip('arp')")
    ok(n>8 and R("UNDO.length")==u1+1 and R("__c.notes.every(x=>x.s>=0&&x.s+x.l<=8+1e-6)"), 'into the open clip: arpeggio, one undo step, inside the clip', n)
    ok(R("__c.notes.filter(n=>n.s<4).every(n=>[0,4,7].includes(n.p%12))"), 'first bar is C major notes only')
    R("undo()"); ok(R("S.tracks.length")>=n0+2, 'undo of the clip write leaves the new tracks')
    R("S.chords=[{b:0,l:4,r:0,q:'maj'}];FT_HOOKS.chords.state.sel=0"); R("FT_HOOKS.chords.fill('and',4,false,3)"); ok(R("S.chords[0].b")==R("barStart(2)"), 'Fill from bar 3 starts at bar 3')
    pg.focus('.ftc [data-a=pre]'); pg.keyboard.press('Escape'); ok(R("FTC.el.hidden"), 'Escape closes the window')
    ok(not [l for l in logs if 'pageerror' in l or l.startswith('error')], 'no console errors', logs[:3])
    b.close()
print('%d checks, %d failed' % (N[0], len(FAIL))); sys.exit(1 if FAIL else 0)
