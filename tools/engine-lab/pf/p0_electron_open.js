/* task PF P0: the desktop app opens a song passed on the command line by its path (al:file-stat, al:file-read), not by base64.
   xvfb-run -a node tools/engine-lab/pf/p0_electron_open.js   (NODE_PATH with playwright, ELECTRON = the binary) */
// for: task H37
const { _electron } = require('playwright'), path = require('path'), fs = require('fs'), os = require('os');
(async () => {
  const ROOT = path.join(__dirname, '..', '..', '..'), ud = fs.mkdtempSync(path.join(os.tmpdir(), 'pfp0-')), song = path.join(ud, 'Fractals_remake.audiolab');
  fs.copyFileSync(path.join(ROOT, 'tools', 'test-songs', 'Fractals_remake.audiolab'), song);
  const app = await _electron.launch({ executablePath: process.env.ELECTRON || require(path.join(ROOT, 'desktop', 'node_modules', 'electron')), args: ['--no-sandbox', path.join(ROOT, 'desktop'), song], env: { ...process.env, XDG_CONFIG_HOME: ud, HOME: ud } });
  const pg = await app.firstWindow(); const errs = []; pg.on('pageerror', (e) => errs.push(String(e)));
  let files = [], t0 = Date.now();
  while (Date.now() - t0 < 60000) { try { files = await pg.evaluate(() => window.AudioLab && AudioLab.run ? AudioLab.run('PJ?PJ.list.map(p=>p.file):[]') : []); } catch (e) { /* loading */ } if (files.includes('Fractals_remake.audiolab')) break; await new Promise((r) => setTimeout(r, 500)); }
  const api = await pg.evaluate(() => !!(window.audiolabDesktop && window.audiolabDesktop.files && window.audiolabHost.openPath));
  const refused = await pg.evaluate(() => window.audiolabDesktop.files.read('/etc/hostname', 0, 10).then(() => 'read', () => 'refused'));
  const ok = files.includes('Fractals_remake.audiolab') && api && refused === 'refused' && !errs.length;
  console.log(JSON.stringify({ ok, files, api, refused, errs, ms: Date.now() - t0 }));
  await app.close(); process.exit(ok ? 0 : 1);
})().catch((e) => { console.error(e); process.exit(1); });
