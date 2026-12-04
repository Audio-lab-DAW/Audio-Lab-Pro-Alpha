#!/usr/bin/env python3
"""Task FT-X10 (group stems with their share of the returns): units by group, stems add up to the mix, solos are put back, the export writes one file per unit.
   python3 tools/ui-tests/taskFT_X10.py [index.html] [out dir]"""
import sys, os, json
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'taskFT_F25a.py'), encoding='utf-8').read()
head = src[:src.index('# for: task FT-F25a')]
exec(compile(head, 'taskFT_F25a_head', 'exec'))
# for: task FT-X10
with sync_playwright() as p:
    b, pg, logs, R = boot(p, dsf=1.75)
    pg.set_viewport_size({'width': 2194, 'height': 1139}); pg.wait_for_timeout(500)
    ok(R("typeof FT_HOOKS.groupStems.units==='function'&&SCA.some(a=>a.id==='export.groupStems')&&XT_SET_NS.exStG==='export.exStG'&&!!document.getElementById('exStG')"), 'hook, command, id and checkbox exist')
    R("""(()=>{ensureCtx();const mk=(n,p,g)=>{const t=mkTrack('inst','keys',n,'#4c8dff');t.clips.push(mkClip({start:0,len:2,name:n,notes:[{p,s:0,l:1.5,v:.8}]}));if(g)t.grp=g.id;return t};
      const G=mkTrack('group',null,'Drums','#f5c84c'),a=mk('Kick',48,G),c1=mk('Hat',72,G),d=mk('Bass',36,null),Rt=mkTrack('return',null,'Verb','#8f6bff');
      const e=mkFx('eq');e.p.out=3;Rt.fx=[e];a.sends={};a.sends[Rt.id]=.5;d.sends={};d.sends[Rt.id]=.4;
      S.tracks=[G,a,c1,d,Rt];window.__G=G;window.__d=d;window.__Rt=Rt})()""")
    r = R("FT_HOOKS.groupStems.units().map(u=>u.label+':'+[...u.ids].length)")
    ok(sorted(r) == ['Bass:1', 'Drums:3'], 'two units: the group with its 2 tracks, and the free track', r)
    R("""(async()=>{const sr=44100,rm=(await renderMixChunked(sr,0,2,0.5,false,null,null,false)),U=ftx10Jobs(),st=[];__d.solo=true;
      for(const J of U)st.push(await ftx10With(J,()=>renderMixChunked(sr,0,2,0.5,false,null,null,false)));
      const n=rm.length,L=rm.getChannelData(0);let e=0,m=0,s2=0;
      for(let i=0;i<n;i++){let v=0;for(const b of st)v+=b.getChannelData(0)[i];const dd=v-L[i];e+=dd*dd;m+=L[i]*L[i];s2+=v*v}
      window.__res={ratio:Math.sqrt(e/m),db:10*Math.log10(s2/m),rms:Math.sqrt(m/n),solo:__d.solo,gs:__G.solo,k:st.length}})()""")
    for _ in range(80):
        if R("!!window.__res"): break
        pg.wait_for_timeout(500)
    r = R("window.__res")
    ok(r and r['rms'] > 1e-4 and r['k'] == 2, 'both stems and the mix have sound', r)
    ok(r and r['ratio'] < 0.01 and abs(r['db']) < 0.1, 'the stems add up to the mix within 0.1 dB', r)
    ok(r and r['solo'] is True and r['gs'] is False, 'your own solo is put back', r)
    # the export writes one file per unit
    R("document.getElementById('exStG').checked=true;document.getElementById('exStG').dispatchEvent(new Event('change'))")
    ok(R("UI.ftX10===true"), 'the choice is remembered')
    R("""(()=>{__d.solo=false;document.getElementById('exFolder').checked=false;window.DL=window.DL||{};try{DL={}}catch(e){}
      saveOut=async(n,d)=>({ok:true,filename:n});const z=ENC.zip;ENC.zip=f=>{window.__files=f.map(x=>x.name);return z(f)};
      document.getElementById('exFast').checked=false;doExport(true)})()""")
    for _ in range(120):
        if R("!!window.__files"): break
        pg.wait_for_timeout(500)
    r = R("window.__files")
    ok(r and len([x for x in r if x.endswith('.wav')]) == 2 and any('Drums.wav' in x for x in r) and any('Bass.wav' in x for x in r), 'the export has a Drums and a Bass stem', r)
    R("document.getElementById('exStG').checked=false")
    ok(R("FT_HOOKS.groupStems.on()===false"), 'off = the old one file per track')
    ok(not [l for l in logs if 'Failed to load resource' not in l], 'no console errors', logs)
    b.close()
print('\n%d checks, %d failed' % (N[0], len(FAIL)))
sys.exit(1 if FAIL else 0)
