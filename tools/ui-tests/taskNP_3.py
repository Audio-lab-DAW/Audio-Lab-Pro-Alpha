#!/usr/bin/env python3
# for: task NP 3
"""Task NP 3 (lane V): per-note slides and pressure (FT-F14a) in 421Brain, the page side. With a stand-in 421Brain, a note's slide
   and pressure (note.nex, set through FT_HOOKS.noteExpr) reach the scene on that note only, a slide edit changes the scene's
   structure (so the song is sent again; nothing waits for a knob check), and the web engine still plays the slide (ftxApply).
   python3 tools/ui-tests/taskNP_3.py [index.html] [out dir]"""
import sys, os, json
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'taskFT_F14a.py'), encoding='utf-8').read()
exec(compile(src.split("with sync_playwright() as p:")[0].replace('# for: task FT-F14a', ''), 'f14a_head', 'exec'))
STUB = """window.audiolabDesktop=window.audiolabDesktop||{};window.audiolabDesktop.nativeEngine={live(o){},cmd(c,o){return Promise.resolve({ok:true})},on(){return()=>{}}};
  NBE.ready=true;NBE.on=true"""
with sync_playwright() as sync:
    b, pg, logs, R = boot(sync)
    J = lambda c: json.loads(R("JSON.stringify(" + c + ")"))
    pg.evaluate('r => AudioLab.build(r)', {'tracks': [{'name': 'Lead', 'preset': 'acid', 'clips': []}]})
    pg.wait_for_timeout(600)
    R(STUB)
    R("(()=>{const t=S.tracks[0];const c=mkClip({start:0,len:4,name:'T',notes:[{p:48,s:0,l:1,v:.8},{p:55,s:1,l:1,v:.8}]});t.clips.push(c);window.__c=c;window.__t=t})()")
    notes = lambda: J("(()=>{const n=nbScene().scene.nodes.find(n=>n.id===String(__t.id));return n.clips[0].notes.map(q=>q.nex||null)})()")
    sk0 = R("nbSkel(nbScene().scene)")
    ok(notes() == [None, None], 'plain notes go without nex (as before)')
    R("(()=>{openPR(__t,__c);__c.notes.forEach((n,i)=>n.sel=i===0);FT_HOOKS.noteExpr.set({sl:{k:'up',a:12},pr:{k:'in',d:1}})})()")
    n = notes()
    ok(n[0] and n[0].get('ps') == [[0, 0], [1, 12]] and n[0].get('pp') and n[1] is None, 'the slide and pressure reach the scene on that note only', n)
    ok(R("nbSkel(nbScene().scene)") != sk0, 'a slide edit is a structure change (the song is sent again)')
    ok(R("(()=>{const r=ccSus(__c,__c.notes);return !!(r[0].nex&&FTX.reg.has(__c.id+'|0|48'))})()") is True, 'the web engine still plays the slide (ftxApply)')
    R("FT_HOOKS.noteExpr.set({sl:null,pr:null})")
    ok(notes() == [None, None], 'Reset: the note goes plain again')
    errs = [l for l in logs if 'AudioContext' not in l and '404' not in l]
    ok(not errs, 'no console errors', errs[:3])
    b.close()
print('%d checks, %d failed' % (N[0], len(FAIL)))
sys.exit(1 if FAIL else 0)
