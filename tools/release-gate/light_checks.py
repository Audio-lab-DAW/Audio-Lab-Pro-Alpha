#!/usr/bin/env python3
"""Light gate checks (task GT1): save and reopen, and export. Prints one 'PASS|FAIL name: detail' line per check, exit 0 when all pass.
  python3 tools/release-gate/light_checks.py INDEX_HTML [--only save,export]
save   the test song (tools/test-songs, opened by the app under automation) is packed to an .audiolab file, a second fresh app
       unpacks it, loads it and plays (renders) it: same tracks, sound present, no page errors.
export the test song's Kick and Bass render without silence, NaN or clipping, and a second render is byte-identical."""
import sys, os, json, base64, hashlib, tempfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'remake'))
from alab import AudioLab
idx = sys.argv[1]; only = (sys.argv[sys.argv.index('--only') + 1] if '--only' in sys.argv else 'save,export').split(',')
bad = []
def res(name, ok, detail):
    print(('PASS ' if ok else 'FAIL ') + name + ': ' + detail, flush=True)
    if not ok: bad.append(name)
def names(al): return json.loads(al.run("JSON.stringify(S.tracks.map(t=>t.name))"))
def stats(x): return (bool(np.isfinite(x).all()), float(np.abs(x).max()), float(np.sqrt(np.mean(x.astype(np.float64) ** 2))))
al = AudioLab(idx); al.start()
try:
    al.tracks = json.loads(al.run("JSON.stringify(Object.fromEntries(S.tracks.map(t=>[t.name,t.id])))"))
    nm = names(al)
    if 'export' in only:
        try:
            ok, det = True, []
            for t in [n for n in ('Kick', 'Bass') if n in al.tracks] or nm[:2]:
                x, sr = al.render(b0=64, b1=80, only=t); y, _ = al.render(b0=64, b1=80, only=t)
                fin, pk, rms = stats(x)
                same = hashlib.md5(x.tobytes()).digest() == hashlib.md5(y.tobytes()).digest()
                good = fin and rms > 1e-5 and pk <= 1.0 + 1e-6 and same
                det.append('%s peak %.3f rms %.4f%s' % (t, pk, rms, '' if good else ' BAD(' + ('NaN ' if not fin else '') + ('silent ' if rms <= 1e-5 else '') + ('clips ' if pk > 1 + 1e-6 else '') + ('repeat differs' if not same else '') + ')'))
                ok &= good
            res('g export without silence, NaN or clipping; repeat byte-identical', ok, '; '.join(det))
        except Exception as e: res('g export without silence, NaN or clipping; repeat byte-identical', False, 'error: %s' % str(e)[:300])
    if 'save' in only:
        try:
            p = al.save(os.path.join(tempfile.mkdtemp(), 'gate.audiolab')); size = os.path.getsize(p)
            b64 = base64.b64encode(open(p, 'rb').read()).decode()
            al.stop(); al = None   # one Playwright at a time
            al2 = AudioLab(idx); al2.start()
            try:
                # the app's own opener: unpackProject, then the project becomes the current one and plays
                al2.page.evaluate("b => { window.__gate = b }", b64)
                r = al2.run("(async()=>{const b=window.__gate,u=Uint8Array.from(atob(b),c=>c.charCodeAt(0));const J=await unpackProject(new File([u],'gate.audiolab'));S=J.project;return{n:S.tracks.length,names:S.tracks.map(t=>t.name)}})()")
                al2.tracks = json.loads(al2.run("JSON.stringify(Object.fromEntries(S.tracks.map(t=>[t.name,t.id])))"))
                t = [n for n in ('Kick', 'Bass') if n in al2.tracks] or list(al2.tracks)[:1]
                x, _ = al2.render(b0=64, b1=72, only=t[0]); fin, pk, rms = stats(x)
                ok = r['names'] == nm and fin and rms > 1e-5 and not al2.errors
                res('g save and reopen', ok, '%d bytes; %d tracks back%s; %s plays rms %.4f%s' % (size, r['n'], '' if r['names'] == nm else ' (names differ)', t[0], rms, '; page errors: ' + al2.errors[0] if al2.errors else ''))
            finally: al2.stop()
        except Exception as e: res('g save and reopen', False, 'error: %s' % str(e)[:300])
finally:
    if al:
        al.stop()
sys.exit(1 if bad else 0)
