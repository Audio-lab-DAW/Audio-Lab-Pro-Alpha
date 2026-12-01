// for: task NB
// H26 step 2 (task NB): with the native engine on, lane J's Settings rows (Dual buffer, Live buffer, Song buffer) drive the engine's
// two paths: the device buffer and {"cmd":"twobuf"} while stopped, the live tracks at any time, the line under Live buffer from the
// engine's status. A pretend engine answers in Chromium. H26 step 3: Auto after the live path ran out (128 -> 256 -> Dual off
// for now, a clean minute back), applied at Stop.   node tools/native-lab/nb_twobuf_page_check.js
const { chromium } = require('playwright'); const path = require('path');
const ROOT = path.join(__dirname, '..', '..'); const sleep = ms => new Promise(r => setTimeout(r, ms));
const res = []; const check = (ok, what, x) => { res.push(!!ok); console.log((ok ? 'ok   ' : 'FAIL ') + what + (x === undefined ? '' : '  ' + JSON.stringify(x).slice(0, 300))); };
(async () => {
  const b = await chromium.launch({ args: ['--autoplay-policy=no-user-gesture-required'] }); const page = await b.newPage(); const errs = [];
  page.on('pageerror', e => errs.push(String(e).slice(0, 300)));
  try {
    await page.addInitScript(require(path.join(ROOT, 'tools/test-songs/alsong.js')).initScript());
    await page.goto('file://' + path.join(ROOT, 'index.html'));
    await page.waitForFunction(() => window.AudioLab && window.AudioLab.version, null, { timeout: 120000 }); await sleep(3000);
    const R = c => page.evaluate(c => AudioLab.run(c), c);
    await R('ensureCtx()');
    await R(`(()=>{const E={buffer:512,tb:{on:false,state:'off',aheadMs:40,live:'[]'}};window.__E=E;window.__C=[];
      const tbj=()=>({on:E.tb.on,state:E.tb.on?(E.play?'run':'idle'):'off',aheadMs:E.tb.aheadMs,live_ms:E.tb.on?(E.buffer+128)/48:0,playback_ms:E.tb.on?E.tb.aheadMs:0,liveNodes:0,rendered:0,late:0,liveRuns:E.runs||0});
      window.audiolabDesktop={nativeEngine:{on:()=>()=>{},cmd:async(n,o)=>{if(n!=='status')__C.push([n,o||{}]);
        if(n==='open'){E.buffer=o.buffer;return{ok:true,notes:'',buffer:E.buffer,rate:48000,uid:'u1'}}
        if(n==='twobuf'){if('on' in o)E.tb.on=o.on;if('aheadMs' in o)E.tb.aheadMs=o.aheadMs;if('live' in o)E.tb.live=o.live;return{ok:true,twoBuf:tbj()}}
        if(n==='status')return{ok:true,rate:48000,buffer:E.buffer,uid:'u1',device:'Pretend',twoBuf:tbj(),plugins:[]};return{ok:true}}}};
      NBE.on=NBE.ready=true;NBE.st={ok:true,rate:48000,buffer:512,uid:'u1',twoBuf:tbj()};UI.lat4=1;UI.ltPlayBuf=-1;UI.buf=-1;S.tracks.forEach(t=>t.arm=false)})()`);
    await sleep(1600);
    let C = JSON.parse(await R('JSON.stringify(__C)'));
    const op = C.find(c => c[0] === 'open'), tb = C.find(c => c[0] === 'twobuf');
    check(op && op[1].buffer === 128 && op[1].uid === 'u1' && C.indexOf(op) < C.indexOf(tb), 'Dual buffer on (Auto): the device reopens at 128 samples, before the two paths', C);
    check(tb && tb[1].on === true && tb[1].aheadMs === 40, 'the two paths on, the song rendered 40 ms ahead (Song buffer Auto)', tb);
    const line = await R('ltTwoLine()');
    check(/^Native engine: Live 5\.3 ms · Song 40 ms/.test(line), 'the line under Live buffer reads the engine', line);
    await R('__C.length=0;const t=S.tracks.find(t=>t.kind==="inst")||S.tracks[0];t.arm=true;window.__T=String(t.id)'); await sleep(900);
    C = JSON.parse(await R('JSON.stringify(__C)')); const id = await R('__T');
    check(C.length === 1 && C[0][0] === 'twobuf' && !('on' in C[0][1]) && JSON.parse(C[0][1].live).includes(id), 'arming a track sends only the live tracks', C);
    await R('__C.length=0;UI.buf=1024'); await sleep(900);
    C = JSON.parse(await R('JSON.stringify(__C)'));
    check(C.length === 1 && C[0][0] === 'twobuf' && C[0][1].aheadMs === 21.3, 'Song buffer 1024 samples: rendered 21.3 ms ahead, the device stays', C);
    await R('__C.length=0;pos=0;toggle()'); await sleep(300); await R('UI.ltPlayBuf=0'); await sleep(1000);
    C = JSON.parse(await R('JSON.stringify(__C)'));
    check(!C.some(c => c[0] === 'open' || (c[0] === 'twobuf' && 'on' in c[1])), 'while playing: no device change and no switch of the paths', C);
    await R('toggle()'); await sleep(1000);
    C = JSON.parse(await R('JSON.stringify(__C)'));
    const op2 = C.find(c => c[0] === 'open'), tb2 = C.find(c => c[0] === 'twobuf' && 'on' in c[1]);
    check(op2 && op2[1].buffer === 512 && tb2 && tb2[1].on === false, 'Dual buffer off, after Stop: the device back at its 512 samples, one path', C);
    check(/for everything \(Dual buffer is off\)/.test(await R('ltTwoLine()')), 'the line says Dual buffer is off', await R('ltTwoLine()'));
    await R('__C.length=0;UI.ltPlayBuf=256'); await sleep(900); await R('__C.length=0;__E.tb.on=false;NBE.st.twoBuf.on=false'); await sleep(900);
    C = JSON.parse(await R('JSON.stringify(__C)'));
    check(C.some(c => c[0] === 'twobuf' && c[1].on === true), 'an engine that lost the paths (restart) gets them again', C);
    // H26 step 3: Auto. The live path runs out while playing -> after Stop 256, then Dual off for now, then a clean minute back
    const tick = async (runs, ms) => { await R(`(()=>{__E.runs=${runs};NBE.st.twoBuf=Object.assign({},NBE.st.twoBuf,{on:__E.tb.on,state:__E.tb.on?'run':'off',liveRuns:${runs}})})()`); await sleep(ms); };
    const playStop = async (runs, extra) => { await R('__E.play=true;pos=0;toggle()'); await tick(0, 1300); if (extra) await R(extra); await tick(runs, 1300); await R('toggle();__E.play=false'); await sleep(1600); };
    await R('UI.ltPlayBuf=-1;LT2.pbA=128;LT2.heavyA=false;LT2.up=LT2.down=false;window.__toasts=[];const _t=toast;toast=function(m){__toasts.push(String(m));return _t.apply(this,arguments)}'); await sleep(1200);
    await R('__C.length=0'); await playStop(3);
    C = JSON.parse(await R('JSON.stringify(__C)'));
    check(await R('LT2.pbA') === 256 && C.some(c => c[0] === 'open' && c[1].buffer === 256) && /Live buffer went up to 256/.test(await R('__toasts.join("|")')), 'Auto: the live path ran out while playing -> after Stop the Live buffer goes to 256', C);
    await R('__C.length=0'); await playStop(5);
    C = JSON.parse(await R('JSON.stringify(__C)'));
    check(await R('LT2.heavyA') === true && C.some(c => c[0] === 'twobuf' && c[1].on === false) && /for now: the live path ran out/.test(await R('ltTwoLine()')), 'Auto: ran out at 256 too -> Dual buffer off for now, the line says why', { C, line: await R('ltTwoLine()') });
    await R('__C.length=0'); await playStop(0, 'LT2.clean=59500');
    C = JSON.parse(await R('JSON.stringify(__C)'));
    check(await R('LT2.heavyA') === false && C.some(c => c[0] === 'twobuf' && c[1].on === true) && /Dual buffer is on again/.test(await R('__toasts.join("|")')), 'Auto: a clean minute of playing -> Dual buffer on again', C);
    await R('NBE.on=false'); await sleep(700);
    check(await R('ltTwoLine()').then(x => !/^Native engine/.test(x)), 'native engine off: lane J\'s own line again');
    check(!errs.length, 'no page errors', errs.slice(0, 3));
  } catch (e) { check(false, 'harness: ' + String(e).slice(0, 300)); }
  await b.close();
  console.log(JSON.stringify({ passed: res.filter(Boolean).length, of: res.length }));
  process.exit(res.every(Boolean) ? 0 : 1);
})();
