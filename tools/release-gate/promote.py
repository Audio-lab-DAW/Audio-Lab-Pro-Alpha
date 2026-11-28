#!/usr/bin/env python3
"""Release gate, the decision and the promotion (task RG2).

  python3 tools/release-gate/promote.py --results DIR [--push] [--native BLOCK.json] [--no-promote] [--run-url URL] [--log-failure]
  python3 tools/release-gate/promote.py --native-only BLOCK.json [--push]

--results: every result.json under DIR (the parts of one gate run, gate.py --only/--scen/--shard) is merged. They must test the same
snapshot, and together cover every step: a, every UI shard, every smoke scenario, frame times, windows, export.
All passed (and not --no-promote):
  1. the release branch gets one new commit: index.html (exactly the tested file, the blob of the tested commit) and app-version.json
     (version, sha256, size, minShell, notes trimmed to the ten newest lines, native block kept, index, commit, promoted). Shells from
     task RG2 on read this.
  2. main: desktop/update-notes.txt trimmed to the ten newest lines; desktop/app-version.json gets the same manifest ONLY when main's
     index.html is still the tested file (then shells from before RG2, which can only download main's index.html, get it too).
Anything failed: nothing is promoted; with --log-failure a short 'task RG' entry naming the failing checks and the likely release is
added to docs/backlog-log.md on main, so the scheduling chat refires that lane.
Exit 0 when the merged run passed."""
import sys, os, json, subprocess, re, glob, time, tempfile, argparse, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
ap = argparse.ArgumentParser()
ap.add_argument('--results'); ap.add_argument('--push', action='store_true'); ap.add_argument('--native'); ap.add_argument('--native-only')
ap.add_argument('--no-promote', action='store_true'); ap.add_argument('--run-url', default=''); ap.add_argument('--log-failure', action='store_true')
ap.add_argument('--full', action='store_true', help='task GT1: the nightly run covers every step (the default is the light gate: lint, 3 smoke scenarios, windows, save and reopen, export)')
ap.add_argument('--shards', type=int, default=0, help='how many UI shards the run had (0: read from the results)')
A = ap.parse_args()
ID = ['-c', 'user.name=Audio-lab-DAW', '-c', 'user.email=360039460+Audio-lab-DAW@users.noreply.github.com']
LIGHTSCEN = ['none', 'keyboard', 'push1-loop']
ALLSCEN = 'real,none,keyboard,push1,push1-loop,push1-loop-on,iac-push,iac-push-short,loopback,loopback-maps,macnames,mackie-loop,mackie-loop-on,noise'.split(',')
def sh(cmd, cwd=REPO, check=False, inp=None, env=None):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, input=inp, env=env)
    if check and r.returncode: raise SystemExit('command failed: %s\n%s%s' % (' '.join(cmd), r.stdout[-1500:], r.stderr[-1500:]))
    return r
def git(*a, **k): return sh(['git'] + list(a), **k)
def fetch():
    git('fetch', '-q', 'origin', 'main')
    git('fetch', '-q', 'origin', '+refs/heads/release:refs/remotes/origin/release')
def rel_manifest():
    r = git('show', 'origin/release:app-version.json')
    try: return json.loads(r.stdout) if r.returncode == 0 else None
    except Exception: return None
def main_manifest():
    try: return json.loads(git('show', 'origin/main:desktop/app-version.json').stdout)
    except Exception: return {}

def commit_release(files, msg):
    """files: {path: blob id}. One commit on top of origin/release (or the first one), pushed with --push."""
    for i in range(5):
        fetch()
        parent = git('rev-parse', '-q', '--verify', 'origin/release').stdout.strip()
        base = {}
        if parent:
            for l in git('ls-tree', 'origin/release').stdout.splitlines():
                meta, name = l.split('\t', 1); base[name] = meta.split()[2]
        base.update(files)
        tree = git('mktree', inp=''.join('100644 blob %s\t%s\n' % (b, n) for n, b in sorted(base.items())), check=True).stdout.strip()
        c = git(*ID, 'commit-tree', tree, *(['-p', parent] if parent else []), '-m', msg, check=True).stdout.strip()
        if not A.push: print('release commit %s (not pushed)' % c[:10]); return c
        if git('push', '-q', 'origin', '%s:refs/heads/release' % c).returncode == 0: print('release branch: %s pushed' % c[:10]); return c
        time.sleep(5)
    raise SystemExit('could not push the release branch')
def blob(text): return git('hash-object', '-w', '--stdin', inp=text, check=True).stdout.strip()
README = """# AudioLab release channel (written only by the release gate)

Installed desktop apps from task RG2 on read `app-version.json` here and download the `index.html` it names from this branch;
its sha256 must match. Every commit is one promotion of a build that passed every check of tools/release-gate on main.
Do not push to this branch by hand. See docs/release-gate.md on main.
"""

def change_main(edit, msg):
    """One small commit on top of the newest main (edit(tree) changes files and returns the paths), pushed with --push."""
    d = tempfile.mkdtemp(prefix='gate-main-')
    try:
        for i in range(5):
            fetch(); git('worktree', 'prune')
            shutil.rmtree(d, ignore_errors=True); git('worktree', 'add', '-q', '--detach', d, 'origin/main', check=True)
            paths = edit(d)
            if not paths: return 'nothing'
            git('add', *paths, cwd=d)
            if git(*ID, 'commit', '-q', '-m', msg, cwd=d).returncode != 0: return 'nothing'
            if not A.push: return 'committed in %s' % d
            if git('push', '-q', 'origin', 'HEAD:main', cwd=d).returncode == 0: return 'pushed'
            git('worktree', 'remove', '--force', d); time.sleep(5)
        return 'push failed'
    finally:
        if A.push: git('worktree', 'remove', '--force', d); shutil.rmtree(d, ignore_errors=True)
def trim_notes(text): return '\n'.join([l for l in text.splitlines() if l.strip()][:10]) + '\n'   # the newest line is on top

# ---------- --native-only: offer a native build, the program version stays ----------
if A.native_only:
    block = json.load(open(A.native_only)); fetch()
    m = rel_manifest()
    if m:
        m['native'] = block
        commit_release({'app-version.json': blob(json.dumps(m, indent=2) + '\n')}, 'release gate: offer the native AudioLab %s (native block checked)' % block['version'])
    def ed(t):
        f = os.path.join(t, 'desktop', 'app-version.json'); j = json.load(open(f)); j['native'] = block
        open(f, 'w').write(json.dumps(j, indent=2) + '\n'); return ['desktop/app-version.json']
    print('main:', change_main(ed, 'release gate: offer the native AudioLab %s to Electron apps (native block checked)' % block['version']))
    sys.exit(0)

# ---------- merge the parts ----------
parts = [json.load(open(f)) for f in sorted(glob.glob(os.path.join(A.results, 'result.json')) + glob.glob(os.path.join(A.results, '*', 'result.json')))]
if not parts: raise SystemExit('no result.json under %s' % A.results)
steps, fail, problems, ui = {}, [], [], {}
commits = {p.get('commit') for p in parts}
if len(commits) != 1: problems.append('the parts tested different snapshots: ' + ', '.join(sorted(c[:10] for c in commits if c)))
P0 = parts[0]
for p in parts:
    for n, s in p['steps'].items():
        steps[n + ('' if n not in steps else ' [%s]' % p.get('label'))] = s
    fail += [f + ' [%s]' % p.get('label') for f in p['fail']]
    ui.update(p.get('ui') or {})
have = lambda pre: any(n.startswith(pre) for n in steps)
need = [('a lint', 'lint'), ('d windows', 'windows'), ('g save and reopen', 'save and reopen'), ('g export', 'export')] + ([('c frame times', 'frame times'), ('e Fractals', 'export levels')] if A.full else [])
for pre, what in need:
    if not have(pre): problems.append('the %s part gave no result' % what)
scen = set(s for p in parts for s in (p.get('scen') or []))
want = ALLSCEN if A.full else LIGHTSCEN
if set(want) - scen: problems.append('smoke scenarios without a result: ' + ', '.join(sorted(set(want) - scen)))
warns = [w + ' [%s]' % p.get('label') for p in parts for w in (p.get('warn') or [])]
for w in warns: print('WARNING ' + w)
if A.full:
    shards = {p['shard'] for p in parts if p.get('shard')}
    n = A.shards or max([int(s.split('/')[1]) for s in shards] or [0])
    if not n or shards != {'%d/%d' % (k, n) for k in range(1, n + 1)}: problems.append('UI test shards without a result: %d of %d came back' % (len(shards), n))
passed = not fail and not problems
VER, COMMIT, IDX, REFV, REFC = P0['version'], P0['commit'], P0['indexSha'], P0['ref'], P0['refCommit']
summary = {'passed': passed, 'version': VER, 'commit': COMMIT, 'indexSha': IDX, 'ref': REFV, 'fail': fail, 'problems': problems,
           'warnings': warns, 'steps': steps, 'run': A.run_url, 'finished': time.strftime('%Y-%m-%d %H:%M:%S UTC', time.gmtime())}
for k, s in sorted(steps.items()): print(('PASS ' if s['ok'] else 'FAIL ') + k + (': ' + s['detail'] if isinstance(s['detail'], str) else ''))
for p in problems: print('MISSING ' + p)

# ---------- passed: promote ----------
if passed and not A.no_promote:
    fetch()
    if git('cat-file', '-e', COMMIT).returncode: raise SystemExit('the tested commit %s is not in this clone' % COMMIT)
    rm = rel_manifest()
    if rm and rm.get('sha256') == IDX: print('v%s is already the release; nothing to promote' % VER); summary['promoted'] = 'already'
    else:
        d = tempfile.mkdtemp(prefix='gate-tested-'); shutil.rmtree(d); git('worktree', 'add', '-q', '--detach', d, COMMIT, check=True)
        try:
            nf = os.path.join(d, 'desktop', 'update-notes.txt')
            open(nf, 'w', encoding='utf-8').write(trim_notes(open(nf, encoding='utf-8').read()))
            native = json.load(open(A.native)) if A.native else ((rm or {}).get('native') or main_manifest().get('native'))
            env = dict(os.environ, AL_PROMOTE='1')
            if native:
                bf = os.path.join(d, '.native-block.json'); json.dump(native, open(bf, 'w')); env['AL_NATIVE_BLOCK'] = bf
            sh(['node', os.path.join('desktop', 'scripts', 'sync-app.js')], cwd=d, env=env, check=True)
            m = json.load(open(os.path.join(d, 'desktop', 'app-version.json')))
        finally:
            git('worktree', 'remove', '--force', d)
        if m['version'] != VER or m['sha256'] != IDX: raise SystemExit('the manifest does not name the tested file (%s %s)' % (m['version'], m['sha256'][:12]))
        m.update(index='index.html', commit=COMMIT, promoted=summary['finished'], gate=A.run_url)
        man = json.dumps(m, indent=2) + '\n'
        idx_blob = git('rev-parse', COMMIT + ':index.html', check=True).stdout.strip()
        commit_release({'index.html': idx_blob, 'app-version.json': blob(man), 'README.md': blob(README)},
                       'v%s promoted (light gate on %s: lint, start-up smoke test, windows, save and reopen, export)' % (VER, COMMIT[:10]))
        summary['promoted'] = VER
        def ed(t):
            out = []
            nf = os.path.join(t, 'desktop', 'update-notes.txt'); old = open(nf, encoding='utf-8').read()
            if trim_notes(old) != old: open(nf, 'w', encoding='utf-8').write(trim_notes(old)); out.append('desktop/update-notes.txt')
            if git('rev-parse', 'HEAD:index.html', cwd=t).stdout.strip() == idx_blob:   # main still has the tested file: old shells get it too
                open(os.path.join(t, 'desktop', 'app-version.json'), 'w').write(man); out.append('desktop/app-version.json'); summary['oldShells'] = True
            else: summary['oldShells'] = False
            return out
        summary['main'] = change_main(ed, 'release gate: v%s promoted on the release branch (notes trimmed; desktop/app-version.json only when main still has the tested index.html)' % VER)
        print('PROMOTED v%s on the release branch; older shells: %s; main: %s' % (VER, 'offered it too (main still has this index.html)' if summary.get('oldShells') else 'not offered (main has a newer index.html)', summary['main']))

# ---------- failed: a short entry for the scheduling chat ----------
def likely(names):
    """the release that most likely broke it: the newest release commit since the reference that names the test's task, else the range"""
    log = git('log', '--format=%h %s', '%s..%s' % (REFC, COMMIT), '--', 'index.html').stdout.splitlines()
    rels = [l for l in log if re.match(r'^\w+ v\d+\.\d+:', l)]
    out = []
    for t in names:
        m = re.match(r'^task([A-Z][A-Za-z0-9]*?)_([A-Za-z0-9]+)', t) or re.match(r'^task([A-Z]+)(\d\w*)', t)
        code = (m.group(1) + '-' + m.group(2)) if m else None
        hit = next((l for l in rels if code and re.search(r'(?<![\w-])%s(?!\w)' % re.escape(code), l, re.I)), None) if code else None
        if not hit:
            last = git('log', '-1', '--format=%h %s', COMMIT, '--', 'tools/ui-tests/' + t).stdout.strip()
            hit = 'the test was last changed by: ' + last[:110] if last else None
        out.append('%s: %s' % (t, (hit or 'not clear')[:140]))
    if not names:
        if rels: out.append('one of %d releases since v%s, newest %s, oldest %s' % (len(rels), REFV, rels[0][:90], rels[-1][:90]))
        else: out.append('no release since v%s' % REFV)
    return out
if not passed:
    print('NOT PROMOTED: ' + '; '.join(fail + problems))
    if A.log_failure:
        regress = sorted(k for k, v in ui.items() if 'tail' in v)   # gate.py keeps the tail only for a regression
        D = time.gmtime()
        lines = ['## %d %s %d, task RG: release gate on GitHub, v%s %s' % (D.tm_mday, time.strftime('%B', D), D.tm_year, VER, 'nightly full suite failed (a warning, nothing blocked)' if A.no_promote else 'not promoted'),
                 '- Snapshot %s (v%s) against v%s; run %s (logs in its artifacts).' % (COMMIT[:10], VER, REFV, A.run_url or 'local')]
        for f in fail:
            nm = re.sub(r' \[.*\]$', '', f); det = steps.get(nm, steps.get(f, {})).get('detail', '')
            lines.append('- Failed: %s: %s' % (f, str(det)[:300]))
        for p in problems: lines.append('- Harness: %s' % p)
        if fail: lines += ['- Likely: ' + x for x in likely(regress)] if regress else ['- Likely: ' + x for x in likely([])]
        lines.append('- Installed apps keep v%s. %s; the gate runs again by itself at the next slot.' % ((rel_manifest() or main_manifest()).get('version', '?'), 'The scheduling chat refires the lane named above' if fail else 'Only the gate itself failed: task RG looks at the run'))
        entry = '\n'.join(lines) + '\n'
        print(entry)
        def ed(t):
            f = os.path.join(t, 'docs', 'backlog-log.md'); s = open(f, encoding='utf-8').read()
            open(f, 'w', encoding='utf-8').write(s.rstrip('\n') + '\n\n' + entry); return ['docs/backlog-log.md']
        print('backlog-log:', change_main(ed, 'docs (task RG): release gate on GitHub, v%s not promoted (%s)' % (VER, ', '.join(re.sub(r' \[.*\]$', '', f).split(' (')[0] for f in fail)[:120] or 'harness')))
json.dump(summary, open(os.path.join(A.results, 'summary.json'), 'w'), indent=1)
sys.exit(0 if passed else 1)
