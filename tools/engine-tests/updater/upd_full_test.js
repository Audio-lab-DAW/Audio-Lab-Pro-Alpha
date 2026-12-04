// for: task UPD
// task UPD (the user, 4 Dec 2026 02:43: "it says it's updated, but then it isn't"): the Native Test app's FULL UPDATE, against a fake
// feed (AL_UPDATE_BASE) and fake apps in a temp folder (AL_NU_SELF), through the shell's own handlers (desktop/native-update.js setup):
//   one click prepares the new app (no quit yet), the restart puts it in place with exactly one swap and one quit (no second question),
//   a second click never starts a second swap, a busy app is not restarted, afterwards Check for updates finds nothing,
//   "updated" is said only when the new app is the one running. Linux: unzip, no relaunch (AL_NU_NOLAUNCH).
//   node tools/engine-tests/updater/upd_full_test.js
'use strict';
const http = require('http'), path = require('path'), fs = require('fs'), os = require('os'), cp = require('child_process'), crypto = require('crypto'), assert = require('assert');
const T = fs.mkdtempSync(path.join(os.tmpdir(), 'upd-full-'));
const APPN = 'AudioLab Pro Native Test.app';
function fakeApp(dir, name, eng) { const a = path.join(dir, name); fs.mkdirSync(path.join(a, 'Contents', 'Resources', 'bin'), { recursive: true }); fs.writeFileSync(path.join(a, 'Contents', 'Resources', 'bin', 'alengine-version.json'), JSON.stringify({ engineVersion: eng, protocol: 1 })); fs.writeFileSync(path.join(a, 'Contents', 'marker'), eng); return a; }
function zipOf(name, eng, out) { const d = fs.mkdtempSync(path.join(T, 'z')); fakeApp(d, name, eng); cp.execFileSync('zip', ['-qr', out, name], { cwd: d }); return fs.readFileSync(out); }
const files = {}, hits = {};
const srv = http.createServer((q, r) => { const p = q.url.split('?')[0].replace(/^\//, ''); hits[p] = (hits[p] || 0) + 1; if (!(p in files)) { r.writeHead(404); return r.end(); } r.writeHead(200); r.end(files[p]); });
let pass = 0, fail = 0;
async function t(name, fn) { try { await fn(); pass++; console.log('ok   ' + name); } catch (e) { fail++; console.log('FAIL ' + name + ': ' + (e && e.stack || e)); } }
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const waitFor = async (fn, ms) => { for (let i = 0; i < (ms || 10000) / 50; i++) { if (fn()) return true; await sleep(50); } return false; };
const marker = (a) => { try { return fs.readFileSync(path.join(a, 'Contents', 'marker'), 'utf8'); } catch (e) { return null; } };

srv.listen(0, '127.0.0.1', async () => {
  const B = 'http://127.0.0.1:' + srv.address().port + '/';
  process.env.AL_UPDATE_BASE = B; process.env.AL_NU_NOLAUNCH = '1'; process.env.AL_NU_DIR = path.join(T, 'work'); process.env.AL_NU_QUIT_MS = '1';
  const apps = path.join(T, 'Applications'); fs.mkdirSync(apps);
  const own = fakeApp(apps, APPN, '0.21'); process.env.AL_NU_SELF = own;
  const prev = path.join(apps, 'AudioLab Pro Native Test (previous).app');
  // the fake feed: one native pre-release with its manifest and the zip
  const zbuf = zipOf(APPN, '0.22', path.join(T, 'new.zip')); files['n.zip'] = zbuf;
  const man = { kind: 'native-test', complete: true, version: '0.600', page: '0.600', engine: 'alengine 0.22', engineVersion: '0.22', protocol: 1, shell: '0.600.0', tag: 'native-app-70', build: 70, file: 'n.zip', size: zbuf.length, sha256: crypto.createHash('sha256').update(zbuf).digest('hex'), url: B + 'n.zip', notes: 'test' };
  files['releases.json'] = JSON.stringify([{ tag_name: 'native-app-70', draft: false, assets: [{ name: 'native-test-manifest.json', browser_download_url: B + 'native-app-70/native-test-manifest.json' }] }]);
  files['native-app-70/native-test-manifest.json'] = JSON.stringify(man);

  const NU = require(path.join(__dirname, '..', '..', '..', 'desktop', 'native-update.js'));
  let shellV = '0.590.0', quits = 0, quitNows = 0; const H = {}, ev = [];
  const ipc = { handle: (k, f) => { H[k] = f; } };
  const sender = { sender: { send: (k, x) => ev.push(x) } };
  NU.setup({ ipcMain: ipc, app: { getVersion: () => shellV, getPath: () => T }, pageVersion: () => '0.590', name: () => 'Fortuan Pro Native Test', quit: () => { quits++; }, quitNow: () => { quitNows++; } });
  // a child stands in for the running app: the swap waits until it ends
  let child = null; const real = process.pid;
  const asApp = (fn) => { Object.defineProperty(process, 'pid', { value: child.pid, configurable: true }); try { return fn(); } finally { Object.defineProperty(process, 'pid', { value: real, configurable: true }); } };

  await t('Check for updates offers the FULL UPDATE', async () => { const r = await H['al:nu-check'](null, {}); assert.strictEqual(r.decision.kind, 'full', JSON.stringify(r.decision)); assert.ok(r.canInstall); });
  await t('a busy app (playing, recording, exporting) is not restarted', async () => {
    const r = await H['al:nu-restart'](null, { busy: true }); assert.strictEqual(r.ok, false); assert.strictEqual(r.why, 'playing'); await sleep(30);
    assert.strictEqual(quits + quitNows, 0); assert.ok(!fs.existsSync(path.join(T, 'work', 'swap.sh')), 'no swap script while busy'); });
  await t('Update prepares the new app and does not quit yet (the page asks "Save and restart now?" next)', async () => {
    const r = await H['al:nu-install'](sender, { tag: man.tag, sha256: man.sha256, prepare: true });
    assert.ok(r.ok, JSON.stringify(r)); assert.strictEqual(r.stage, 'ready'); await sleep(30);
    assert.strictEqual(quits + quitNows, 0, 'no quit before the restart'); assert.ok(fs.existsSync(own + '.next'), 'the new app waits next to this one');
    assert.strictEqual(marker(own), '0.21'); assert.strictEqual(hits['n.zip'], 1); });
  await t('a second Update click uses the prepared app (no second download)', async () => {
    const r = await H['al:nu-install'](sender, { tag: man.tag, sha256: man.sha256, prepare: true }); assert.ok(r.ok && r.reused, JSON.stringify(r)); assert.strictEqual(hits['n.zip'], 1); });
  await t('the restart: exactly one swap and one quit without a second question, also when clicked twice', async () => {
    child = cp.spawn('sleep', ['30']);
    const a = asApp(() => H['al:nu-restart'](null, { busy: false })); assert.ok(a.ok, JSON.stringify(a));
    const b = asApp(() => H['al:nu-restart'](null, { busy: false })); assert.ok(b.ok);
    await sleep(60); assert.strictEqual(quits, 0, 'never the old quit with its hidden question'); assert.ok(quitNows >= 1);
    const st = JSON.parse(fs.readFileSync(path.join(T, 'work', 'state.json'), 'utf8')); assert.strictEqual(st.pid, child.pid);
    // only one script waits for the app (the second click did not start another)
    const ps = cp.execFileSync('sh', ['-c', 'ps -eo args | grep -c "[s]h ' + path.join(T, 'work', 'swap.sh') + '" || true']).toString().trim();
    assert.strictEqual(ps, '1', 'swap scripts waiting: ' + ps);
    child.kill(); // the app has quit
    assert.ok(await waitFor(() => { try { return fs.readFileSync(path.join(T, 'work', 'swap.log'), 'utf8').trim() === 'ok'; } catch (e) { return false; } }, 10000), 'the swap ran');
    await sleep(300);
    assert.strictEqual(marker(own), '0.22', 'the new app is in place'); assert.strictEqual(marker(prev), '0.21', 'the old one is kept as the previous app');
    assert.ok(!fs.existsSync(own + '.next')); });
  await t('two swap scripts at once: only one moves anything (the lock)', async () => {
    const d = fs.mkdtempSync(path.join(T, 'lk')), o = fakeApp(d, 'X Native Test.app', '1'), n = fakeApp(d, 'X Native Test.app.next', '2'), k = path.join(d, 'X Native Test (previous).app');
    const log = path.join(d, 'swap.log'), sh = NU._t.swapScript(o, n, k, log).replace(/^PID=\d+$/m, 'PID=999999');
    fs.writeFileSync(path.join(d, 's.sh'), sh); const p1 = cp.spawn('sh', [path.join(d, 's.sh')]), p2 = cp.spawn('sh', [path.join(d, 's.sh')]);
    await Promise.all([new Promise((r) => p1.on('exit', r)), new Promise((r) => p2.on('exit', r))]);
    assert.strictEqual(marker(o), '2'); assert.strictEqual(marker(k), '1'); assert.strictEqual(fs.readFileSync(log, 'utf8').trim(), 'ok'); });
  await t('after the restart into the new app, the window says updated and Check for updates finds nothing', async () => {
    shellV = '0.600.0';   // the new app runs (its own pid differs from the one that started the swap)
    const r = await H['al:nu-check'](null, {}); assert.strictEqual(r.lastInstall.result, 'ok', JSON.stringify(r.lastInstall));
    assert.strictEqual(r.installed.engineVersion, '0.22'); assert.strictEqual(r.decision.kind, 'none', JSON.stringify(r.decision)); assert.strictEqual(r.offered && r.offered.tag, 'native-app-70');
    const again = await H['al:nu-restart'](null, {}); assert.strictEqual(again.ok, false, 'nothing prepared any more'); });
  await t('"updated" is never said when the old app is still the one running', async () => {
    shellV = '0.590.0'; const r = await H['al:nu-check'](null, {}); assert.ok(/^fail: the new app did not start/.test(r.lastInstall.result), r.lastInstall.result); shellV = '0.600.0'; });
  await t('a failed download says one clear sentence and the next click retries', async () => {
    NU._t.reset(); fs.rmSync(path.join(T, 'work'), { recursive: true, force: true });
    const z2 = zipOf(APPN, '0.23', path.join(T, 'n2.zip')); delete files['n2.zip'];
    files['native-app-70/native-test-manifest.json'] = JSON.stringify(Object.assign({}, man, { engineVersion: '0.23', engine: 'alengine 0.23', shell: '0.601.0', file: 'n2.zip', url: B + 'n2.zip', size: z2.length, sha256: crypto.createHash('sha256').update(z2).digest('hex') }));
    const c = await H['al:nu-check'](null, {}); assert.strictEqual(c.decision.kind, 'full');
    const r = await H['al:nu-install'](sender, { tag: c.offered.tag, sha256: c.offered.sha256, prepare: true }); assert.strictEqual(r.ok, false); assert.strictEqual(r.why, 'http'); assert.ok(r.error.length > 5);
    assert.strictEqual(marker(own), '0.22', 'this app is unchanged');
    files['n2.zip'] = z2; const r2 = await H['al:nu-install'](sender, { tag: c.offered.tag, sha256: c.offered.sha256, prepare: true }); assert.ok(r2.ok && r2.stage === 'ready', JSON.stringify(r2)); });
  console.log((fail ? 'FAILED ' : 'PASSED ') + pass + '/' + (pass + fail));
  srv.close(); try { fs.rmSync(T, { recursive: true, force: true }); } catch (e) { /* ignore */ }
  process.exit(fail ? 1 : 0);
});
