// for: task NB
// The bridge in the real desktop app (task NB, N2c), on Linux: Electron with desktop/main.js, the engine (alengine) on
// its null device (AL_ENGINE_TEST=1), the Fractals song. The switch on, Play: the engine plays the song (status says
// playing, sound reaches its device), the web output is muted; Stop stops the engine; the switch off brings the web
// output back and stops the engine. 'Does it work' checks only.
//   xvfb-run -a node tools/native-lab/nb_electron_check.js <electron> <alengine> [desktop dir]
const { _electron } = require('playwright');
const path = require('path'), os = require('os'), fs = require('fs');
const [exe, eng, dirArg] = process.argv.slice(2);
const ROOT = path.join(__dirname, '..', '..'), DIR = path.resolve(dirArg || path.join(ROOT, 'desktop'));
const sleep = ms => new Promise(r => setTimeout(r, ms));
const res = []; const check = (ok, what, x) => { res.push(!!ok); console.log((ok ? 'ok   ' : 'FAIL ') + what + (x === undefined ? '' : '  ' + JSON.stringify(x).slice(0, 500))); };
(async () => {
  fs.mkdirSync(path.join(DIR, 'app'), { recursive: true });
  fs.copyFileSync(path.join(ROOT, 'index.html'), path.join(DIR, 'app', 'index.html'));
  const ud = fs.mkdtempSync(path.join(os.tmpdir(), 'alnb-'));
  const app = await _electron.launch({ executablePath: exe, args: ['--no-sandbox', DIR], env: { ...process.env, XDG_CONFIG_HOME: ud, HOME: ud, AL_ENGINE_TEST: '1', AL_ENGINE: path.resolve(eng) } });
  try {
    const page = await app.firstWindow(); const errs = [];
    page.on('pageerror', e => errs.push(String(e).slice(0, 300)));
    await app.context().addInitScript(require(path.join(ROOT, 'tools', 'test-songs', 'alsong.js')).initScript());
    await page.reload();
    await page.waitForFunction(() => window.AudioLab && window.AudioLab.version && window.audiolabHost && window.audiolabHost.ready && window.audiolabHost.ready(), null, { timeout: 120000 });
    const R = c => page.evaluate(c => AudioLab.run(c), c);
    await page.evaluate(() => { const r = document.getElementById('liteNote'); if (r) r.remove(); return AudioLab.run('openDemoFractals()'); });
    await sleep(9000);
    check(await page.evaluate(() => !!(window.audiolabDesktop && window.audiolabDesktop.nativeEngine)), 'the shell offers the native engine (test mode)');
    await R('ensureCtx()');
    await page.evaluate(() => window.nbToggle());
    for (let i = 0; i < 60 && !(await R('NBE.on&&NBE.info?1:0')); i++) await sleep(250);
    const info = await R('JSON.stringify(NBE.info)');
    check(await R('NBE.on?1:0') && info && JSON.parse(info).ok, 'the switch: the engine starts and takes the song', info && JSON.parse(info));
    await R('pos=16;toggle()'); await sleep(4000);
    const st = await page.evaluate(() => window.audiolabDesktop.nativeEngine.cmd('status'));
    check(st && st.playing && st.peak > 0.02 && st.beat > 16, 'Play: the engine plays the song from the playhead', st && { playing: st.playing, beat: st.beat, peak: st.peak, source: st.source });
    check(await R('MON.out.gain.value<0.01?1:0'), 'the web output is muted while the engine plays');
    await R('toggle()'); await sleep(600);
    const st2 = await page.evaluate(() => window.audiolabDesktop.nativeEngine.cmd('status'));
    check(st2 && !st2.playing, 'Stop: the engine stops', st2 && { playing: st2.playing });
    check(await R('MON.out.gain.value>0.99?1:0'), 'the web output is back when stopped');
    await page.evaluate(() => window.nbToggle()); await sleep(1500);
    check(!(await R('NBE.on?1:0')) && !(await R('UI.nbNative?1:0')), 'the switch off: the web engine plays again');
    check(!errs.length, 'no page errors', errs.slice(0, 3));
  } catch (e) { check(false, 'harness: ' + String(e).slice(0, 300)); }
  finally { await app.close().catch(() => {}); }
  console.log(JSON.stringify({ passed: res.filter(Boolean).length, of: res.length }));
  process.exit(res.every(Boolean) ? 0 : 1);
})();
