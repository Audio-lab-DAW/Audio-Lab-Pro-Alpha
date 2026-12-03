/* task PF P1: the desktop save in the main process (desktop/pf-files.js): temp file, flush, check, backup, swap.
   A crash at every step (PF_FAIL_AT ends the process there) must leave the old song exactly as it was; a bad file is never swapped in.
   node tools/engine-lab/pf/p1_save_node.js        (plain Node, no Electron needed) */
// for: task H37
const fs = require('fs'), path = require('path'), os = require('os'), zlib = require('zlib'), { spawnSync } = require('child_process');
const PF = path.join(__dirname, '..', '..', '..', 'desktop', 'pf-files.js');
let fails = 0, n = 0; const ok = (c, m, d) => { n++; console.log((c ? 'ok   ' : 'FAIL ') + m + (d !== undefined ? '   ' + JSON.stringify(d).slice(0, 200) : '')); if (!c) fails++; };
function zip(entries) {   // a small stored-only ZIP writer, enough for a song-shaped file
  const parts = [], cd = []; let off = 0;
  for (const [name, data] of entries) {
    const nb = Buffer.from(name), d = Buffer.from(data), crc = zlib.crc32(d), h = Buffer.alloc(30);
    h.writeUInt32LE(0x04034b50, 0); h.writeUInt16LE(20, 4); h.writeUInt32LE(crc, 14); h.writeUInt32LE(d.length, 18); h.writeUInt32LE(d.length, 22); h.writeUInt16LE(nb.length, 26);
    const c = Buffer.alloc(46); c.writeUInt32LE(0x02014b50, 0); c.writeUInt16LE(20, 4); c.writeUInt16LE(20, 6); c.writeUInt32LE(crc, 16); c.writeUInt32LE(d.length, 20); c.writeUInt32LE(d.length, 24); c.writeUInt16LE(nb.length, 28); c.writeUInt32LE(off, 42);
    parts.push(h, nb, d); cd.push(c, nb); off += 30 + nb.length + d.length;
  }
  const cdb = Buffer.concat(cd), e = Buffer.alloc(22); e.writeUInt32LE(0x06054b50, 0); e.writeUInt16LE(entries.length, 8); e.writeUInt16LE(entries.length, 10); e.writeUInt32LE(cdb.length, 12); e.writeUInt32LE(off, 16);
  return Buffer.concat([...parts, cdb, e]);
}
const song = (tag, big) => zip([['mimetype', 'application/x-fortuan-song'], ['audio/b1.f32z', Buffer.alloc(big ? 9 << 20 : 1000, tag.charCodeAt(0))], ['manifest.json', JSON.stringify({ format: 'fortuan-song', tag })]]);
const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'pf p1 ')), target = path.join(dir, 'My song.421');
const tmps = () => fs.readdirSync(dir).filter((f) => f.endsWith('.nosync'));
// a child process does one save and may be ended at a step
const CHILD = `const F=require(${JSON.stringify(PF)}),fs=require('fs');(async()=>{F.grant(process.argv[1]);const t=await F.saveBegin(process.argv[1]),b=fs.readFileSync(process.argv[2]);
 for(let o=0;o<b.length;o+=4<<20)await F.saveWrite(t,new Uint8Array(b.subarray(o,o+(4<<20))));const r=await F.saveCommit(t,{});console.log(JSON.stringify(r))})().catch(e=>{console.log('ERR '+e.message);process.exit(3)})`;
const run = (bytes, env) => { const src = path.join(os.tmpdir(), 'pf-new-' + process.pid + '.421'); fs.writeFileSync(src, bytes); const r = spawnSync(process.execPath, ['-e', CHILD, target, src], { env: { ...process.env, ...env }, encoding: 'utf8' }); fs.unlinkSync(src); return r; };
(async () => {
  const F = require(PF);
  // 1. a first save (no old file), then a second one with a backup
  let r = run(song('A', true)); ok(r.status === 0 && fs.readFileSync(target).equals(song('A', true)), 'first save writes the song', r.stdout.trim());
  r = run(song('B', true)); const bdir = path.join(dir, 'My song backups');
  ok(r.status === 0 && fs.readFileSync(target).equals(song('B', true)), 'second save replaces the song', r.stdout.trim());
  ok(fs.existsSync(bdir) && fs.readdirSync(bdir).length === 1 && fs.readFileSync(path.join(bdir, fs.readdirSync(bdir)[0])).equals(song('A', true)), 'the previous save is in "My song backups"');
  ok(tmps().length === 0, 'no temp file left after a good save');
  // 2. a crash at every step leaves the old song as it was
  for (const step of ['begin', 'write', 'sync', 'verify', 'backup', 'rename']) {
    const r2 = run(song('C', true), { PF_FAIL_AT: step });
    ok(r2.status === 70 && fs.readFileSync(target).equals(song('B', true)), `killed at "${step}": the song is unchanged`, { status: r2.status, err: (r2.stderr || '').trim().slice(0, 80) });
  }
  ok(tmps().length > 0, 'the crashed saves left temp files (named .~… .nosync)', tmps().length);
  for (const f of tmps()) fs.utimesSync(path.join(dir, f), new Date(Date.now() - 2 * 86400000), new Date(Date.now() - 2 * 86400000));
  ok((await F.sweep(dir)) >= 1 && tmps().length === 0, 'the sweep removes temp files older than a day');
  // 3. a damaged file (wrong CRC) is refused by the check and never swapped in
  const bad = Buffer.from(song('D')); bad[bad.indexOf('audio/b1.f32z') + 20] ^= 0xff;
  r = run(bad); ok(r.status === 3 && /checksum/.test(r.stdout) && fs.readFileSync(target).equals(song('B', true)) && tmps().length === 0, 'a file that fails the check is not swapped in, temp removed', r.stdout.trim());
  r = run(Buffer.from('not a zip at all')); ok(r.status === 3 && fs.readFileSync(target).equals(song('B', true)), 'a file with no end record is refused', r.stdout.trim());
  // 4. at most 3 backups
  for (const t of 'EFGH') { run(song(t)); await new Promise((res) => setTimeout(res, 1100)); }
  ok(fs.readdirSync(bdir).length === 3, 'the backups folder keeps the last 3 saves', fs.readdirSync(bdir));
  // 5. only granted paths, only .421
  await F.saveBegin(path.join(dir, 'other.421')).then(() => ok(false, 'ungranted path refused'), () => ok(true, 'a path the user did not choose is refused'));
  F.grant(path.join(dir, 'x.audiolab')); await F.saveBegin(path.join(dir, 'x.audiolab')).then(() => ok(false, '.audiolab refused'), () => ok(true, 'the save never writes over an old .audiolab file'));
  // 6. an old .audiolab opened by path saves to Name.421 next to it
  const old = path.join(dir, 'Old one.audiolab'); fs.writeFileSync(old, 'x'); F.grant(old);
  const sib = await F.sibling(old); ok(sib === path.join(dir, 'Old one.421') && F.isGranted(sib), 'the first Save of an old project goes to "Old one.421" next to it', sib);
  fs.writeFileSync(sib, 'taken'); ok((await F.sibling(old)) === null, 'if that name is taken, the Save dialog asks instead');
  // 7. a big file: time of the check (measured in the cloud, not on the Mac)
  const big = zip([['mimetype', 'application/x-fortuan-song'], ...Array.from({ length: 50 }, (_, i) => ['audio/b' + i + '.f32z', Buffer.alloc(8 << 20, i)]), ['manifest.json', '{}']]);
  let t0 = Date.now(); r = run(big); const ms = Date.now() - t0;
  ok(r.status === 0, `a 400 MB song saves through temp, flush, check, backup and swap in ${ms} ms (cloud)`, r.stdout.trim());
  fs.rmSync(dir, { recursive: true, force: true });
  console.log(`${n - fails}/${n} ${fails ? 'FAILED' : 'passed'}`); process.exit(fails ? 1 : 0);
})().catch((e) => { console.error(e); process.exit(1); });
