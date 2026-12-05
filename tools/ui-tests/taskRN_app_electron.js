// for: task RN
/* Task RN step 3 (5 Dec 2026): the one app "Fortuan 4:2:1 Alpha".
   Run after `node desktop/scripts/sync-app.js`:   xvfb-run -a node tools/ui-tests/taskRN_app_electron.js [desktop dir]
   Part 1 (plain node, desktop/rn-rename.js): the settings copy with a fake old folder: everything that matters is copied, caches, locks,
   the old downloaded page and the takes are not, an existing file in the new folder is never overwritten, the old folder is unchanged
   (nothing moved or deleted), a second start copies nothing, the note is due once.
   Part 2 (Electron): AudioLab Pro (the old name) writes a localStorage value into '<appData>/AudioLab Studio'; then the app built as
   "Fortuan 4-2-1 Alpha" (a copy of desktop/ with that productName, as tools/native-lab/make_native_test_pkg.js makes it) starts on the
   same appData: its settings folder is '<appData>/Fortuan 4-2-1 Alpha', it reads the value, the window title is
   "Fortuan 4:2:1 (VERSION) Alpha" with the page's own VERSION, the note was shown once, the old folder still has its files; a second start
   copies nothing and shows no note. The old app's page shows no replacement card in the tests' shell (it has rnInfo). */
'use strict';
const { _electron } = require('playwright');
const path = require('path'), os = require('os'), fs = require('fs'), crypto = require('crypto');
const ROOT = path.join(__dirname, '..', '..');
const DIR = path.resolve(process.argv[2] || path.join(ROOT, 'desktop'));
const fail = []; const ok = (c, m) => { console.log((c ? 'ok   ' : 'FAIL ') + m); if (!c) fail.push(m); };
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const RN = require(path.join(DIR, 'rn-rename.js'));
function tree(d) {   // path -> sha256 of every file under d
  const out = {}; const walk = (r) => { for (const e of fs.readdirSync(path.join(d, r), { withFileTypes: true })) { const x = path.join(r, e.name); if (e.isDirectory()) walk(x); else if (e.isFile()) out[x] = crypto.createHash('sha256').update(fs.readFileSync(path.join(d, x))).digest('hex'); } };
  if (fs.existsSync(d)) walk(''); return out;
}
const put = (f, t) => { fs.mkdirSync(path.dirname(f), { recursive: true }); fs.writeFileSync(f, t); };
async function launch(dir, appData) {
  const exe = process.env.ELECTRON || require(path.join(DIR, 'node_modules', 'electron'));
  const app = await _electron.launch({ executablePath: exe, args: ['--no-sandbox', dir], env: { ...process.env, AL_TEST_APPDATA: appData } });
  const page = await app.firstWindow(); const errs = [];
  page.on('pageerror', (e) => errs.push(String(e).slice(0, 300)));
  await page.waitForFunction(() => window.AudioLab && window.AudioLab.version, null, { timeout: 120000 });
  return { app, page, errs };
}
(async () => {
  // ---------- part 1: the copy, with a fake old folder ----------
  const T = fs.mkdtempSync(path.join(os.tmpdir(), 'rn-copy-')), OLD = path.join(T, RN.OLD_DIR), NEW = path.join(T, RN.FILE);
  put(path.join(OLD, 'Local Storage', 'leveldb', '000003.log'), 'projects list, themes, presets');
  put(path.join(OLD, 'IndexedDB', 'audiolab_app_0.indexeddb.leveldb', '000005.ldb'), 'samples and presets');
  put(path.join(OLD, 'midi-setup.json'), '{"push":1}'); put(path.join(OLD, 'window-state.json'), '{"x":1}');
  put(path.join(OLD, 'Cache', 'Cache_Data', 'f_000001'), 'cache'); put(path.join(OLD, 'GPUCache', 'data_0'), 'gpu');
  put(path.join(OLD, 'app-update', 'index.html'), 'old page'); put(path.join(OLD, 'Recordings', '2026', 'take.wav'), 'take');
  put(path.join(OLD, 'SingletonLock'), 'lock');
  put(path.join(NEW, 'window-state.json'), '{"x":2}');   // the new app already has this one: never overwritten
  const before = tree(OLD);
  const r1 = RN.copyOld(T, NEW);
  ok(r1.copied === true && r1.files >= 3, 'first start: copied (' + r1.files + ' files)');
  ok(fs.readFileSync(path.join(NEW, 'Local Storage', 'leveldb', '000003.log'), 'utf8') === 'projects list, themes, presets' && fs.existsSync(path.join(NEW, 'IndexedDB', 'audiolab_app_0.indexeddb.leveldb', '000005.ldb')) && fs.existsSync(path.join(NEW, 'midi-setup.json')), 'localStorage, IndexedDB and the settings files are in the new folder');
  ok(['Cache', 'GPUCache', 'app-update', 'Recordings', 'SingletonLock'].every((n) => !fs.existsSync(path.join(NEW, n))), 'caches, the lock, the old downloaded page and the takes are not copied');
  ok(fs.readFileSync(path.join(NEW, 'window-state.json'), 'utf8') === '{"x":2}', 'a file the new app already has is not overwritten');
  ok(JSON.stringify(tree(OLD)) === JSON.stringify(before), 'the old folder is unchanged: nothing moved or deleted (' + Object.keys(before).length + ' files)');
  ok(RN.noteDue(NEW) === true, 'the note is due after the copy');
  RN.noteDone(NEW);
  ok(RN.noteDue(NEW) === false, 'the note is shown once');
  fs.writeFileSync(path.join(OLD, 'midi-setup.json'), '{"push":2}');
  const r2 = RN.copyOld(T, NEW);
  ok(r2.copied === false && fs.readFileSync(path.join(NEW, 'midi-setup.json'), 'utf8') === '{"push":1}', 'a second start copies nothing (' + r2.why + ')');
  const T2 = fs.mkdtempSync(path.join(os.tmpdir(), 'rn-none-')), r3 = RN.copyOld(T2, path.join(T2, RN.FILE));
  ok(r3.copied === false && r3.why === 'no old folder', 'no old folder: nothing to copy, no note');
  ok(RN.title('0.681') === 'Fortuan 4:2:1 (0.681) Alpha' && RN.isNewApp('Fortuan 4-2-1 Alpha') && RN.isNewApp(RN.NAME) && !RN.isNewApp('AudioLab Pro') && RN.isNativeApp('AudioLab Pro Native Test'), 'names: the title pattern and which app is which');

  // ---------- part 2: the real shell ----------
  const AD = fs.mkdtempSync(path.join(os.tmpdir(), 'rn-appdata-'));
  // the old app (productName AudioLab Pro) leaves a value in its storage
  let s = await launch(DIR, AD);
  await sleep(3000);
  await s.page.evaluate(() => { localStorage.setItem('rn-test-key', 'from AudioLab Pro'); });
  const oldTitle = await s.page.title();
  const card = await s.page.evaluate(() => new Promise((r) => setTimeout(() => r(!!document.getElementById('rnRepl')), 7000)));
  ok(!card, "the tests' shell (it has rnInfo) shows no replacement card (title '" + oldTitle + "')");
  await s.app.close(); await sleep(1000);
  ok(fs.existsSync(path.join(AD, RN.OLD_DIR, 'Local Storage')), "the old app's storage is in '" + RN.OLD_DIR + "'");
  const oldTree = tree(path.join(AD, RN.OLD_DIR));
  // the new app: a copy of desktop/ named as the packager names it
  const NDIR = fs.mkdtempSync(path.join(os.tmpdir(), 'rn-desktop-'));
  for (const e of fs.readdirSync(DIR)) { if (/^(node_modules|dist)$/.test(e)) continue; fs.cpSync(path.join(DIR, e), path.join(NDIR, e), { recursive: true }); }
  fs.symlinkSync(path.join(DIR, 'node_modules'), path.join(NDIR, 'node_modules'));
  const pj = JSON.parse(fs.readFileSync(path.join(NDIR, 'package.json'), 'utf8')); pj.productName = pj.build.productName = RN.FILE; fs.writeFileSync(path.join(NDIR, 'package.json'), JSON.stringify(pj, null, 2));
  s = await launch(NDIR, AD);
  await sleep(6000);
  const info = await s.page.evaluate(() => window.audiolabDesktop.rnInfo());
  ok(info && info.app === true && info.name === RN.NAME && path.basename(info.userData) === RN.FILE, 'the new app: name ' + (info && info.name) + ', settings folder ' + (info && path.basename(info.userData)));
  ok(info && info.copy && info.copy.copied === true, 'first start: the old settings were copied (' + JSON.stringify(info && info.copy) + ')');
  const val = await s.page.evaluate(() => localStorage.getItem('rn-test-key'));
  ok(val === 'from AudioLab Pro', "the old app's localStorage value is there: " + val);
  const ver = await s.page.evaluate(() => window.AudioLab.version);
  await s.page.waitForFunction((t) => document.title === t, 'Fortuan 4:2:1 (' + ver + ') Alpha', { timeout: 15000 }).catch(() => {});
  const t1 = await s.page.title();
  ok(t1 === 'Fortuan 4:2:1 (' + ver + ') Alpha', 'the window title shows the live version: "' + t1 + '"');
  const wt = await s.app.evaluate(({ BrowserWindow }) => BrowserWindow.getAllWindows()[0].getTitle());
  ok(wt === t1, 'the native window title follows: "' + wt + '"');
  await sleep(2000);
  ok(RN.noteDue(path.join(AD, RN.FILE)) === false, 'the note "' + RN.NOTE + '" was shown');
  ok(!(await s.page.evaluate(() => !!document.getElementById('rnRepl'))), 'the new app shows no replacement card');
  ok(s.errs.length === 0, 'no page errors' + (s.errs.length ? ': ' + s.errs.join(' | ') : ''));
  await s.app.close(); await sleep(1000);
  ok(JSON.stringify(Object.keys(tree(path.join(AD, RN.OLD_DIR))).filter((k) => !/^(Local Storage|IndexedDB|Session Storage|Network|Shared Dictionary|WebStorage|Preferences|Local State|Cookies|DIPS|Trust Tokens|blob_storage)/.test(k)).sort()) === JSON.stringify(Object.keys(oldTree).filter((k) => !/^(Local Storage|IndexedDB|Session Storage|Network|Shared Dictionary|WebStorage|Preferences|Local State|Cookies|DIPS|Trust Tokens|blob_storage)/.test(k)).sort()) && fs.existsSync(path.join(AD, RN.OLD_DIR, 'Local Storage')), 'the old settings folder is still there with its files');
  // a second start: nothing copied, no note
  fs.rmSync(path.join(AD, RN.FILE, 'window-state.json'), { force: true });
  s = await launch(NDIR, AD); await sleep(4000);
  const info2 = await s.page.evaluate(() => window.audiolabDesktop.rnInfo());
  ok(info2 && info2.copy && info2.copy.copied === false, 'second start: nothing copied (' + (info2 && info2.copy && info2.copy.why) + ')');
  await s.app.close();
  console.log(fail.length ? '\n' + fail.length + ' FAILED' : '\nall passed');
  process.exit(fail.length ? 1 : 0);
})().catch((e) => { console.error(e); process.exit(1); });
