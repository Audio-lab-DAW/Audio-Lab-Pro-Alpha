#!/usr/bin/env python3
"""Task PF P7 (H37, project file v2): the song's picture in Finder and Explorer.
   The page: the two settings (Song icon in Finder, on a Mac; Also save the picture next to the song, on the desktop) are hidden in the browser,
   their values reach the desktop save (pfDeskWrite passes pfPicOpts()); the old Fractals .audiolab opens as before; a saved .421 starts with
   the pictures; a newer file is refused. Then tools/engine-lab/pf/p7_thumb_node.js checks the C walk the Explorer DLL uses, the app's own
   reader, the save that writes "<song>.png" after the swap (and not after a crash), and the 50-track song (measured in the cloud, not on the Mac).
   python3 tools/ui-tests/taskPF_P7.py [index.html] [fixture.421: also write the 50-track song for the thumbnail check workflow]"""
# for: task H37
import sys, os, json, base64, subprocess, tempfile
import sys as _ws_sys, os as _ws_os; _ws_sys.path.insert(0, _ws_os.path.join(_ws_os.path.dirname(_ws_os.path.abspath(__file__)), '../test-songs')); from alsong import alsong
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
F = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'index.html')
FIX = sys.argv[2] if len(sys.argv) > 2 and not os.path.isdir(sys.argv[2]) else None  # task QA 3: the gate's 2nd argument is its out dir
SRC = open(F, encoding='utf-8').read()
FAIL = []; N = [0]
def ok(c, m, d=''):
    N[0] += 1; print(('ok   ' if c else 'FAIL ') + m + (('   ' + str(d)[:300]) if d != '' else ''), flush=True)
    if not c: FAIL.append(m)
INIT = "if(!sessionStorage.getItem('c1i')){sessionStorage.setItem('c1i','1');localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1}))}"
B64 = "async blob=>{const u=new Uint8Array(await blob.arrayBuffer());let s='';for(let i=0;i<u.length;i+=32768)s+=String.fromCharCode.apply(null,u.subarray(i,i+32768));return btoa(s)}"
tmp = tempfile.mkdtemp(prefix='pf p7 ')
with sync_playwright() as p:
    b = p.chromium.launch(args=["--autoplay-policy=no-user-gesture-required", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--js-flags=--max-old-space-size=4096"])
    logs = []
    cx = b.new_context(viewport={'width': 1400, 'height': 900}); pg = cx.new_page()
    pg.on('pageerror', lambda e: logs.append('pageerror: ' + str(e)[:300]))
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(status=200, content_type='text/html', body=SRC) if r.request.url.endswith('.html') else r.fulfill(status=404, body='')))
    pg.add_init_script(INIT)
    pg.goto('https://app.test/index.html', timeout=120000); pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version", timeout=120000); pg.wait_for_timeout(2500)
    A = lambda c: pg.evaluate("async c=>{const f=AudioLab.run('(async()=>{'+c+'})()');return await f}", c)
    r = A("""const d=id=>{const e=$(id);return e?getComputedStyle(e).display:'missing'};return{fn:['pfPicOpts','pfP7UI','pfDeskWrite'].every(n=>eval('typeof '+n)==='function'),
      row:d('#pfFiconRow'),png:d('#pfPngNextRow'),hint:!!$('#pfPicHint'),o:pfPicOpts(),off:(UI.pfPics=false,pfPicOpts()),back:(delete UI.pfPics,!!pfPicOpts())}""")
    ok(r['fn'] and r['hint'], 'the P7 functions exist; the Project file page says the picture updates when you save', r)
    ok(r['row'] == 'none' and r['png'] == 'none', 'in the browser the Finder and .png settings are hidden', r)
    ok(r['o'] == {'finderIcon': 'auto', 'pngNext': False} and r['off'] is None and r['back'], 'defaults: Finder icon Automatic, no .png; nothing when the picture setting is off', r)
    # the desktop save receives the settings (a stand-in for the desktop bridge: platform darwin)
    r = A("""const got=[];window.audiolabDesktop={isDesktop:true,platform:'darwin',files:{saveBegin:async()=>'t1',saveWrite:async()=>0,saveAbort:async()=>{},saveCommit:async(t,o)=>{got.push(o);return{ok:true}}}};
      pfP7UI();const vis=[getComputedStyle($('#pfFiconRow')).display,getComputedStyle($('#pfPngNextRow')).display];
      $('#pfFicon').value='on';$('#pfFicon').dispatchEvent(new Event('change'));$('#pfPngNext').checked=true;$('#pfPngNext').dispatchEvent(new Event('change'));
      await pfDeskWrite(window.audiolabDesktop.files,'/x/Song.421',new Blob([new Uint8Array(10)]),'fid');saveUINow();const saved=JSON.parse(localStorage.getItem('audiolab-ui')||'{}');
      window.audiolabDesktop.platform='win32';pfP7UI();const win=[getComputedStyle($('#pfFiconRow')).display,getComputedStyle($('#pfPngNextRow')).display];
      delete window.audiolabDesktop;delete UI.pfFicon;delete UI.pfPngNext;saveUINow();pfP7UI();return{vis,win,got,saved:{f:saved.pfFicon,n:saved.pfPngNext}}""")
    ok(r['vis'] == ['block', 'block'] or ('none' not in r['vis']), 'on a Mac both settings show', r['vis'])
    ok(r['win'][0] == 'none' and r['win'][1] != 'none', 'on Windows only the .png setting shows (Explorer uses the thumbnail DLL)', r['win'])
    ok(r['got'] and r['got'][0].get('pics') == {'finderIcon': 'on', 'pngNext': True} and r['got'][0].get('fileId') == 'fid' and r['saved'] == {'f': 'on', 'n': True}, 'the chosen settings are kept and handed to the desktop save', r)
    # the old Fractals opens as before; its .421 starts with the pictures; the 50-track song; a newer file is refused
    r = A("""const f=await fetch('tools/test-songs/Fractals_remake.audiolab');await openProjectBlob(new File([await f.blob()],'Fractals_remake.audiolab'));await new Promise(r=>setTimeout(r,2500));
      const tr=S.tracks.length;S.info={title:'Fractals (remake)',key:'F# minor'};const{blob}=await pfPack(curP(),{noHist:true});
      const T=[];for(let k=0;k<50;k++){const notes=[];for(let j=0;j<240;j++)notes.push({p:36+(j*7+k)%48,s:j*0.25,l:0.25,v:0.8});T.push({id:'t'+k,name:'Track '+(k+1),color:'hsl('+(k*37%360)+',60%,55%)',vol:0.8,clips:[{id:'c'+k,start:k%8,len:56+k%9,notes}]})}
      const PS={...JSON.parse(JSON.stringify(S)),tracks:T,info:{title:'Big 50',key:'A minor'}},p={id:'pf50',name:'Big 50',S:PS,view:null,undo:[],redo:[]};PJ.list.push(p);
      const t=performance.now();const big=(await pfPack(p,{noHist:true})).blob;const ms=Math.round(performance.now()-t);PJ.list=PJ.list.filter(q=>q!==p);
      const W=pfZipW();await W.add('mimetype',pfTe.encode(PF_MIME));await W.add('manifest.json',pfTe.encode(JSON.stringify({format:'fortuan-song',formatVersion:3,minReader:3,songSchema:1,root:{m:'x',t:[]}})));
      let msg='';try{await pfUnpack(pfSrcBlob(W.finish()),{})}catch(e){msg=e.pfMsg||''}
      const b64=@B64@;return{tr,song:await b64(blob),big:await b64(big),ms,msg,old:await b64(await (await fetch('tools/test-songs/Fractals_remake.audiolab')).blob())}""".replace('@B64@', B64))
    ok(r['tr'] > 0, 'the old Fractals .audiolab still opens', r['tr'])
    ok(r['msg'].startswith('This song was saved by a newer Fortuan'), 'a file from a newer version is still refused with the clear sentence', r['msg'])
    paths = {}
    for k in ('song', 'big', 'old'):
        paths[k] = os.path.join(tmp, {'song': 'Fractals.421', 'big': 'Big 50.421', 'old': 'Fractals_remake.audiolab'}[k]); open(paths[k], 'wb').write(base64.b64decode(r[k]))
    print(f"   Fractals.421 {os.path.getsize(paths['song'])} bytes, Big 50.421 {os.path.getsize(paths['big'])} bytes, saved in {r['ms']} ms", flush=True)
    if FIX: open(FIX, 'wb').write(base64.b64decode(r['big']))
    ok(not logs, 'no page errors', logs[:3])
    b.close()
nd = subprocess.run(['node', os.path.join(ROOT, 'tools/engine-lab/pf/p7_thumb_node.js'), paths['song'], paths['big'], paths['old']], capture_output=True, text=True, timeout=300)
print(nd.stdout.rstrip()); ok(nd.returncode == 0, 'p7_thumb_node.js: the C walk, the app reader, the save with the picture, the packaging', (nd.stderr or '')[-300:])
print(f"\n{N[0] - len(FAIL)}/{N[0]} passed"); sys.exit(1 if FAIL else 0)
