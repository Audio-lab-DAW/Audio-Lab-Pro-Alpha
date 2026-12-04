#!/usr/bin/env python3
"""Task FT-F27 (VCA faders): level, mute, members, one undo step, faders untouched, the fader tap of a bounce, the window.
   python3 tools/ui-tests/taskFT_F27.py [index.html] [out dir]"""
import sys, os, json, math
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'taskFT_F25a.py'), encoding='utf-8').read()
head = src[:src.index('# for: task FT-F25a')]
exec(compile(head, 'taskFT_F25a_head', 'exec'))
# for: task FT-F27
with sync_playwright() as p:
    b, pg, logs, R = boot(p, dsf=1.75)
    pg.set_viewport_size({'width': 2194, 'height': 1139}); pg.wait_for_timeout(500)
    ok(R("typeof FT_HOOKS.vca.create==='function'&&SCA.some(a=>a.id==='mix.vca')"), 'hook and command exist')
    R("""(()=>{ensureCtx();const mk=n=>{const t=mkTrack('inst','keys',n,'#4c8dff');t.clips.push(mkClip({start:0,len:2,name:'k',notes:[{p:60,s:0,l:1.5,v:.8}]}));t.vol=.5;return t};
      const a=mk('A'),c=mk('C'),d=mk('D');S.tracks=[a,c,d];window.__T=n=>S.tracks.find(t=>t.name===n)})()""")
    v = R("FT_HOOKS.vca.create('Drums').id"); V = json.dumps(v)
    ok(R("FT_HOOKS.vca.add(%s,__T('A').id)&&FT_HOOKS.vca.add(%s,__T('C').id)" % (V, V)), 'two tracks added')
    ok(R("FT_HOOKS.vca.members(%s).length===2" % V), 'members listed')
    ok(R("FT_HOOKS.vca.gain(__T('A'))===1&&FT_HOOKS.vca.gain(__T('D'))===1"), 'at 0 dB nothing changes')
    R("FT_HOOKS.vca.set(%s,{db:-6})" % V)
    g = R("FT_HOOKS.vca.gain(__T('A'))")
    ok(abs(20 * math.log10(g) + 6) < .01 and R("FT_HOOKS.vca.gain(__T('D'))===1"), 'minus 6 dB for members only', g)
    ok(R("__T('A').vol===.5&&__T('C').vol===.5"), 'member faders are not moved')
    pg.wait_for_timeout(400)
    live = R("NODES.get(__T('A').id)?NODES.get(__T('A').id).vol.gain.value:-1")
    ok(abs(live - .5 * g) < .02, 'the live volume node carries fader times VCA', live)
    rms = """(async(tap)=>{const b=await bounceRender(__T('A'),__T('A').clips[0],null,undefined,1,1,tap);const d=b.getChannelData(0);let s=0;for(let i=0;i<d.length;i++)s+=d[i]*d[i];return Math.sqrt(s/d.length)})"""
    R("FT_HOOKS.vca.set(%s,{db:0})" % V); r0 = R("(" + rms + ")('fader')")
    R("FT_HOOKS.vca.set(%s,{db:-6})" % V); r6 = R("(" + rms + ")('fader')")
    ok(r0 > 0 and abs(20 * math.log10(r6 / r0) + 6) < .3, 'the fader tap of a render is 6 dB lower', (r0, r6))
    R("FT_HOOKS.vca.set(%s,{mute:true})" % V)
    ok(R("FT_HOOKS.vca.gain(__T('A'))") == 0 and R("FT_HOOKS.vca.gain(__T('D'))") == 1, 'mute silences members only')
    R("undo()")
    ok(R("FT_HOOKS.vca.get(%s).mute===false" % V), 'mute is one undo step')
    ok(R("FT_HOOKS.vca.add(%s,__T('D').id)&&FT_HOOKS.vca.take(__T('D').id)&&!__T('D').vca" % V), 'add and take off')
    ok(R("FT_HOOKS.vca.remove(%s)&&!__T('A').vca&&!__T('C').vca&&FT_HOOKS.vca.gain(__T('A'))===1" % V), 'delete frees the members, level back to 1')
    R("undo()")
    ok(R("__T('A').vca===%s" % V), 'undo of the delete brings the membership back')
    R("FT_HOOKS.vca.open()"); pg.wait_for_timeout(200)
    ok(R("!!document.querySelector('#ft27Win .ft27 .v')"), 'the window lists the VCA')
    ok(R("(()=>{const j=JSON.parse(JSON.stringify(S));return !!(j.vca&&j.vca.length&&j.tracks[0].vca)})()"), 'saved in the project data')
    errs = [l for l in logs if 'VCA' in str(l)]
    ok(not errs, 'no errors logged', errs)
    b.close()
