#!/usr/bin/env python3
# for: task FT-F10
"""Task FT-F10 (note chance, ratchets, conditions).
   python3 tools/ui-tests/taskFT_F10.py [index.html] [out dir]"""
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
    ok(R("typeof FT_HOOKS.noteChance")=='object', 'hook FT_HOOKS.noteChance exists')
    ok(R("SCA.some(a=>a.id==='note.chance')")==True, 'command note.chance in the registry')
    # a clip of 16 notes
    R("(()=>{const t=S.tracks.find(t=>t.inst)||S.tracks[0];const c=mkClip({start:0,len:16,name:'T',notes:Array.from({length:16},(_,i)=>({p:60,s:i,l:.5,v:.8}))});t.clips.push(c);window.__c=c;window.__t=t})()")
    ap = lambda pas: J("(()=>{FTN.fix=%d;const r=ccSus(__c,__c.notes).map(n=>n.s);FTN.fix=null;return r})()" % pas)
    ok(len(ap(0))==16, 'plain notes untouched', len(ap(0)))
    R("__c.notes.forEach(n=>n.ch=0)"); ok(len(ap(0))==0, 'chance 0 never plays')
    R("__c.notes.forEach(n=>n.ch=.5)")
    a0=ap(0); a0b=ap(0); a1=ap(1)
    ok(a0==a0b, 'same pass, same notes (deterministic)', a0)
    ok(a0!=a1, 'next pass rolls differently', (a0,a1))
    cnt=sum(len(ap(k)) for k in range(40))
    ok(220<cnt<420, 'chance 50 % plays about half over 40 passes', cnt)
    s0=R("S.chSeed||0"); R("FT_HOOKS.noteChance.reroll()"); ok(R("S.chSeed")!=s0 and ap(0)!=a0, 'Re-roll changes the seed and the set')
    R("__c.notes.forEach(n=>{delete n.ch;n.rt=4})")
    r=J("ccSus(__c,__c.notes)"); ok(len(r)==64 and abs(r[1]['s']-r[0]['s']-.125)<1e-6 and abs(r[0]['l']-.1)<1e-6, 'ratchet 4 gives 4 hits of a quarter length, 80 % long', (len(r),r[:2]))
    R("__c.notes.forEach(n=>{delete n.rt;n.cd='1:2'})")
    ok(len(ap(0))==16 and len(ap(1))==0 and len(ap(2))==16, 'condition 1:2 plays on passes 1, 3, 5')
    R("__c.notes.forEach(n=>{n.cd='first'})"); ok(len(ap(0))==16 and len(ap(1))==0, 'first: only the first pass')
    R("__c.notes.forEach(n=>{n.cd='!first'})"); ok(len(ap(0))==0 and len(ap(3))==16, 'not first: every pass but the first')
    R("__c.notes.forEach(n=>{n.cd='3:4'})"); ok(len(ap(2))==16 and len(ap(3))==0 and len(ap(6))==16, '3:4 plays on pass 3 of 4')
    # chance + ratchet share one roll
    R("__c.notes.forEach(n=>{delete n.cd;n.ch=.5;n.rt=3})")
    r=J("(()=>{FTN.fix=0;const x=ccSus(__c,__c.notes).map(n=>n.s);FTN.fix=null;return x})()")
    ok(len(r)%3==0, 'the hits of one note play together or not at all', len(r))
    # no effect on muted notes; steps keep working
    R("__c.notes.forEach(n=>{n.m=1})"); ok(len(ap(0))==16, 'muted notes pass through untouched')
    # saved with the song
    R("S.chSeed=1234");ok(R("JSON.parse(JSON.stringify(S)).chSeed")==1234, 'seed is in the saved song')
    # piano roll UI
    R("(()=>{__c.notes.forEach(n=>{delete n.m;delete n.ch;delete n.rt;delete n.cd});S.chSeed=0;openPR(__t,__c)})()"); pg.wait_for_timeout(400)
    ok(pg.locator('#prNp').count()==1 and pg.locator('#prNp').is_visible(), 'Chance button in the piano roll bar')
    R("__c.notes.forEach((n,i)=>n.sel=i<3)")
    pg.click('#prNp'); pg.wait_for_timeout(200)
    ok(pg.locator('.ftn').is_visible(), 'panel opens')
    ok('3 notes' in pg.inner_text('.ftn [data-a=cnt]'), 'panel counts the selected notes', pg.inner_text('.ftn [data-a=cnt]'))
    u0=R("UNDO.length")
    pg.locator('.ftn [data-rt="4"]').click(); pg.wait_for_timeout(100)
    ok(R("__c.notes.slice(0,3).every(n=>n.rt===4)&&!__c.notes[3].rt")==True, 'ratchet button sets the selected notes only')
    ok(R("UNDO.length")==u0+1, 'one undo step')
    pg.select_option('.ftn [data-a=cd]','1:2'); pg.wait_for_timeout(100)
    ok(R("__c.notes[0].cd")=='1:2', 'condition set')
    pg.locator('.ftn [data-a=ch]').evaluate("e=>{e.value=60;e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}))}"); pg.wait_for_timeout(100)
    ok(abs(R("__c.notes[1].ch")-.6)<1e-9, 'chance set to 60 %')
    pg.wait_for_timeout(300)
    pg.screenshot(path=os.path.join(OUT,'ft_f10_roll.png'))
    R("undo()"); R("undo()"); R("undo()"); ok(R("(()=>{const n=prClip().c.notes[0];return !n.cd&&!n.rt&&n.ch==null})()")==True, 'three undos take it all back')
    pg.click('.ftn [data-a=x]'); ok(not pg.locator('.ftn').is_visible(), 'panel closes')
    # offline render: chance 0 is silent, plain notes sound
    ok(not logs, 'no console errors', logs)
    b.close()
print('FAILED' if FAIL else 'all %d ok' % N[0]); sys.exit(1 if FAIL else 0)
