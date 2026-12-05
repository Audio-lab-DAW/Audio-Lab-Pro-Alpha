// for: task RN
/* Task RN step 1 (5 Dec 2026): link safety for the rename of the repository to Audio-lab-DAW/Fortuan421.
   The updaters try the new name first and fall back to the old one (the new name answers 404 until the user renames it).
   Plain node, no window:   node tools/ui-tests/taskRN_links_electron.js
   Checks: desktop/native-update.js feed() with fetch faked (new name 404 -> old name answers; new name answers -> the old one is never
   asked; both down -> the raw feed of the new then the old name), desktop/main.js's page-update URLs (new name first, both API and raw,
   then the old), the page's rnUrls/rnGetAny (index.html), and the mac job's lock in native-app.yml (repository id, not the name). */
'use strict';
const fs = require('fs'), path = require('path');
const ROOT = path.join(__dirname, '..', '..');
const fail = []; const ok = (c, m) => { console.log((c ? 'ok   ' : 'FAIL ') + m); if (!c) fail.push(m); };
const NEW = 'Audio-lab-DAW/Fortuan421', OLD = 'Audio-lab-DAW/Audio-Lab-Pro-Alpha';
const sha = 'a'.repeat(64);
const man = (tag) => ({ kind: 'native-test', name: 'x', version: '0.700', page: '0.700', engine: 'alengine 0.60', engineVersion: '0.60', protocol: 9, shell: '0.700.0', tag, build: 99, file: 'x.zip', size: 10, sha256: sha, url: 'https://github.com/' + OLD + '/releases/download/' + tag + '/x.zip', complete: true });
function fakeFetch(answer) {
  const asked = [];
  global.fetch = async (url) => {
    asked.push(String(url));
    const r = answer(String(url));
    if (r instanceof Error) throw r;
    if (r == null) return { ok: false, status: 404, text: async () => 'Not Found' };
    return { ok: true, status: 200, text: async () => (typeof r === 'string' ? r : JSON.stringify(r)) };
  };
  return asked;
}
(async () => {
  delete process.env.AL_UPDATE_BASE;
  const NU = require(path.join(ROOT, 'desktop', 'native-update.js'));
  ok(Array.isArray(NU.REPOS) && NU.REPOS[0] === NEW && NU.REPOS.includes(OLD), 'native-update.js: the new name first, the old one after it (' + (NU.REPOS || []).join(', ') + ')');
  const rel = [{ tag_name: 'native-app-99', draft: false, assets: [{ name: NU.MANIFEST, browser_download_url: 'https://github.com/' + OLD + '/releases/download/native-app-99/' + NU.MANIFEST }] }];
  // 1. before the rename: the new name 404s, the old one answers
  let asked = fakeFetch((u) => (u.includes('/repos/' + NEW + '/') ? null : u.includes('/repos/' + OLD + '/releases') ? rel : u.endsWith('/' + NU.MANIFEST) ? man('native-app-99') : null));
  let r = await NU.feed();
  ok(r.status === 'ok' && r.build.tag === 'native-app-99', 'before the rename: the feed falls back to the old name and finds the build (' + r.status + ')');
  ok(asked[0].includes('/repos/' + NEW + '/releases') && asked.some((u) => u.includes('/repos/' + OLD + '/releases')), 'before the rename: the new name was asked first, then the old one');
  // 2. after the rename: the new name answers, the old one is never asked
  asked = fakeFetch((u) => (u.includes('/repos/' + NEW + '/releases') ? rel : u.endsWith('/' + NU.MANIFEST) ? man('native-app-99') : null));
  r = await NU.feed();
  ok(r.status === 'ok' && !asked.some((u) => u.includes(OLD + '/releases?')), 'after the rename: the new name answers and the old one is not asked');
  // 3. the releases API is down for both: the raw feed, new name first
  asked = fakeFetch((u) => (u.includes('api.github.com') ? new Error('HTTP 503') : u.includes('raw.githubusercontent.com/' + OLD + '/native-feed/') ? man('native-app-98') : null));
  r = await NU.feed();
  const raws = asked.filter((u) => u.includes('raw.githubusercontent.com'));
  ok(r.status === 'ok' && r.via === 'raw' && raws[0].includes(NEW) && raws.some((u) => u.includes(OLD)), 'API down: the raw feed of the new name, then the old one (' + r.status + ' via ' + r.via + ')');
  // 4. the shell's page updater (main.js): every file is tried at the new name (API, raw), then the old one
  const M = fs.readFileSync(path.join(ROOT, 'desktop', 'main.js'), 'utf8');
  const rep = /const RN_REPOS = (\[[^\]]+\]);/.exec(M), tr = /const updTries = (\(file, ref\) => \{[^\n]+\});/.exec(M);
  ok(!!rep && !!tr, 'main.js has RN_REPOS and updTries');
  if (rep && tr) {
    const RN_REPOS = eval(rep[1]); const updTries = eval(tr[1]); const t = updTries('app-version.json', 'release').map((x) => x[0]);
    ok(t[0].startsWith('https://api.github.com/repos/' + NEW + '/contents/app-version.json?ref=release') && t[1].startsWith('https://raw.githubusercontent.com/' + NEW + '/release/app-version.json'), 'main.js: the new name first (API, then raw)');
    ok(t.some((u) => u.includes('/repos/' + OLD + '/contents/')) && t.some((u) => u.includes('raw.githubusercontent.com/' + OLD + '/')), 'main.js: then the old name (API and raw)');
  }
  ok(!/Audio-Lab-Beta/.test(M), 'main.js names Audio-Lab-Beta nowhere any more');
  // 5. the page (index.html): rnUrls gives the new name first, then the old ones
  const H = fs.readFileSync(path.join(ROOT, 'index.html'), 'utf8');
  const a = H.indexOf('const RN_REPOS='), b = H.indexOf('/* ===== end task RN ===== */');
  ok(a > 0 && b > a, 'index.html has the task RN block');
  if (a > 0) {
    const L = H.slice(a, H.indexOf('\n', H.indexOf('function rnUrls', a)));
    const f = new Function(L + '\nreturn rnUrls;')();
    const u = f('https://raw.githubusercontent.com/Audio-lab-DAW/Fortuan421/main/desktop/app-version.json');
    ok(u[0].includes('/Fortuan421/') && u[1].includes('/Audio-Lab-Pro-Alpha/'), 'the page: Fortuan421 first, then Audio-Lab-Pro-Alpha');
  }
  ok(/rnGetAny\(UPDU\.man/.test(H), "the page's own update check goes through rnGetAny");
  // 6. the self-hosted Mac job's lock compares ids, which survive a rename
  const W = fs.readFileSync(path.join(ROOT, '.github', 'workflows', 'native-app.yml'), 'utf8');
  ok(/github\.repository_id == '1468147080'/.test(W) && /github\.repository_owner_id == '360039460'/.test(W), 'native-app.yml: the Mac job is locked to the repository id and the owner id');
  console.log(fail.length ? '\n' + fail.length + ' FAILED' : '\nall passed');
  process.exit(fail.length ? 1 : 0);
})().catch((e) => { console.error(e); process.exit(1); });
