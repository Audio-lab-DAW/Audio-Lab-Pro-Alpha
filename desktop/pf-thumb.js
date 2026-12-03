/* task PF P7 (H37, lane O): the song's picture outside the app, after each Save of a .421 (called by pf-files.js saveCommit).
   - macOS: Finder shows the picture through the app's Quick Look extension (Contents/PlugIns/FortuanThumb.appex, desktop/native/pf-thumb/mac).
     Where that extension is not registered (an older build, a Mac that refuses unsigned extensions), the app sets the song's own Finder icon
     from the picture instead (NSWorkspace setIcon through osascript). Setting UI.pfFicon: 'auto' (default) | 'on' (always) | 'off'.
     A custom icon lives in the file's extended attributes: it stays on this Mac, and is lost by email, zip and some cloud drives.
   - Any system: "Also save the picture next to the song" writes "<song>.png" beside it (UI.pfPngNext, off).
   - Windows: Explorer's thumbnail comes from pf-thumb.dll (desktop/native/pf-thumb/win), registered by the installer; nothing to do here.
   The picture is read from the front of the saved file with the same walk as native/pf-thumb/pf_zip.h (no zip table, CRC checked). */
const fs = require('fs'), path = require('path'), os = require('os'), zlib = require('zlib'), crypto = require('crypto');
const { execFile } = require('child_process');
const MIME = 'application/x-fortuan-song';
function findFront(b, name) {
  let o = 0; const want = Buffer.from(name, 'utf8');
  for (let k = 0; k < 8; k++) {
    if (b.length < 30 || o > b.length - 30 || b.readUInt32LE(o) !== 0x04034b50) return null;
    const fl = b.readUInt16LE(o + 6), m = b.readUInt16LE(o + 8), crc = b.readUInt32LE(o + 14), cs = b.readUInt32LE(o + 18), us = b.readUInt32LE(o + 22), nl = b.readUInt16LE(o + 26), xl = b.readUInt16LE(o + 28);
    if ((fl & 8) || m !== 0 || cs !== us || cs === 0xFFFFFFFF) return null;
    const d = o + 30 + nl + xl; if (d > b.length || cs > b.length - d) return null;
    const nm = b.subarray(o + 30, o + 30 + nl);
    if (k === 0 && !(nm.toString('latin1') === 'mimetype' && b.subarray(d, d + cs).toString('latin1') === MIME)) return null;
    if (nm.equals(want)) { const u = b.subarray(d, d + cs); return (zlib.crc32(u) >>> 0) === crc ? Buffer.from(u) : null; }
    o = d + cs;
  }
  return null;
}
async function pictureOf(p, name) {
  const fh = await fs.promises.open(p, 'r');
  try { const b = Buffer.alloc(1 << 20); const { bytesRead } = await fh.read(b, 0, b.length, 0); return findFront(b.subarray(0, bytesRead), name || 'preview/icon.png'); }
  finally { await fh.close(); }
}
const run = (cmd, args, ms) => new Promise((r) => execFile(cmd, args, { timeout: ms || 5000 }, (e, out, err) => r({ e, out: String(out || ''), err: String(err || '') })));
let extState = null;   // the Quick Look extension: asked once per start
async function macExtension() {
  if (process.platform !== 'darwin') return false; if (extState !== null) return extState;
  const r = await run('pluginkit', ['-m', '-i', 'com.audiolab.studio.thumbnail']);
  extState = !r.e && r.out.split('\n').some((l) => l.includes('com.audiolab.studio.thumbnail') && !/^\s*-/.test(l));
  return extState;
}
const JXA = "ObjC.import('AppKit');function run(a){var i=$.NSImage.alloc.initWithContentsOfFile(a[0]);if(!i||i.isNil())return 'no picture';" +
  "return $.NSWorkspace.sharedWorkspace.setIconForFileOptions(i,a[1],0)?'ok':'refused'}";
async function setFinderIcon(target, png) {
  if (process.platform !== 'darwin') return 'not a Mac';
  const tmp = path.join(os.tmpdir(), 'fortuan-icon-' + crypto.randomBytes(4).toString('hex') + '.png');
  try { await fs.promises.writeFile(tmp, png); const r = await run('osascript', ['-l', 'JavaScript', '-e', JXA, tmp, target], 8000); return r.e ? 'failed: ' + (r.err || r.e.message).trim().slice(0, 120) : r.out.trim(); }
  finally { fs.promises.unlink(tmp).catch(() => {}); }
}
async function pngNext(target, png) {
  const out = target.replace(/\.421$/i, '') + '.png', tmp = path.join(path.dirname(target), '.~' + path.basename(out) + '.' + crypto.randomBytes(4).toString('hex') + '.nosync');
  await fs.promises.writeFile(tmp, png); await fs.promises.rename(tmp, out); return out;
}
/* o: {finderIcon:'auto'|'on'|'off', pngNext:bool}; returns what was done (for the tests and the log) */
async function afterSave(target, o) {
  o = o || {}; const res = {};
  const png = await pictureOf(target); if (!png) return { picture: false };
  res.picture = png.length;
  if (o.pngNext) { try { res.png = await pngNext(target, png); } catch (e) { res.png = 'failed: ' + e.message; } }
  if (process.platform === 'darwin' && o.finderIcon !== 'off') {
    const ext = await macExtension(); res.extension = ext;
    res.icon = (o.finderIcon === 'on' || !ext) ? await setFinderIcon(target, png) : 'Quick Look extension';
  }
  return res;
}
module.exports = { findFront, pictureOf, afterSave, macExtension, setFinderIcon };
