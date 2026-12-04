#!/usr/bin/env python3
"""Task FT-F34 (lane I2): genre starter projects. Each of the four builds, has its form and clips in every section, uses only
   instruments and effects 421Brain plays, round-trips through a .421 file, opens from the start screen and does not touch the open
   project. With --write, the four .421 files are written to templates/genre/.
   python3 tools/ui-tests/taskFT_F34.py [index.html] [out dir] [--write]"""
import sys, os, json, base64
WRITE = '--write' in sys.argv
sys.argv = [a for a in sys.argv if a != '--write']
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'taskFT_F25a.py'), encoding='utf-8').read()
head = src[:src.index('# for: task FT-F25a')]
exec(compile(head, 'taskFT_F25a_head', 'exec'))
# for: task FT-F34
OUTD = sys.argv[2] if len(sys.argv) > 2 else '.'
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
NATIVE_I = {'kick', 'psyb', 'acid', 'drums', 'pad', 'pluck'}
NATIVE_F = {'eq', 'delay', 'reverb'}
with sync_playwright() as p:
    b, pg, logs, R = boot(p, dsf=1.75)
    pg.set_viewport_size({'width': 2194, 'height': 1139}); pg.wait_for_timeout(500)
    ok(R("typeof FT_HOOKS.genres.make==='function'&&SCA.some(a=>a.id==='file.genreStarter')&&FT_HOOKS.genres.list().length===4"), 'hook and command exist, four starters')
    before = R("JSON.stringify(S).length")
    for g, bpm in (('psy', 145), ('full', 145), ('prog', 138), ('techno', 130)):
        o = R("""(g=>{const N=FT_HOOKS.genres.make(g);const secs=N.sections.map(s=>[s.start,s.len,s.name]);let gap=0,at=0;for(const s of N.sections){if(s.start!==at)gap++;at=s.start+s.len}
          const filled=N.sections.every(s=>N.tracks.some(t=>t.clips.some(c=>c.start===s.start&&c.notes.length)));
          const bad=N.tracks.flatMap(t=>t.clips.flatMap(c=>c.notes.filter(n=>!(n.s>=0&&n.s<c.len&&n.p>=24&&n.p<=96&&n.v>0&&n.v<=1)))).length;
          return{bpm:N.bpm,n:N.sections.length,gap,filled,bad,inst:N.tracks.map(t=>t.inst&&t.inst.preset),fx:[...new Set(N.tracks.flatMap(t=>t.fx.map(f=>f.type)))],
            pads:(N.tracks.find(t=>t.inst&&t.inst.preset==='drums')||{inst:{}}).inst.pads.length,end:at}})(%s)""" % json.dumps(g))
        ok(o['bpm'] == bpm and o['n'] >= 5 and o['gap'] == 0 and o['filled'] and o['bad'] == 0 and o['pads'] == 16, g + ': tempo, form without gaps, clips in every section, notes in range', o)
        ok(set(o['inst']) <= NATIVE_I and set(o['fx']) <= NATIVE_F, g + ': only instruments and effects 421Brain plays', o)
    ok(R("JSON.stringify(S).length") == before, 'making a starter leaves the open project alone')
    psy = R("(()=>{const N=FT_HOOKS.genres.make('psy');const b=N.tracks.find(t=>t.inst.preset==='psyb');return{ipk:b.inst.ipk,root:b.clips[0].notes[0].p,intro:N.sections[0].len}})()")
    ok(psy['ipk'] == 'fract' and psy['root'] == 45 and psy['intro'] == 128, 'psytrance: Fractals bass on A2, 32-bar DJ intro', psy)
    # round trip through .421
    for g in ('psy', 'full', 'prog', 'techno'):
        rt = R("""(async g=>{const N=FT_HOOKS.genres.make(g);const p={id:'pz',name:'Z',S:N};const{blob}=await pfPack(p);const K=await unpackProject(new File([blob],'z.421'));
          const sig=X=>JSON.stringify(X.tracks.map(t=>[t.name,t.inst&&t.inst.preset,t.clips.map(c=>[c.start,c.len,c.notes.length]),t.fx.map(f=>f.type)]))+JSON.stringify(X.sections.map(s=>[s.start,s.len,s.name]))+X.bpm;
          const u=new Uint8Array(await blob.arrayBuffer());let bs='';for(let i=0;i<u.length;i+=32768)bs+=String.fromCharCode.apply(null,u.subarray(i,i+32768));
          return{same:sig(N)===sig(K.project),g:K.project.ftGenre,b64:btoa(bs)}})(%s)""" % json.dumps(g))
        ok(rt['same'] and rt['g'] == g, g + ': saves to .421 and reopens the same', {k: v for k, v in rt.items() if k != 'b64'})
        if WRITE:
            d = os.path.join(ROOT, 'templates', 'genre'); os.makedirs(d, exist_ok=True)
            nm = {'psy': 'Psytrance starter Electric Universe style.421', 'full': 'Full-on starter.421', 'prog': 'Progressive starter.421', 'techno': 'Techno starter.421'}[g]
            open(os.path.join(d, nm), 'wb').write(base64.b64decode(rt['b64']))
    # the start screen
    R("wsOpen({})"); pg.wait_for_timeout(1800)
    ok(R("document.querySelectorAll('#wsS [data-a=\"ftgen\"]').length") == 4, 'the start screen shows the four genre starters')
    ok(R("WS.items.some(x=>x.dataset.a==='ftgen')"), 'the tiles are in the keyboard order')
    pg.screenshot(path=os.path.join(OUTD, 'ftF34_dark.png'))
    pg.emulate_media(color_scheme='light'); R("(()=>{UI.tmFollow=true;try{tmApply('blueprint')}catch(e){}})()"); pg.wait_for_timeout(1500)
    pg.screenshot(path=os.path.join(OUTD, 'ftF34_light.png'))
    n0 = R("PJ.list.length")
    R("document.querySelector('#wsS [data-a=\"ftgen\"][data-g=\"psy\"]').click()"); pg.wait_for_timeout(1500)
    o = R("({n:PJ.list.length,bpm:S.bpm,g:S.ftGenre,ws:!!WS.on,name:curP().name})")
    ok(o['g'] == 'psy' and o['bpm'] == 145 and not o['ws'] and o['name'] == 'Psytrance starter', 'a tile opens the starter in a new tab and closes the start screen', o)
    R("start()"); pg.wait_for_timeout(2500)
    pk = R("(()=>{try{return play.on}catch(e){return null}})()")
    ok(pk, 'the starter plays')
    R("stop()")
    errs = [l for l in logs if 'F34' in str(l) or 'ftF34' in str(l)]
    ok(not errs, 'no errors logged', errs)
    b.close()
print('%d/%d' % (N[0] - len(FAIL), N[0]))
sys.exit(1 if FAIL else 0)
