#!/usr/bin/env python3
"""Task FT-F32d (lane I2): a .dawproject the desktop app hands over (double-click, Open With, the Dock, the Open song dialog) opens as a
   new project through FT-F32b's import, by path (read in parts) and by bytes; a .421 still opens as a song.
   python3 tools/ui-tests/taskFT_F32d.py [index.html] [out dir]"""
import sys, os, re
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'taskFT_F25a.py'), encoding='utf-8').read()
head = src[:src.index('# for: task FT-F25a')]
exec(compile(head, 'taskFT_F25a_head', 'exec'))
# for: task FT-F32d
OUTD = sys.argv[2] if len(sys.argv) > 2 else '.'
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
m = open(os.path.join(ROOT, 'desktop', 'main.js'), encoding='utf-8').read()
ok(re.search(r"\(421\|audiolab\|dawproject\)\$/i\.test\(a\)", m) is not None, 'desktop: a .dawproject on the command line or from Open With is passed on')
ok("/\\.dawproject$/i.test(String(file))) pfFiles.grant(file)" in m, 'desktop: granted for this session only')
import json
J = json.load(open(os.path.join(ROOT, 'desktop', 'package.json'), encoding='utf-8'))
D = [d for d in J['build']['mac']['extendInfo']['CFBundleDocumentTypes'] if 'dawproject' in d.get('CFBundleTypeExtensions', [])]
ok(len(D) == 1 and D[0]['LSHandlerRank'] == 'Alternate', 'Mac: DAWproject listed for Open With, not taken over', D)
MK = r"""(async()=>{ensureCtx();const k=mkTrack('inst','pad','Path pad','#b583ff');k.clips.push(mkClip({start:0,len:4,name:'C',notes:[{p:60,s:0,l:1,v:.8}]}));
  S.tracks.push(k);changed(true);const B=await FT_HOOKS.dawproject.build();const blob=await FT_HOOKS.dawproject.pack(B);S.tracks.splice(S.tracks.indexOf(k),1);changed(true);
  window.__dpU=new Uint8Array(await blob.arrayBuffer());window.__reads=0;FTF32D.part=4096;
  window.audiolabDesktop=window.audiolabDesktop||{};window.__oldFiles=window.audiolabDesktop.files;
  window.audiolabDesktop.files={stat:async p=>({size:__dpU.length,mtime:Date.now(),name:'x'}),read:async(p,o,n)=>{__reads++;return __dpU.slice(o,o+n)}};
  return __dpU.length})()"""
def wait(R, c, ms=30000):
    import time; t = time.time()
    while time.time() - t < ms / 1000:
        if R(c): return True
        time.sleep(.25)
    return False
with sync_playwright() as p:
    b, pg, logs, R = boot(p, dsf=1.75)
    pg.set_viewport_size({'width': 2194, 'height': 1139}); pg.wait_for_timeout(500)
    ok(R("typeof FT_HOOKS.dawproject.openPath==='function'"), 'hook exists')
    size = R(MK); ok(size > 4096, 'a DAWproject file made', size)
    n0 = R("PJ.list.length"); p0 = R("PJ.cur")
    R("(()=>{window.__r1=audiolabHost.openPath('/Users/x/Music/Path test.dawproject','Path test.dawproject');return 1})()")
    wait(R, "PJ.list.length>%d" % n0); pg.wait_for_timeout(800)
    r = R("({n:PJ.list.length,cur:PJ.cur,names:S.tracks.map(t=>t.name),reads:__reads})")
    ok(r['n'] == n0 + 1 and r['cur'] != p0 and 'Path pad' in r['names'] and r['reads'] > 1, 'by path: read in parts, opens as a new project', r)
    ok(R("[...document.querySelectorAll('*')].some(e=>e.children.length<3&&/DAWproject opened/.test(e.textContent||''))"), 'the report dialog opens')
    pg.screenshot(path=os.path.join(OUTD, 'ftF32d_dark.png'))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    R("(()=>{window.__r2=audiolabHost.open('Bytes test.dawproject',__dpU.slice());return 1})()")
    wait(R, "PJ.list.length>%d" % (n0 + 1)); pg.wait_for_timeout(800)
    ok(R("PJ.list.length") == n0 + 2 and 'Path pad' in R("S.tracks.map(t=>t.name)"), 'by bytes: opens as a new project')
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    R("(()=>{window.audiolabDesktop.files=window.__oldFiles;return 1})()")
    # a .421 is still a song
    R("switchProject(" + json.dumps(p0) + ")"); pg.wait_for_timeout(600)
    R("(async()=>{const k=mkTrack('inst','pad','Song pad','#b583ff');S.tracks.push(k);changed(true);const{blob}=await pfPack(curP());window.__s421=blob;S.tracks.splice(S.tracks.indexOf(k),1);changed(true);return 1})()")
    wait(R, "!!window.__s421")
    n2 = R("PJ.list.length")
    R("(async()=>{const u=new Uint8Array(await __s421.arrayBuffer());await audiolabHost.open('Song test.421',u);return 1})()")
    wait(R, "PJ.list.length>%d" % n2, 20000); pg.wait_for_timeout(800)
    ok(R("PJ.list.length") == n2 + 1 and 'Song pad' in R("S.tracks.map(t=>t.name)"), 'a .421 still opens as a song')
    errs = [l for l in logs if 'F32' in str(l) or 'pageerror' in str(l)]
    ok(not errs, 'no errors logged', errs)
    b.close()
print('%d/%d' % (N[0] - len(FAIL), N[0]))
sys.exit(1 if FAIL else 0)
