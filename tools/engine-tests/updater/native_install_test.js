// for: task NB
// task NB H25 step 3: the Native Test app installs a full build, keeps the previous app and goes back (desktop/native-update.js),
// against a local server (AL_UPDATE_BASE) and fake apps in a temp folder (AL_NU_SELF). Linux: unzip, no relaunch (AL_NU_NOLAUNCH).
//   node tools/engine-tests/updater/native_install_test.js
'use strict';
const http = require('http'), path = require('path'), fs = require('fs'), os = require('os'), cp = require('child_process'), crypto = require('crypto'), assert = require('assert');
const T = fs.mkdtempSync(path.join(os.tmpdir(), 'nu-inst-'));
const APPN = 'AudioLab Pro Native Test.app';
function fakeApp(dir, name, eng) { const a = path.join(dir, name); fs.mkdirSync(path.join(a, 'Contents', 'Resources', 'bin'), { recursive: true }); fs.writeFileSync(path.join(a, 'Contents', 'Resources', 'bin', 'alengine-version.json'), JSON.stringify({ engineVersion: eng, protocol: 1 })); fs.writeFileSync(path.join(a, 'Contents', 'marker'), eng); return a; }
function zipOf(name, eng, out) { const d = fs.mkdtempSync(path.join(T, 'z')); fakeApp(d, name, eng); cp.execFileSync('zip', ['-qr', out, name], { cwd: d }); return fs.readFileSync(out); }
let files = {};
const srv = http.createServer((q, r) => { const p = q.url.split('?')[0].replace(/^\//, ''); if (!(p in files)) { r.writeHead(404); return r.end(); } r.writeHead(200); r.end(files[p]); });
let pass = 0, fail = 0;
async function t(name, fn) { try { await fn(); pass++; console.log('ok   ' + name); } catch (e) { fail++; console.log('FAIL ' + name + ': ' + e.message); } }
const waitFile = async (f, ms) => { for (let i = 0; i < (ms || 8000) / 50; i++) { if (fs.existsSync(f)) return true; await new Promise((r) => setTimeout(r, 50)); } return false; };

srv.listen(0, '127.0.0.1', async () => {
  const B = 'http://127.0.0.1:' + srv.address().port + '/';
  process.env.AL_UPDATE_BASE = B; process.env.AL_NU_NOLAUNCH = '1'; process.env.AL_NU_DIR = path.join(T, 'work');
  const apps = path.join(T, 'Applications'); fs.mkdirSync(apps);
  const own = fakeApp(apps, APPN, '0.21'); process.env.AL_NU_SELF = own;
  const NU = require(path.join(__dirname, '..', '..', '..', 'desktop', 'native-update.js'));
  let quits = 0; NU._t.setH({ app: { getVersion: () => '0.447.0', getPath: () => T }, quit: () => { quits++; } }); process.env.AL_NU_QUIT_MS = '1';
  const zbuf = zipOf(APPN, '0.22', path.join(T, 'new.zip')); files['n.zip'] = zbuf;
  const sha = crypto.createHash('sha256').update(zbuf).digest('hex');
  const offer = (o) => NU._t.setLast({ offered: Object.assign({ version: '0.452', page: '0.452', engineVersion: '0.22', protocol: 1, shell: '0.452.0', tag: 'native-app-30', file: 'n.zip', size: zbuf.length, sha256: sha, url: B + 'n.zip' }, o) });
  const ev = []; const send = (x) => ev.push(x);
  // a child that stands in for the running app: the swap waits until it ends
  const runAs = async (fn) => { const ch = cp.spawn('sleep', ['30']); const real = process.pid; Object.defineProperty(process, 'pid', { value: ch.pid, configurable: true }); try { return await fn(ch); } finally { Object.defineProperty(process, 'pid', { value: real, configurable: true }); } };

  await t('never while playing', async () => { offer(); const r = await NU._t.install({ busy: true }, send); assert.strictEqual(r.why, 'playing'); });
  await t('hash mismatch is refused, the app stays', async () => { offer({ sha256: 'b'.repeat(64) }); const r = await NU._t.install({}, send); assert.strictEqual(r.why, 'checksum'); assert.ok(/nothing was installed/.test(r.error)); assert.strictEqual(fs.readFileSync(path.join(own, 'Contents', 'marker'), 'utf8'), '0.21'); });
  await t('wrong size is refused', async () => { offer({ size: zbuf.length + 5 }); const r = await NU._t.install({}, send); assert.strictEqual(r.why, 'size'); });
  await t('no space', async () => { offer(); process.env.AL_NU_FREE = '1000'; const r = await NU._t.install({}, send); delete process.env.AL_NU_FREE; assert.strictEqual(r.why, 'space'); assert.ok(/MB are free/.test(r.error)); });
  await t('an offer that changed meanwhile is not installed', async () => { offer(); const r = await NU._t.install({ sha256: 'c'.repeat(64) }, send); assert.strictEqual(r.why, 'none'); });
  await t('a zip with another app (the Developer Release) is refused', async () => {
    const b2 = zipOf('AudioLab Pro Developer Release.app', '0.22', path.join(T, 'dev.zip')); files['d.zip'] = b2;
    offer({ url: B + 'd.zip', file: 'd.zip', size: b2.length, sha256: crypto.createHash('sha256').update(b2).digest('hex') }); const r = await NU._t.install({}, send); assert.strictEqual(r.why, 'bundle'); });
  await t('a zip whose engine is not the one the manifest names is refused', async () => { offer({ engineVersion: '0.23' }); const r = await NU._t.install({}, send); assert.strictEqual(r.why, 'engine'); });
  await t('cancelled download', async () => {
    const big = Buffer.alloc(8 << 20, 1); files['slow.zip'] = big;
    offer({ url: B + 'slow.zip', file: 'slow.zip', size: big.length, sha256: crypto.createHash('sha256').update(big).digest('hex') });
    const p = NU._t.install({}, send);
    // the window's Cancel button: IPC al:nu-cancel aborts the download; a second install meanwhile is refused as busy
    const H2 = {}; const ipc = { handle: (k, f) => { H2[k] = f; } }; NU.setup({ ipcMain: ipc, app: { getVersion: () => '0.447.0', getPath: () => T }, name: () => 'AudioLab Pro Native Test', quit: () => { quits++; } });
    const busy = await NU._t.install({}, send); assert.strictEqual(busy.why, 'busy');
    assert.strictEqual(await H2['al:nu-cancel'](), true);
    const r = await p; assert.strictEqual(r.why, 'cancelled', JSON.stringify(r)); assert.ok(!fs.existsSync(path.join(T, 'work', 'slow.zip.part')));
  });
  await t('full update: download, check, swap after the app quit, previous kept', async () => {
    offer(); ev.length = 0; quits = 0;
    await runAs(async (ch) => {
      const r = await NU._t.install({ tag: 'native-app-30', sha256: sha }, send);
      assert.ok(r.ok, JSON.stringify(r)); assert.strictEqual(r.stage, 'restart');
      await new Promise((res) => setTimeout(res, 50)); assert.strictEqual(quits, 1, 'asked the app to quit');
      assert.strictEqual(fs.readFileSync(path.join(own, 'Contents', 'marker'), 'utf8'), '0.21', 'nothing replaced while the app runs');
      ch.kill();
    });
    assert.ok(await waitFile(path.join(T, 'work', 'swap.log')), 'swap ran');
    assert.strictEqual(fs.readFileSync(path.join(T, 'work', 'swap.log'), 'utf8').trim(), 'ok');
    assert.strictEqual(fs.readFileSync(path.join(own, 'Contents', 'marker'), 'utf8'), '0.22');
    assert.strictEqual(fs.readFileSync(path.join(NU._t.prevOf(own), 'Contents', 'marker'), 'utf8'), '0.21');
    assert.ok(ev.some((x) => x.stage === 'download') && ev.some((x) => x.stage === 'unpack') && ev.some((x) => x.stage === 'restart'));
    NU._t.setH({ app: { getVersion: () => '0.452.0', getPath: () => T }, quit: () => { quits++; } });   // task UPD: 'ok' only once the new app runs
    const li = NU._t.readLast(); assert.strictEqual(li.kind, 'full'); assert.strictEqual(li.to.engineVersion, '0.22'); assert.strictEqual(li.result, 'ok');
  });
  await t('go back: the previous app returns, the new one is kept as previous', async () => {
    assert.strictEqual(NU._t.previous().engine, '0.21');
    await runAs(async (ch) => { const r = NU._t.rollback({}); assert.ok(r.ok, JSON.stringify(r)); ch.kill(); });
    await new Promise((res) => setTimeout(res, 100)); assert.ok(await waitFile(path.join(T, 'work', 'swap.log')));
    assert.strictEqual(fs.readFileSync(path.join(own, 'Contents', 'marker'), 'utf8'), '0.21');
    assert.strictEqual(fs.readFileSync(path.join(NU._t.prevOf(own), 'Contents', 'marker'), 'utf8'), '0.22');
  });
  await t('only one previous app: a second full update replaces the kept one', async () => {
    offer(); await runAs(async (ch) => { const r = await NU._t.install({}, send); assert.ok(r.ok); ch.kill(); });
    await new Promise((res) => setTimeout(res, 100)); assert.ok(await waitFile(path.join(T, 'work', 'swap.log')));
    assert.strictEqual(fs.readFileSync(path.join(own, 'Contents', 'marker'), 'utf8'), '0.22');
    assert.strictEqual(fs.readdirSync(apps).filter((n) => /\.app$/.test(n)).length, 2, fs.readdirSync(apps).join(','));
  });
  await t('the Developer Release does not install native builds', async () => {
    const H3 = {}; NU.setup({ ipcMain: { handle: (k, f) => { H3[k] = f; } }, app: { getVersion: () => '0.447.0', getPath: () => T }, name: () => 'AudioLab Pro Developer Release' });
    const r = await H3['al:nu-install']({ sender: { send() {} } }, {}); assert.strictEqual(r.ok, false);
  });
  // task NB N3 W7: Windows: the checked installer is kept as is and run silently by a PowerShell script after the app has quit
  await t('Windows: download and check the Setup.exe, then the install script runs it with /S after the quit', async () => {
    const exe = Buffer.from('MZ fake installer ' + 'x'.repeat(5000)); files['AudioLab-Pro-Native-Test-Setup-0.460.exe'] = exe; files['other.exe'] = exe;
    const wsha = crypto.createHash('sha256').update(exe).digest('hex');
    process.env.AL_NU_PLATFORM = 'win32'; process.env.AL_NU_PS = 'true'; NU._t.reset();
    NU._t.setH({ app: { getVersion: () => '0.447.0', getPath: () => T }, quit: () => { quits++; } });
    try {
      offer({ tag: 'native-app-40', file: 'other.exe', size: exe.length, sha256: wsha, url: B + 'other.exe' });
      const bad = await NU._t.install({ prepare: true }, send); assert.strictEqual(bad.why, 'bundle', JSON.stringify(bad));
      offer({ tag: 'native-app-41', file: 'AudioLab-Pro-Native-Test-Setup-0.460.exe', size: exe.length, sha256: wsha, url: B + 'AudioLab-Pro-Native-Test-Setup-0.460.exe' });
      const r = await NU._t.install({ prepare: true }, send); assert.strictEqual(r.stage, 'ready', JSON.stringify(r)); assert.strictEqual(r.previous, '');
      const q0 = quits; const rs = NU._t.restart({}); assert.ok(rs.ok, JSON.stringify(rs)); assert.ok(/swap\.ps1$/.test(rs.script));
      const ps = fs.readFileSync(rs.script, 'utf8');
      assert.ok(ps.includes('Wait-Process -Id ' + process.pid) && ps.includes('"/S", "--updated"') && ps.includes('Setup-0.460.exe') && !ps.includes('--force-run'), ps);
      assert.strictEqual(NU._t.previous(), null);
      await new Promise((res) => setTimeout(res, 50)); assert.ok(quits > q0, 'the app quits for the install');
      assert.ok(fs.existsSync(path.join(T, 'work', 'AudioLab-Pro-Native-Test-Setup-0.460.exe')));
    } finally { delete process.env.AL_NU_PLATFORM; delete process.env.AL_NU_PS; NU._t.reset(); }
  });
  console.log('\nnative install: ' + pass + '/' + (pass + fail) + ' passed');
  srv.close(); fs.rmSync(T, { recursive: true, force: true }); process.exit(fail ? 1 : 0);
});
