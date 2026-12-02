// for: task NB
// task NB H25 step 4: the Native Test app's update window in the real desktop app (main.js, preload.js, index.html) against a local
// server: the page updater's app-version.json and index.html, the native feed (releases.json, the manifest) and a fake full build (zip).
// The 'installed app' is a fake bundle in a temp folder (AL_NU_SELF) holding engine 0.21; nothing is launched (AL_NU_NOLAUNCH).
//   MODE=page|full|both xvfb-run -a <electron> --no-sandbox tools/engine-tests/updater/nu_window_rig.js   (or run nu_window_check.sh)
// Prints RESULT {...} with the window's label, table and buttons; in full mode it clicks Full update and writes the outcome to
// $NU_OUT (the swap happens after this process ends; nu_window_check.sh checks it).
const { app, BrowserWindow, dialog } = require('electron'); const fs = require('fs'), http = require('http'), path = require('path'), crypto = require('crypto'), os = require('os'), cp = require('child_process');
const R = path.join(__dirname, '..', '..', '..'), T = process.env.NU_T || path.join(os.tmpdir(), 'al-nu-rig'); const mode = process.env.MODE || 'both';
app.setPath('userData', path.join(T, 'userdata')); const _sp = app.setPath.bind(app); app.setPath = (k, v) => { if (k === 'userData') return; return _sp(k, v); };
app.getName = () => 'AudioLab Pro Native Test';
const cur = fs.readFileSync(path.join(R, 'index.html'), 'utf8'), cv = cur.match(/const VERSION='([\d.]+)'/)[1];
const next = cur.replace(/const VERSION='0\.(\d+)'/, (m, n) => "const VERSION='0." + (+n + 1) + "'"), nv = next.match(/const VERSION='([\d.]+)'/)[1];
app.getVersion = () => cv + '.0';
const own = process.env.AL_NU_SELF, zip = fs.readFileSync(path.join(T, 'full.zip'));
const pageMan = JSON.stringify({ version: nv, sha256: crypto.createHash('sha256').update(Buffer.from(next, 'utf8')).digest('hex'), size: Buffer.byteLength(next), minShell: '0.147.0', notes: 'Notes for ' + nv });
let base = '', late = false;   // the newer page is offered only once the window is opened (else the start-up check installs it)
const curMan = JSON.stringify({ version: cv, sha256: crypto.createHash('sha256').update(Buffer.from(cur, 'utf8')).digest('hex'), size: Buffer.byteLength(cur), minShell: '0.147.0' });
const nMan = () => ({ kind: 'native-test', version: nv, page: nv, engine: 'alengine ' + (mode === 'page' ? '0.21' : '0.22'), engineVersion: mode === 'page' ? '0.21' : '0.22', protocol: 1, shell: mode === 'page' ? cv + '.0' : nv + '.0',
  tag: 'native-app-40', build: 40, file: 'full.zip', size: zip.length, sha256: crypto.createHash('sha256').update(zip).digest('hex'), url: base + 'dl/full.zip', notes: 'A test build.', complete: true });
const srv = http.createServer((q, r) => { const u = q.url.split('?')[0];
  if (u.endsWith('app-version.json')) return r.end(late ? pageMan : curMan); if (u.endsWith('index.html')) return r.end(next);
  if (u === '/releases.json') return r.end(JSON.stringify([{ tag_name: 'native-app-40', draft: false, prerelease: true, assets: [{ name: 'full.zip' }, { name: 'native-test-manifest.json' }] }]));
  if (u === '/native-app-40/native-test-manifest.json') return r.end(JSON.stringify(nMan()));
  if (u === '/dl/full.zip') return r.end(zip);
  r.statusCode = 404; r.end(); });
srv.listen(0, '127.0.0.1', () => { base = 'http://127.0.0.1:' + srv.address().port + '/'; process.env.AL_UPDATE_BASE = base; require(path.join(R, 'desktop', 'main.js')); go(); });
dialog.showMessageBox = (w, o) => { log.push('SYSTEM DIALOG ' + (o.message || '')); return Promise.resolve({ response: 1 }); };
const log = [], wait = (ms) => new Promise((r) => setTimeout(r, ms));
const J = (t) => { try { return JSON.parse(t); } catch (e) { return { label: String(t) }; } };
const js = (c) => BrowserWindow.getAllWindows()[0].webContents.executeJavaScript(c, true).catch((e) => 'err ' + e.message);
const W = "(()=>{const d=document.getElementById('updDlg');if(!d)return 'no window';const k=d.querySelector('.nbupk');return JSON.stringify({label:k?k.textContent:'',rows:[...d.querySelectorAll('.nbup tr')].map(t=>t.innerText.replace(/\\s+/g,' ').trim()),buttons:[...d.querySelectorAll('.cdb button')].map(b=>b.textContent),ist:(d.querySelector('.nbuist')||{}).textContent||'',small:[...d.querySelectorAll('.nbup small')].map(x=>x.textContent)})})()";
let out = { mode };
const save = () => { try { fs.writeFileSync(process.env.NU_OUT || path.join(T, 'out.json'), JSON.stringify(out, null, 1)); } catch (e) { /* ignore */ } };
app.on('will-quit', save);
async function go() {
  await app.whenReady(); await wait(14000);
  out.version = await js("window.AudioLab.run('VERSION')");
  late = true; await js("updOpen();updRun()"); for (let i = 0; i < 40; i++) { await wait(500); const w = J(await js(W)); if (w.label && !/Looking/.test(w.label)) break; }
  out.window = J(await js(W));
  if (mode !== 'page') {
    out.click = await js("(()=>{const b=document.querySelector('#updDlg [data-up=nbfull]');if(!b)return 'no button';b.click();return 'clicked'})()");
    for (let i = 0; i < 60; i++) { await wait(250); const w = J(await js(W)); out.after = w; if (/Ready|stopped/.test(w.ist)) break; }
  }
  out.head = await js("(()=>{const u=document.querySelector('#updDlg .updh b');return (u?u.textContent:'none')+' | '+document.title})()");   // H31 b
  out.about = await js("(()=>{openSettings('general');const s=document.querySelector('.nbuv');return s?s.textContent:'none'})()");
  console.log('RESULT ' + JSON.stringify(out, null, 1)); save();
  if (mode === 'page') app.exit(0);
  else setTimeout(() => app.exit(0), 8000);   // the app normally quits by itself (askQuit); the swap script waits for this process
}
