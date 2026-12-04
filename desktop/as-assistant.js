// The built-in Assistant on the Claude API, only on the owner's own Mac (task AS, 4 Dec 2026).
//
// The key lives in the macOS Keychain (service "Fortuan 4:2:1 Assistant") and never leaves this process: the page only gets
// text, tool calls, token counts and errors (al:as-* IPC, accepted only from the main window's top frame). The key is typed
// into a small window of its own (as-key-preload.js), never into the page. No key in the app, the repository, a project,
// the update feed, logs or reports; errors are redacted.
// Windows: the Credential Manager comes later (KEYSTORE.win32 is a stub). Linux: not supported (tests use a memory store).
// Spend: tokens per answer and a month total (userData/as-usage.json, no key in it); a "Monthly stop" in dollars blocks
// calls once the estimate reaches it; a 4xx about credit or billing answers { code: 'credit' } so the page falls back.
'use strict';
const fs = require('fs');
const path = require('path');
const https = require('https');
const http = require('http');
const { execFile } = require('child_process');

const SERVICE = 'Fortuan 4:2:1 Assistant', ACCOUNT = 'claude-api-key';
const API_VERSION = '2023-06-01';
// $ per million tokens (input, output), platform.claude.com/docs/en/about-claude/pricing, 4 Dec 2026. Unknown models count as the dearest.
const PRICES = {
  'claude-sonnet-5-5': [2, 10], 'claude-opus-5-5': [4, 20], 'claude-haiku-5-5': [0.1, 0.5], 'claude-fable-5-2': [8, 40],
  'claude-opus-5': [5, 25], 'claude-sonnet-5': [2, 10], 'claude-haiku-4-5': [1, 5]
};
const MODELS = ['claude-sonnet-5-5', 'claude-haiku-5-5', 'claude-opus-5-5', 'claude-fable-5-2'];
const DEFAULTS = { model: 'claude-sonnet-5-5', stopUsd: 200, touchId: true, maxTokens: 2048 };

function asCost(model, inTok, outTok) {
  let p = PRICES[model];
  if (model === 'claude-haiku-5-5' && inTok > 100000) p = [0.5, 2.5];
  if (!p) p = [10, 50];
  return (inTok * p[0] + outTok * p[1]) / 1e6;
}
function asRedact(s, key) {
  s = String(s == null ? '' : s);
  if (key) s = s.split(key).join('[key]');
  return s.replace(/sk-ant-[A-Za-z0-9_\-]{6,}/g, '[key]').slice(0, 600);
}
const asValidKey = k => typeof k === 'string' && /^sk-ant-[A-Za-z0-9_\-]{20,300}$/.test(k.trim());

// ---- key stores ----
function macStore(run) {
  run = run || ((cmd, args, input) => new Promise((res) => {
    const p = execFile(cmd, args, { timeout: 15000 }, (err, out) => res({ code: err ? (err.code || 1) : 0, out: String(out || '') }));
    if (input != null) { p.stdin.end(input); }
  }));
  return {
    supported: true, where: "your Mac's Keychain",
    async get() { const r = await run('/usr/bin/security', ['find-generic-password', '-a', ACCOUNT, '-s', SERVICE, '-w']); const k = r.code === 0 ? r.out.trim() : ''; return asValidKey(k) ? k : null; },
    async set(k) {   // the key goes in on stdin (interactive mode), never on a command line other processes could see
      const r = await run('/usr/bin/security', ['-i'], `add-generic-password -U -a ${ACCOUNT} -s "${SERVICE}" -l "${SERVICE}" -D "Claude API key" -w ${k}\n`);
      if (r.code !== 0) return false;
      return (await this.get()) === k;
    },
    async del() { await run('/usr/bin/security', ['delete-generic-password', '-a', ACCOUNT, '-s', SERVICE]); return !(await this.get()); }
  };
}
function memStore() { let k = null; return { supported: true, where: 'memory (test)', async get() { return k; }, async set(x) { k = x; return true; }, async del() { k = null; return true; } }; }
const winStub = { supported: false, where: 'Windows Credential Manager (later)', async get() { return null; }, async set() { return false; }, async del() { return true; } };   // TODO task AS-W: CredWrite/CredRead
const noStore = { supported: false, where: 'not on this system', async get() { return null; }, async set() { return false; }, async del() { return true; } };

// ---- one streamed Messages API call ----
function asStream({ base, ca, key, body, signal, onText }) {
  return new Promise((resolve) => {
    const u = new URL('/v1/messages', base || 'https://api.anthropic.com');
    const mod = u.protocol === 'http:' ? http : https;
    const data = Buffer.from(JSON.stringify(Object.assign({}, body, { stream: true })));
    const out = { content: [], stopReason: null, usage: { in: 0, out: 0 } };
    let done = false; const fin = (r) => { if (!done) { done = true; resolve(r); } };
    const req = mod.request(u, { method: 'POST', ca: ca || undefined, headers: { 'content-type': 'application/json', 'x-api-key': key, 'anthropic-version': API_VERSION, 'content-length': data.length } }, (res) => {
      if (res.statusCode >= 400) {
        let t = ''; res.setEncoding('utf8'); res.on('data', c => { t += c; });
        res.on('end', () => { let j = null; try { j = JSON.parse(t); } catch (e) { j = null; } fin(asErr(res.statusCode, j && j.error ? j.error : { message: t }, key)); });
        return;
      }
      res.setEncoding('utf8'); let buf = '', partial = {};
      const ev = (name, j) => {
        if (name === 'message_start' && j.message && j.message.usage) { const us = j.message.usage; out.usage.in = (us.input_tokens || 0) + (us.cache_creation_input_tokens || 0) + (us.cache_read_input_tokens || 0); out.usage.out = us.output_tokens || 0; }
        else if (name === 'content_block_start') { const b = j.content_block || {}; out.content[j.index] = b.type === 'tool_use' ? { type: 'tool_use', id: b.id, name: b.name, input: {} } : b.type === 'text' ? { type: 'text', text: b.text || '' } : null; partial[j.index] = ''; }
        else if (name === 'content_block_delta') { const b = out.content[j.index], d = j.delta || {}; if (!b) return; if (d.type === 'text_delta') { b.text += d.text || ''; onText && onText(d.text || ''); } else if (d.type === 'input_json_delta') partial[j.index] += d.partial_json || ''; }
        else if (name === 'content_block_stop') { const b = out.content[j.index]; if (b && b.type === 'tool_use') { try { b.input = partial[j.index] ? JSON.parse(partial[j.index]) : {}; } catch (e) { b.input = {}; } } }
        else if (name === 'message_delta') { if (j.delta && j.delta.stop_reason) out.stopReason = j.delta.stop_reason; if (j.usage && j.usage.output_tokens != null) out.usage.out = j.usage.output_tokens; if (j.usage && j.usage.input_tokens) out.usage.in = j.usage.input_tokens; }
        else if (name === 'error') fin(Object.assign(asErr(500, j.error || {}, key), { usage: out.usage }));
      };
      res.on('data', (c) => {
        buf += c; let i;
        while ((i = buf.indexOf('\n\n')) >= 0) {
          const blk = buf.slice(0, i); buf = buf.slice(i + 2); let name = '', dat = '';
          for (const ln of blk.split('\n')) { if (ln.startsWith('event:')) name = ln.slice(6).trim(); else if (ln.startsWith('data:')) dat += ln.slice(5).trim(); }
          if (!dat) continue; let j; try { j = JSON.parse(dat); } catch (e) { continue; } ev(name || j.type, j);
        }
      });
      res.on('end', () => { out.content = out.content.filter(Boolean); fin({ ok: true, ...out }); });
      res.on('error', (e) => fin({ ok: false, code: 'network', error: asRedact(e && e.message, key), usage: out.usage }));
    });
    req.on('error', (e) => fin(signal && signal.aborted ? { ok: false, code: 'stopped', error: 'Stopped.', usage: out.usage, content: out.content.filter(Boolean) } : { ok: false, code: 'network', error: asRedact(e && e.message, key) }));
    if (signal) { if (signal.aborted) { req.destroy(); return fin({ ok: false, code: 'stopped', error: 'Stopped.' }); } signal.addEventListener('abort', () => { req.destroy(new Error('stopped')); fin({ ok: false, code: 'stopped', error: 'Stopped.', usage: out.usage, content: out.content.filter(Boolean) }); }, { once: true }); }
    req.end(data);
  });
}
function asErr(status, e, key) {
  const msg = asRedact((e && e.message) || ('HTTP ' + status), key), ty = String(e && e.type || '');
  let code = 'api';
  if (status === 401) code = 'auth';
  else if (status === 429 || ty === 'rate_limit_error') code = /credit|billing|spend|balance|quota/i.test(msg) ? 'credit' : 'rate';
  else if (status === 529 || ty === 'overloaded_error') code = 'busy';
  else if (status >= 400 && status < 500 && (status === 402 || ty === 'billing_error' || /credit|billing|spend limit|balance|quota|payment/i.test(msg))) code = 'credit';
  return { ok: false, status, code, error: msg };
}

// ---- the core, usable without Electron (desktop tests) ----
function asCore(o) {
  o = o || {};
  const store = o.store || noStore, dir = o.dir || null, now = o.now || (() => new Date());
  const runs = new Map();
  let unlocked = false;
  const rd = (f, d) => { if (!dir) return d; try { return Object.assign({}, d, JSON.parse(fs.readFileSync(path.join(dir, f), 'utf8'))); } catch (e) { return d; } };
  const wr = (f, j) => { if (!dir) return; try { fs.mkdirSync(dir, { recursive: true }); fs.writeFileSync(path.join(dir, f), JSON.stringify(j)); } catch (e) { /* read-only */ } };
  let settings = rd('as-settings.json', DEFAULTS), usage = rd('as-usage.json', { month: '', in: 0, out: 0, usd: 0, calls: 0 });
  const month = () => { const d = now(); return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0'); };
  const cur = () => { if (usage.month !== month()) usage = { month: month(), in: 0, out: 0, usd: 0, calls: 0 }; return usage; };
  const api = {
    async status() {
      const k = await store.get().catch(() => null);
      return { supported: !!store.supported, where: store.where, hasKey: !!k, unlocked: unlocked || !settings.touchId, model: settings.model, stopUsd: settings.stopUsd, touchId: !!settings.touchId, maxTokens: settings.maxTokens, models: MODELS.slice(), month: Object.assign({}, cur()), over: cur().usd >= settings.stopUsd };
    },
    set(p) {
      p = p || {}; const s = Object.assign({}, settings);
      if (typeof p.model === 'string' && /^[a-z0-9][a-z0-9.\-]{2,60}$/i.test(p.model.trim())) s.model = p.model.trim();
      if (p.stopUsd != null && isFinite(+p.stopUsd)) s.stopUsd = Math.max(0, Math.min(10000, +p.stopUsd));
      if (p.touchId != null) s.touchId = !!p.touchId;
      if (p.maxTokens != null && isFinite(+p.maxTokens)) s.maxTokens = Math.max(256, Math.min(8192, Math.round(+p.maxTokens)));
      settings = s; wr('as-settings.json', settings); return api.status();
    },
    async setKey(k) {
      k = String(k || '').trim();
      if (!store.supported) return { ok: false, error: 'The Claude API key can only be kept on a Mac for now.' };
      if (!asValidKey(k)) return { ok: false, error: 'That does not look like a Claude API key (it starts with sk-ant-).' };
      const ok = await store.set(k).catch(() => false);
      return ok ? { ok: true } : { ok: false, error: 'The key could not be saved in ' + store.where + '.' };
    },
    async removeKey() { const ok = await store.del().catch(() => false); unlocked = false; return { ok }; },
    async unlock(ask) { if (!settings.touchId || unlocked) return { ok: true }; const ok = ask ? await ask().catch(() => false) : false; if (ok) unlocked = true; return ok ? { ok: true } : { ok: false, code: 'locked', error: 'Touch ID or your password was not given.' }; },
    async test() {   // GET /v1/models costs nothing
      const key = await store.get().catch(() => null); if (!key) return { ok: false, code: 'nokey', error: 'No key saved.' };
      return new Promise((res) => {
        const u = new URL('/v1/models?limit=1', o.base || 'https://api.anthropic.com'), mod = u.protocol === 'http:' ? http : https;
        const rq = mod.request(u, { method: 'GET', ca: o.ca || undefined, headers: { 'x-api-key': key, 'anthropic-version': API_VERSION } }, (r) => { let t = ''; r.setEncoding('utf8'); r.on('data', c => { t += c; }); r.on('end', () => { if (r.statusCode < 400) return res({ ok: true }); let j = null; try { j = JSON.parse(t); } catch (e) { j = null; } res(asErr(r.statusCode, j && j.error ? j.error : { message: t }, key)); }); });
        rq.on('error', e => res({ ok: false, code: 'network', error: asRedact(e && e.message, key) })); rq.setTimeout(20000, () => rq.destroy(new Error('timed out'))); rq.end();
      });
    },
    // req: { id, system, messages, tools } -> one model turn: { ok, content, stopReason, usage, usd, month } or { ok:false, code, error }
    async send(req, onText, ask) {
      req = req || {}; const id = String(req.id || '');
      const key = await store.get().catch(() => null);
      if (!key) return { ok: false, code: 'nokey', error: 'No Claude API key saved.' };
      if (cur().usd >= settings.stopUsd) return { ok: false, code: 'stop', error: 'The monthly stop of $' + settings.stopUsd + ' is reached.', month: Object.assign({}, cur()) };
      const u = await api.unlock(ask); if (!u.ok) return u;
      const ctl = new AbortController(); if (id) runs.set(id, ctl);
      const body = { model: settings.model, max_tokens: settings.maxTokens, system: String(req.system || '').slice(0, 20000), messages: Array.isArray(req.messages) ? req.messages : [], tools: Array.isArray(req.tools) ? req.tools : undefined };
      const r = await asStream({ base: o.base, ca: o.ca, key, body, signal: ctl.signal, onText });
      runs.delete(id);
      const us = r.usage || { in: 0, out: 0 }, usd = asCost(settings.model, us.in || 0, us.out || 0), m = cur();
      m.in += us.in || 0; m.out += us.out || 0; m.usd = +(m.usd + usd).toFixed(6); m.calls++; wr('as-usage.json', m);
      return Object.assign(r, { usage: us, usd, model: settings.model, month: Object.assign({}, m) });
    },
    stop(id) { const c = runs.get(String(id || '')); if (c) { c.abort(); runs.delete(String(id)); return true; } return false; },
    _lock() { unlocked = false; }
  };
  return api;
}

// ---- Electron wiring ----
function setup({ ipcMain, app, BrowserWindow, mainWin }) {
  const { systemPreferences } = require('electron');
  const test = process.env.AL_AS_TEST === '1';
  const store = test ? memStore() : process.platform === 'darwin' ? macStore() : process.platform === 'win32' ? winStub : noStore;
  const core = asCore({ store, dir: app.getPath('userData'), base: test && process.env.AL_AS_API_BASE ? process.env.AL_AS_API_BASE : undefined });
  if (test) global.__asCore = core;   // desktop tests only (AL_AS_TEST=1)
  const own = (e) => { const w = mainWin && mainWin(); return !!(w && !w.isDestroyed() && e.sender === w.webContents && e.senderFrame === w.webContents.mainFrame); };
  const ask = async () => {
    if (test) return process.env.AL_AS_TEST_UNLOCK !== '0';
    if (process.platform !== 'darwin') return false;
    const why = 'use the Claude API key for the Assistant';
    try { if (systemPreferences.canPromptTouchID && systemPreferences.canPromptTouchID()) { await systemPreferences.promptTouchID(why); return true; } } catch (e) { /* cancelled or not enrolled: the password below */ }
    return new Promise((res) => execFile('/usr/bin/osascript', ['-e', 'do shell script "true" with prompt "Fortuan 4:2:1 wants to ' + why + '." with administrator privileges'], { timeout: 120000 }, (err) => res(!err)));
  };
  const H = (ch, f) => ipcMain.handle(ch, async (e, ...a) => { if (!own(e)) return { ok: false, code: 'denied', error: 'Only the Assistant panel may use this.' }; try { return await f(e, ...a); } catch (x) { return { ok: false, code: 'error', error: asRedact(x && x.message) }; } });
  H('al:as-status', () => core.status());
  H('al:as-set', (e, p) => core.set(p));
  H('al:as-remove', () => core.removeKey());
  H('al:as-test', () => core.test());
  H('al:as-unlock', () => core.unlock(ask));
  H('al:as-stop', (e, id) => core.stop(id));
  H('al:as-send', (e, req) => { const wc = e.sender, id = String(req && req.id || ''); return core.send(req, (t) => { try { if (!wc.isDestroyed()) wc.send('al:as-chunk', { id, text: t }); } catch (x) { /* window closed */ } }, ask); });
  // the key is typed into this small window, never into the page
  let kw = null;
  H('al:as-key-window', () => new Promise((resolve) => {
    if (kw && !kw.isDestroyed()) { kw.focus(); return resolve({ ok: false, code: 'open' }); }
    const parent = mainWin && mainWin();
    kw = new BrowserWindow({ width: 460, height: 230, resizable: false, minimizable: false, maximizable: false, parent: parent || undefined, modal: !!parent, title: 'Claude API key', backgroundColor: '#14161c', show: false,
      webPreferences: { preload: path.join(__dirname, 'as-key-preload.js'), contextIsolation: true, nodeIntegration: false, sandbox: true, spellcheck: false } });
    let result = { ok: false, code: 'cancel' };
    const onSave = async (e, k) => { if (!kw || e.sender !== kw.webContents) return { ok: false }; const r = await core.setKey(k); if (r.ok) { result = { ok: true }; setTimeout(() => { try { kw.close(); } catch (x) { /* closed */ } }, 50); } return r; };
    ipcMain.removeHandler('al:as-key-save'); ipcMain.handle('al:as-key-save', onSave);
    kw.on('closed', () => { kw = null; ipcMain.removeHandler('al:as-key-save'); resolve(result); });
    kw.webContents.on('will-navigate', (ev) => ev.preventDefault());
    kw.webContents.setWindowOpenHandler(() => ({ action: 'deny' }));
    kw.loadURL('data:text/html;charset=utf-8,' + encodeURIComponent(KEYPAGE)); kw.once('ready-to-show', () => kw.show());
  }));
  return core;
}
const KEYPAGE = `<!doctype html><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'"><title>Claude API key</title>
<style>body{margin:0;padding:18px 20px;background:#14161c;color:#e7e9ee;font:13px -apple-system,system-ui,sans-serif}p{margin:0 0 10px;color:#9aa1ad;line-height:1.4}input{width:100%;box-sizing:border-box;padding:8px 10px;border-radius:7px;border:1px solid #333845;background:#0d0f14;color:#fff;font:13px ui-monospace,Menlo,monospace}.r{display:flex;gap:8px;justify-content:flex-end;margin-top:14px}button{padding:6px 14px;border-radius:7px;border:1px solid #333845;background:#20242e;color:#e7e9ee;font:inherit}button.p{background:#3b6df0;border-color:#3b6df0}#m{color:#ff8a7a;min-height:16px;margin-top:8px}</style>
<p>Paste the key you made in the Claude Console. It is kept in your Mac's Keychain and only this app's Assistant uses it.</p>
<form id="f"><input id="k" type="password" autocomplete="off" spellcheck="false" placeholder="sk-ant-…" autofocus><div id="m"></div><div class="r"><button type="button" id="c">Cancel</button><button class="p">Save</button></div></form>
<script>const k=document.getElementById('k'),m=document.getElementById('m');document.getElementById('c').onclick=()=>window.close();document.getElementById('f').onsubmit=async e=>{e.preventDefault();m.textContent='Saving…';const r=await asKey.save(k.value);if(!r||!r.ok){m.textContent=(r&&r.error)||'Not saved.'}else{k.value='';m.textContent='Saved.'}};addEventListener('keydown',e=>{if(e.key==='Escape')window.close()})</script>`;

module.exports = { setup, asCore, asStream, asCost, asRedact, asErr, macStore, memStore, PRICES, MODELS, SERVICE };
