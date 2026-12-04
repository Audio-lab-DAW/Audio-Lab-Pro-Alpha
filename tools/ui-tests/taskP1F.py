#!/usr/bin/env python3
"""Task P1F (v0.578): the Push 1 fixes from the user's first test on his real Push 1, with the fake Push 1 of the C2 tests (its ports
can close and open, and it can be plugged in without being turned on as a control surface, as on the user's Mac).
   python3 tools/ui-tests/taskP1F.py [index.html] [out dir]"""
# for: task P1F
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
 F.plug=(name,man,outName)=>{if(!window.__noOn)/* from v0.261 (task HF1) a control surface works only once the user turned it on in Controllers: these tests turn every fake device on */try{AudioLab.run('UI.ctlOn=Object.assign({},UI.ctlOn||{},{'+JSON.stringify(name)+':1})')}catch(e){}const id='in-'+name,oid='out-'+name;const i={id,name,manufacturer:man||'Fake',type:'input',state:'connected',onmidimessage:null};i.open=()=>{i.opened=(i.opened||0)+1;return Promise.resolve(i)};i.close=()=>{i.closed=(i.closed||0)+1;return Promise.resolve(i)};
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


PUSH = 'Ableton Push'
def sx(R): return J(R, "FAKEMIDI.sent.filter(x=>x.port==='Ableton Push'&&x.data[0]===0xF0).map(x=>x.data)")
LP, UP = 'Ableton Push Live Port', 'Ableton Push User Port'
def sent(R, port, st): return J(R, "FAKEMIDI.sent.filter(x=>x.port===%s&&x.data[0]===%d).map(x=>x.data)" % (json.dumps(port), st))
def lines(R):
    out = {}
    for d in sent(R, LP, 0xF0):
        if d[:4] == [0xF0, 0x47, 0x7F, 0x15] and 0x18 <= d[4] <= 0x1B: out[d[4] - 0x18] = ''.join(chr(c) for c in d[8:-1])
        if d[:4] == [0xF0, 0x47, 0x7F, 0x15] and 0x1C <= d[4] <= 0x1F: out[d[4] - 0x1C] = ''
    return out
def msg(R, *ms): R(";".join("FAKEMIDI.msg(%s,%s)" % (json.dumps(LP), json.dumps(list(m))) for m in ms))
def press(R, cc): msg(R, [0xB0, cc, 127], [0xB0, cc, 0])
P1KEYS = "[...LIVE.keys()].filter(k=>typeof k==='string'&&/^p1d?:/.test(k))"
DEV = "[...CTL.devs.values()].find(d=>d.name===%s)" % json.dumps(LP)
with sync_playwright() as p:
    b, pg, logs, R = boot(p)
    v = R("VERSION"); ok(tuple(map(int, v.split('.'))) >= (0, 578), 'version 0.578 or later', v)
    R("initMidi()"); pg.wait_for_timeout(200)
    bass = J(R, "(()=>{const t=S.tracks.find(t=>t.name==='Bass');selectTrack(t.id);PR.root=9;PR.scale='minor';return t.id})()")
    # --- 2. found, not yet on: the hint and the Controllers page name the Live Port ---
    R("window.__noOn=1;UI.ctlOn={};FAKEMIDI.plug(%s,'Ableton');FAKEMIDI.plug(%s,'Ableton')" % (json.dumps(LP), json.dumps(UP))); pg.wait_for_timeout(1800)
    pr = J(R, "Object.fromEntries([...CTL.devs.values()].map(d=>[d.name,[d.prof.id,d.cand&&d.cand.id]]))")
    ok(pr.get(LP) == ['generic', 'push1'] and pr.get(UP) == ['generic', None], 'plugged in: the Live Port is a Push 1 candidate, nothing ticked, the User Port plain', pr)
    nt = J(R, "[...document.querySelectorAll('.ovn')].map(e=>e.textContent).join(' | ')")
    ok('Tick Control surface on ' + LP in nt and 'Use this Push' in nt, 'the hint names the Live Port and offers Use this Push', nt[:200])
    ok(not sent(R, LP, 0xF0) and not sent(R, UP, 0xF0), 'nothing sent to either port before the click (task HF1)')
    R("ctlPage()"); pg.wait_for_timeout(200)
    ban = J(R, "(()=>{const e=document.querySelector('#ctlWin .p1fuse');return e?[e.textContent,e.title,!!e.querySelector('button[data-p1f=use]')]:null})()")
    ok(ban and LP in ban[0] and 'Live Port' in ban[0] and ban[1] and ban[2], 'Controllers page: a line naming the Live Port, with a tooltip and Use this Push', ban)
    ems = J(R, "[...document.querySelectorAll('#ctlWin .hfsurf em')].map(e=>e.textContent)")
    ok(any('tick this one' in e for e in ems) and any('User Port' in e and 'leave it off' in e for e in ems), 'the two rows say which port to tick', ems)
    # the user's mistake first: the User Port ticked
    R("ctlSurfSet(%s,true)" % json.dumps(UP)); pg.wait_for_timeout(200)
    ok(J(R, "[...CTL.devs.values()].find(d=>d.name===%s).prof.id" % json.dumps(UP)) == 'generic' and not sent(R, UP, 0xF0), 'ticking the User Port by mistake changes nothing')
    pg.screenshot(path=os.path.join(OUT, 'p1f_page_found.png'))
    # --- 1 and 2: one click; input arrives at once ---
    R("document.querySelector('#ctlWin .p1fuse button[data-p1f=use]').click()"); pg.wait_for_timeout(300)
    ok(J(R, DEV + ".prof.id") == 'push1' and J(R, "!!(UI.ctlOn||{})[%s]&&!(UI.ctlOn||{})[%s]" % (json.dumps(LP), json.dumps(UP))), 'Use this Push: the Live Port on, the User Port unticked and left Generic MIDI')
    ok(J(R, "!document.querySelector('#ctlWin .p1fuse')"), 'the line goes once the Push is on')
    ins = J(R, "(()=>{const i=FAKEMIDI.acc.inputs.get('in-'+%s);return[i.closed|0,i.opened|0,typeof i.onmidimessage]})()" % json.dumps(LP))
    ok(ins[0] >= 1 and ins[1] >= 1 and ins[2] == 'function', 'the tick re-opens the input as a replug does (closed, opened, listened to)', ins)
    ok(any(d[:6] == [0xF0, 0x7E, 0x7F, 0x06, 0x01, 0xF7] for d in sent(R, LP, 0xF0)) and any(d[4] == 0x62 for d in sent(R, LP, 0xF0)), 'Live mode and an identity request sent to the Live Port')
    R("VO_=[];{const o=voiceOn;voiceOn=function(t,p,v){VO_.push([t.name,p]);return o.apply(this,arguments)}}0")
    msg(R, [0x90, 36, 100]); ok(J(R, "CTL.last&&CTL.last.dev") == LP and J(R, "VO_") == [['Bass', 45 - 24]], 'right after the tick a pad plays (no replug)', J(R, "VO_"))
    msg(R, [0x80, 36, 0]); ok(J(R, P1KEYS) == [], 'and stops')
    R("ctlSurfSet(%s,false)" % json.dumps(LP)); pg.wait_for_timeout(200); ok(J(R, DEV + ".prof.id") == 'generic', 'untick: plain device again')
    R("ctlSurfSet(%s,true)" % json.dumps(LP)); pg.wait_for_timeout(300); R("VO_.length=0"); msg(R, [0x90, 37, 100], [0x80, 37, 0])
    ok(J(R, DEV + ".prof.id") == 'push1' and len(J(R, "VO_")) == 1, 'tick again: the pads play at once', J(R, "VO_"))
    r0 = J(R, "P1F.n.reopen"); R("ctlStopAll(true)"); pg.wait_for_timeout(200); R("ctlStopAll(false)"); pg.wait_for_timeout(300); R("VO_.length=0"); msg(R, [0x90, 38, 100], [0x80, 38, 0])
    ok(J(R, "P1F.n.reopen") > r0 and len(J(R, "VO_")) == 1, 'Stop all controllers, then start: re-opened, the pads play', J(R, "VO_"))
    # --- 5. Shift: lit while held, fine knobs, Shift+Undo redo, also with a mapping on CC 49 from another device ---
    R("ctlG().maps.push({id:'mS',dev:'*',type:'cc',ch:0,num:49,target:'ms',min:0,max:1,take:'jump',enc:'abs',fb:false});ctlDirty()")
    R("FAKEMIDI.sent.length=0"); msg(R, [0xB0, 49, 127])
    ok(J(R, DEV + ".p1.b.shift") is True and [0xB0, 49, 4] in sent(R, LP, 0xB0), 'Shift held: read (a mapping from any device does not take it) and lit', sent(R, LP, 0xB0))
    m0 = J(R, "CT.get('fx:pl:morph')?CT.get('fx:pl:morph').spec.n(CT.get('fx:pl:morph').get()):null")
    msg(R, *[[0xB0, 71, 1]] * 10); m1 = J(R, "CT.get('fx:pl:morph')?CT.get('fx:pl:morph').spec.n(CT.get('fx:pl:morph').get()):null")
    ok(m0 is not None and abs(m1 - m0 - 1 / 127) < .004, 'Shift + knob: fine steps', (m0, m1))
    msg(R, [0xB0, 49, 0]); ok(J(R, DEV + ".p1.b.shift") is False and sent(R, LP, 0xB0)[-1] == [0xB0, 49, 1], 'Shift let go: dim again')
    press(R, 119); m2 = J(R, "CT.get('fx:pl:morph').spec.n(CT.get('fx:pl:morph').get())"); ok(abs(m2 - m0) < .002, 'Undo puts the knob back', (m0, m2))
    msg(R, [0xB0, 49, 127]); press(R, 119); msg(R, [0xB0, 49, 0]); ok(abs(J(R, "CT.get('fx:pl:morph').spec.n(CT.get('fx:pl:morph').get())") - m1) < .002, 'Shift+Undo: redo')
    l0 = J(R, "!!S.loop"); msg(R, [0xB0, 49, 127]); press(R, 85); msg(R, [0xB0, 49, 0]); ok(J(R, "!!S.loop") != l0 and not J(R, "play.on"), 'Shift+Play: loop on or off')
    R("ctlG().maps=ctlG().maps.filter(m=>m.id!=='mS');ctlDirty()")
    # --- 4. stuck notes ---
    msg(R, [0x90, 36, 100]); k1 = J(R, P1KEYS); ok(k1 == ['p1:45'], 'pad held: its note', k1)
    press(R, 58); msg(R, [0xB0, 71, 1], [0xB0, 71, 1], [0xB0, 71, 1]); ok(J(R, "PR.root") == 10, 'Scales: root up a semitone while the pad is held')
    ok(J(R, P1KEYS) == [], 'the held note stops when the root changes', J(R, P1KEYS))
    msg(R, [0x90, 37, 100]); k2 = J(R, P1KEYS); msg(R, [0x80, 36, 0])
    ok(J(R, P1KEYS) == k2 and len(k2) == 1, 'letting go of the first pad does not stop a note started after the change', (k2, J(R, P1KEYS)))
    msg(R, [0x80, 37, 0]); ok(J(R, P1KEYS) == [], 'the second pad stops exactly its own note')
    msg(R, [0x90, 40, 100])
    for _ in range(3): msg(R, [0xB0, 71, 1], [0xB0, 71, 1], [0xB0, 71, 1])
    msg(R, [0xB0, 73, 1], [0xB0, 73, 1], [0xB0, 73, 1]); msg(R, [0x80, 40, 0])
    ok(J(R, P1KEYS) == [] and J(R, "[..." + DEV + ".p1.held]") == [], 'root changed 3 times and the layout once while held: no pile-up, nothing left', J(R, P1KEYS))
    msg(R, [0xB0, 73, 127], [0xB0, 73, 127], [0xB0, 73, 127]); msg(R, *[[0xB0, 71, 127]] * 12); press(R, 58)
    msg(R, [0x90, 36, 100]); press(R, 55); ok(J(R, P1KEYS) == [], 'octave up while held: stopped'); msg(R, [0x80, 36, 0]); press(R, 54)
    msg(R, [0x90, 36, 100]); press(R, 51); ok(J(R, P1KEYS) == [], 'Session while held: stopped'); msg(R, [0x80, 36, 0]); press(R, 50)
    msg(R, [0x90, 36, 100]); R("ctlSurfSet(%s,false)" % json.dumps(LP)); ok(J(R, P1KEYS) == [], 'turned off while held: stopped'); R("ctlSurfSet(%s,true)" % json.dumps(LP)); pg.wait_for_timeout(200); msg(R, [0x80, 36, 0])
    msg(R, [0x90, 36, 100]); R("Object.defineProperty(document,'hidden',{configurable:true,get:()=>true});document.dispatchEvent(new Event('visibilitychange'));delete document.hidden")
    ok(J(R, P1KEYS) == [], 'page hidden while held: stopped'); msg(R, [0x80, 36, 0])
    # --- 3. the strip's bend reaches the native engine for the track the Push plays ---
    R("window.__nb=[];window.__nbA=nbApi;window.__nbO=[NBE.on,NBE.ready];nbApi=()=>({live:x=>__nb.push(x),cmd:()=>Promise.resolve({}),on:()=>{}});NBE.on=true;NBE.ready=true;UI.kbPiano=false")
    ok(J(R, "S.tracks.filter(t=>t.arm).length") == 0 and J(R, "liveTracks().length") == 0, 'the Bass track selected, not armed: the keyboard hook would not reach it')
    msg(R, [0xE0, 0, 96]); bd = J(R, "__nb.filter(x=>x.t==='bend')")
    ok(bd and bd[-1]['n'] == bass and abs(bd[-1]['v'] - (96 * 128 / 16383 * 2 - 1)) < .01, 'pitch bend from the strip goes to the engine for the Bass track', bd)
    R("p1Set('strip','mod')"); msg(R, [0xE0, 0, 127]); md = J(R, "__nb.filter(x=>x.t==='cc')")
    ok(md and md[-1]['p'] == 1 and md[-1]['n'] == bass, 'strip on Modulation: CC 1 to the engine', md)
    R("p1Set('strip','pb');S.tracks.find(t=>t.id==='%s').arm=true;__nb.length=0" % bass); msg(R, [0xE0, 0, 64])
    ok(len(J(R, "__nb.filter(x=>x.t==='bend')")) == 1, 'an armed track gets the bend once (the keyboard path), not twice', J(R, "__nb"))
    R("S.tracks.find(t=>t.id==='%s').arm=false;nbApi=__nbA;NBE.on=__nbO[0];NBE.ready=__nbO[1]" % bass)
    # --- 6. tempo and master on the display ---
    R("FAKEMIDI.sent.length=0"); msg(R, [0x90, 10, 127]); L = lines(R)
    ok(L.get(0, '').startswith('Tempo  %.2f BPM' % J(R, "S.bpm")) and len(L[0]) == 68, 'touching the tempo knob: the tempo on the display, over the left cells', L.get(0))
    msg(R, [0x90, 10, 0]); ok(not lines(R).get(0, '').startswith('Tempo'), 'let go: the normal view at once (task P1G took out the 1.5 s hold)', lines(R).get(0))
    t0 = J(R, "S.bpm"); msg(R, [0xB0, 14, 1]); ok(J(R, "S.bpm") == t0 + 1 and lines(R).get(0, '').startswith('Tempo  %.2f BPM' % (t0 + 1)), 'turning it: the new tempo shown', lines(R).get(0))
    msg(R, [0xB0, 14, 127]); pg.wait_for_timeout(600); ok(not lines(R).get(0, '').startswith('Tempo'), 'and back right after the turn (task P1G)')
    msg(R, [0xB0, 79, 1]); L = lines(R); ok('Master' in L.get(0, '')[34:] and not L.get(0, '').startswith('Master'), 'the master knob: its level over the right cells', L.get(0))
    pg.wait_for_timeout(600); ok('Master' not in lines(R).get(0, ''), 'and back right after the turn (task P1G)')
    # --- 7. pad brightness (task P1G: the Pads slider among the brightness sliders on the MIDI controllers tab) ---
    R("ctlPage()"); pg.wait_for_timeout(200)
    sel = J(R, "(()=>{const s=document.querySelector('#ctlWin .p1set input[data-p1g=pad]');return s?[s.dataset.sid,s.title,s.value,s.max]:null})()")
    ok(sel and sel[0] == 'p1.lv.pad' and sel[1] and sel[2] == '2' and sel[3] == '2', 'MIDI controllers tab: the Pads brightness slider (Low, Medium, Full), a tooltip and a settings id', sel)
    full = {d[1]: d[2] for d in sent(R, LP, 0x90) if 36 <= d[1] <= 99}; full.update({k: v for k, v in J(R, "[..." + DEV + ".p1.led]")})
    R("FAKEMIDI.sent.length=0;const s=document.querySelector('#ctlWin .p1set input[data-p1g=pad]');s.value=1;s.dispatchEvent(new Event('input',{bubbles:true}))"); pg.wait_for_timeout(100)
    med = {d[1]: d[2] for d in sent(R, LP, 0x90)}
    def dim(c, to):
        if c == 0: return 0
        if c <= 3: return (2 if c == 3 else 1) if to == 2 else 1
        g = c - (c - 4) % 4; return c if (c - 4) % 4 >= to else g + to
    ok(len(med) == 64 and all(med[n] == dim(full[n], 2) for n in med) and any(full[n] != med[n] for n in med), 'Medium: all 64 pads resent in the dimmer shade of their colour', {n: (full[n], med[n]) for n in list(med)[:6]})
    ok(J(R, "p1gLv('on')") == 2 and not sent(R, LP, 0xF0), 'the display unchanged, the button sliders untouched')
    R("FAKEMIDI.sent.length=0;p1gSetLv('pad',0)"); low = {d[1]: d[2] for d in sent(R, LP, 0x90)}
    ok(all(low[n] == dim(full[n], 3) for n in low) and J(R, "UI.p1.lv.pad") == 0, 'Low: the darkest shades, kept in UI.p1', J(R, "UI.p1.lv"))
    msg(R, [0x90, 36, 100]); hp = [d for d in sent(R, LP, 0x90) if d[1] == 36][-1]; ok(hp[2] == 23, 'a held pad: green, in the low shade', hp); msg(R, [0x80, 36, 0])
    pg.screenshot(path=os.path.join(OUT, 'p1f_page_on.png'))
    R("p1gSetLv('pad',null)")
    # --- nothing runs while the Push is still ---
    pg.wait_for_timeout(1700); c0 = J(R, "[CTL.n.out," + DEV + ".p1f.ovT]"); pg.wait_for_timeout(1500)
    ok(J(R, "[CTL.n.out," + DEV + ".p1f.ovT]") == c0 and c0[1] == 0, 'nothing runs or is sent while the Push is still', c0)
    ok(not logs, 'no console errors', logs)
    b.close()
print('%d checks, %d failed' % (N[0], len(FAIL)))
sys.exit(1 if FAIL else 0)
