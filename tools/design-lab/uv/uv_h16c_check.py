#!/usr/bin/env python3
# for: task UV H16
"""Task UV H16 part 3 check (lane O): copy automation with Shift in headless Chromium (hand check, not a gate test).
   python3 tools/design-lab/uv/uv_h16c_check.py index.html"""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../test-songs')); from alsong import alsong
from playwright.sync_api import sync_playwright
SRC = open(sys.argv[1], encoding='utf-8').read()
INIT = "if(!localStorage.getItem('audiolab-ui'))localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1}))"
ok = []
def chk(name, cond, info=''):
    ok.append(bool(cond)); print(('PASS ' if cond else 'FAIL ') + name, info)
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': 1600, 'height': 1000}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(status=200, content_type='text/html', body=SRC) if r.request.url.endswith('.html') else r.fulfill(status=404, body='')))
    pg.add_init_script(INIT); pg.goto('https://app.test/index.html'); pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version", timeout=120000); pg.wait_for_timeout(4000)
    pg.evaluate("()=>{for(const i of['splash','liteNote']){const s=document.getElementById(i);if(s)s.remove()}}")
    R = lambda c: pg.evaluate("c=>AudioLab.run(c)", c)
    R("openDemoFractals()"); pg.wait_for_timeout(7000); pg.evaluate("()=>{const s=document.getElementById('liteNote');if(s)s.remove()}")
    info = json.loads(R("""(()=>{const t=S.tracks.find(t=>!t.kind||t.kind==='audio'||t.kind==='synth'||t.kind==='midi')||S.tracks[0];const i=S.tracks.indexOf(t);selT=i;
      const E=paEnum();const e=E.find(q=>q.owner===t)||E.find(q=>q.owner&&S.tracks.includes(q.owner))||E[0];S.pauto=S.pauto||{};
      S.pauto[e.id]=[{b:0,v:.2},{b:8,v:.8},{b:16,v:.3},{b:24,v:.6},{b:400,v:.1},{b:404,v:.9}];t.lanes=['p:'+e.id];V.th=90;V.y=Math.max(0,TRY[i]-40);V.x=0;V.ppb=24;
      layoutRows();renderHeaders();dirty=true;window.__id=e.id;window.__i=i;
      window.__ev=(type,x,y,o)=>{const r=arr.getBoundingClientRect();arr.dispatchEvent(new PointerEvent(type,Object.assign({bubbles:true,cancelable:true,clientX:r.left+x,clientY:r.top+y,button:0,buttons:type==='pointerup'?0:1,pointerId:1,pointerType:'mouse',isPrimary:true},o||{})))};
      window.__key=(k,o)=>window.dispatchEvent(new KeyboardEvent('keydown',Object.assign({key:k,bubbles:true,cancelable:true},o||{})));
      window.__L=()=>S.pauto[window.__id].map(q=>q.b+':'+q.v).join(' ');
      window.__px=q=>({x:X0+(q.b-V.x)*V.ppb,y:AY+TRY[window.__i]+V.th-V.y+3+(1-q.v)*(LH-6)});
      return JSON.stringify({i,id:e.id})})()"""))
    pg.wait_for_timeout(800); print('lane', info)
    # 1. Shift + drag of a point drops a copy
    r = json.loads(R("""(()=>{const L=S.pauto[__id],q=L[1],P=__px(q);__ev('pointerdown',P.x,P.y);__ev('pointerup',P.x,P.y);
      const st=uvGridStep();__ev('pointerdown',P.x,P.y,{shiftKey:true});__ev('pointermove',P.x+st*4*V.ppb,P.y,{shiftKey:true});__ev('pointerup',P.x+st*4*V.ppb,P.y,{shiftKey:true});
      return JSON.stringify({n:L.length,L:__L(),st,sel:[...PSEL.set].map(z=>z.b)})})()"""))
    chk('Shift+drag a point leaves a copy at 8 and moves the selection', r['n'] == 7 and ' 8:0.8' in ' ' + r['L'] and r['sel'] == [8 + 4 * r['st']], r)
    R("undo()"); pg.wait_for_timeout(100)
    chk('undo removes the copy', R("S.pauto[__id].length") == 6, R("__L()"))
    # 2. Shift click without moving still takes a selected point out of the selection
    r = json.loads(R("""(()=>{const L=S.pauto[__id];PSEL.id=__id;PSEL.ids=null;PSEL.set=new Set([L[0],L[2]]);const P=__px(L[2]);
      __ev('pointerdown',P.x,P.y,{shiftKey:true});__ev('pointerup',P.x,P.y,{shiftKey:true});return JSON.stringify({n:L.length,sel:[...PSEL.set].map(z=>z.b)})})()"""))
    chk('Shift click without a move takes the point out of the selection', r['n'] == 6 and r['sel'] == [0], r)
    # 3. Shift + Right arrow copies selected points one grid step over; plain Right only moves
    r = json.loads(R("""(()=>{const L=S.pauto[__id];PSEL.id=__id;PSEL.ids=null;PSEL.set=new Set([L[1],L[2]]);UVAS.pt=1;focusArea='arr';SELR=null;const st=uvGridStep();
      __key('ArrowRight',{shiftKey:true});const a=__L(),n1=S.pauto[__id].length,sel=[...PSEL.set].map(z=>z.b).sort((x,y)=>x-y);
      __key('ArrowRight');return JSON.stringify({st,a,n1,sel,n2:S.pauto[__id].length,sel2:[...PSEL.set].map(z=>z.b).sort((x,y)=>x-y)})})()"""))
    chk('Shift+Right copies two points one step over', r['n1'] == 8 and ' 8:0.8' in ' ' + r['a'] and ' 16:0.3' in ' ' + r['a'] and r['sel'] == [8 + r['st'], 16 + r['st']], r)
    chk('plain Right moves without copying', r['n2'] == 8 and r['sel2'] == [8 + 2 * r['st'], 16 + 2 * r['st']], r)
    R("undo()"); R("undo()"); pg.wait_for_timeout(100)
    chk('two undos give the six points back', R("S.pauto[__id].length") == 6, R("__L()"))
    # 4. an automation-only range: Shift + Right copies it, the old curve stays
    r = json.loads(R("""(()=>{PSEL.set=new Set();SELCS=new Set();selC=null;SELR={b0:398,b1:406,r0:__i,r1:__i};focusArea='arr';UVAS.pt=0;const st=uvGridStep();
      __key('ArrowRight',{shiftKey:true});const L=S.pauto[__id];return JSON.stringify({st,L:__L(),R:[SELR.b0,SELR.b1],at400:envAt(L,400,0),at404:envAt(L,404,0),at400s:envAt(L,400+st,0),at404s:envAt(L,404+st,0)})})()"""))
    # one step over overlaps the range itself: the copy is written over it (as a paste); the copy's curve must be exact
    chk('Shift+Right on a range copies its automation', abs(r['at400s'] - .1) < 1e-6 and abs(r['at404s'] - .9) < 1e-6 and r['R'][0] == 398 + r['st'] and r['L'].count(':') == 9, r)
    R("undo()"); pg.wait_for_timeout(100)
    # 5. Shift + drag of the automation-only range drops a copy 8 beats later
    r = json.loads(R("""(()=>{SELR={b0:398,b1:406,r0:__i,r1:__i};V.x=390;dirty=true;const y=AY+TRY[__i]-V.y+V.th/2,x=X0+(400-V.x)*V.ppb;
      __ev('pointerdown',x,y,{shiftKey:true});const cp=ad&&ad.uvCopy,rip=ad&&ad.rip;__ev('pointermove',x+8*V.ppb,y,{shiftKey:true});const mid=S.pauto[__id].length;__ev('pointerup',x+8*V.ppb,y,{shiftKey:true});
      const L=S.pauto[__id];return JSON.stringify({cp,rip,mid,L:__L(),a:envAt(L,400,0),b:envAt(L,404,0),c:envAt(L,408,0),d:envAt(L,412,0),R:[SELR.b0,SELR.b1]})})()"""))
    chk('Shift+drag on an automation-only range copies (not ripple)', r['cp'] and not r['rip'] and abs(r['a'] - .1) < 1e-6 and abs(r['b'] - .9) < 1e-6 and abs(r['c'] - .1) < 1e-6 and abs(r['d'] - .9) < 1e-6, r)
    R("undo()"); pg.wait_for_timeout(100)
    # 6. plain drag of the range still moves it
    r = json.loads(R("""(()=>{SELR={b0:398,b1:406,r0:__i,r1:__i};const y=AY+TRY[__i]-V.y+V.th/2,x=X0+(400-V.x)*V.ppb;
      __ev('pointerdown',x,y);__ev('pointermove',x+8*V.ppb,y);__ev('pointerup',x+8*V.ppb,y);const L=S.pauto[__id];
      return JSON.stringify({L:__L(),c:envAt(L,408,0),d:envAt(L,412,0),pts400:L.filter(q=>q.b>399&&q.b<405).length})})()"""))
    chk('plain range drag still moves', abs(r['c'] - .1) < 1e-6 and abs(r['d'] - .9) < 1e-6 and r['pts400'] == 0, r)
    chk('no page errors', not errs, errs[:3])
    b.close()
print('%d/%d' % (sum(ok), len(ok)))
