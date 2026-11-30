# task GV step 1: the developer measurement. Run on a fresh index.html: python3 tools/design-lab/gv/gv_1.py index.html
import sys, os
P = sys.argv[1]; s = open(P, encoding='utf-8').read(); D = os.path.dirname(os.path.abspath(__file__))
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:80], s.count(a)); s = s.replace(a, b)
assert 'function gvMeasure(' not in s
# 1 the Developer row (always shown; the desktop app's Load from folder row stays as it was)
a = '<p class="hint" id="lfPath"></p></div>'
rep(a, a + '\n        <div id="gvDev"><h4>Developer</h4><div class="row" style="gap:8px;margin-top:4px"><button type="button" id="gvGo">Measure scrolling and zooming</button><button type="button" id="gvCopy" hidden>Copy</button></div>'
       '<p class="hint">Scrolls and zooms the open song for about 10 seconds and shows the frame time, the frames per second reached and how many frames the glass was behind. Untick a switch below to measure the old way.</p>'
       '<div id="gvSws"></div><pre id="gvOut" hidden style="white-space:pre-wrap;font-size:11px;line-height:1.45;user-select:text;max-height:260px;overflow:auto;margin:6px 0 0"></pre></div>')
# 2 the engine says which view its backdrop was last drawn with
rep('    var scene = null, sVao = null,', '    var drawn = null; /* task GV: the view the backdrop was last drawn with [scrollX, scrollY, zoom, zoomY] */\n    var scene = null, sVao = null,')
rep('      stats.sceneDraws++;\n', '      stats.sceneDraws++; drawn = [sc.scrollX, sc.scrollY, sc.zoom, sc.zoomY];\n')
rep('      get pending() {', '      get drawnView() { return drawn; },   /* task GV: the view of the last backdrop drawn from the scene (null before the first) */\n      get pending() {')
# 3 the block
blk = open(os.path.join(D, 'gv_block1.js'), encoding='utf-8').read()
rep('function askChoice(title,text,btns,icon){', blk + 'function askChoice(title,text,btns,icon){')
open(P, 'w', encoding='utf-8').write(s); print('gv_1 applied')
