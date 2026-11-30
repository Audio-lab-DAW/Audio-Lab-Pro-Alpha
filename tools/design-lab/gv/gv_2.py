# task GV step 2 (H2): the glass follows view changes in the frame they happen, also where its backdrop refresh is capped
# (level Light: 30 a second; the overview's canvas copy: copyRate; the floating layers over the overview: every 500 ms when stopped).
# Behind the switch UI.gvSw.h2 (on unless unticked). python3 tools/design-lab/gv/gv_2.py index.html
import sys
P = sys.argv[1]; s = open(P, encoding='utf-8').read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:90], s.count(a)); s = s.replace(a, b)
assert 'setFollow: function' not in s
rep('    var drawn = null; /* task GV:', '    var follow = false, urgent = false; /* task GV H2: follow = a change of the view, the scene or the copied canvas is drawn in this frame even where the level caps the refreshes (the playhead alone stays capped) */\n    var drawn = null; /* task GV:')
rep('        if (ch) sceneDirty = true;', '        if (ch) { sceneDirty = true; urgent = true; }')
rep('      setScene: function (d) {\n', '      setScene: function (d) {\n        urgent = true;\n')
rep('      markDirty: function () { if (src) srcDirty = true; },', '      markDirty: function () { if (src) { srcDirty = true; urgent = true; } },\n      setFollow: function (b) { follow = !!b; return api; },   /* task GV H2 */')
rep('if (sceneDirty && (!rate || now - lastScene >= 1000 / rate - 2)) {', 'if (sceneDirty && (!rate || (follow && urgent) || now - lastScene >= 1000 / rate - 2)) { urgent = false;')
rep('if (srcDirty && (!srcReady || !rate || now - lastUp >= 1000 / rate - 2)) {', 'if (srcDirty && (!srcReady || !rate || (follow && urgent) || now - lastUp >= 1000 / rate - 2)) { urgent = false;')
rep('  GLE.g=g;GLE.cv=c;GLE.n.made++}', '  GLE.g=g;GLE.cv=c;GLE.n.made++;try{g.setFollow(gvSw(\'h2\'))}catch(e){}}')
rep('L=GLF.L[i]={i,cv:c,g,', 'try{g.setFollow(gvSw(\'h2\'))}catch(e){}L=GLF.L[i]={i,cv:c,g,')
rep("backdrop refreshes '+(i.rate?'at most '+i.rate+' a second':'on every change')", "backdrop refreshes '+(i.rate?'at most '+i.rate+' a second'+(gvSw('h2')?' (scroll and zoom drawn in the same frame, H2)':''):'on every change')")
blk = r'''/* task GV H2: the switch, and the floating glass over the overview or the full-screen piano roll takes a new copy after every full drawing (it waited up to 500 ms) */
GVX_APPLY.h2=on=>{if(GLE.g)GLE.g.setFollow(on);for(const L of GLF.L)if(L&&L.g)L.g.setFollow(on)};
{const _gvDa=drawArr;drawArr=function(ph){const r=_gvDa.apply(this,arguments);if(!ph&&gvSw('h2')&&GLF.act&&GLF.src!=='scene')for(const L of GLF.L)if(L&&L.vis)try{L.g.markDirty()}catch(e){}return r}}
'''
rep('function askChoice(title,text,btns,icon){', blk + 'function askChoice(title,text,btns,icon){')
open(P, 'w', encoding='utf-8').write(s); print('gv_2 applied')
