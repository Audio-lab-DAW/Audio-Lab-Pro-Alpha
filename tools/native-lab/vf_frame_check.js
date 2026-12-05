// for: task VF
// The in-app plug-in windows (task NB N1, fixed by task VF), in Chromium with a pretend shell and engine: a plug-in view of
// 800 x 500 points at devicePixelRatio 1.75, UI zoom 1.0 and 1.25. The frame is exactly the view's size (no black space);
// a drag of 100 px moves the native window 100 points (the shell's own nbPageToScreen turns the page's hole into points);
// the tab stays under the pointer; dragging past every edge keeps the tab inside; a smaller window brings it back; a resize
// from the plug-in (its size menu) and from the corner grip resizes the frame; double-click and "Bring plug-in windows back".
//   node tools/native-lab/vf_frame_check.js
const { chromium } = require('playwright'); const path = require('path');
const ROOT = path.join(__dirname, '..', '..'); const sleep = ms => new Promise(r => setTimeout(r, ms));
const { nbPageToScreen } = require(path.join(ROOT, 'desktop/native-engine.js'));
const res = []; const check = (ok, what, x) => { res.push(!!ok); console.log((ok ? 'ok   ' : 'FAIL ') + what + (x === undefined ? '' : '  ' + JSON.stringify(x).slice(0, 300))); };
const near = (a, b, t) => Math.abs(a - b) <= (t || 1);
// the pretend desktop: the shell's conversion (content origin 200,100, webContents zoom 1) and an engine whose plug-in is VW x VH points
const FAKE = `window.__vf={calls:[],ls:[],VW:800,VH:500};window.audiolabDesktop={nativeEngine:{
  on:f=>{__vf.ls.push(f);return()=>{}},
  cmd:async(n,o)=>{const v=__vf;o=o||{};if(n!=='editor')return{ok:true};v.calls.push(JSON.parse(JSON.stringify(o)));
    if(o.action==='open')return{ok:true,open:true,inApp:true,resizable:true,width:v.VW,height:v.VH,cssW:v.VW,cssH:v.VH};
    if(o.action==='frame'){v.last=window.__vfConv(o);return{ok:true,inApp:true,resizable:true,width:v.VW,height:v.VH,cssW:v.VW,cssH:v.VH}}
    if(o.action==='size'){v.VW=Math.round(o.w/10)*10;v.VH=Math.round(o.h/10)*10;return{ok:true,inApp:true,resizable:true,width:v.VW,height:v.VH,cssW:v.VW,cssH:v.VH}}
    return{ok:true}}}};`;
(async () => {
  const b = await chromium.launch(); const ctx = await b.newContext({ deviceScaleFactor: 1.75, viewport: { width: 1400, height: 900 } });
  const page = await ctx.newPage(); const errs = [];
  page.on('pageerror', e => errs.push(String(e).slice(0, 300)));
  try {
    // the shell's own conversion, its source run in the page (content origin 200,100, zoom factor 1)
    await page.addInitScript(FAKE + 'window.__vfConv=o=>(' + nbPageToScreen.toString() + ')(o,{x:200,y:100},1);');
    await page.addInitScript(require(path.join(ROOT, 'tools/test-songs/alsong.js')).initScript());
    await page.goto('file://' + path.join(ROOT, 'index.html'));
    await page.waitForFunction(() => window.AudioLab && window.AudioLab.version, null, { timeout: 120000 }); await sleep(2500);
    const R = c => page.evaluate(c => AudioLab.run(c), c);
    check(await page.evaluate(() => window.devicePixelRatio) === 1.75, 'devicePixelRatio 1.75');
    for (const zoom of [100, 125]) {
      const Z = zoom / 100;
      await R(`(()=>{UI.scale=${zoom};applyScale();NBE.on=true;NBE.ready=true;__vf.VW=800;__vf.VH=500;for(const k of[...NBF.m.keys()])nbPfDrop(k,false);if(!document.getElementById('vfNoToast')){const st=document.createElement('style');st.id='vfNoToast';st.textContent='#ovNt,.ovnT{display:none!important}';document.head.appendChild(st)}})()`); await sleep(300);
      await R(`nbPfShow({key:'vf${zoom}',name:'Fake Serum'},{ok:true,inApp:true,resizable:true,width:800,height:500,cssW:800,cssH:500})`); await sleep(400);
      const geo = () => R(`((k)=>{ const f = NBF.m.get(k), r = f.el.getBoundingClientRect(), t = f.el.querySelector('.nbpfh').getBoundingClientRect(), Z = ZOOM;
        return { f: { x: f.x, y: f.y, w: f.w, h: f.h }, inner: { w: (f.el.clientWidth) * Z, h: (f.el.clientHeight) * Z }, outer: { w: r.width, h: r.height, l: r.left, t: r.top }, tab: { l: t.left, r: t.right, t: t.top, b: t.bottom, cx: (t.left + 30), cy: (t.top + t.bottom) / 2 }, W: innerWidth, H: innerHeight }; })('vf${zoom}')`);
      let g = await geo();
      if (process.env.VF_DEBUG) console.log(await R(`(()=>{const e=document.elementFromPoint(${g.tab.cx},${g.tab.cy});return e&&(e.id+' '+e.className+' '+(e.closest('[id]')||{}).id)})()`));
      check(g.f.w === 800 && g.f.h === 500 && near(g.inner.w, 800) && near(g.inner.h, 500), `zoom ${Z}: the frame's hole is exactly the plug-in's 800 x 500 points (no black space)`, g);
      check(g.outer.w < 800 + 2 * Z + 1.5, `zoom ${Z}: the frame's outside is the hole plus its 1px edge, nothing more`, g.outer);
      const p0 = await page.evaluate(() => __vf.last);
      check(p0 && p0.w === 800 && p0.h === 500 && near(p0.x, 200 + g.f.x, .5) && near(p0.y, 100 + g.f.y, .5), `zoom ${Z}: the hole is sent in page px and becomes exactly the view's points`, p0);
      // drag the tab by 100 px right and 40 down: the native window moves 100 and 40 points, the tab stays under the pointer
      await page.mouse.move(g.tab.cx, g.tab.cy); await page.mouse.down();
      for (let i = 1; i <= 10; i++) { await page.mouse.move(g.tab.cx + 10 * i, g.tab.cy + 4 * i); await sleep(20); }
      await page.mouse.up(); await sleep(200);
      const p1 = await page.evaluate(() => __vf.last), g1 = await geo();
      check(p1 && near(p1.x - p0.x, 100, .5) && near(p1.y - p0.y, 40, .5), `zoom ${Z}: a drag of 100 px moves the native window 100 points (and 40 down: 40)`, { dx: p1.x - p0.x, dy: p1.y - p0.y });
      check(near(g1.tab.cx - g.tab.cx, 100, .6) && near(g1.tab.cy - g.tab.cy, 40, .6), `zoom ${Z}: the tab moved with the pointer (1:1)`, { dx: g1.tab.cx - g.tab.cx, dy: g1.tab.cy - g.tab.cy });
      // past every edge: the tab (grip, name, X) stays inside the window
      for (const [nm, tx, ty] of [['left', -3000, 300], ['right', 5000, 300], ['top', 600, -3000], ['bottom', 600, 5000], ['top-left corner', -3000, -3000], ['bottom-right corner', 5000, 5000]]) {
        const s = await geo(); await page.mouse.move(s.tab.cx, s.tab.cy); await page.mouse.down();
        await page.mouse.move((s.tab.cx + tx) / 2, (s.tab.cy + ty) / 2); await page.mouse.move(tx, ty); await page.mouse.up(); await sleep(120);
        const e = await geo(), p = await page.evaluate(() => __vf.last);
        const inside = e.tab.l >= -0.5 && e.tab.t >= -0.5 && e.tab.r <= e.W + 0.5 && e.tab.b <= e.H + 0.5;
        check(inside && p && near(p.x, 200 + e.f.x, .5) && near(p.y, 100 + e.f.y, .5), `zoom ${Z}: dragged past the ${nm} edge, the tab stays inside and the native window follows`, { tab: e.tab, W: e.W, H: e.H });
      }
      // a smaller window: a frame partly outside comes back in
      await page.mouse.move(g.tab.cx, g.tab.cy); await sleep(50);
      await R(`(()=>{const f=NBF.m.get('vf${zoom}');f.x=1300;f.y=600;nbVfPut(f)})()`);
      await page.setViewportSize({ width: 900, height: 600 }); await sleep(400);
      let e = await geo();
      if (process.env.VF_DEBUG) console.log('shrink', e.f, await R(`(()=>{const f=NBF.m.get('vf${zoom}');const a=[f.x,f.y];nbVfPlace(f);return [a,f.x,f.y,innerWidth,innerHeight]})()`));
      check(e.tab.r <= e.W + 0.5 && e.tab.b <= e.H + 0.5 && e.tab.l >= -0.5 && e.tab.t >= -0.5, `zoom ${Z}: after the window shrinks the tab is back inside`, { tab: e.tab, W: e.W, H: e.H });
      await page.setViewportSize({ width: 1400, height: 900 }); await sleep(300);
      // the plug-in resizes itself (Serum's size menu): the engine's editor event with the new size
      await page.evaluate(k => { __vf.VW = 1000; __vf.VH = 625; for (const f of __vf.ls) try { f({ ev: 'editor', key: k, open: true, inApp: true, width: 1000, height: 625, cssW: 1000, cssH: 625 }); } catch (x) { } }, 'vf' + zoom); await sleep(300);
      e = await geo();
      check(e.f.w === 1000 && e.f.h === 625 && near(e.inner.w, 1000) && near(e.inner.h, 625), `zoom ${Z}: a resize from the plug-in resizes the frame to exactly its size`, e.f);
      // the corner grip (the plug-in allows resizing): asks the engine for a size, the frame takes the size the plug-in answers
      const gr = await R(`(()=>{ const r = NBF.m.get('vf${zoom}').el.querySelector('.nbpfg').getBoundingClientRect(); return { x: r.left + r.width / 2, y: r.top + r.height / 2, vis: r.width > 0 }; })()`);
      check(gr.vis, `zoom ${Z}: the corner grip shows for a plug-in that can be resized`);
      const rl = await R(`(()=>{const f=NBF.m.get('vf${zoom}');f.x=50;f.y=60;nbVfPlace(f);const g=f.el.querySelector('.nbpfg'),r=g.getBoundingClientRect(),q=f.el.getBoundingClientRect();return [f.x,f.y,f.el.style.left,f.el.style.top,r.left,r.top,q.left,q.top,getComputedStyle(g).position,getComputedStyle(f.el).transition,document.querySelectorAll('.nbpf').length]})()`); if (process.env.VF_DEBUG) console.log('reloc', gr, rl);
      const gr2 = await R(`(()=>{ const r = NBF.m.get('vf${zoom}').el.querySelector('.nbpfg').getBoundingClientRect(); return { x: r.left + r.width / 2, y: r.top + r.height / 2 }; })()`);
      if (process.env.VF_DEBUG) console.log('grip', gr2, await R(`(()=>{const e=document.elementFromPoint(${gr2.x},${gr2.y});return e&&(e.id+' '+e.className+' '+(e.closest('[id]')||{}).id)})()`));
      await page.mouse.move(gr2.x, gr2.y); await page.mouse.down(); await page.mouse.move(gr2.x - 100, gr2.y - 50, { steps: 5 }); await page.mouse.up(); await sleep(300);
      e = await geo(); const sz = await page.evaluate(() => __vf.calls.filter(c => c.action === 'size').pop());
      check(sz && sz.page === true && e.f.w === 900 && e.f.h === 580, `zoom ${Z}: the grip asks for a size in page px, the frame takes the plug-in's answer`, { sz, f: e.f });
      // double-click the tab, and the command: in the middle
      await R(`(()=>{const f=NBF.m.get('vf${zoom}');f.x=10;f.y=40;nbVfPlace(f)})()`); e = await geo();
      await page.mouse.dblclick(e.tab.cx, e.tab.cy); await sleep(200); e = await geo();
      check(near(e.f.x + e.f.w / 2, e.W / 2, 2), `zoom ${Z}: a double-click on the tab puts the plug-in in the middle`, e.f);
      await R(`(()=>{const f=NBF.m.get('vf${zoom}');f.x=900;f.y=600;nbVfPlace(f);nbVfBack()})()`); await sleep(200); e = await geo();
      check(near(e.f.x + e.f.w / 2, e.W / 2, 2) && e.tab.t >= 0, `zoom ${Z}: Bring plug-in windows back puts it in the middle`, e.f);
      await R(`nbPfDrop('vf${zoom}',false)`);
    }
    // the UI zoom changes while a frame is open: the same page px (the plug-in's size does not change), the tab inside
    await R(`(()=>{UI.scale=100;applyScale();__vf.VW=800;__vf.VH=500;nbPfShow({key:'vfz',name:'Fake'},{ok:true,inApp:true,cssW:800,cssH:500,width:800,height:500});const f=NBF.m.get('vfz');f.x=1350;nbVfPlace(f);UI.scale=150;applyScale()})()`); await sleep(1400);
    const z = await R(`(()=>{ const f = NBF.m.get('vfz'), t = f.el.querySelector('.nbpfh').getBoundingClientRect(); return { w: f.el.clientWidth * ZOOM, f: { w: f.w }, tr: t.right, W: innerWidth }; })()`);
    check(near(z.w, 800) && z.tr <= z.W + .5, 'UI zoom 1.0 to 1.5 with the frame open: still exactly 800 px, the tab inside', z);
    await R(`(()=>{nbPfDrop('vfz',false);UI.scale=100;applyScale()})()`);
    check(!errs.length, 'no page errors', errs.slice(0, 3));
  } catch (e) { check(false, 'harness: ' + String(e).slice(0, 300)); }
  await b.close();
  console.log(JSON.stringify({ passed: res.filter(Boolean).length, of: res.length }));
  process.exit(res.every(Boolean) ? 0 : 1);
})();
