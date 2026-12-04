#!/usr/bin/env python3
"""Task FT-X11 (lane I2): the Routing map. Every link drawn once, re-route by dragging (a loop refused), the send menu, the mixer button.
   python3 tools/ui-tests/taskFT_X11.py [index.html] [out dir]"""
import sys, os
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'taskFT_F25a.py'), encoding='utf-8').read()
head = src[:src.index('# for: task FT-F25a')]
exec(compile(head, 'taskFT_F25a_head', 'exec'))
# for: task FT-X11
OUTD = sys.argv[2] if len(sys.argv) > 2 else '.'
with sync_playwright() as p:
    b, pg, logs, R = boot(p, dsf=1.75)
    pg.set_viewport_size({'width': 2194, 'height': 1139}); pg.wait_for_timeout(500)
    ok(R("typeof FT_HOOKS.routing.open==='function'&&SCA.some(a=>a.id==='mix.routing')"), 'hook and command exist')
    R("""(()=>{const A=mkTrack('inst','orb','Lead','#4c8dff'),B=mkTrack('inst','keys','Bass','#ff8a4c'),K=mkTrack('audio',null,'Kick','#ffd166'),
      G=mkTrack('group',null,'Synths','#9b8cff'),V=mkTrack('return',null,'Reverb','#5bd68a');G.kind='group';V.kind='return';V.fx=[mkFx('reverb')];
      A.grp=G.id;A.sends={[V.id]:.4};B.sends={[V.id]:.2};B.sendPre={[V.id]:true};const c=mkFx('comp');c.p.sc={src:K.id};B.fx=[c];
      S.tracks=[K,A,B,G,V];selT=A.id;changed(true)})()""")
    pg.wait_for_timeout(600)
    R("FT_HOOKS.routing.open()"); pg.wait_for_timeout(400)
    st = R("(()=>{const s=FT_HOOKS.routing.state();return{n:s.nodes.length,l:s.links.length,L:MX_HOOKS.links().length,k:s.links.map(k=>k.l.k).sort().join(',')}})()")
    ok(st['n'] == 6, 'one box per track and the master', st)
    ok(st['l'] == st['L'] and st['k'] == 'out,out,out,out,out,sc,send,send', 'every link of the project drawn once', st)
    ok(R("FT_HOOKS.routing.state().nodes.find(n=>n.t.name==='Synths').ci>FT_HOOKS.routing.state().nodes.find(n=>n.t.name==='Lead').ci"), 'a group sits right of what plays into it')
    pg.screenshot(path=os.path.join(OUTD, 'ftX11_dark.png'))
    def ctr(name, port=False):
        return R("""(n=>{const s=FT_HOOKS.routing.state(),N=s.nodes.find(x=>(x.t==='master'?'Master':x.t.name)===n),r=s.cv.getBoundingClientRect(),k=r.width/s.W;
          return{x:r.left+(N.x+(%s?N.w:N.w/2))*k,y:r.top+(N.y+N.h/2)*k}})('%s')""" % ('true' if port else 'false', name))
    def drag(a, bb):
        s, e = ctr(a), ctr(bb); pg.mouse.move(s['x'], s['y']); pg.mouse.down(); pg.mouse.move(s['x'] + 12, s['y'] + 6, steps=3); pg.mouse.move(e['x'], e['y'], steps=6); pg.mouse.up(); pg.wait_for_timeout(300)
    drag('Bass', 'Synths')
    ok(R("MX_HOOKS.outOf(S.tracks[2]).name==='Synths'"), 'drag Bass onto the group: Bass plays into Synths')
    R("undo()"); pg.wait_for_timeout(200)
    ok(R("MX_HOOKS.outOf(S.tracks[2])==='master'"), 'one undo step puts it back')
    drag('Synths', 'Lead')
    ok(R("MX_HOOKS.outOf(S.tracks[3])==='master'"), 'a loop is refused (the group onto a track that plays into it)')
    ok(R("/loop/.test(FT_HOOKS.routing.state().msg)"), 'the reason is shown', R("FT_HOOKS.routing.state().msg"))
    drag('Kick', 'Reverb')
    ok(R("MX_HOOKS.outOf(S.tracks[0]).name==='Reverb'"), 'a track can play into a return')
    R("FT_HOOKS.routing.close();openMixer();renderMixer()"); pg.wait_for_timeout(300)
    ok(R("!!document.querySelector('#mixWin .mx.master [data-ftx11]')"), 'Routing button on the master strip')
    R("document.getElementById('mixWin').hidden=true;FT_HOOKS.routing.open()"); pg.wait_for_timeout(300)
    pg.emulate_media(color_scheme='light'); R("(()=>{UI.tmFollow=true;try{tmApply('blueprint')}catch(e){}FT_HOOKS.routing.open()})()"); pg.wait_for_timeout(1200)
    pg.screenshot(path=os.path.join(OUTD, 'ftX11_light.png'))
    errs = [l for l in logs if 'routing map' in str(l) or 'ftX11' in str(l)]
    ok(not errs, 'no errors logged', errs)
    b.close()
print('%d/%d' % (N[0] - len(FAIL), N[0]))
sys.exit(1 if FAIL else 0)
