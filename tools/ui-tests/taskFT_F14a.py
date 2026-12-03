#!/usr/bin/env python3
# for: task FT-F14a
"""Task FT-F14a (per-note slide and pressure).
   python3 tools/ui-tests/taskFT_F14a.py [index.html] [out dir]"""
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
    ok(R("typeof FT_HOOKS.noteExpr")=='object', 'hook FT_HOOKS.noteExpr exists')
    ok(R("SCA.some(a=>a.id==='note.expr')")==True, 'command note.expr in the registry')
    R("(()=>{const t=S.tracks.find(t=>t.inst)||S.tracks[0];const c=mkClip({start:0,len:4,name:'T',notes:[{p:48,s:0,l:1,v:.8},{p:55,s:1,l:1,v:.8}]});t.clips.push(c);window.__c=c;window.__t=t})()")
    ok(J("FT_HOOKS.noteExpr.slide('up',12)")==[[0,0],[1,12]], 'slide up path')
    ok(abs(R("FT_HOOKS.noteExpr.at([[0,0],[1,12]],.5,0)")-6)<1e-9, 'path value at the middle')
    ok(J("FT_HOOKS.noteExpr.pressure('in',1)")==[[0,0],[1,1]], 'pressure swell in at full depth')
    # selection and set
    R("(()=>{openPR(__t,__c);__c.notes.forEach((n,i)=>n.sel=i===0)})()"); pg.wait_for_timeout(400)
    ok(pg.locator('#prNx').count()==1 and pg.locator('#prNx').is_visible(), 'Slide button in the piano roll bar')
    u0=R("UNDO.length")
    pg.click('#prNx'); pg.wait_for_timeout(200)
    ok(pg.locator('.ftx').is_visible(), 'panel opens')
    ok('1 note' in pg.inner_text('.ftx [data-a=cnt]'), 'panel counts the selected note', pg.inner_text('.ftx [data-a=cnt]'))
    pg.select_option('.ftx [data-a=sk]','up'); pg.wait_for_timeout(100)
    ok(R("__c.notes[0].nex.sk")=='up' and R("!__c.notes[1].nex"), 'slide set on the selected note only')
    pg.locator('.ftx [data-a=sa]').evaluate("e=>{e.value=12;e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}))}"); pg.wait_for_timeout(100)
    ok(J("__c.notes[0].nex.ps")==[[0,0],[1,12]], 'range 12 st rewrites the path', J("__c.notes[0].nex.ps"))
    pg.select_option('.ftx [data-a=pk]','hump'); pg.wait_for_timeout(100)
    ok(R("__c.notes[0].nex.pk")=='hump' and len(J("__c.notes[0].nex.pp"))==3, 'pressure hump set')
    ok(R("UNDO.length")==u0+3, 'one undo step per change', R("UNDO.length")-u0)
    ok(R("JSON.parse(JSON.stringify(S)).tracks.find(t=>t.id===__t.id).clips.find(c=>c.id===__c.id).notes[0].nex.sk")=='up', 'saved with the song')
    pg.wait_for_timeout(300); pg.screenshot(path=os.path.join(OUT,'ft_f14a_roll.png'))
    # ccSus keeps the field and registers it
    ok(R("(()=>{const r=ccSus(__c,__c.notes);return r[0].nex&&FTX.reg.has(__c.id+'|0|48')&&!FTX.reg.has(__c.id+'|1|55')})()")==True, 'ccSus keeps nex and registers the note')
    # offline render: the slide of one octave doubles the pitch over the note
    R("(()=>{S.tracks.forEach(t=>{if(t!==__t)t.mute=true})})()")
    res=R("""(async()=>{const sr=44100;const run=async nx=>{const oc=new OfflineAudioContext(1,sr,sr);
      const T2=mkTrack('inst','sub','Sub');const c2=mkClip({start:0,len:4,name:'U',notes:[{p:48,s:0,l:2,v:.9}]});if(nx)c2.notes[0].nex=nx;ccSus(c2,c2.notes);
      const g=oc.createGain();g.connect(oc.destination);synthB(oc,T2.inst,g,48,0,.9,.9,c2,0,.5);const b=await oc.startRendering();const d=b.getChannelData(0);
      const zc=(a,z)=>{let n=0;for(let i=a+1;i<z;i++)if(d[i-1]<0&&d[i]>=0)n++;return n/((z-a)/sr)};const rms=(a,z)=>{let s=0;for(let i=a;i<z;i++)s+=d[i]*d[i];return Math.sqrt(s/(z-a))};
      return {f0:zc(2000,8000),f1:zc(Math.floor(sr*.6),Math.floor(sr*.85)),r0:rms(2000,8000),r1:rms(Math.floor(sr*.6),Math.floor(sr*.85))}};
      return {plain:await run(null),slide:await run({ps:[[0,0],[1,12]]}),press:await run({pp:[[0,0],[1,1]]})}})()""")
    print(res)
    ok(res['plain']['r0']>.001, 'the plain note sounds', res['plain'])
    ok(abs(res['plain']['f1']/max(1,res['plain']['f0'])-1)<.1, 'plain note keeps its pitch', res['plain'])
    ok(res['slide']['f1']/max(1,res['slide']['f0'])>1.5, 'slide up 12 st raises the pitch over the note (about 1.5 times or more)', res['slide'])
    ok(res['press']['r1']>res['press']['r0']*2, 'pressure swell in gets louder over the note', res['press'])
    R("undo()"); R("undo()"); R("undo()")
    ok(R("!prClip().c.notes[0].nex")==True, 'three undos take it all back')
    pg.click('.ftx [data-a=x]'); ok(not pg.locator('.ftx').is_visible(), 'panel closes')
    ok(not logs, 'no console errors', logs)
    b.close()
print('FAILED' if FAIL else 'all %d ok' % N[0]); sys.exit(1 if FAIL else 0)
