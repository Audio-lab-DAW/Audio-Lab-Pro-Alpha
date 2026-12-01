// Takes written to disk while they record (task LT H22, pick R1, lane J; docs/research-recording.md).
//
// The web engine records in its AudioWorklet (al-lt-rec, index.html). In the desktop app the page also sends each
// take's audio here about once a second, and it is appended to a 32-bit float stereo WAV at the project's rate. The
// WAV's sizes are rewritten after every append, so the file is valid on disk while it grows. A small sidecar (.json)
// says which track, which beat and that the take is still open; at Stop it is closed.
//
// The folder and the files are the native engine's (task NB, alengine 0.16): <settings folder>/Recordings/<date time>/,
// <take>.wav + <take>.json {id, name, project, beat, rate, time, open}. So after a crash the native engine's start-up
// card ("A recorded take from a session that ended unexpectedly was found", Put back) finds these takes too; on
// systems without the native engine the page asks list() here and shows the same card. Sample 0 of the WAV is the
// take's first beat (the sidecar's beat). Recordings older than 7 days are tidied by native-engine.js.
'use strict';
const fs = require('fs');
const path = require('path');

function setup({ ipcMain, app }) {
  const ROOT = (() => { try { return path.join(app.getPath('userData'), 'Recordings'); } catch (x) { return path.join(require('os').tmpdir(), 'AudioLab Recordings'); } })();
  const open = new Map();   // key -> { fd, wav, side, j, frames }
  let dir = null, seq = 0;
  const sideOf = w => w.replace(/\.wav$/i, '.json');
  const readSide = f => { try { return JSON.parse(fs.readFileSync(f, 'utf8')); } catch (x) { return null; } };
  const writeSide = (f, j) => { try { fs.writeFileSync(f, JSON.stringify(j) + '\n'); } catch (x) { /* read-only */ } };
  const inRoot = w => { const r = path.resolve(String(w || '')); return r.startsWith(path.resolve(ROOT) + path.sep) && /\.wav$/i.test(r) ? r : null; };
  function header(frames, rate) {   // WAVE_FORMAT_IEEE_FLOAT (3), 2 channels, 32 bit
    const b = Buffer.alloc(44), bytes = frames * 8;
    b.write('RIFF', 0, 'ascii'); b.writeUInt32LE(36 + bytes, 4); b.write('WAVE', 8, 'ascii'); b.write('fmt ', 12, 'ascii');
    b.writeUInt32LE(16, 16); b.writeUInt16LE(3, 20); b.writeUInt16LE(2, 22); b.writeUInt32LE(rate, 24); b.writeUInt32LE(rate * 8, 28);
    b.writeUInt16LE(8, 32); b.writeUInt16LE(32, 34); b.write('data', 36, 'ascii'); b.writeUInt32LE(bytes, 40);
    return b;
  }
  // o: { project, takes: [{ id, name, beat }], rate } -> { ok, keys: [..] }
  ipcMain.handle('al:lt-rec-open', async (e, o) => {
    o = o && typeof o === 'object' ? o : {};
    const rate = Math.max(8000, Math.min(384000, Math.round(+o.rate || 48000)));
    const takes = (Array.isArray(o.takes) ? o.takes : []).slice(0, 64);
    if (!takes.length) return { ok: false, error: 'no take' };
    if (!dir) {
      const st = new Date(), z = n => String(n).padStart(2, '0');
      dir = path.join(ROOT, st.getFullYear() + '-' + z(st.getMonth() + 1) + '-' + z(st.getDate()) + ' ' + z(st.getHours()) + '.' + z(st.getMinutes()) + '.' + z(st.getSeconds()) + '-web-' + process.pid);
      try { fs.mkdirSync(dir, { recursive: true }); } catch (x) { dir = null; return { ok: false, error: 'no folder for the takes: ' + (x && x.message || x) }; }
    }
    const keys = [];
    for (const t of takes) {
      const name = String(t && t.name || 'Audio').slice(0, 80), key = 'k' + (++seq);
      const base = (name.replace(/[^\w .-]+/g, '_').trim() || 'take') + ' ' + seq;
      const wav = path.join(dir, base + '.wav');
      try {
        const fd = fs.openSync(wav, 'w'); fs.writeSync(fd, header(0, rate), 0, 44, 0);
        const j = { id: String(t && t.id || ''), name, project: String(o.project || '').slice(0, 120), beat: +t.beat || 0, rate, time: Date.now(), open: true, web: true };
        writeSide(sideOf(wav), j); open.set(key, { fd, wav, side: sideOf(wav), j, frames: 0 }); keys.push(key);
      } catch (x) { keys.push(null); }
    }
    return { ok: true, keys, dir };
  });
  // key, interleaved stereo Float32Array (L R L R ...) -> { ok, frames }
  ipcMain.handle('al:lt-rec-write', async (e, key, data) => {
    const r = open.get(String(key)); if (!r) return { ok: false, error: 'not open' };
    try {
      const f = data instanceof Float32Array ? data : new Float32Array(data || []), n = Math.floor(f.length / 2);
      if (n > 0) {
        const b = Buffer.from(f.buffer, f.byteOffset, n * 8);
        fs.writeSync(r.fd, b, 0, b.length, 44 + r.frames * 8); r.frames += n;
        fs.writeSync(r.fd, header(r.frames, r.j.rate), 0, 44, 0);   // sizes: the file stays valid while it grows
      }
      return { ok: true, frames: r.frames };
    } catch (x) { return { ok: false, error: String(x && x.message || x) }; }
  });
  // key, kept (the take became a clip) -> the sidecar is closed
  ipcMain.handle('al:lt-rec-close', async (e, key) => {
    const r = open.get(String(key)); if (!r) return { ok: false };
    open.delete(String(key));
    try { fs.closeSync(r.fd); } catch (x) { /* closed */ }
    r.j.open = false; r.j.frames = r.frames; writeSide(r.side, r.j);
    if (!open.size) dir = null;
    return { ok: true, wav: r.wav, frames: r.frames };
  });
  // recovery where the native engine's own (nativeEngine.recList) is not there: the same folder and files
  ipcMain.handle('al:lt-rec-list', async () => {
    const out = []; let ds = []; try { ds = fs.readdirSync(ROOT).map(d => path.join(ROOT, d)).filter(d => d !== dir); } catch (x) { /* none */ }
    for (const d of ds) {
      let fl = []; try { fl = fs.readdirSync(d); } catch (x) { continue; }
      for (const f of fl) {
        if (!f.endsWith('.json')) continue;
        const j = readSide(path.join(d, f)); if (!j || !j.open || j.recovered) continue;
        const w = path.join(d, f.replace(/\.json$/, '.wav')); let sz = 0; try { sz = fs.statSync(w).size; } catch (x) { continue; }
        const frames = Math.floor(Math.max(0, sz - 44) / 8); if (frames < 2400) continue;
        out.push({ wav: w, id: String(j.id || ''), name: String(j.name || ''), project: String(j.project || ''), beat: +j.beat || 0, rate: +j.rate || 48000, frames, time: +j.time || 0 });
      }
    }
    return { ok: true, takes: out };
  });
  ipcMain.handle('al:lt-rec-load', async (e, w) => {
    const f = inRoot(w); if (!f) return { ok: false, error: 'not a recording' };
    try {
      const b = fs.readFileSync(f); if (b.length < 44 || b.toString('ascii', 0, 4) !== 'RIFF') throw new Error('not a WAV');
      const n = Math.floor((b.length - 44) / 8), al = Buffer.from(b.subarray(44, 44 + n * 8)), all = new Float32Array(al.buffer, al.byteOffset, n * 2);
      const L = new Float32Array(n), R = new Float32Array(n); for (let i = 0; i < n; i++) { L[i] = all[2 * i]; R[i] = all[2 * i + 1]; }
      const sf = sideOf(f), j = readSide(sf) || {}; j.recovered = true; j.open = false; writeSide(sf, j);
      return { ok: true, L, R, rate: +j.rate || 48000 };
    } catch (x) { return { ok: false, error: String(x && x.message || x) }; }
  });
  ipcMain.handle('al:lt-rec-forget', async (e, w) => { const f = inRoot(w); if (!f) return { ok: false }; const sf = sideOf(f), j = readSide(sf); if (j) { j.recovered = true; writeSide(sf, j); } return { ok: true }; });
  // the window closes while a take is open: the files stay valid and open, so the next start offers them
  try { app.on('before-quit', () => { for (const r of open.values()) { try { fs.closeSync(r.fd); } catch (x) { /* closed */ } } }); } catch (x) { /* tests */ }
}
module.exports = { setup };
