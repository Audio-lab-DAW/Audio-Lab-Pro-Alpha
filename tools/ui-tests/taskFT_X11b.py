#!/usr/bin/env python3
"""Task FT-X11b (lane I2): sends in the Routing map. Alt drag adds a send, dragging a send moves it (level, pre and lane go along),
   Remove send, refusals with the reason, one undo step each.
   python3 tools/ui-tests/taskFT_X11b.py [index.html] [out dir]"""
import sys, os
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'taskFT_F25a.py'), encoding='utf-8').read()
head = src[:src.index('# for: task FT-F25a')]
exec(compile(head, 'taskFT_F25a_head', 'exec'))
# for: task FT-X11b
OUTD = sys.argv[2] if len(sys.argv) > 2 else '.'
with sync_playwright() as p:
    b, pg, logs, R = boot(p, dsf=1.75)
    pg.set_viewport_size({'width': 2194, 'height': 1139}); pg.wait_for_timeout(500)
    ok(R("typeof FT_HOOKS.routing.addSend==='function'&&typeof FT_HOOKS.routing.moveSend==='function'"), 'hooks exist')
    R("""(()=>{const A=mkTrack('inst','orb','Lead','#4c8dff'),B=mkTrack('inst','keys','Bass','#ff8a4c'),
      V=mkTrack('return',null,'Reverb','#5bd68a'),D=mkTrack('return',null,'Delay','#4cc9f0');V.kind='return';D.kind='return';V.fx=[mkFx('reverb')];D.fx=[mkFx('delay')];
      A.sends={[V.id]:.4};A.sendPre={[V.id]:true};S.pauto=S.pauto||{};S.pauto['t:'+A.id+':sd-'+V.id]=[{b:0,v:.2},{b:4,v:.8}];
      S.tracks=[A,B,V,D];selT=A.id;changed(true)})()""")
    pg.wait_for_timeout(600)
    R("FT_HOOKS.routing.open()"); pg.wait_for_timeout(400)
    def ctr(name):
        return R("""(n=>{const s=FT_HOOKS.routing.state(),N=s.nodes.find(x=>(x.t==='master'?'Master':x.t.name)===n),r=s.cv.getBoundingClientRect(),k=r.width/s.W;
          return{x:r.left+(N.x+N.w/2)*k,y:r.top+(N.y+N.h/2)*k}})('%s')""" % name)
    def sendpt(a, r):
        return R("""((a,rn)=>{const s=FT_HOOKS.routing.state(),K=s.links.find(k=>k.l.k==='send'&&k.l.a.name===a&&k.l.b.name===rn),E=ftX11Ends(K),q=ftX11Pt(E,.3),r=s.cv.getBoundingClientRect(),k=r.width/s.W;
          return{x:r.left+q[0]*k,y:r.top+q[1]*k}})('%s','%s')""" % (a, r))
    def drag(s, e, alt=False):
        if alt: pg.keyboard.down('Alt')
        pg.mouse.move(s['x'], s['y']); pg.mouse.down(); pg.mouse.move(s['x'] + 12, s['y'] + 6, steps=3); pg.mouse.move(e['x'], e['y'], steps=6); pg.mouse.up(); pg.wait_for_timeout(300)
        if alt: pg.keyboard.up('Alt')
    T = "S.tracks.find(t=>t.name==='%s')"
    drag(ctr('Bass'), ctr('Delay'), alt=True)
    ok(R("(%s.sends||{})[%s.id]===.5&&MX_HOOKS.outOf(%s)==='master'" % (T % 'Bass', T % 'Delay', T % 'Bass')), 'Alt drag Bass onto Delay adds a send and leaves its output alone')
    R("undo()"); pg.wait_for_timeout(200)
    ok(R("!((%s.sends||{})[%s.id]>0)" % (T % 'Bass', T % 'Delay')), 'one undo step removes it')
    drag(ctr('Bass'), ctr('Lead'), alt=True)
    ok(R("!Object.keys(%s.sends||{}).length" % (T % 'Bass')) and R("/return/.test(FT_HOOKS.routing.state().msg)"), 'a send onto a non-return is refused with the reason', R("FT_HOOKS.routing.state().msg"))
    drag(sendpt('Lead', 'Reverb'), ctr('Delay'))
    st = R("""(()=>{const A=%s,V=%s,D=%s;return{v:(A.sends||{})[V.id]||0,d:(A.sends||{})[D.id]||0,pre:!!(A.sendPre&&A.sendPre[D.id]),lane:!!S.pauto['t:'+A.id+':sd-'+D.id],old:!!S.pauto['t:'+A.id+':sd-'+V.id]}})()""" % (T % 'Lead', T % 'Reverb', T % 'Delay'))
    ok(st == {'v': 0, 'd': .4, 'pre': True, 'lane': True, 'old': False}, 'dragging the send to Delay moves level, before the fader and its lane', st)
    ok(R("MX_HOOKS.links().some(l=>l.k==='send'&&l.a.name==='Lead'&&l.b.name==='Delay')"), 'lane K sees the moved send')
    R("FT_HOOKS.routing.addSend(%s,%s)" % (T % 'Lead', T % 'Reverb'))
    r = R("FT_HOOKS.routing.moveSend(%s,%s,%s)" % (T % 'Lead', T % 'Reverb', T % 'Delay'))
    ok(not r['ok'] and 'already sends' in r['why'], 'moving onto a return it already sends to is refused', r)
    R("FT_HOOKS.routing.removeSend(%s,%s)" % (T % 'Lead', T % 'Reverb'))
    ok(R("!((%s.sends||{})[%s.id]>0)" % (T % 'Lead', T % 'Reverb')), 'Remove send')
    blob = R("""(async()=>{const{blob}=await pfPack(curP());const P=(await unpackProject(new File([blob],'x.421'))).project;const A=P.tracks.find(t=>t.name==='Lead'),D=P.tracks.find(t=>t.name==='Delay');
      return{d:(A.sends||{})[D.id]||0,lane:!!(P.pauto||{})['t:'+A.id+':sd-'+D.id]}})()""")
    ok(blob == {'d': .4, 'lane': True}, 'the moved send saves and reopens', blob)
    R("FT_HOOKS.routing.paint&&0;ftX11Paint()"); pg.wait_for_timeout(200)
    pg.screenshot(path=os.path.join(OUTD, 'ftX11b_dark.png'))
    pg.emulate_media(color_scheme='light'); R("(()=>{UI.tmFollow=true;try{tmApply('blueprint')}catch(e){}ftX11Paint()})()"); pg.wait_for_timeout(1200)
    pg.screenshot(path=os.path.join(OUTD, 'ftX11b_light.png'))
    errs = [l for l in logs if 'routing map' in str(l) or 'ftX11' in str(l)]
    ok(not errs, 'no errors logged', errs)
    b.close()
print('%d/%d' % (N[0] - len(FAIL), N[0]))
sys.exit(1 if FAIL else 0)
