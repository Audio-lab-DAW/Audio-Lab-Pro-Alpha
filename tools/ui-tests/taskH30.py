#!/usr/bin/env python3
# for: task H30
"""Task H30 (device frame buttons): Change on the side bar above Remove; the mini-device button (left half picture, right half controls);
   both hidden folds; a click on the side bar opens everything; the choice survives save and reopen.
   python3 tools/ui-tests/taskH30.py [index.html] [out dir]"""
import sys, os, json
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'taskFT_F14a.py'), encoding='utf-8').read()
exec(compile(src.split("with sync_playwright() as p:")[0].replace('# for: task FT-F14a', ''), 'f14a_head', 'exec'))
DEV = "#fxin>.dev.du"
INFO = "JSON.stringify([...fxin.querySelectorAll(':scope>.dev.du')].map(D=>{const B=D.querySelector(':scope>.devb'),v=B&&B.querySelector(':scope>.dfv,:scope>.eqmain'),m=D.querySelector('.lfdm'),c=D.querySelector('.duchg');return{cls:D.className,w:D.offsetWidth,bw:B?B.clientWidth:0,vw:v?v.offsetWidth:0,m:m?m.parentElement.className:'',p:m?[...m.children].map(b=>b.getAttribute('aria-pressed')):[],chg:!!(c&&c.parentElement.matches('.devh.dsl')&&c.nextElementSibling&&c.nextElementSibling.matches('.dsrm'))}}))"
ST = "JSON.stringify([__t.inst,...__t.fx].map(o=>[!!o.lfFold,o.lfPic===false,o.lfKn===false,o.kOpen!==false]))"
with sync_playwright() as sync:
    b, pg, logs, R = boot(sync)
    J = lambda c: json.loads(R(c))
    R("(()=>{const t=mkTrack('inst','saw');t.fx=[mkFx('filter'),mkFx('eq'),mkFx('chord')];S.tracks.push(t);window.__t=t;try{rebuild()}catch(e){}selectTrack(t.id)})()"); pg.wait_for_timeout(1500)
    def clk(i, k):
        pg.locator(DEV).nth(i).locator('.lfdm>[data-lfd=%s]' % k).scroll_into_view_if_needed(); pg.locator(DEV).nth(i).locator('.lfdm>[data-lfd=%s]' % k).click(); pg.wait_for_timeout(450)
    I = J(INFO)
    ok(all(d['chg'] for d in I), 'Change sits on the side bar right above Remove on every device', [d['chg'] for d in I])
    ok(all(d['m'].startswith('dspr') and d['p'] == ['true', 'true'] for d in I[:3]), 'the mini-device button sits in the preset row, both halves on', [(d['m'], d['p']) for d in I])
    ok(R("(()=>{const m=fxin.querySelector('.dev.du .lfdm');return m.nextElementSibling&&m.nextElementSibling.classList.contains('kpre')})()") == True, 'left of the preset picker')
    for i in range(3): clk(i, 'k')
    I = J(INFO)
    ok(all('lfnokn' in d['cls'] and 'dvtr' in d['m'] for d in I[:3]), 'controls hidden: picture only, the button moves into the pill', [(d['cls'][-30:], d['m']) for d in I])
    ok(all(d['vw'] >= d['bw'] - 20 for d in I[:3]), 'controls hidden: the picture fills the device (no empty box)', [(d['vw'], d['bw']) for d in I])
    ok(R("[...fxin.querySelectorAll('.dev.lfnokn')].every(D=>[...D.querySelectorAll(':scope>.devb>:is(.dfs,.eqside,.dug,.dvval)')].every(e=>!e.offsetWidth))") == True, 'no controls, gain or values line are shown')
    for i in range(3): clk(i, 'k')
    for i in range(3): clk(i, 'p')
    I = J(INFO)
    ok(all('lfpar' in d['cls'] and d['vw'] == 0 and d['p'] == ['false', 'true'] for d in I[:3]), 'picture hidden: controls only', [(d['vw'], d['p']) for d in I])
    clk(0, 'k'); I = J(INFO)
    ok('lffold' in I[0]['cls'] and I[0]['w'] == 30, 'both hidden: the device folds to its 30 px bar', I[0]['w'])
    h = pg.locator(DEV).nth(0).locator('.devh.dsl'); h.scroll_into_view_if_needed(); bb = h.bounding_box(); pg.mouse.click(bb['x'] + 15, bb['y'] + bb['height'] / 2); pg.wait_for_timeout(500)
    ok(J(ST)[0] == [False, False, False, True], 'a click on the side bar opens the whole device', J(ST)[0])
    clk(1, 'k')   # filter: picture hidden + controls hidden -> folded
    clk(2, 'p')   # Pro EQ: picture back
    clk(2, 'k')   # Pro EQ: controls hidden
    before = J(ST)
    ok(before[1][0] and before[2][2], 'states set before saving', before)
    b64 = R("(async()=>{const p=PJ.list.find(p=>p.id===PJ.cur);const bl=await packProject(p);const u=new Uint8Array(await bl.arrayBuffer());let s='';for(let i=0;i<u.length;i+=8192)s+=String.fromCharCode(...u.subarray(i,i+8192));return btoa(s)})()")
    b.close()
    b, pg, logs2, R = boot(sync)
    pg.evaluate("b => { window.__gate = b }", b64)
    R("(async()=>{const b=window.__gate,u=Uint8Array.from(atob(b),c=>c.charCodeAt(0));const J=await unpackProject(new File([u],'h30.audiolab'));S=J.project;const t=S.tracks.find(t=>t.inst&&t.inst.preset==='saw'&&t.fx.length===3);window.__t=t;selectTrack(t.id);return 1})()"); pg.wait_for_timeout(1500)
    after = json.loads(R(ST)); I = json.loads(R(INFO))
    ok(after == before, 'the choice survives save and reopen', (before, after))
    ok('lffold' in I[1]['cls'] and 'lfnokn' in I[2]['cls'], 'and is shown again after reopening', [d['cls'][-25:] for d in I])
    pg.locator(DEV).nth(0).locator('.devh .duchg').click(); pg.wait_for_timeout(600)
    ok(R("!document.getElementById('ib').hidden") == True, 'Change on the side bar still opens the browser')
    logs += logs2
    ok(not logs, 'no page errors', logs[:3])
    b.close()
print('taskH30: %d/%d' % (N[0] - len(FAIL), N[0]))
sys.exit(1 if FAIL else 0)
