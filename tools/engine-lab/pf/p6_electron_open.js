/* task PF P6: the desktop app's File menu (Open Song, Save, Save As, Save a Copy), a 2 GB .421 opened by path without a memory spike
   (read in ranges, never as one buffer), and a second start of the app handing its file to the running one.
   xvfb-run -a node tools/engine-lab/pf/p6_electron_open.js   (NODE_PATH with playwright, ELECTRON = the binary; run desktop/scripts/sync-app.js first)
   The 2 GB part is a sparse file (zeros), so it costs no disk. */
// for: task H37
const { _electron } = require('playwright'), path = require('path'), fs = require('fs'), os = require('os'), zlib = require('zlib'), cp = require('child_process');
const ROOT = path.join(__dirname, '..', '..', '..'), EXE = process.env.ELECTRON || require(path.join(ROOT, 'desktop', 'node_modules', 'electron'));
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const BIG = 2 * 2 ** 30;
async function start(ud, arg, wantFile) {
  const app = await _electron.launch({ executablePath: EXE, args: ['--no-sandbox', path.join(ROOT, 'desktop'), arg], env: { ...process.env, XDG_CONFIG_HOME: ud, HOME: ud } });
  const pg = await app.firstWindow(), errs = []; pg.on('pageerror', (e) => errs.push(String(e)));
  let peak = 0, files = [], t0 = Date.now(), base = 0;
  const mem = async () => { try { const m = await app.evaluate(({ app }) => app.getAppMetrics().reduce((a, x) => a + (x.memory.workingSetSize || 0), 0)); peak = Math.max(peak, m); return m; } catch (e) { return 0; } };
  while (Date.now() - t0 < 120000) { await mem(); try { files = await pg.evaluate(() => window.AudioLab && AudioLab.run ? AudioLab.run('PJ?PJ.list.map(p=>p.file):[]') : []); } catch (e) { /* loading */ } if (files.includes(wantFile)) break; await sleep(250); }
  const ms = Date.now() - t0; for (let i = 0; i < 8; i++) { await mem(); await sleep(250); } base = await mem();
  return { app, pg, errs, files, ms, peakKB: peak, afterKB: base };
}
/* add a stored entry 'pad/big.bin' of BIG zero bytes before the central directory (sparse on disk) */
function addBig(src, dst) {
  const u = fs.readFileSync(src), e = u.length - 22; if (u.readUInt32LE(e) !== 0x06054b50) throw new Error('no plain end record');
  const n = u.readUInt16LE(e + 10), cdSize = u.readUInt32LE(e + 12), cdOff = u.readUInt32LE(e + 16); if (n === 0xFFFF || cdOff === 0xFFFFFFFF) throw new Error('zip64 test song');
  let crc = 0; const z = Buffer.alloc(64 << 20); for (let o = 0; o < BIG; o += z.length) crc = zlib.crc32(z, crc);
  const name = Buffer.from('pad/big.bin'), lh = Buffer.alloc(30); lh.writeUInt32LE(0x04034b50, 0); lh.writeUInt16LE(20, 4); lh.writeUInt32LE(crc >>> 0, 14); lh.writeUInt32LE(BIG, 18); lh.writeUInt32LE(BIG, 22); lh.writeUInt16LE(name.length, 26);
  const ch = Buffer.alloc(46); ch.writeUInt32LE(0x02014b50, 0); ch.writeUInt16LE(20, 4); ch.writeUInt16LE(20, 6); ch.writeUInt32LE(crc >>> 0, 16); ch.writeUInt32LE(BIG, 20); ch.writeUInt32LE(BIG, 24); ch.writeUInt16LE(name.length, 28); ch.writeUInt32LE(cdOff, 42);
  const fd = fs.openSync(dst, 'w'); fs.writeSync(fd, u, 0, cdOff, 0); fs.writeSync(fd, Buffer.concat([lh, name]), 0, 30 + name.length, cdOff);
  const nOff = cdOff + 30 + name.length + BIG, cd = Buffer.concat([u.subarray(cdOff, cdOff + cdSize), ch, name]), end = Buffer.from(u.subarray(e, e + 22));
  end.writeUInt16LE(n + 1, 8); end.writeUInt16LE(n + 1, 10); end.writeUInt32LE(cd.length, 12); end.writeUInt32LE(nOff, 16);
  fs.writeSync(fd, Buffer.concat([cd, end]), 0, cd.length + 22, nOff); fs.closeSync(fd);
}
(async () => {
  const ud = fs.mkdtempSync(path.join(os.tmpdir(), 'pfp6e-')), dir = path.join(ud, 'Songs'); fs.mkdirSync(dir);
  const old = path.join(dir, 'Fractals_remake.audiolab'), small = path.join(dir, 'Fractals_remake.421'), big = path.join(dir, 'Big song.421');
  fs.copyFileSync(path.join(ROOT, 'tools', 'test-songs', 'Fractals_remake.audiolab'), old);
  /* 1: save the test song as a .421; the File menu */
  let A = await start(ud, old, 'Fractals_remake.audiolab');
  const r1 = await A.pg.evaluate(() => AudioLab.run(`(async()=>{const p=PJ.list.find(q=>q.file==='Fractals_remake.audiolab');if(p.id!==PJ.cur)switchProject(p.id);const ok=await writeProject(curP(),false);return{ok,tracks:S.tracks.length,file:curP().file}})()`));
  const menu = await A.app.evaluate(({ Menu }) => { const m = Menu.getApplicationMenu(), f = m && m.items.find((i) => i.label === 'File'); return f ? f.submenu.items.map((i) => ({ l: i.label, acc: i.accelerator || '', reg: i.registerAccelerator })) : []; });
  const small1 = { ms: A.ms, peakKB: A.peakKB, afterKB: A.afterKB }; await A.app.close();
  /* 2: a 2 GB song opens by path, read in ranges */
  const t0 = Date.now(); addBig(small, big); const mkMs = Date.now() - t0, st = fs.statSync(big);
  const B = await start(ud, big, 'Big song.421');
  const r2 = await B.pg.evaluate(() => AudioLab.run(`(()=>{const p=PJ.list.find(q=>q.file==='Big song.421');if(p&&p.id!==PJ.cur)switchProject(p.id);return p?{tracks:S.tracks.length,path:p.path}:null})()`));
  /* 3: a second start with another file hands it to the running app */
  const env = { ...process.env, XDG_CONFIG_HOME: ud, HOME: ud }, c = cp.spawn(EXE, ['--no-sandbox', path.join(ROOT, 'desktop'), old], { env, stdio: 'ignore' });
  let second = false, exited = null; c.on('exit', (code) => { exited = code; });
  for (let i = 0; i < 120 && !second; i++) { await sleep(500); try { second = (await B.pg.evaluate(() => AudioLab.run('PJ.list.map(p=>p.file)'))).includes('Fractals_remake.audiolab'); } catch (e) { /* busy */ } }
  for (let i = 0; i < 20 && exited === null; i++) await sleep(250); if (exited === null) try { c.kill(); } catch (e) { /* gone */ }
  const bigRun = { ms: B.ms, peakKB: B.peakKB, afterKB: B.afterKB }, errs = A.errs.concat(B.errs).slice(0, 3); await B.app.close();
  const L = menu.map((i) => i.l), mb = (k) => Math.round(k / 1024);
  const res = { r1, menu: L, size: st.size, onDiskMB: Math.round(st.blocks * 512 / 2 ** 20), mkMs, r2, second, secondExited: exited,
    smallOpen: { ms: small1.ms, peakMB: mb(small1.peakKB), afterMB: mb(small1.afterKB) }, bigOpen: { ms: bigRun.ms, peakMB: mb(bigRun.peakKB), afterMB: mb(bigRun.afterKB) }, errs };
  const ok = r1.ok && r1.file === 'Fractals_remake.421' && ['Open Song…', 'Save', 'Save As…', 'Save a Copy…'].every((l) => L.includes(l))
    && menu.filter((i) => i.l === 'Save' || i.l === 'Save As…').every((i) => i.reg === false)
    && st.size > BIG && r2 && r2.tracks === r1.tracks && r2.path === big && bigRun.peakKB < small1.peakKB + 400 * 1024 && second && !errs.length;
  console.log(JSON.stringify(res, null, 1)); console.log(ok ? 'ok: menu, 2 GB open by path without a memory spike, second start' : 'FAIL');
  fs.rmSync(ud, { recursive: true, force: true }); process.exit(ok ? 0 : 1);
})().catch((e) => { console.error(e); process.exit(1); });
