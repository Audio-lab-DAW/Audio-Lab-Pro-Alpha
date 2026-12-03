/* task PF P1: in the real desktop app, Save writes the song through the main process (temp, flush, check, backup, swap) as a .421,
   and a second start with that .421 on the command line opens it by path (read in ranges) with the same tracks.
   xvfb-run -a node tools/engine-lab/pf/p1_electron_save.js   (NODE_PATH with playwright, ELECTRON = the binary; run desktop/scripts/sync-app.js first) */
// for: task H37
const { _electron } = require('playwright'), path = require('path'), fs = require('fs'), os = require('os');
const ROOT = path.join(__dirname, '..', '..', '..'), EXE = process.env.ELECTRON || require(path.join(ROOT, 'desktop', 'node_modules', 'electron'));
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
async function start(ud, arg, wantFile) {
  const app = await _electron.launch({ executablePath: EXE, args: ['--no-sandbox', path.join(ROOT, 'desktop'), arg], env: { ...process.env, XDG_CONFIG_HOME: ud, HOME: ud } });
  const pg = await app.firstWindow(), errs = []; pg.on('pageerror', (e) => errs.push(String(e)));
  let files = [], t0 = Date.now();
  while (Date.now() - t0 < 90000) { try { files = await pg.evaluate(() => window.AudioLab && AudioLab.run ? AudioLab.run('PJ?PJ.list.map(p=>p.file):[]') : []); } catch (e) { /* loading */ } if (files.includes(wantFile)) break; await sleep(500); }
  return { app, pg, errs, files, ms: Date.now() - t0 };
}
(async () => {
  const ud = fs.mkdtempSync(path.join(os.tmpdir(), 'pfp1e-')), dir = path.join(ud, 'Songs'); fs.mkdirSync(dir);
  const old = path.join(dir, 'Fractals_remake.audiolab'), neu = path.join(dir, 'Fractals_remake.421');
  fs.copyFileSync(path.join(ROOT, 'tools', 'test-songs', 'Fractals_remake.audiolab'), old);
  let A = await start(ud, old, 'Fractals_remake.audiolab');
  const opened1 = A.files.includes('Fractals_remake.audiolab');
  const r1 = await A.pg.evaluate(() => AudioLab.run(`(async()=>{const p=PJ.list.find(q=>q.file==='Fractals_remake.audiolab');if(p.id!==PJ.cur)switchProject(p.id);
    const ok=await writeProject(curP(),false);const q=curP();return{ok,file:q.file,path:q.path,seq:q.saveSeq,tracks:S.tracks.length}})()`));
  const ok2 = await A.pg.evaluate(() => AudioLab.run(`(async()=>{S.bpm=S.bpm+1;return await writeProject(curP(),false)})()`));
  await A.app.close();
  const bdir = path.join(dir, 'Fractals_remake backups'), left = fs.readdirSync(dir);
  const B = await start(ud, neu, 'Fractals_remake.421');
  const r2 = await B.pg.evaluate(() => AudioLab.run(`(()=>{const p=PJ.list.find(q=>q.file==='Fractals_remake.421');if(p&&p.id!==PJ.cur)switchProject(p.id);return p?{tracks:S.tracks.length,bpm:S.bpm,path:p.path,fid:!!p.fileId}:null})()`));
  await B.app.close();
  const res = { opened1, r1, ok2, oldKept: fs.existsSync(old), backups: fs.existsSync(bdir) ? fs.readdirSync(bdir) : [], left, r2, errs: A.errs.concat(B.errs).slice(0, 3), ms: [A.ms, B.ms] };
  const ok = opened1 && r1.ok && r1.file === 'Fractals_remake.421' && r1.path === neu && ok2 && res.oldKept && res.backups.length === 1 && !left.some((f) => f.endsWith('.nosync'))
    && r2 && r2.tracks === r1.tracks && r2.path === neu && r2.fid && !res.errs.length;
  console.log(JSON.stringify(res, null, 1)); console.log(ok ? 'ok: desktop save and open of a .421' : 'FAIL');
  fs.rmSync(ud, { recursive: true, force: true }); process.exit(ok ? 0 : 1);
})().catch((e) => { console.error(e); process.exit(1); });
