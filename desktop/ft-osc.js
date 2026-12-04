// OSC remote control (task FT-F39b, lane I2): one UDP socket for the page's OSC (index.html, FT_HOOKS.osc).
//
// The page codes and decodes OSC itself; this process only moves bytes:
//   al:osc-open {port}  -> binds a UDP socket on all network interfaces at that port (one at a time; a second open moves it),
//                          answers {ok, port, addrs: this computer's IPv4 addresses} or {ok: false, err}.
//   al:osc-close        -> closes it.
//   al:osc-send {h,p,b} -> sends the bytes b to host h, port p (only while open, at most 64 KB).
//   al:osc-in {b,h,p}   -> each packet received goes to the page that opened the socket (at most 2000 a second; a flood is dropped).
// Nothing listens until the page asks (the user turns OSC on). The socket closes with the page.
'use strict';
const dgram = require('dgram');
const os = require('os');

let sock = null, owner = null, port = 0;
const rate = { t: 0, n: 0 };

function addrs() {
  const out = [];
  try { for (const L of Object.values(os.networkInterfaces())) for (const a of L || []) if ((a.family === 'IPv4' || a.family === 4) && !a.internal) out.push(a.address); } catch (e) { /* ignore */ }
  return out;
}
function close() {
  if (sock) { try { sock.close(); } catch (e) { /* ignore */ } }
  sock = null; owner = null; port = 0;
}
function open(sender, want) {
  close();
  const p = Math.round(+want) || 9000;
  if (p < 1024 || p > 65535) return Promise.resolve({ ok: false, err: 'port out of range' });
  return new Promise((res) => {
    const s = dgram.createSocket({ type: 'udp4', reuseAddr: false });
    let done = false;
    s.on('error', (e) => {
      if (!done) { done = true; try { s.close(); } catch (e2) { /* ignore */ } res({ ok: false, err: (e && (e.code || e.message)) || 'error' }); return; }
      try { if (owner && !owner.isDestroyed()) owner.send('al:osc-err', String((e && (e.code || e.message)) || 'error')); } catch (e2) { /* ignore */ }
    });
    s.on('message', (b, r) => {
      const now = Date.now();
      if (now - rate.t > 1000) { rate.t = now; rate.n = 0; }
      if (++rate.n > 2000) return;
      try { if (owner && !owner.isDestroyed()) owner.send('al:osc-in', { b: new Uint8Array(b), h: r.address, p: r.port }); } catch (e) { /* ignore */ }
    });
    s.bind(p, () => {
      done = true; sock = s; owner = sender; port = p;
      try { if (sender && sender.once) sender.once('destroyed', () => { if (owner === sender) close(); }); } catch (e) { /* ignore */ }
      res({ ok: true, port: p, addrs: addrs() });
    });
  });
}
function send(m) {
  if (!sock || !m || !m.b) return false;
  const h = String(m.h || '').trim(), p = Math.round(+m.p);
  if (!h || h.length > 253 || !(p >= 1 && p <= 65535)) return false;
  const b = Buffer.from(m.b instanceof Uint8Array ? m.b : new Uint8Array(m.b));
  if (!b.length || b.length > 65000) return false;
  try { sock.send(b, p, h); return true; } catch (e) { return false; }
}
function setup({ ipcMain }) {
  ipcMain.handle('al:osc-open', (e, o) => open(e.sender, o && o.port));
  ipcMain.handle('al:osc-close', () => { close(); return true; });
  ipcMain.on('al:osc-send', (e, m) => { if (owner && e.sender === owner) send(m); });
}
module.exports = { setup, open, close, send, state: () => ({ open: !!sock, port }) };
