/* Task AS: the main-process module of the Assistant's Claude API path (desktop/as-assistant.js), against a fake HTTPS server.
   // for: task AS
   node tools/ui-tests/taskAS_core.js      (needs openssl for a throwaway self-signed certificate)
   Checks: a streamed answer with text, a tool call with its JSON arriving in pieces, the key sent only in x-api-key, token counts
   and the month total, the Monthly stop, a 4xx about credit -> code 'credit', a 401 -> 'auth' with the key redacted, Stop aborts
   a slow stream, the Touch ID lock, no key in the files written. */
'use strict';
const https = require('https'), fs = require('fs'), os = require('os'), path = require('path'), { execFileSync } = require('child_process');
const AS = require(path.join(__dirname, '..', '..', 'desktop', 'as-assistant.js'));
const fail = []; const ok = (c, m, i) => { console.log((c ? 'ok   ' : 'FAIL ') + m + (i !== undefined ? ' ' + JSON.stringify(i) : '')); if (!c) fail.push(m); };
const KEY = 'sk-ant-api03-TESTKEY' + 'x'.repeat(40);
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'astest-'));
execFileSync('openssl', ['req', '-x509', '-newkey', 'rsa:2048', '-nodes', '-keyout', path.join(tmp, 'k.pem'), '-out', path.join(tmp, 'c.pem'), '-days', '1', '-subj', '/CN=127.0.0.1', '-addext', 'subjectAltName=IP:127.0.0.1'], { stdio: 'ignore' });
const ca = fs.readFileSync(path.join(tmp, 'c.pem'));
const sse = (res, evs, gap) => { res.writeHead(200, { 'content-type': 'text/event-stream' }); let i = 0; const next = () => { if (i >= evs.length) return res.end(); const [n, d] = evs[i++]; res.write(`event: ${n}\ndata: ${JSON.stringify(d)}\n\n`); setTimeout(next, gap || 2); }; next(); };
let mode = 'text', seen = [];
const srv = https.createServer({ key: fs.readFileSync(path.join(tmp, 'k.pem')), cert: ca }, (req, res) => {
  let b = ''; req.on('data', c => { b += c; }); req.on('end', () => {
    seen.push({ url: req.url, key: req.headers['x-api-key'], ver: req.headers['anthropic-version'], body: b ? JSON.parse(b) : null });
    if (req.url.startsWith('/v1/models')) { res.writeHead(200, { 'content-type': 'application/json' }); return res.end('{"data":[]}'); }
    if (mode === 'text') return sse(res, [['message_start', { type: 'message_start', message: { usage: { input_tokens: 1200, output_tokens: 1 } } }], ['content_block_start', { index: 0, content_block: { type: 'text', text: '' } }], ['content_block_delta', { index: 0, delta: { type: 'text_delta', text: 'Wrote a ' } }], ['ping', {}], ['content_block_delta', { index: 0, delta: { type: 'text_delta', text: 'bassline.' } }], ['content_block_stop', { index: 0 }], ['message_delta', { delta: { stop_reason: 'end_turn' }, usage: { output_tokens: 300 } }], ['message_stop', {}]]);
    if (mode === 'tool') return sse(res, [['message_start', { message: { usage: { input_tokens: 900 } } }], ['content_block_start', { index: 0, content_block: { type: 'tool_use', id: 'tu_1', name: 'add_notes', input: {} } }], ['content_block_delta', { index: 0, delta: { type: 'input_json_delta', partial_json: '{"track_id":"t1","start_' } }], ['content_block_delta', { index: 0, delta: { type: 'input_json_delta', partial_json: 'bar":1,"bars":16,"notes":[{"pitch":29,"beat":0}]}' } }], ['content_block_stop', { index: 0 }], ['message_delta', { delta: { stop_reason: 'tool_use' }, usage: { output_tokens: 80 } }], ['message_stop', {}]]);
    if (mode === 'credit') { res.writeHead(400, { 'content-type': 'application/json' }); return res.end(JSON.stringify({ type: 'error', error: { type: 'invalid_request_error', message: 'Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits.' } })); }
    if (mode === 'auth') { res.writeHead(401, { 'content-type': 'application/json' }); return res.end(JSON.stringify({ type: 'error', error: { type: 'authentication_error', message: 'invalid x-api-key ' + KEY } })); }
    if (mode === 'slow') return sse(res, [['message_start', { message: { usage: { input_tokens: 10 } } }], ['content_block_start', { index: 0, content_block: { type: 'text', text: '' } }]].concat(Array.from({ length: 200 }, () => ['content_block_delta', { index: 0, delta: { type: 'text_delta', text: 'la ' } }])), 25);
  });
});
(async () => {
  await new Promise(r => srv.listen(0, '127.0.0.1', r));
  const base = 'https://127.0.0.1:' + srv.address().port, dir = path.join(tmp, 'ud');
  const store = AS.memStore();
  let locks = 0, allow = true; const ask = async () => { locks++; return allow; };
  const core = AS.asCore({ store, dir, base, ca, now: () => new Date('2026-12-04T10:00:00Z') });
  ok((await core.send({ id: 'a', messages: [{ role: 'user', content: 'hi' }] })).code === 'nokey', 'no key: code nokey, no request', seen.length);
  ok(!(await core.setKey('hello')).ok, 'a string that is not a key is refused');
  ok((await core.setKey(KEY)).ok && (await core.status()).hasKey, 'key saved');
  ok(!JSON.stringify(await core.status()).includes(KEY), 'status() never carries the key');
  allow = false; let r = await core.send({ id: 'b', messages: [{ role: 'user', content: 'hi' }] }, null, ask);
  ok(r.code === 'locked' && seen.length === 0, 'Touch ID refused: no call', r.code);
  allow = true; const chunks = [];
  r = await core.send({ id: 'c', system: 'sys', messages: [{ role: 'user', content: 'a 16-bar rolling bassline' }], tools: [{ name: 'add_notes', description: 'x', input_schema: { type: 'object', properties: {} } }] }, t => chunks.push(t), ask);
  ok(r.ok && r.content[0].text === 'Wrote a bassline.' && chunks.join('') === 'Wrote a bassline.' && r.stopReason === 'end_turn', 'streamed text arrives in chunks', chunks);
  ok(r.usage.in === 1200 && r.usage.out === 300 && Math.abs(r.usd - (1200 * 2 + 300 * 10) / 1e6) < 1e-9, 'tokens and cost for the default model (Sonnet 5.5)', r.usage);
  const s0 = seen[seen.length - 1]; ok(s0.key === KEY && s0.ver === '2023-06-01' && s0.body.stream === true && s0.body.model === 'claude-sonnet-5-5' && s0.body.system === 'sys' && s0.body.tools[0].input_schema, 'request: key only in x-api-key, version header, streaming, tools in input_schema form');
  ok(!JSON.stringify(s0.body).includes(KEY), 'the key is not in the request body');
  r = await core.send({ id: 'd', messages: [{ role: 'user', content: 'x' }] }, null, ask);
  ok(locks === 2, 'Touch ID asked only until it is given once', locks);
  mode = 'tool'; r = await core.send({ id: 'e', messages: [{ role: 'user', content: 'bass' }] }, null, ask);
  ok(r.ok && r.stopReason === 'tool_use' && r.content[0].type === 'tool_use' && r.content[0].input.bars === 16 && r.content[0].input.notes[0].pitch === 29, 'a tool call with its JSON in pieces', r.content);
  ok(r.month.calls === 3 && r.month.in === 1200 * 2 + 900, 'month total adds up', r.month);
  mode = 'credit'; r = await core.send({ id: 'f', messages: [{ role: 'user', content: 'x' }] }, null, ask);
  ok(!r.ok && r.code === 'credit' && r.status === 400, 'a 4xx about credit -> code credit', r);
  mode = 'auth'; r = await core.send({ id: 'g', messages: [{ role: 'user', content: 'x' }] }, null, ask);
  ok(!r.ok && r.code === 'auth' && !r.error.includes(KEY) && r.error.includes('[key]'), '401 -> auth, the key redacted in the error', r.error);
  mode = 'slow'; const t0 = Date.now(); const p = core.send({ id: 'h', messages: [{ role: 'user', content: 'x' }] }, null, ask);
  setTimeout(() => core.stop('h'), 300); r = await p;
  ok(!r.ok && r.code === 'stopped' && Date.now() - t0 < 2000, 'Stop aborts a running stream', { code: r.code, ms: Date.now() - t0 });
  ok((await core.test()).ok, 'Test: GET /v1/models works');
  await core.set({ stopUsd: 0.001 }); const n = seen.length; mode = 'text';
  r = await core.send({ id: 'i', messages: [{ role: 'user', content: 'x' }] }, null, ask);
  ok(r.code === 'stop' && seen.length === n, 'Monthly stop reached: no call', r.code);
  ok((await core.removeKey()).ok && !(await core.status()).hasKey, 'Remove deletes the key');
  const files = fs.readdirSync(dir).map(f => fs.readFileSync(path.join(dir, f), 'utf8')).join('\n');
  ok(files.length > 0 && !files.includes(KEY) && !files.includes('sk-ant'), 'no key in the files the module writes', fs.readdirSync(dir));
  ok(AS.asRedact('x ' + KEY + ' y') === 'x [key] y', 'asRedact');
  { const calls = []; let kc = ''; const ms = AS.macStore(async (cmd, args, input) => { calls.push({ cmd, args, input }); if (args[0] === '-i') { kc = (input.match(/-w (\S+)/) || [])[1] || ''; return { code: 0, out: '' }; } if (args[0] === 'find-generic-password') return kc ? { code: 0, out: kc + '\n' } : { code: 44, out: '' }; if (args[0] === 'delete-generic-password') { kc = ''; return { code: 0, out: '' }; } return { code: 1, out: '' }; });
    ok(await ms.set(KEY) && (await ms.get()) === KEY && calls.every(c => !c.args.join(' ').includes(KEY)) && calls[0].input.includes('-s "Fortuan 4:2:1 Assistant"'), 'Keychain: the key goes in on stdin, never on a command line', calls.map(c => c.args[0]));
    ok(await ms.del() && (await ms.get()) === null, 'Keychain: delete'); }
  srv.close(); fs.rmSync(tmp, { recursive: true, force: true });
  console.log(fail.length ? `FAILED ${fail.length}` : 'ALL PASS'); process.exit(fail.length ? 1 : 0);
})().catch(e => { console.error(e); process.exit(1); });
