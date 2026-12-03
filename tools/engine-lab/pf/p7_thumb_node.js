/* task PF P7: the song's picture outside the app, checked without a Mac or Windows.
   - the C walk of desktop/native/pf-thumb/pf_zip.h (the one the Explorer DLL uses; the Mac extension has the same in Swift) and desktop/pf-thumb.js
     find preview/icon.png at the front of a real .421, byte for byte, and refuse damaged, cut, foreign and crafted files;
   - the desktop save (desktop/pf-files.js) with pics {pngNext} writes "<song>.png" after the swap, never before: a crash before the swap leaves
     the old song and no picture; the Finder icon is not attempted off a Mac;
   - every file main.js loads is in the build's file list (pf-files.js was missing from the packaged app before v0.565).
   node tools/engine-lab/pf/p7_thumb_node.js song.421 [big.421] [old.audiolab]    (needs gcc for the C walk) */
// for: task H37
const fs = require('fs'), path = require('path'), os = require('os'), zlib = require('zlib'), { spawnSync } = require('child_process');
const ROOT = path.join(__dirname, '..', '..', '..'), DESK = path.join(ROOT, 'desktop'), PF = path.join(DESK, 'pf-files.js'), T = require(path.join(DESK, 'pf-thumb.js'));
let fails = 0, n = 0; const ok = (c, m, d) => { n++; console.log((c ? 'ok   ' : 'FAIL ') + m + (d !== undefined ? '   ' + JSON.stringify(d).slice(0, 220) : '')); if (!c) fails++; };
const [SONG, BIG, OLD] = process.argv.slice(2); if (!SONG) { console.log('usage: p7_thumb_node.js song.421 [big.421] [old.audiolab]'); process.exit(2); }
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'pf p7 ')), good = fs.readFileSync(SONG);
// what the zip table says about the icon (the truth to compare with)
function entries(b) {
  let at = -1; for (let i = b.length - 22; i >= 0; i--) if (b.readUInt32LE(i) === 0x06054b50) { at = i; break; }
  let q = b.readUInt32LE(at + 16); const nn = b.readUInt16LE(at + 10), out = [];
  for (let k = 0; k < nn; k++) { const nl = b.readUInt16LE(q + 28), xl = b.readUInt16LE(q + 30), cl = b.readUInt16LE(q + 32), off = b.readUInt32LE(q + 42), cs = b.readUInt32LE(q + 20), name = b.toString('utf8', q + 46, q + 46 + nl);
    const d = off + 30 + b.readUInt16LE(off + 26) + b.readUInt16LE(off + 28); out.push({ name, off: d, len: cs, method: b.readUInt16LE(q + 10), flags: b.readUInt16LE(q + 8) }); q += 46 + nl + xl + cl; }
  return out;
}
const E = entries(good), icon = E.find((e) => e.name === 'preview/icon.png');
ok(E[0].name === 'mimetype' && E[1].name === 'preview/icon.png' && E[2].name === 'preview/wide.png', 'the file starts with mimetype, preview/icon.png, preview/wide.png', E.slice(0, 4).map((e) => e.name));
ok(icon && icon.method === 0 && !(icon.flags & 8) && icon.off + icon.len < 300 * 1024, `the icon is stored, has no data descriptor and ends at byte ${icon && icon.off + icon.len} (under 300 KB)`);
// the C walk
const exe = path.join(tmp, 'tpz'); const cc = spawnSync('gcc', ['-O2', '-Wall', '-Wextra', '-Werror', '-o', exe, path.join(DESK, 'native', 'pf-thumb', 'test_pf_zip.c')], { encoding: 'utf8' });
ok(cc.status === 0, 'pf_zip.h compiles with -Wall -Wextra -Werror', (cc.stderr || '').slice(0, 300));
const C = (file, name) => { const r = spawnSync(exe, [file, name || 'preview/icon.png'], { encoding: 'utf8' }); return r.stdout.trim().split(' ').slice(1).join(' '); };
const put = (nm, b) => { const p = path.join(tmp, nm); fs.writeFileSync(p, b); return p; };
ok(C(SONG) === `${icon.off} ${icon.len}` && C(SONG, 'preview/wide.png') === `${E[2].off} ${E[2].len}`, 'the C walk finds both pictures where the zip table says', [C(SONG), icon.off, icon.len]);
ok(C(SONG, 'manifest.json') === 'none' && C(SONG, 'obj/x') === 'none', 'it reads nothing past the front parts');
const flip = Buffer.from(good); flip[icon.off + (icon.len >> 1)] ^= 0x5a;
const crafted = Buffer.from(good); crafted.writeUInt32LE(0x7fffffff, 30 + 8 + 26 + 18); crafted.writeUInt32LE(0x7fffffff, 30 + 8 + 26 + 22);
const notSong = Buffer.from(good); notSong.write('application/zip-not-a-song', 30 + 8, 'latin1');
const bad = { 'a damaged picture (CRC)': flip, 'a file cut after 2000 bytes': good.subarray(0, 2000), 'sizes past the end of the file': crafted, 'another kind of zip': notSong, 'an empty file': Buffer.alloc(0) };
if (OLD) bad['an old .audiolab file'] = fs.readFileSync(OLD);
for (const [k, b] of Object.entries(bad)) { const p = put('bad.421', b); ok(C(p) === 'none' && T.findFront(b, 'preview/icon.png') === null, 'refused by the C walk and the app: ' + k); }
// the app's reader in desktop/pf-thumb.js (same walk)
(async () => {
  const png = await T.pictureOf(SONG);
  ok(png && png.equals(good.subarray(icon.off, icon.off + icon.len)) && png.subarray(1, 4).toString() === 'PNG', 'desktop/pf-thumb.js reads the same picture byte for byte', png && png.length);
  if (BIG) { const m0 = process.memoryUsage().rss, t0 = process.hrtime.bigint(); let k = 0; for (; k < 20; k++) await T.pictureOf(BIG); const ms = Number(process.hrtime.bigint() - t0) / 1e6 / 20;
    ok(ms < 50, `50-track song: the picture is read from the file in ${ms.toFixed(2)} ms, ${((process.memoryUsage().rss - m0) / 1048576).toFixed(1)} MB more memory (measured in the cloud, not on the Mac)`); }
  // the desktop save hands the picture on after the swap
  const dir = path.join(tmp, 'songs'); fs.mkdirSync(dir); const target = path.join(dir, 'My song.421'), src = put('new.421', good), old = Buffer.from('old song bytes');
  fs.writeFileSync(target, old);
  const CHILD = `const F=require(${JSON.stringify(PF)}),fs=require('fs');(async()=>{F.grant(process.argv[1]);const t=await F.saveBegin(process.argv[1]),b=fs.readFileSync(process.argv[2]);
   await F.saveWrite(t,new Uint8Array(b));const r=await F.saveCommit(t,{pics:{finderIcon:'auto',pngNext:true,wait:true}});console.log(JSON.stringify(r))})().catch(e=>{console.log('ERR '+e.message);process.exit(3)})`;
  const run = (env) => spawnSync(process.execPath, ['-e', CHILD, target, src], { env: { ...process.env, ...env }, encoding: 'utf8' });
  let r = run({ PF_FAIL_AT: 'rename' });
  ok(r.status === 70 && fs.readFileSync(target).equals(old) && !fs.existsSync(path.join(dir, 'My song.png')), 'a crash just before the swap: the old song is as it was and no picture was written');
  r = run({}); let j = {}; try { j = JSON.parse(r.stdout.trim()); } catch (e) {}
  const pn = path.join(dir, 'My song.png');
  ok(r.status === 0 && fs.readFileSync(target).equals(good) && j.pics && j.pics.picture === icon.len && j.pics.png === pn && fs.readFileSync(pn).equals(png), 'Save with "also save the picture next to the song": the song is swapped in, then "My song.png" is the stored picture', j.pics);
  ok(process.platform === 'darwin' || !('icon' in (j.pics || {})), 'off a Mac no Finder icon is attempted');
  const left = fs.readdirSync(dir).filter((f) => f.endsWith('.nosync')), F = require(PF); await F.sweep(dir, 0);
  ok(left.length === 1 && left[0].startsWith('.~My song.421.') && !fs.readdirSync(dir).some((f) => f.endsWith('.nosync')), 'only the crashed save left a temp file (never the picture), and the start-up sweep removes it', left);
  r = spawnSync(process.execPath, ['-e', CHILD.replace("pics:{finderIcon:'auto',pngNext:true,wait:true}", 'fileId:1'), target, src], { encoding: 'utf8' }); try { j = JSON.parse(r.stdout.trim()); } catch (e) { j = {}; }
  ok(r.status === 0 && j.ok && j.pics === null, 'a save without the setting (an older page) does nothing more', j);
  // packaging: every file main.js loads must be in the build
  const pj = JSON.parse(fs.readFileSync(path.join(DESK, 'package.json'), 'utf8')), files = pj.build.files;
  const need = new Set(); for (const f of ['main.js', 'pf-files.js', 'pf-thumb.js']) for (const m of fs.readFileSync(path.join(DESK, f), 'utf8').matchAll(/require\('\.\/([^']+)'\)/g)) need.add(m[1].endsWith('.js') ? m[1] : m[1] + '.js');
  const missing = [...need].filter((f) => !f.startsWith('app/') && !files.includes(f) && !fs.readFileSync(path.join(DESK, 'main.js'), 'utf8').includes(`require('./app/${f}')`));
  ok(!missing.length, 'every file main.js and the song-file code load is packed into the app', missing);
  ok(fs.existsSync(path.join(DESK, 'build', 'installer.nsh')) && pj.build.nsis.include === 'build/installer.nsh' && /pf-thumb-\$\{VERSION\}\.dll/.test(fs.readFileSync(path.join(DESK, 'build', 'installer.nsh'), 'utf8')), 'the Windows installer registers the per-version thumbnail DLL for this user');
  console.log(`\n${n - fails}/${n} passed`); process.exit(fails ? 1 : 0);
})().catch((e) => { console.log('FAIL ' + e.stack); process.exit(1); });
