// AudioLab Pro Native Test: the full updater's feed (task NB, H25 step 1, 1 Dec 2026; the user's yes 12:39 Brussels).
// "Check for updates" in the Native Test app swapped only the page (index.html); the native engine and the shell stayed as installed.
// This module finds the newest Native Test build and says, in plain words, what kind of update is on offer:
//   FULL UPDATE: a new native engine and/or app shell (with its page) -> the app reinstalls itself and restarts (step 3 installs it);
//   PAGE UPDATE: only the page changes (the shell's existing updater, main.js updDo, does that);
//   nothing new.
// The feed: every native pre-release 'native-app-<run>' carries the asset native-test-manifest.json (tools/native-lab/native_manifest.js,
// .github/workflows/native-app.yml); the branch 'native-feed' holds the newest one as native-test.json (the raw fallback). A release
// whose manifest is missing or incomplete reads "still being published", never an error. Every request has a 15 s time limit.
// Only Native Test builds are offered (kind 'native-test'), never the Developer Release's installer. Node built-ins and fetch only.
// Tests: AL_UPDATE_BASE=http://127.0.0.1:<port>/ serves releases.json, <tag>/native-test-manifest.json and native-feed/native-test.json.
'use strict';

const REPO = 'Audio-lab-DAW/Audio-Lab-Pro-Alpha';
const API = 'https://api.github.com/repos/' + REPO + '/releases?per_page=30';
const RAW = 'https://raw.githubusercontent.com/' + REPO + '/native-feed/native-test.json';
const MANIFEST = 'native-test-manifest.json';
const LIMIT_MS = 15000;
const HEX64 = /^[0-9a-f]{64}$/;

const cmpV = (a, b) => { const x = String(a || '').split('.').map((n) => parseInt(n, 10) || 0), y = String(b || '').split('.').map((n) => parseInt(n, 10) || 0); for (let i = 0; i < Math.max(x.length, y.length, 3); i++) { const d = (x[i] || 0) - (y[i] || 0); if (d) return d > 0 ? 1 : -1; } return 0; };
const base = () => process.env.AL_UPDATE_BASE || '';

async function get(url, ms, json) {
  const ac = new AbortController(); let tm = null;
  const limit = new Promise((_, rej) => { tm = setTimeout(() => { try { ac.abort(); } catch (e) { /* ignore */ } rej(Object.assign(new Error('no answer in time'), { timeout: true })); }, ms || LIMIT_MS); });
  try {
    const r = await Promise.race([limit, fetch(url, { headers: json ? { Accept: 'application/vnd.github+json' } : {}, cache: 'no-store', signal: ac.signal })]);
    if (r.status === 404) return null;
    if (!r.ok) throw new Error('HTTP ' + r.status);
    const t = await Promise.race([limit, r.text()]);
    return t;
  } finally { clearTimeout(tm); }
}

// a manifest the app can act on, or why not ('publishing')
function valid(m) {
  if (!m || typeof m !== 'object' || m.kind !== 'native-test') return false;
  if (!m.complete || !m.version || !m.engineVersion || !(+m.protocol > 0) || !m.shell || !m.url || !(+m.size > 0)) return false;
  if (!HEX64.test(String(m.sha256 || '').toLowerCase())) return false;
  try { const u = new URL(m.url); if (u.protocol !== 'https:' && !(base() && /^(127\.0\.0\.1|localhost)$/.test(u.hostname))) return false; } catch (e) { return false; }
  return true;
}
function clean(m, tag) {
  return { version: String(m.version), page: String(m.page || m.version), engine: String(m.engine || 'alengine ' + m.engineVersion), engineVersion: String(m.engineVersion),
    protocol: +m.protocol, shell: String(m.shell), tag: String(m.tag || tag || ''), build: +m.build || 0, file: String(m.file || ''), size: +m.size,
    sha256: String(m.sha256).toLowerCase(), url: String(m.url), notes: String(m.notes || '').slice(0, 400), released: String(m.released || '') };
}

// The newest Native Test build: { status: 'ok', build } | { status: 'publishing', tag } | { status: 'error', reason }
async function feed() {
  const B = base();
  let list = null, err = null;
  try { const t = await get(B ? B + 'releases.json' : API, LIMIT_MS, true); list = t ? JSON.parse(t) : null; } catch (e) { err = e; }
  if (Array.isArray(list)) {
    const rel = list.filter((r) => r && !r.draft && /^native-app-\d+$/.test(r.tag_name || ''))
      .sort((a, b) => (+b.tag_name.slice(11)) - (+a.tag_name.slice(11)))[0];
    if (!rel) return { status: 'none' };
    const a = (rel.assets || []).find((x) => x && x.name === MANIFEST);
    if (!a) return { status: 'publishing', tag: rel.tag_name };
    try {
      const t = await get(B ? B + rel.tag_name + '/' + MANIFEST : a.browser_download_url, LIMIT_MS, false);
      const m = t ? JSON.parse(t) : null;
      if (!valid(m)) return { status: 'publishing', tag: rel.tag_name };
      return { status: 'ok', build: clean(m, rel.tag_name), via: 'releases' };
    } catch (e) { if (e && e.timeout) return { status: 'error', reason: 'timeout' }; return { status: 'publishing', tag: rel.tag_name }; }
  }
  // the raw fallback (the releases list could not be read: rate limit, a proxy, GitHub down)
  try {
    const t = await get(B ? B + 'native-feed/native-test.json' : RAW + '?t=' + Date.now(), LIMIT_MS, false);
    const m = t ? JSON.parse(t) : null;
    if (m && valid(m)) return { status: 'ok', build: clean(m), via: 'raw' };
    if (m) return { status: 'publishing', tag: String(m.tag || '') };
    return { status: 'error', reason: err && err.timeout ? 'timeout' : 'unreachable' };
  } catch (e) { return { status: 'error', reason: (e && e.timeout) || (err && err.timeout) ? 'timeout' : 'unreachable' }; }
}

// What kind of update is it? installed = { page, engineVersion, protocol, shell }; build = the feed's build; page = the newest page
// the page updater offers ({ version, needsProtocol }) or null. Returns { kind: 'full' | 'page' | 'none', full, pageOnly, label, sub }.
function decide(installed, build, page) {
  const I = installed || {};
  // a full build is worth installing only when it brings a newer engine or app shell (a newer page alone comes with the page updater)
  const fullAny = !!build && (cmpV(build.engineVersion, I.engineVersion) > 0 || cmpV(build.shell, I.shell) > 0);
  // a newer page that needs a newer engine protocol than the installed one is offered only as part of a full update
  const pageNeedsEngine = !!page && ((+page.needsProtocol || 0) > (+I.protocol || 0) || (!!page.minShell && cmpV(page.minShell, I.shell) > 0));
  const pageOnly = !!page && cmpV(page.version, I.page) > 0 && !pageNeedsEngine;
  const kind = fullAny ? 'full' : pageOnly ? 'page' : 'none';
  let label = '', sub = '';
  if (kind === 'full') {
    label = 'FULL UPDATE: new native engine ' + build.engineVersion + ' + new app + new page; the app restarts and reinstalls itself';
    if (pageOnly) sub = 'A page-only update (' + page.version + ') is also there: it is smaller but does not bring the new engine.';
    else if (pageNeedsEngine) sub = 'The newer page (' + page.version + ') needs a newer engine or app than this one, so it comes only with the full update.';
  } else if (kind === 'page') label = 'PAGE UPDATE: only the page changes; your engine and app stay as they are';
  else if (pageNeedsEngine && !build) sub = 'A newer page needs a newer engine; the full update for it is still being published.';
  return { kind, full: fullAny, pageOnly, pageNeedsEngine, label, sub };
}

// the three lines of the update window and About: [label, installed, offered]
function lines(installed, build, page) {
  const I = installed || {};
  return [
    ['Page (index.html)', I.page || '?', build ? build.page : page ? page.version : ''],
    ['Engine (alengine)', (I.engineVersion ? I.engineVersion : '?') + (I.protocol ? ', protocol ' + I.protocol : ''), build ? build.engineVersion + ', protocol ' + build.protocol : ''],
    ['App shell', I.shell || '?', build ? build.shell : ''],
  ];
}

// the engine inside this app: Resources/bin/alengine-version.json, written when the app is packaged (make_native_test_pkg.js)
function engineInstalled() {
  const fs = require('fs'), path = require('path');
  for (const d of [process.resourcesPath && path.join(process.resourcesPath, 'bin'), path.join(__dirname, 'bin'), path.join(__dirname, '..', 'bin')]) {
    if (!d) continue;
    try { const j = JSON.parse(fs.readFileSync(path.join(d, 'alengine-version.json'), 'utf8')); if (j && j.engineVersion) return { engineVersion: String(j.engineVersion), protocol: +j.protocol || 0 }; } catch (e) { /* next */ }
  }
  return { engineVersion: '', protocol: 0 };
}
const isNativeTest = (name) => /Native Test/.test(String(name || ''));

// main.js: setup({ ipcMain, app, pageVersion: () => liveVer, name: () => relName() }). Only the Native Test app looks at the feed; the
// Developer Release answers { nativeTest: false } and keeps its own page and installer updates.
let last = null;
function setup(h) {
  h.ipcMain.handle('al:nu-check', async (e, o) => {
    const eng = engineInstalled();
    const installed = { page: String((h.pageVersion && h.pageVersion()) || h.app.getVersion()).replace(/\.0$/, ''), engineVersion: (o && o.engineVersion) || eng.engineVersion,
      protocol: +((o && o.protocol) || eng.protocol) || 0, shell: h.app.getVersion() };
    if (!isNativeTest(h.name ? h.name() : '')) return { nativeTest: false, installed, lines: lines(installed, null, null) };
    if (o && o.cached && last && Date.now() - last.at < 60000) return last;
    const f = await feed();
    const page = o && o.page && o.page.version ? { version: String(o.page.version), needsProtocol: +o.page.needsProtocol || 0, minShell: String(o.page.minShell || '') } : null;
    const build = f.status === 'ok' ? f.build : null;
    const d = decide(installed, build, page);
    last = { nativeTest: true, at: Date.now(), installed, feed: f, offered: build, decision: d, lines: lines(installed, build, page) };
    return last;
  });
}

module.exports = { feed, decide, lines, valid, cmpV, engineInstalled, setup, MANIFEST, LIMIT_MS };
