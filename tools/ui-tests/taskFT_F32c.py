#!/usr/bin/env python3
"""Task FT-F32c (lane I2): a .dawproject dropped on the window or the arrangement opens as a new project (FT-F32b's import);
   audio dropped with it still lands in the project it was dropped on; a plain audio drop is unchanged.
   python3 tools/ui-tests/taskFT_F32c.py [index.html] [out dir]"""
import sys, os
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'taskFT_F25a.py'), encoding='utf-8').read()
head = src[:src.index('# for: task FT-F25a')]
exec(compile(head, 'taskFT_F25a_head', 'exec'))
# for: task FT-F32c
OUTD = sys.argv[2] if len(sys.argv) > 2 else '.'
MK = r"""(async()=>{ensureCtx();const k=mkTrack('inst','pad','Dropped pad','#b583ff');k.clips.push(mkClip({start:0,len:4,name:'C',notes:[{p:60,s:0,l:1,v:.8}]}));
  S.tracks.push(k);changed(true);const B=await FT_HOOKS.dawproject.build();const blob=await FT_HOOKS.dawproject.pack(B);S.tracks.splice(S.tracks.indexOf(k),1);changed(true);
  window.__dp=new File([blob],'Drop test.dawproject');const sr=48000,n=sr/2,ab=new ArrayBuffer(44+n*2),v=new DataView(ab),w=(o,s)=>{for(let i=0;i<s.length;i++)v.setUint8(o+i,s.charCodeAt(i))};
  w(0,'RIFF');v.setUint32(4,36+n*2,true);w(8,'WAVEfmt ');v.setUint32(16,16,true);v.setUint16(20,1,true);v.setUint16(22,1,true);v.setUint32(24,sr,true);v.setUint32(28,sr*2,true);v.setUint16(32,2,true);v.setUint16(34,16,true);w(36,'data');v.setUint32(40,n*2,true);
  for(let i=0;i<n;i++)v.setInt16(44+i*2,Math.round(8000*Math.sin(i*.05)),true);window.__wav=new File([ab],'tone.wav',{type:'audio/wav'});return true})()"""
def wait(R, c, ms=30000):
    import time; t = time.time()
    while time.time() - t < ms / 1000:
        if R(c): return True
        time.sleep(.25)
    return False
with sync_playwright() as p:
    b, pg, logs, R = boot(p, dsf=1.75)
    pg.set_viewport_size({'width': 2194, 'height': 1139}); pg.wait_for_timeout(500)
    ok(R("typeof FT_HOOKS.dawproject.drop==='function'&&FT_HOOKS.dawproject.isFile({name:'a.DAWproject'})&&!FT_HOOKS.dawproject.isFile({name:'a.421'})"), 'hook exists, names checked')
    ok(R(MK), 'a DAWproject file and a wav made')
    n0 = R("PJ.list.length"); p0 = R("PJ.cur")
    R("(()=>{const dt=new DataTransfer();dt.items.add(__dp);document.body.dispatchEvent(new DragEvent('drop',{bubbles:true,cancelable:true,dataTransfer:dt}));return 1})()")
    wait(R, "PJ.list.length>%d" % n0); pg.wait_for_timeout(800)
    r = R("({n:PJ.list.length,cur:PJ.cur,names:S.tracks.map(t=>t.name),name:curP().name})")
    ok(r['n'] == n0 + 1 and r['cur'] != p0 and 'Dropped pad' in r['names'], 'dropped on the window: opens as a new project with its tracks', r)
    ok(R("[...document.querySelectorAll('*')].some(e=>e.children.length<3&&/DAWproject opened/.test(e.textContent||''))"), 'the report dialog opens')
    pg.screenshot(path=os.path.join(OUTD, 'ftF32c_dark.png'))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    R("switchProject(" + repr(p0).replace("'", '"') + ")"); pg.wait_for_timeout(800)
    t0 = R("S.tracks.length")
    R("(()=>{window.__imp=importFiles([__wav,__dp],null,0);return 1})()")
    ok(wait(R, "!!document.getElementById('impOK')", 15000), 'the audio file asks first (as before)')
    R("document.getElementById('impOK').click()")
    wait(R, "PJ.list.length>%d" % (n0 + 1)); pg.wait_for_timeout(1000)
    r2 = R("(()=>{const P=PJ.list.find(q=>q.id==="+repr(p0).replace("'", '"')+"),T=P.id===PJ.cur?S.tracks:(P.S&&P.S.tracks)||[];return{n:PJ.list.length,t:T.length,hasTone:T.some(t=>(t.clips||[]).some(c=>c.buf&&!c.notes))}})()")
    ok(r2['n'] == n0 + 2 and r2['t'] == t0 + 1 and r2['hasTone'], 'arrangement drop with a wav: the wav lands in the old project, the DAWproject opens new', r2)
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    n2 = R("PJ.list.length"); R("(()=>{window.__imp2=importFiles([__wav],null,4);return 1})()"); wait(R, "!!document.getElementById('impOK')", 15000); R("document.getElementById('impOK').click()"); pg.wait_for_timeout(2500)
    ok(R("PJ.list.length") == n2, 'a plain audio drop opens no project')
    errs = [l for l in logs if 'F32' in str(l) or 'pageerror' in str(l)]
    ok(not errs, 'no errors logged', errs)
    b.close()
print('%d/%d' % (N[0] - len(FAIL), N[0]))
sys.exit(1 if FAIL else 0)
