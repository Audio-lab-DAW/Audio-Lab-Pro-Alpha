"""Task LT H15 B2 (lane J): forced layouts in mid-frame. Checks: a repeated canvas font is skipped and text draws the same as without the
skip; ltOP sees a hidden canvas through the observer; floating glass follows a window moved by its style (at once) and by a stylesheet
(within the 250 ms read), and keeps the boxes while nothing moves; the devices panel no longer rewrites its classes every frame; the
performance report splits 'other' by name. Measured in headless Chromium in the cloud, not on the Mac.
  python3 tools/ui-tests/taskLT_H15b2.py [index.html]"""
# for: task LT H15 B2 (lane J)
import sys, os, json
from playwright.sync_api import sync_playwright
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
IDX = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'index.html')
N = [0, 0]; FAIL = []
def ok(c, m, info=''):
    N[0] += 1
    if c: N[1] += 1; print('ok   ', m, info)
    else: FAIL.append(m); print('FAIL ', m, info)
src = open(IDX, encoding='utf-8').read()
with sync_playwright() as p:
    b = p.chromium.launch(args=["--autoplay-policy=no-user-gesture-required", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
    cx = b.new_context(viewport={"width": 1600, "height": 900})
    pg = cx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
    pg.route("https://app.test/**", lambda r: r.fulfill(body=src, content_type="text/html"))
    pg.goto("https://app.test/"); pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version", timeout=60000); pg.wait_for_timeout(3000)
    R = lambda c: pg.evaluate("c=>AudioLab.run(c)", c)
    W = lambda ms: pg.wait_for_timeout(ms)
    print('version', R("VERSION"))
    R("(()=>{for(const m of document.querySelectorAll('.modal,#ws,#wsStart'))if(!m.hidden&&m.id!=='set')m.hidden=true})();0")
    # 1. fonts
    r = json.loads(R("""(()=>{const c=document.createElement('canvas');c.width=200;c.height=40;document.body.appendChild(c);const g=c.getContext('2d');
      const draw=()=>{g.clearRect(0,0,200,40);g.fillStyle='#fff';for(let i=0;i<6;i++){g.font=i%2?'7px monospace':'bold 11px sans-serif';g.fillText('Ab '+i,i*30,20)}g.font='7px monospace';g.fillText('x',5,35);g.save();g.font='12px serif';g.restore();g.fillText('y',20,35);return Array.from(g.getImageData(0,0,200,40).data)};
      const f0=LTB2.fs;const a=draw();const f1=LTB2.fs;UI.ltH15=Object.assign({},UI.ltH15,{fs:false});const bb=draw();UI.ltH15=Object.assign({},UI.ltH15,{fs:true});
      g.font='9px monospace';const s0=LTB2.fs;g.font='9px monospace';const s1=LTB2.fs;c.width=c.width;g.font='9px monospace';const s2=LTB2.fs;const fnt=g.font;c.remove();
      let d=0;for(let i=0;i<a.length;i++)if(a[i]!==bb[i])d++;return JSON.stringify({same:d,skipped:f1-f0,rep:s1-s0,afterReset:s2-s1,fnt})})()"""))
    ok(r['same'] == 0, 'text draws the same with the font skip as without', r)
    ok(r['rep'] == 1, 'the same font set twice: the second is skipped')
    ok(r['afterReset'] == 0 and '9px' in r['fnt'], 'after a canvas reset the font is set again', r['fnt'])
    # 2. ltOP via the observer
    r = json.loads(R("""(async()=>{const w=ms=>new Promise(r=>setTimeout(r,ms));const c=document.createElement('canvas');c.width=c.height=20;document.body.appendChild(c);
      ltOP(c);await w(150);const v1=!!ltOP(c);c.style.display='none';await w(150);const v2=!!ltOP(c);c.style.display='';await w(150);const v3=!!ltOP(c);c.remove();return JSON.stringify({v1,v2,v3,io:LTB2.io})})()"""))
    ok(r['v1'] and not r['v2'] and r['v3'], 'ltOP(canvas) follows shown, hidden, shown without a layout read', r)
    # 3. floating glass boxes
    st = json.loads(R("""(async()=>{const w=ms=>new Promise(r=>setTimeout(r,ms));try{pmSetOn(false);UI.trans=100;UI.gl=Object.assign({},UI.gl||{},{lv:'glass'});gleApply();applyTrans()}catch(e){}
      openSettings();await w(1200);return JSON.stringify({on:GLE.on,g:!!GLE.g,fail:GLF.fail||GLE.fail||'',act:GLF.act,n:GLF.items.length,it:GLF.items.map(x=>[x.k,x.opaque,x.lv,x.el.className,x.bg.join(' ')]),lv:GLE.lv})})()"""))
    print('glass', st)
    if st['act']:
        r = json.loads(R("""(async()=>{const w=ms=>new Promise(r=>setTimeout(r,ms));const it=GLF.items.find(x=>x.k==='sheet'&&x.el.closest('#set'))||GLF.items[0];const el=it.el;
          const box=()=>glfR(el.getBoundingClientRect()).join(','),cur=()=>{const x=GLF.items.find(y=>y.el===el);return x?x.R.slice(0,4).join(','):''};
          LTGB.held=false;await w(500);const h0=LTB2.gbHit,r0=LTB2.gbRead;await w(1000);const hits=LTB2.gbHit-h0,reads=LTB2.gbRead-r0;
          const t0=performance.now();el.style.translate='37px 21px';await w(60);const a1=cur()===box();
          const ss=document.createElement('style');ss.textContent='#set .sheet{margin-left:-23px!important}';document.head.appendChild(ss);await w(40);const early=cur()===box();await w(400);const a2=cur()===box();
          el.style.translate='';ss.remove();await w(400);const a3=cur()===box();return JSON.stringify({hits,reads,a1,early,a2,a3})})()"""))
        ok(r['hits'] > r['reads'], 'while nothing moves, the window boxes are kept (fewer reads than frames)', r)
        ok(r['a1'], 'a window moved by its style: the glass follows within 60 ms')
        ok(r['a2'], 'a window moved by a stylesheet only: the glass follows within the 250 ms read', 'early ' + str(r['early']))
        ok(r['a3'], 'moved back: the glass follows')
    else:
        ok(False, 'floating glass active in headless Chromium', st)
    R("try{closeSettings&&closeSettings()}catch(e){};document.querySelectorAll('.modal').forEach(m=>{if(m.id==='set')m.hidden=true});0")
    # 4. devices panel: no class rewrite loop while playing
    r = json.loads(R("""(async()=>{const w=ms=>new Promise(r=>setTimeout(r,ms));ensureCtx();await ctx.resume();if(!play.on)start();await w(800);let n=0;
      const mo=new MutationObserver(l=>{n+=l.length});mo.observe(fxin,{subtree:true,attributes:true,attributeFilter:['class']});await w(1500);mo.disconnect();
      const rep=await ltpReport(null);stop();return JSON.stringify({n,devs:fxin.querySelectorAll(':scope>.dev').length,other:(rep.match(/other, by name:[^\\n]*/)||[''])[0]})})()"""))
    ok(r['n'] < 10, 'devices panel: no class rewrites every frame while playing', r['n'])
    ok(r['other'].startswith('other, by name:'), "the report splits 'other' by name", r['other'][:160])
    ok(not errs, 'no page errors', errs[:3])
    b.close()
print('%d/%d' % (N[1], N[0]))
sys.exit(1 if FAIL else 0)
