// for: task RN
/* Task RN step 2 (5 Dec 2026): the Fortuan 4:2:1 icon (docs/brand/fortuan-app-icon.png) at every size, from the vector
   tools/icon-lab/fortuan/fortuan-icon.svg (tools/icon-lab/fortuan/ship.py). Plain node:  node tools/ui-tests/taskRN_icons_electron.js
   Checks: the vector exists; icon.icns has 16 to 512 pt @2x, each its own size; icon.ico 16 to 256; the app's pictures 16 to 1024; the DMG
   background at 1x and 2x; the song file icons; the favicons and PWA icons; the plug-in host's icon; the picker's default is 'fortuan';
   the icon's colours are the picture's (navy tile, gold dot, white ring), not the old Earth and Moon. */
'use strict';
const fs = require('fs'), path = require('path');
const ROOT = path.join(__dirname, '..', '..'), D = path.join(ROOT, 'desktop'), IA = path.join(D, 'icon-assets');
const fail = []; const ok = (c, m) => { console.log((c ? 'ok   ' : 'FAIL ') + m); if (!c) fail.push(m); };
const pngSize = (b) => (b && b.slice(1, 4).toString() === 'PNG' ? [b.readUInt32BE(16), b.readUInt32BE(20)] : null);
const isPng = (f, n) => { try { const s = pngSize(fs.readFileSync(f)); return !!s && s[0] === n && s[1] === n; } catch (e) { return false; } };
const svg = path.join(ROOT, 'tools', 'icon-lab', 'fortuan', 'fortuan-icon.svg');
ok(fs.existsSync(svg) && /<svg[^>]+viewBox="0 0 1024 1024"/.test(fs.readFileSync(svg, 'utf8')) && /#e2c85e/i.test(fs.readFileSync(svg, 'utf8')), 'the vector master fortuan-icon.svg (1024, gold dot)');
for (const f of [path.join(IA, 'icon.icns'), path.join(D, 'build', 'icon.icns')]) {
  const b = fs.readFileSync(f), parts = {};
  for (let p = 8; p < b.length;) { const t = b.slice(p, p + 4).toString(), n = b.readUInt32BE(p + 4); parts[t] = b.slice(p + 8, p + n); p += n; }
  const want = { icp4: 16, icp5: 32, ic11: 32, ic12: 64, ic07: 128, ic13: 256, ic08: 256, ic14: 512, ic09: 512, ic10: 1024 };
  ok(Object.keys(want).every((t) => parts[t] && String(pngSize(parts[t])) === String([want[t], want[t]])), path.relative(ROOT, f) + ': 16 pt to 512 pt @2x, each its own pixel size');
}
for (const f of [path.join(IA, 'icon.ico'), path.join(D, 'build', 'icon.ico')]) {
  const b = fs.readFileSync(f), n = b.readUInt16LE(4), sizes = [];
  for (let k = 0; k < n; k++) { const w = b.readUInt8(6 + 16 * k) || 256, len = b.readUInt32LE(6 + 16 * k + 8), off = b.readUInt32LE(6 + 16 * k + 12); const s = pngSize(b.slice(off, off + len)); if (s && s[0] === w) sizes.push(w); }
  ok(String(sizes) === '16,20,24,32,40,48,64,96,128,256', path.relative(ROOT, f) + ': 16 to 256 (' + sizes.join(' ') + ')');
}
ok([16, 32, 64, 128, 256, 512, 1024].every((n) => isPng(path.join(IA, 'fortuan', 'AppIcon-' + n + '.png'), n)), "the app's pictures 16 to 1024 (Apple grid)");
ok([16, 20, 24, 32, 40, 48, 64, 96, 128, 256, 512, 1024].every((n) => isPng(path.join(IA, 'fortuan', 'full-' + n + '.png'), n)), 'the edge-to-edge pictures 16 to 1024 (Windows, web)');
ok(isPng(path.join(IA, 'icon.png'), 1024) && isPng(path.join(D, 'dock-icon.png'), 1024) && isPng(path.join(D, 'build', 'icon.png'), 1024), 'icon.png and dock-icon.png at 1024');
const bg = pngSize(fs.readFileSync(path.join(D, 'build', 'background.png'))), bg2 = pngSize(fs.readFileSync(path.join(D, 'build', 'background@2x.png')));
ok(String(bg) === '540,380' && String(bg2) === '1080,760', 'the DMG background at 540 x 380 and @2x');
ok(fs.existsSync(path.join(D, 'build', 'doc.icns')) && fs.existsSync(path.join(D, 'build', 'doc.ico')), 'the song file icons');
ok(isPng(path.join(ROOT, 'favicon-16.png'), 16) && isPng(path.join(ROOT, 'favicon-32.png'), 32) && isPng(path.join(ROOT, 'favicon-48.png'), 48) && isPng(path.join(ROOT, 'apple-touch-icon.png'), 180) && isPng(path.join(ROOT, 'icon-192.png'), 192) && isPng(path.join(ROOT, 'icon-512.png'), 512), 'favicons 16, 32, 48, apple-touch 180, PWA 192 and 512');
ok(isPng(path.join(IA, 'fortuan-icon.png'), 512) && /fortuan-icon\.png/.test(fs.readFileSync(path.join(ROOT, 'tools', 'native-lab', 'make_native_test_pkg.js'), 'utf8')), "the plug-in host's icon (bin/fortuan-icon.png next to 421Brain)");
const IJ = JSON.parse(fs.readFileSync(path.join(IA, 'picker', 'icons.json'), 'utf8'));
ok(IJ.default === 'fortuan' && IJ.groups[0].icons[0].id === 'fortuan' && isPng(path.join(IA, 'picker', 'fortuan.png'), 512), "the picker: 'fortuan' first and the default");
ok(/APIC_DEF='fortuan'/.test(fs.readFileSync(path.join(ROOT, 'index.html'), 'utf8')) && /def: 'fortuan'/.test(fs.readFileSync(path.join(D, 'main.js'), 'utf8')), 'the page and the shell default to fortuan');
// colours: the 1024 picture's centre is the gold dot, a point on the inner ring is white, the corner area of the tile is navy
try {
  const { PNG } = (() => { try { return require('pngjs'); } catch (e) { return {}; } })();
  if (PNG) {
    const im = PNG.sync.read(fs.readFileSync(path.join(IA, 'fortuan', 'full-1024.png')));
    const at = (x, y) => { const i = (y * im.width + x) * 4; return [im.data[i], im.data[i + 1], im.data[i + 2]]; };
    const c = at(512, 512), w = at(512 + Math.round(0.153 * 1024), 512), t = at(160, 512);
    ok(c[0] > 200 && c[2] < 120 && w.every((v) => v > 240) && t[0] < 40 && t[2] > 50, 'colours: gold centre ' + c + ', white ring ' + w + ', navy tile ' + t);
  } else console.log('note pngjs not installed: colour check skipped');
} catch (e) { ok(false, 'colour check: ' + e.message); }
console.log(fail.length ? '\n' + fail.length + ' FAILED' : '\nall passed');
process.exit(fail.length ? 1 : 0);
