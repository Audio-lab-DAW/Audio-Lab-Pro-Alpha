// for: task NB
// VST3 in the page (task NB, N4 part 2), in Chromium: the VST3 plug-ins sheet lists a (pretend) scan, adds an
// instrument track and an effect, the scene for the engine carries both, the web engine keeps the instrument silent
// without errors (live keys and an offline render), and the performance report hook answers. 'Does it work' checks.
//   node tools/native-lab/nb_vst3_page_check.js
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
    check(await R('!!FXDEF.vst3&&!!PRESETS.vst3'), 'the VST3 device and instrument are known to the page');
    await R("NBV.list={at:Date.now(),plugins:[{name:'Fake Synth',vendor:'X',uid:'AA',path:'/x/a.vst3',instrument:true,effect:false},{name:'Fake Verb',vendor:'X',uid:'BB',path:'/x/b.vst3',instrument:false,effect:true}],bad:[]}");
    await R('nbVstOpen()'); await sleep(300);
    const rows = await page.$$eval('#nbVst .nbvl button', x => x.length);
    check(rows === 2, 'the sheet lists the scanned instrument and effect', rows);
    await page.click('#nbVst .nbvl button[data-fx="0"]'); await sleep(300);
    const t = JSON.parse(await R('JSON.stringify(S.tracks.find(t=>t.id===selT))'));
    check(t && t.inst.preset === 'vst3' && t.inst.vst3 && t.inst.vst3.uid === 'AA' && t.inst.vst3.key && t.name === 'Fake Synth', 'New track: an instrument track with the plug-in', t && t.inst.vst3);
    await R('nbVstOpen()'); await page.click('#nbVst .nbvl button[data-fx="1"]'); await sleep(300);
    const fx = JSON.parse(await R('JSON.stringify(S.tracks.find(t=>t.id===selT).fx)'));
    check(fx.length === 1 && fx[0].type === 'vst3' && fx[0].p.uid === 'BB' && fx[0].p.key, 'an effect on the selected track', fx);
    await R("(()=>{const t=S.tracks.find(t=>t.id===selT);t.clips.push({id:'c1',start:0,len:4,notes:[{p:60,s:0,l:1,v:.9}]});changed(true)})()");
    const n = JSON.parse(await R('JSON.stringify(nbScene().scene.nodes.find(n=>n.id===String(selT)))'));
    check(n && n.inst.preset === 'vst3' && n.inst.vst3.uid === 'AA' && n.fx[0].type === 'vst3' && n.fx[0].p.uid === 'BB', 'the scene for the engine carries both');
    const rnd = await R("(()=>{S.tracks.forEach(x=>x.mute=x.id!==selT);return renderMix(44100,0,4,0.5,false,null).then(b=>{let m=0;for(let c=0;c<b.numberOfChannels;c++)for(const x of b.getChannelData(c))m=Math.max(m,Math.abs(x));return m},e=>String(e))})()");
    check(rnd === 0, 'the web engine: an offline render of the VST3 track is silent, no error', rnd);
    check(await R("(()=>{try{preview(S.tracks.find(t=>t.id===selT),60,.8);return 1}catch(e){return String(e)}})()") === 1, 'the web engine: a live key on the VST3 track, no error');
    await R('pos=0;toggle()'); await sleep(1500); await R('toggle()');
    const rep = await page.evaluate(() => window.NB_HOOKS && window.NB_HOOKS.report && window.NB_HOOKS.report());
    check(typeof rep === 'string' && /off/.test(rep), 'the performance report hook answers', rep);
    check(!errs.length, 'no page errors', errs.slice(0, 3));
  } catch (e) { check(false, 'harness: ' + String(e).slice(0, 300)); }
  await b.close();
  console.log(JSON.stringify({ passed: res.filter(Boolean).length, of: res.length }));
  process.exit(res.every(Boolean) ? 0 : 1);
})();
