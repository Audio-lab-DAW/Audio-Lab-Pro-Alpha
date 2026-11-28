"""Task AB2 (About, Design page): puts the Design tab into index.html. Run on a fresh main:
    python3 tools/about-lab/ab2d/ab2d_edit.py index.html
Inserts ab2d_css.txt after the About window's CSS (AB1), ab2d_block.js after the AB1 block, the data (design.json and the two sprites, base64)
as <script type="text/plain" id="ab2dData"> before </body>, and AB1.hold (the picture holds still while Design is shown). Every anchor asserted unique."""
import sys, os, base64
H = os.path.dirname(os.path.abspath(__file__)); P = sys.argv[1]
s = open(P, encoding='utf-8').read(); assert 'const AB2D=' not in s, 'already in'
def rep(a, b):
    global s; assert s.count(a) == 1, ('anchor', a[:80], s.count(a)); s = s.replace(a, b)
css = open(os.path.join(H, 'ab2d_css.txt'), encoding='utf-8').read().rstrip('\n')
a = '#splash.ab2 .abCr{font-size:var(--fs1);line-height:14.7px;color:var(--abdim);margin-top:12px}\n'; rep(a, a + css + '\n')
js = open(os.path.join(H, 'ab2d_block.js'), encoding='utf-8').read().rstrip('\n')
a = "{const _hs=hideSplash;hideSplash=function(){const a=AB1.state(),r=_hs.apply(this,arguments);if(a&&(!SPL||SPL.el!==a.el))AB1.stop();return r}}\n"; rep(a, a + js + '\n')
# AB1: hold (no frames while the Design page covers the picture)
rep("if(!A.el.isConnected||!SPL||SPL.el!==A.el){stop();return}if(A.st)return;", "if(!A.el.isConnected||!SPL||SPL.el!==A.el){stop();return}if(A.st||A.hold)return;")
rep("function kick(refit){const A=S;if(!A||!A.on)return;", "function kick(refit){const A=S;if(!A||!A.on||A.hold)return;")
rep("  return{open,stop,pick,KINDS,force:k=>{force=k||null},n,",
    "  /* task AB2: the Design page covers the picture; hold(true) stops the frames, hold(false) draws again (refit, as the text is back) */\n"
    "  function hold(v){const A=S;if(!A)return;A.hold=!!v;if(v){if(A.raf){try{window.cancelAnimationFrame(A.raf)}catch(e){}A.raf=0}}else kick(true)}\n"
    "  return{open,stop,pick,KINDS,hold,force:k=>{force=k||null},n,")
b64 = lambda f: base64.b64encode(open(os.path.join(H, f), 'rb').read()).decode()
data = open(os.path.join(H, 'design.json'), encoding='utf-8').read().replace('|', '/').replace('</', '<\\/')
rep('</body>\n</html>', '<script type="text/plain" id="ab2dData">' + data + '|' + b64('icons.webp') + '|' + b64('draws.webp') + '</script>\n</body>\n</html>')
open(P, 'w', encoding='utf-8').write(s); print('AB2 in', P)
