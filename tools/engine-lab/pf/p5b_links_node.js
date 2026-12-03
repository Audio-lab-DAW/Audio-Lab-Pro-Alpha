// for: task H37
/* task PF P5b: the desktop rules for linked samples (desktop/pf-files.js): a song reads only audio files inside its own folder, files the user
   allowed, or files found by Search a folder (name and size). node tools/engine-lab/pf/p5b_links_node.js */
const fs = require('fs'), path = require('path'), os = require('os');
const pf = require('../../../desktop/pf-files.js');
let n = 0, bad = 0; const ok = (c, m) => { n++; if (!c) bad++; console.log((c ? 'ok   ' : 'FAIL ') + m); };
(async () => {
  const T = fs.mkdtempSync(path.join(os.tmpdir(), 'pf5b-')), song = path.join(T, 'Song', 'My song.421'), inS = path.join(T, 'Song', 'Samples', 'kick.wav'), out = path.join(T, 'Lib', 'deep', 'snare.wav'), secret = path.join(T, 'Song', 'notes.txt');
  for (const f of [song, inS, out, secret]) { fs.mkdirSync(path.dirname(f), { recursive: true }); fs.writeFileSync(f, Buffer.alloc(f === out ? 3000 : 1000, 7)); }
  pf.grant(song);
  ok(pf.linkAllowed(song, inS), 'an audio file inside the song folder can be read');
  ok(!pf.linkAllowed(song, out), 'an audio file outside the song folder cannot, until the user allows it');
  ok(!pf.linkAllowed(song, secret), 'a file that is not audio cannot, even inside the song folder');
  ok(!pf.linkAllowed(path.join(T, 'Other.421'), inS), 'a song that was not opened by the user grants nothing');
  ok((await pf.linkStat(song, out)).denied === true, 'linkStat says denied for an outside file');
  const u = await pf.linkRead(song, inS, 0, 4000); ok(u.length === 1000 && u[0] === 7, 'linkRead reads a sample in the song folder');
  let threw = false; try { await pf.linkRead(song, out, 0, 10); } catch (e) { threw = true; } ok(threw, 'linkRead refuses the outside file');
  const r = await pf.searchIn(path.join(T, 'Lib'), [{ name: 'SNARE.wav', size: 3000 }, { name: 'snare.wav', size: 5 }, { name: 'notes.txt', size: 1000 }]);
  ok(r.length === 1 && r[0].path === path.resolve(out), 'Search a folder finds the file by name (any case) and size, in sub-folders');
  ok(pf.linkAllowed(song, out) && (await pf.linkStat(song, out)).size === 3000, 'a found file may be read from then on');
  ok(pf.linkGrant(secret) === null && !pf.linkAllowed(song, secret), 'only audio files can ever be allowed');
  const t0 = Date.now(); for (let i = 0; i < 300; i++) { const d = path.join(T, 'Big', 'd' + (i % 30)); fs.mkdirSync(d, { recursive: true }); fs.writeFileSync(path.join(d, 'x' + i + '.wav'), 'x'); }
  const r2 = await pf.searchIn(path.join(T, 'Big'), [{ name: 'x299.wav', size: 1 }]); ok(r2.length === 1, `a folder of 300 files is searched in ${Date.now() - t0} ms`);
  fs.rmSync(T, { recursive: true, force: true }); console.log(`\n${n - bad}/${n} passed`); process.exit(bad ? 1 : 0);
})();
