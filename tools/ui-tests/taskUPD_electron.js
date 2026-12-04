/* for: task UPD
   The in-app PAGE UPDATE in the real desktop app (Electron with desktop/main.js), against a fake feed (AL_UPDATE_BASE: the release
   branch's app-version.json and an index.html whose VERSION is one step newer). The user's bug (4 Dec 2026): "It says it's updated,
   but then it isn't; check again offers the same update; update again and then it restarts."
   Run after `node desktop/scripts/sync-app.js`:   xvfb-run -a node tools/ui-tests/taskUPD_electron.js [desktop dir]
   Start 1 (the "is ready" window after the background download): busy (an export running) delays the restart and says so; when it
     stops, exactly one restart into the new version; then Check for updates says "You are up to date" and offers nothing.
   Start 2 (Check for updates, Update now): a song with unsaved changes asks once "Save and restart now?" ABOVE the update window;
     Cancel keeps the old version and offers Restart now; Restart now gives exactly one restart into the new version; nothing again. */
const { _electron } = require('playwright');
const path = require('path'), os = require('os'), fs = require('fs'), http = require('http'), crypto = require('crypto');
const DIR = path.resolve(process.argv[2] || path.join(__dirname, '..', '..', 'desktop'));
const fail = []; const ok = (c, m) => { console.log((c ? 'ok   ' : 'FAIL ') + m); if (!c) fail.push(m); };
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const SRC = fs.readFileSync(path.join(DIR, 'app', 'index.html'), 'utf8');
const CUR = /const VERSION='([\d.]+)'/.exec(SRC)[1], NEW = (Math.round((+CUR + 0.001) * 1000) / 1000).toFixed(3);
const NEWHTML = Buffer.from(SRC.replace("const VERSION='" + CUR + "'", "const VERSION='" + NEW + "'"), 'utf8');
const feed = { on: true };
const srv = http.createServer((q, r) => {
  const p = q.url.split('?')[0];
  if (feed.on && p === '/release/app-version.json') { r.writeHead(200, { 'Content-Type': 'application/json' }); return r.end(JSON.stringify({ version: NEW, sha256: crypto.createHash('sha256').update(NEWHTML).digest('hex'), size: NEWHTML.length, minShell: '0.147.0', notes: 'test update', index: 'index.html' })); }
  if (feed.on && p === '/release/index.html') { r.writeHead(200); return r.end(NEWHTML); }
  r.writeHead(404); r.end();
});
async function start(base) {
  const ud = fs.mkdtempSync(path.join(os.tmpdir(), 'alupd-'));
  const exe = process.env.ELECTRON || require(path.join(DIR, 'node_modules', 'electron'));
  const app = await _electron.launch({ executablePath: exe, args: ['--no-sandbox', DIR], env: { ...process.env, XDG_CONFIG_HOME: ud, HOME: ud, AL_UPDATE_BASE: base } });
  const page = await app.firstWindow(); const errs = []; let loads = 0;
  page.on('pageerror', (e) => errs.push(String(e).slice(0, 300))); page.on('load', () => { loads++; });
  await page.waitForFunction(() => window.audiolabHost && window.audiolabHost.ready && window.audiolabHost.ready() && window.UPD_HOOKS && window.AudioLab, null, { timeout: 90000 });
  await sleep(3000); loads = 0;
  return { app, page, errs, loads: () => loads };
}
const ver = (t) => t.page.evaluate(() => window.AudioLab.version).catch(() => '?');   // the page's consts live in a block: globals only
async function afterRestart(t, tag) {
  await t.page.waitForFunction((v) => window.AudioLab && window.AudioLab.version === v && window.audiolabHost && window.audiolabHost.ready && window.audiolabHost.ready(), NEW, { timeout: 60000 }).catch(() => {});
  ok(await ver(t) === NEW, tag + ': the new version ' + NEW + ' runs');
  await sleep(6000);
  ok(t.loads() === 1, tag + ': exactly one restart (' + t.loads() + ')');
  const st = await t.page.evaluate(() => window.audiolabDesktop.updateStatus());
  ok(st.installed === NEW && st.applied && st.applied.ok === true, tag + ': the shell checked the running page (' + JSON.stringify(st.applied) + ')');
  const r = await t.page.evaluate(() => window.audiolabDesktop.updateCheck({ download: false }));
  ok(r.status === 'current', tag + ': Check for updates finds nothing (' + r.status + ')');
  await t.page.evaluate(() => updOpen());
  await t.page.waitForFunction(() => { const s = document.querySelector('#updDlg .upds'); return s && /up to date/.test(s.textContent); }, null, { timeout: 30000 }).catch(() => {});
  const txt = await t.page.evaluate(() => (document.querySelector('#updDlg .upds') || {}).textContent || '');
  ok(/You are up to date/.test(txt), tag + ': the window says "You are up to date" (' + txt.trim().slice(0, 80) + ')');
  ok(await t.page.evaluate(() => !document.querySelector('#updDlg [data-up="go"]')), tag + ': no Update button for the same version');
  ok(!t.errs.length, tag + ': no page errors' + (t.errs.length ? ': ' + t.errs.join(' | ') : ''));
}
srv.listen(0, '127.0.0.1', async () => {
  const base = 'http://127.0.0.1:' + srv.address().port + '/';
  console.log('     ' + CUR + ' -> ' + NEW);
  try {
    // ---- start 1: the background download, the "is ready" window, busy first ----
    { feed.on = true; const t = await start(base);
      await t.page.waitForFunction(() => document.querySelector('#uywM [data-uy="go"]'), null, { timeout: 60000 }).catch(() => {});
      ok(await t.page.evaluate(() => !!document.querySelector('#uywM [data-uy="go"]')), 'start 1: the background download shows "' + NEW + ' is ready" with Restart now');
      await t.page.evaluate(() => busyOn('Exporting'));   // an export is running
      await t.page.click('#uywM [data-uy="go"]', { force: true }).catch(() => t.page.evaluate(() => uywAct('go')));
      await sleep(3500);
      ok(t.loads() === 0 && await ver(t) === CUR, 'start 1: busy: no restart yet (' + t.loads() + ' loads, version ' + await ver(t) + ')');
      const say = await t.page.evaluate(() => [UPD_HOOKS.state().st, '', (document.querySelector('#updCard:not([hidden])') || {}).textContent || '']);
      ok(say[0] === 'wait' && /as soon as playback, recording or the export stops/.test(say[2]), 'start 1: it says it restarts when stopped (' + say[2].slice(0, 90) + ')');
      await t.page.evaluate(() => busyOff());   // the export ends
      await afterRestart(t, 'start 1');
      await t.app.close(); }
    // ---- start 2: Check for updates, Update now, an unsaved song ----
    { feed.on = false; const t = await start(base); feed.on = true;
      await t.page.evaluate(() => { try { uywClose(); } catch (e) {} const p = curP(); if (p) { p.dirty = true; p.name = p.name || 'Test song'; } updOpen(); });
      await t.page.waitForFunction(() => document.querySelector('#updDlg [data-up="go"]'), null, { timeout: 60000 }).catch(() => {});
      ok(await t.page.evaluate(() => !!document.querySelector('#updDlg [data-up="go"]')), 'start 2: Check for updates offers ' + NEW);
      await t.page.click('#updDlg [data-up="go"]');
      await t.page.waitForFunction(() => { const c = document.getElementById('cdlg'); return c && !c.hidden && /Save and restart now/.test(c.textContent); }, null, { timeout: 60000 }).catch(() => {});
      const top = await t.page.evaluate(() => { const c = document.getElementById('cdlg'), b = [...c.querySelectorAll('button')].find((x) => /Save and restart/.test(x.textContent)); if (!b) return 'no button'; const r = b.getBoundingClientRect(), e = document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2); return c.contains(e) ? 'top' : 'covered by ' + (e && (e.id || e.className)); });
      ok(top === 'top', 'start 2: "Save and restart now?" is asked once, above the update window (' + top + ')');
      await t.page.evaluate(() => { const b = [...document.querySelectorAll('#cdlg button')].find((x) => /^Cancel$/.test(x.textContent.trim())); b.click(); });
      await sleep(2500);
      ok(t.loads() === 0 && await ver(t) === CUR, 'start 2: Cancel: no restart, still ' + CUR);
      ok(await t.page.evaluate(() => UPD_HOOKS.state().st === 'later' && !!document.querySelector('#updDlg [data-up="updzGo"]')), 'start 2: Cancel: "Restart now" stays offered');
      await t.page.evaluate(() => { const p = curP(); if (p) p.dirty = false; });   // saved in the meantime
      await t.page.click('#updDlg [data-up="updzGo"]');
      await afterRestart(t, 'start 2');
      await t.app.close(); }
  } catch (e) { ok(false, 'run: ' + (e && e.stack || e)); }
  srv.close();
  console.log(fail.length ? 'FAILED ' + fail.length : 'PASSED'); process.exit(fail.length ? 1 : 0);
});
