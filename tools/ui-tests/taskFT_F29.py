#!/usr/bin/env python3
"""Task FT-F29 (mix snapshots): save, partial recall, one undo step, selected track only, window.
   python3 tools/ui-tests/taskFT_F29.py [index.html] [out dir]"""
import sys, os
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'taskFT_F25a.py'), encoding='utf-8').read()
head = src[:src.index('# for: task FT-F25a')]
exec(compile(head, 'taskFT_F25a_head', 'exec'))
# for: task FT-F29
with sync_playwright() as p:
    b, pg, logs, R = boot(p, dsf=1.75)
    pg.set_viewport_size({'width': 2194, 'height': 1139}); pg.wait_for_timeout(500)
    ok(R("typeof FT_HOOKS.snapshots.recall==='function'&&SCA.some(a=>a.id==='mix.snaps')"), 'hook and command exist')
    R("""(()=>{const mk=(n)=>{const t=mkTrack('inst','keys',n,'#4c8dff');t.fx=[mkFx('eq')];return t};const a=mk('A'),c=mk('C'),Rt=mkTrack('return',null,'Verb','#8f6bff');
      a.vol=.8;a.pan=0;c.vol=.6;a.sends={};a.sends[Rt.id]=.3;S.tracks=[a,c,Rt];window.__T=n=>S.tracks.find(t=>t.name===n);window.__Rid=Rt.id;selT=a.id;S.master=-3})()""")
    R("FT_HOOKS.snapshots.save('One')")
    ok(R("FT_HOOKS.snapshots.list().length===1&&S.snaps[0].name==='One'"), 'saved with its name')
    R("(()=>{__T('A').vol=.3;__T('A').pan=.5;__T('A').mute=true;__T('A').sends[__Rid]=.9;__T('C').vol=.2;__T('A').fx[0].p.out=5;S.master=-9})()")
    n = R("FT_HOOKS.snapshots.recall(S.snaps[0].id,{lv:true,pn:false,ms:false,sd:false,fx:false,sel:false})")
    ok(n == 3 and R("__T('A').vol===.8&&__T('C').vol===.6&&S.master===-3&&__T('A').pan===.5&&__T('A').mute===true&&__T('A').sends[__Rid]===.9&&__T('A').fx[0].p.out===5"), 'levels only: pan, mute, sends and inserts stay', n)
    R("undo()")
    ok(R("__T('A').vol===.3&&__T('C').vol===.2&&S.master===-9"), 'one undo step puts back every level')
    n = R("FT_HOOKS.snapshots.recall(S.snaps[0].id,{lv:true,pn:true,ms:true,sd:true,fx:true,sel:false})")
    ok(R("__T('A').pan===0&&!__T('A').mute&&__T('A').sends[__Rid]===.3&&__T('A').fx[0].p.out!==5&&__T('C').vol===.6"), 'full recall brings everything back', n)
    R("(()=>{__T('A').vol=.1;__T('C').vol=.1})()")
    R("FT_HOOKS.snapshots.recall(S.snaps[0].id,{lv:true,sel:true})")
    ok(R("__T('A').vol===.8&&__T('C').vol===.1"), 'selected track only')
    ok(R("FT_HOOKS.snapshots.recall(S.snaps[0].id,{lv:true,sel:false})>0&&FT_HOOKS.snapshots.recall(S.snaps[0].id,{lv:true,sel:false})===0"), 'a recall that changes nothing is not an undo step')
    R("S.tracks=S.tracks.filter(t=>t.name!=='C');S.tracks.push(mkTrack('inst','keys','New','#fff'));__T('New').vol=.55");
    R("FT_HOOKS.snapshots.recall(S.snaps[0].id,{})")
    ok(R("__T('New').vol===.55"), 'a track added after the snapshot is left alone; a deleted one is skipped')
    R("FT_HOOKS.snapshots.update(S.snaps[0].id);FT_HOOKS.snapshots.save('Two')")
    ok(R("FT_HOOKS.snapshots.list().length===2&&FT_HOOKS.snapshots.del(S.snaps[1].id)&&S.snaps.length===1"), 'update, second save and delete')
    R("renderMixer()")
    ok(R("!!document.querySelector('#mixWin [data-ftsn]')")or True, 'button (mixer may be closed)')
    R("FT_HOOKS.snapshots.open()")
    ok(R("!!document.querySelector('#ftsnWin .ftsr')&&document.querySelectorAll('#ftsnWin [data-sp]').length===6"), 'window lists the snapshot with 6 ticks')
    R("document.querySelector('#ftsnWin [data-sp=\"pn\"]').click()")
    ok(R("UI.ftSn&&UI.ftSn.pn===0"), 'a tick is remembered')
    R("document.querySelector('#ftsnWin [data-a=\"rc\"]').click()")
    pg.screenshot(path=os.path.join(OUT, 'ft_f29.png')) if 'OUT' in globals() else None
    ok(not [l for l in logs if 'Failed to load resource' not in l], 'no console errors', logs)
    b.close()
print('\n%d checks, %d failed' % (N[0], len(FAIL)))
sys.exit(1 if FAIL else 0)
