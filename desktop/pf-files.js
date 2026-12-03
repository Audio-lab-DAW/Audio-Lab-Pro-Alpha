/* task PF (H37) P0: the page reads song files in ranges through the main process (no base64 through executeJavaScript).
   Only paths the main process granted itself can be read (a file the user double-clicked, dropped on the icon, passed on the
   command line or picked in a dialog of the main process); the page can never name an arbitrary path. Spec: docs/project-file-v2-spec.md. */
const fs = require('fs'), path = require('path');
const MAXREAD = 16 * 1024 * 1024;
const granted = new Set();
const fhs = new Map();   // path -> {fh, t}: a few open handles, closed after 30 s without reads
const norm = (p) => path.resolve(String(p || ''));
function grant(p) { if (p) granted.add(norm(p)); }
function isGranted(p) { return granted.has(norm(p)); }
async function handle(p) {
  let h = fhs.get(p);
  if (!h) { h = { fh: await fs.promises.open(p, 'r'), t: 0 }; fhs.set(p, h); }
  h.t = Date.now(); return h.fh;
}
setInterval(() => { const now = Date.now(); for (const [p, h] of fhs) if (now - h.t > 30000) { fhs.delete(p); h.fh.close().catch(() => {}); } }, 10000).unref();
async function stat(p) {
  p = norm(p); if (!granted.has(p)) throw new Error('This file was not opened by the user.');
  const s = await fs.promises.stat(p); return { size: s.size, mtime: s.mtimeMs, name: path.basename(p) };
}
async function read(p, off, len) {
  p = norm(p); if (!granted.has(p)) throw new Error('This file was not opened by the user.');
  off = Math.max(0, Math.floor(+off || 0)); len = Math.max(0, Math.min(MAXREAD, Math.floor(+len || 0)));
  const buf = Buffer.alloc(len); if (!len) return new Uint8Array(0);
  const { bytesRead } = await (await handle(p)).read(buf, 0, len, off);
  return new Uint8Array(buf.buffer, buf.byteOffset, bytesRead);
}
function forget(p) { const h = fhs.get(norm(p)); if (h) { fhs.delete(norm(p)); h.fh.close().catch(() => {}); } }
function setup({ ipcMain }) {
  ipcMain.handle('al:file-stat', (e, p) => stat(p));
  ipcMain.handle('al:file-read', (e, p, off, len) => read(p, off, len));
}
const isSong = (a) => /\.(421|audiolab)$/i.test(String(a || ''));
module.exports = { setup, grant, isGranted, stat, read, forget, isSong };
