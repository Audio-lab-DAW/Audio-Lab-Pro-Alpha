/* Task AS: the Assistant on the Claude API in the real desktop app (test key store and a fake API, AL_AS_TEST=1).
   // for: task AS
   Run after `node desktop/scripts/sync-app.js`:  xvfb-run -a node tools/ui-tests/taskAS_electron.js [desktop dir]
   Checks: the panel's calls are handed out once (a second claim gets null); without a key the Assistant answers with aiLocal and no
   request is made; with a key (put into the main process directly, never through the page) a request becomes a tool call run in
   the page (add_notes) and a final text, with tokens shown; the key is nowhere in the page's HTML, localStorage, UI or the
   saved project; the settings pane shows the key as saved without showing it; a credit error falls back to the built-in rules. */
'use strict';
const { _electron } = require('playwright');
const http = require('http'), path = require('path'), os = require('os'), fs = require('fs');
const argv = process.argv.slice(2);
const DIR = path.resolve(argv.find(a => !a.startsWith('--')) || path.join(__dirname, '..', '..', 'desktop'));
const fail = []; const ok = (c, m, i) => { console.log((c ? 'ok   ' : 'FAIL ') + m + (i !== undefined ? ' ' + JSON.stringify(i).slice(0, 300) : '')); if (!c) fail.push(m); };
const sleep = ms => new Promise(r => setTimeout(r, ms));
const KEY = 'sk-ant-api03-PAGETEST' + 'q'.repeat(40);
const seen = []; let mode = 'ok';
const sse = (res, evs) => { res.writeHead(200, { 'content-type': 'text/event-stream' }); for (const [n, d] of evs) res.write(`event: ${n}\ndata: ${JSON.stringify(d)}\n\n`); res.end(); };
const srv = http.createServer((req, res) => { let b = ''; req.on('data', c => { b += c; }); req.on('end', () => {
  const j = b ? JSON.parse(b) : null; seen.push({ key: req.headers['x-api-key'], body: j });
  if (mode === 'credit') { res.writeHead(400, { 'content-type': 'application/json' }); return res.end(JSON.stringify({ type: 'error', error: { type: 'invalid_request_error', message: 'Your credit balance is too low to access the Anthropic API.' } })); }
  const last = j.messages[j.messages.length - 1];
  if (typeof last.content === 'string') {   // first turn: ask for a tool
    return sse(res, [['message_start', { message: { usage: { input_tokens: 2000 } } }], ['content_block_start', { index: 0, content_block: { type: 'tool_use', id: 'tu_9', name: 'add_notes', input: {} } }],
      ['content_block_delta', { index: 0, delta: { type: 'input_json_delta', partial_json: JSON.stringify({ track_id: (String(last.content).match(/on (\S+)$/) || [])[1] || 'Bass', start_bar: 1, bars: 16, name: 'Rolling bass', notes: [0, 1, 2, 3].map(i => ({ pitch: 29, beat: i * 0.25 + 0.25, length: 0.2 })) }) } }],
      ['content_block_stop', { index: 0 }], ['message_delta', { delta: { stop_reason: 'tool_use' }, usage: { output_tokens: 150 } }], ['message_stop', {}]]);
  }
  sse(res, [['message_start', { message: { usage: { input_tokens: 2300 } } }], ['content_block_start', { index: 0, content_block: { type: 'text', text: '' } }], ['content_block_delta', { index: 0, delta: { type: 'text_delta', text: 'Wrote a 16-bar rolling bassline.' } }],
    ['content_block_stop', { index: 0 }], ['message_delta', { delta: { stop_reason: 'end_turn' }, usage: { output_tokens: 20 } }], ['message_stop', {}]]);
}); });
(async () => {
  await new Promise(r => srv.listen(0, '127.0.0.1', r));
  const ud = fs.mkdtempSync(path.join(os.tmpdir(), 'alas-'));
  const exe = process.env.ELECTRON || require(path.join(DIR, 'node_modules', 'electron'));
  const app = await _electron.launch({ executablePath: exe, args: ['--no-sandbox', DIR], env: { ...process.env, XDG_CONFIG_HOME: ud, AL_AS_TEST: '1', AL_AS_API_BASE: 'http://127.0.0.1:' + srv.address().port } });
  const page = await app.firstWindow(); const errs = [];
  page.on('pageerror', e => errs.push(String(e).slice(0, 300)));
  await page.waitForFunction(() => window.AudioLab && window.AudioLab.version, null, { timeout: 90000 }); await sleep(2500);
  const R = c => page.evaluate(c => AudioLab.run(c), c);
  ok(await R('!!AS.api&&window.audiolabAssistant.claim()===null'), 'the API path is claimed once at start-up; a second claim gets null');
  ok(await R("typeof window.audiolabDesktop.assistant==='undefined'&&!('key' in AS)"), 'nothing key-like on the page objects');
  const ask = async (q) => { await R(`(aiOpen(true),aiSend(${JSON.stringify(q)}),1)`); await page.waitForFunction(() => !AudioLab.run('AI.busy'), null, { timeout: 30000 }); return R('AI.msgs[AI.msgs.length-1]'); };
  await R("(()=>{let t=S.tracks.find(t=>t.kind==='inst');if(!t){t=mkTrack('inst','saw','Bass','#7aa2ff');S.tracks.push(t);changed(true);renderHeaders()}selT=t.id;return 1})()");
  let m = await ask('louder');
  ok(seen.length === 0 && /Raised|I can do/.test(m.t), 'no key: aiLocal answers, no request', m.t);
  await app.evaluate(async (x, k) => global.__asCore.setKey(k), KEY);
  const tid = await R("(S.tracks.find(t=>t.kind==='inst')||{}).id");
  const n0 = await R("S.tracks.find(t=>t.id===" + JSON.stringify(tid) + ").clips.length");
  m = await ask('a 16-bar rolling bassline on ' + tid);
  ok(await R("S.tracks.find(t=>t.id===" + JSON.stringify(tid) + ").clips.length") === n0 + 1, 'add_notes wrote a clip on the track', tid);
  ok(seen.length >= 1 && seen.every(s => s.key === KEY), 'with a key: the request reaches the API with the key header', seen.length);
  ok(seen[0] && seen[0].body.tools.some(t => t.name === 'add_notes' && t.input_schema) && /Fortuan/.test(seen[0].body.system), 'AITOOLS sent in the Messages API form, AISYS as system');
  ok(seen.length === 2 && seen[1].body.messages.some(x => Array.isArray(x.content) && x.content[0].type === 'tool_result' && x.content[0].tool_use_id === 'tu_9'), 'the tool ran in the page and its result went back', seen[1] && seen[1].body.messages.map(x => x.role));
  ok(/16-bar rolling bassline/.test(m.t) && m.as && m.as.in === 4300 && m.as.out === 170, 'final text and the tokens of both turns', { t: m.t, as: m.as });
  ok(await R("!!document.querySelector('#aip .astok')"), 'the token line is shown');
  await R("(document.querySelector('#aip [data-asset]').click(),1)"); await sleep(600);
  const pane = await R("document.querySelector('#aip .asset').textContent");
  ok(/Saved in memory/.test(pane) && /Monthly stop/.test(pane) && /This month/.test(pane) && /auto-reload off/.test(pane), 'settings pane: key saved, Monthly stop, month total, the Console help', pane.slice(0, 200));
  await R('(saveProjects(),typeof saveUI==="function"&&saveUI(),1)');
  const where = await R(`(()=>{const k=${JSON.stringify(KEY)};let ls='';for(let i=0;i<localStorage.length;i++){const n=localStorage.key(i);ls+=n+localStorage.getItem(n)}
    return{html:document.documentElement.outerHTML.includes(k),ls:ls.includes(k)||/sk-ant-/.test(ls),proj:JSON.stringify(S).includes(k),ui:JSON.stringify(UI).includes(k),ai:JSON.stringify(AI.msgs).includes(k)}})()`);
  ok(!where.html && !where.ls && !where.proj && !where.ui && !where.ai, 'the key is nowhere in the page, localStorage, UI or the project', where);
  mode = 'credit'; m = await ask('louder please');
  ok(/monthly Claude API credit is used up/.test(m.t) && /Raised|I can do/.test(m.t), 'a credit error: the message and the built-in rules', m.t);
  const n2 = seen.length; m = await ask('quieter');
  ok(seen.length === n2, 'after a credit error the month runs on the built-in rules (no more calls)');
  ok(errs.length === 0, 'no page errors', errs);
  await Promise.race([app.close(), sleep(5000)]); srv.close();
  console.log(fail.length ? `FAILED ${fail.length}` : 'ALL PASS'); process.exit(fail.length ? 1 : 0);
})().catch(e => { console.error(e); process.exit(1); });
