"""The page's side of the bridge (task NB, N2c): the real page builds the scene of the Fractals song (nbScene() in
index.html, native/bridge/page-nb.js), the shell's writer (desktop/native-engine.js writeProject) puts it and its audio
clips on disk, and the engine (alengine, null device) loads and plays it. 'Does it work' checks (streamline N5).
    python3 tools/native-lab/nb_scene_check.py build/alengine [outdir]
"""
import base64, json, os, subprocess, sys, tempfile, threading, time
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'test-songs')); from alsong import alsong  # noqa: E402
exe = os.path.abspath(sys.argv[1]); out = os.path.abspath(sys.argv[2] if len(sys.argv) > 2 else tempfile.mkdtemp()); os.makedirs(out, exist_ok=True)
results = []
def check(ok, what, extra=None):
    results.append(bool(ok)); print(("ok   " if ok else "FAIL ") + what + ("" if extra is None else "  " + json.dumps(extra)[:600]), flush=True)

def serve(route):
    p = route.request.url.split('https://app.test/', 1)[1].split('?')[0] or 'index.html'; f = os.path.join(ROOT, p)
    if p.endswith('coi-serviceworker.js') or not os.path.isfile(f): return route.fulfill(status=404, body=b'')
    route.fulfill(status=200, body=open(f, 'rb').read(), content_type='text/html' if f.endswith('.html') else 'application/octet-stream')
JS = """()=>{const r=nbScene();const b64=a=>{const u=new Uint8Array(a.buffer,a.byteOffset,a.byteLength);let s='';for(let i=0;i<u.length;i+=32768)s+=String.fromCharCode.apply(null,u.subarray(i,i+32768));return btoa(s)};
 return {scene:r.scene,bufs:r.bufs.map(b=>({key:b.key,sr:b.sr,ch:b.ch.map(b64)}))}}"""
with sync_playwright() as p:
    b = p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']); pg = b.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:300])); pg.route('https://app.test/**', alsong(serve))
    pg.add_init_script("localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1}))")
    pg.goto('https://app.test/index.html'); pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version", timeout=90000); pg.wait_for_timeout(2000)
    pg.evaluate("()=>AudioLab.run('openDemoFractals()')")
    pg.wait_for_function("()=>AudioLab.run('S.tracks.length>10&&S.tracks.every(t=>(t.clips||[]).every(c=>c.notes||BUFS.has(c.buf)))')", timeout=180000); pg.wait_for_timeout(3000)
    check(pg.evaluate("()=>typeof nbScene==='function'&&typeof nbToggle==='function'"), "the page has the bridge (nbScene, nbToggle)")
    d = pg.evaluate(JS); b.close()
check(not errs, "no page errors", errs[:3])
sc = d['scene']; n = sc['nodes']
check(len(n) > 10 and any(x.get('inst') for x in n) and sum(len(x.get('aclips', [])) for x in n) > 0, "the scene has the song's tracks, instruments and audio clips",
      {"nodes": len(n), "instruments": sum(1 for x in n if x.get('inst')), "audioClips": sum(len(x.get('aclips', [])) for x in n), "buffers": len(d['bufs'])})
j = os.path.join(out, 'page_scene.json'); json.dump(d, open(j, 'w'))
node = ("const W=require(process.argv[1]),d=require(process.argv[2]);const bufs=d.bufs.map(b=>({key:b.key,sr:b.sr,ch:b.ch.map(x=>{const u=Buffer.from(x,'base64');return new Float32Array(u.buffer,u.byteOffset,u.length/4)})}));"
        "console.log(W.writeProject(d.scene,bufs,new Set()))")
r = subprocess.run(['node', '-e', node, os.path.join(ROOT, 'desktop', 'native-engine.js'), j], capture_output=True, text=True)
check(r.returncode == 0, "the shell writes the project for the engine", r.stderr[-400:] or None)
sp = r.stdout.strip()
e = subprocess.Popen([exe], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, bufsize=1)
ans = []; cv = threading.Condition()
def rd():
    for line in e.stdout:
        try: m = json.loads(line)
        except Exception: continue
        if 're' in m:
            with cv: ans.append(m); cv.notify_all()
threading.Thread(target=rd, daemon=True).start()
def cmd(**o):
    with cv: k = len(ans)
    e.stdin.write(json.dumps(o) + "\n"); e.stdin.flush(); t = time.time() + 60
    with cv:
        while time.time() < t:
            for a in ans[k:]:
                if a.get('re') == o['cmd']: return a
            cv.wait(1)
    return {"ok": False, "error": "no answer"}
cmd(cmd="open", rate=48000, buffer=256)
pr = cmd(cmd="project", path=sp)
check(pr.get("ok"), "the engine loads the Fractals song", {k: pr.get(k) for k in ("nodes", "devices", "instruments", "audioClips", "loadMs", "skipped", "error")})
cmd(cmd="play", beat=32); time.sleep(6)
st = cmd(cmd="status")
check(st.get("playing") and st.get("peak", 0) > 0.05, "it plays: sound reaches the device", {"beat": st.get("beat"), "peak": st.get("peak")})
check(st.get("protect", {}).get("nonFinite", 1) == 0 and st.get("renderWorstMicroseconds", 1e9) < 5333 * 4, "no NaN; a callback's worst render time", {"nonFinite": st.get("protect", {}).get("nonFinite"), "avgUs": st.get("renderAvgMicroseconds"), "worstUs": st.get("renderWorstMicroseconds"), "overloads": st.get("overloads")})
cmd(cmd="stop"); cmd(cmd="quit"); e.wait(5)
print(json.dumps({"passed": sum(results), "of": len(results)}))
sys.exit(0 if all(results) else 1)
