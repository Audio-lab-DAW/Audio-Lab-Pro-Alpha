// for: v0.250 (task RG2 changes desktop/main.js, not index.html: this test applies to every build)
/* Task RG2: the update channel of the desktop shell (desktop/main.js), against a local update server (AL_UPDATE_BASE).
     node tools/ui-tests/taskRG2_electron.js [desktop dir]          (Linux: xvfb-run -a)
   1. the release branch and main both offer a build: the shell takes the release branch's (the tested file), checks its sha256 and keeps it
   2. no release branch: the shell falls back to main's desktop/app-version.json and main's index.html (what shells before RG2 do)
   3. the release branch's file does not match its manifest: nothing is kept ("publishing") */
const { _electron } = require('playwright');
const path = require('path'), os = require('os'), fs = require('fs'), http = require('http'), crypto = require('crypto'), { execFileSync } = require('child_process');
const ROOT = path.join(__dirname, '..', '..');
const DIR = path.resolve(process.argv[2] || path.join(ROOT, 'desktop'));
const exe = process.env.ELECTRON || require(path.join(DIR, 'node_modules', 'electron'));
const fail = []; const ok = (c, m) => { console.log((c ? 'ok   ' : 'FAIL ') + m); if (!c) fail.push(m); return c; };
const TMP = fs.mkdtempSync(path.join(os.tmpdir(), 'alrg2-'));
if (!fs.existsSync(path.join(DIR, 'app', 'index.html'))) execFileSync('node', [path.join(DIR, 'scripts', 'sync-app.js')]);
const sha = (b) => crypto.createHash('sha256').update(b).digest('hex');
function site(tag, o) {   // a folder served like GitHub: <base>/<file> is main, <base>/release/<file> the release branch
  const d = path.join(TMP, 'srv-' + tag); fs.mkdirSync(path.join(d, 'desktop'), { recursive: true });
  const mainIdx = Buffer.from('<!doctype html><title>main ' + tag + '</title>'), relIdx = Buffer.from('<!doctype html><title>release ' + tag + '</title>');
  fs.writeFileSync(path.join(d, 'index.html'), mainIdx);
  fs.writeFileSync(path.join(d, 'desktop', 'app-version.json'), JSON.stringify({ version: '9.9.2', sha256: sha(mainIdx), size: mainIdx.length, minShell: '0.1.0', notes: 'main' }));
  if (o.release) {
    fs.mkdirSync(path.join(d, 'release'));
    fs.writeFileSync(path.join(d, 'release', 'index.html'), relIdx);
    fs.writeFileSync(path.join(d, 'release', 'app-version.json'), JSON.stringify({ version: '9.9.1', sha256: o.badSha ? sha(Buffer.from('x')) : sha(relIdx), size: relIdx.length, minShell: '0.1.0', notes: 'release', index: 'index.html', commit: 'abc' }));
  }
  return new Promise((res) => { const s = http.createServer((q, r) => { const f = path.join(d, decodeURIComponent(new URL(q.url, 'http://x').pathname)); if (!f.startsWith(d) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); r.end(); return; } r.end(fs.readFileSync(f)); }).listen(0, '127.0.0.1', () => res({ s, port: s.address().port, mainIdx, relIdx })); });
}
async function check(tag, o) {
  const srv = await site(tag, o), ad = path.join(TMP, 'ad-' + tag); fs.mkdirSync(ad, { recursive: true });
  const app = await _electron.launch({ executablePath: exe, args: ['--no-sandbox', DIR], env: { ...process.env, AL_UPDATE_BASE: `http://127.0.0.1:${srv.port}/`, AL_TEST_APPDATA: ad, XDG_CONFIG_HOME: ad, HOME: ad }, timeout: 120000 });
  try {
    const page = await app.firstWindow();
    await page.waitForFunction(() => window.audiolabDesktop && window.audiolabDesktop.updateCheck, null, { timeout: 120000 });
    const r = await page.evaluate(() => window.audiolabDesktop.updateCheck({ download: true }));
    const ud = await app.evaluate(({ app }) => app.getPath('userData'));
    const f = path.join(ud, 'app-update', 'index.html'), got = fs.existsSync(f) ? fs.readFileSync(f) : null;
    return { r, got, srv };
  } finally { try { await app.evaluate(({ app }) => app.exit(0)); } catch (e) { /* gone */ } srv.s.close(); }
}
(async () => {
  let x = await check('both', { release: true });
  ok(x.r.status === 'ready' && x.r.latest === '9.9.1', 'release branch and main: the release branch is taken (' + x.r.status + ' ' + x.r.latest + ')');
  ok(x.got && x.got.equals(x.srv.relIdx), 'release branch: the kept index.html is the release branch\'s file');
  x = await check('main', { release: false });
  ok(x.r.status === 'ready' && x.r.latest === '9.9.2', 'no release branch: falls back to main (' + x.r.status + ' ' + x.r.latest + ')');
  ok(x.got && x.got.equals(x.srv.mainIdx), 'fallback: the kept index.html is main\'s file');
  x = await check('bad', { release: true, badSha: true });
  ok(x.r.status === 'publishing' && !x.got, 'release file not matching its manifest: nothing kept (' + x.r.status + ')');
  console.log(fail.length ? 'FAILED ' + fail.length : 'ALL PASSED');
  process.exit(fail.length ? 1 : 0);
})().catch((e) => { console.log('FAIL crashed: ' + e.message); process.exit(1); });
