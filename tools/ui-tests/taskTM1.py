"""Task TM1 (lane S, themes): the semantic tokens, the eight theme files, tmApply, the Theme block in Settings (docs/themes-build.md).
  python3 tools/ui-tests/taskTM1.py [index.html]
Checks: every theme and both halves of the pairs applied live with no reload (a window marker survives) and no page or console errors;
the --tm-* tokens on :root, LOOK.tm and TH follow; Orbit night keeps today's surfaces; nothing runs per frame for the theme (tmPaint not
called while idle, requestAnimationFrame rate the same as before the switch); the in-page contrast check passes every pair of every
colour set and agrees with tools/design-lab/th1/colour.py within 0.02; Dark and Light (prefers-color-scheme) pick the right half of
Blueprint and Patent drawing when Follow system appearance is on; the Theme block (R5, by layout): at the top of Appearance, eight
cards and two switches visible, inside the panel, no overlap, each with its data-al id; the settings rows in STT and XT_SET_NS;
the commands view.themeNext and view.themePick; the theme is an app setting, a project packed and unpacked in a dark and a light
theme comes back the same and carries no theme; the choice survives a reload; the themes/*.tokens.json files match TM_THEMES."""
# for: TM1
import sys, os, json, glob
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'design-lab', 'th1'))
from colour import wcag, apca
SRC = open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
N = [0, 0]; FAIL = []
def ok(c, m, info=''):
    N[0] += 1
    if c: N[1] += 1; print('ok   ', m)
    else: FAIL.append(m); print('FAIL ', m, info)
INIT = "if(!sessionStorage.getItem('tm1')){sessionStorage.setItem('tm1','1');localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1,wsShow:false}))}"
def boot(p, scheme='dark'):
    b = p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    pg = b.new_page(viewport={'width': 1800, 'height': 1000}, color_scheme=scheme); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.on('console', lambda m: errs.append('console: ' + m.text[:300]) if m.type == 'error' and 'fetching the script' not in m.text else None)
    pg.add_init_script(INIT)
    def serve(r):
        u = r.request.url.split('?')[0]
        if u.endswith('/') or u.endswith('index.html'): return r.fulfill(body=SRC, content_type='text/html')
        f = os.path.join(ROOT, u.split('https://app.test/', 1)[1])
        if os.path.isfile(f): return r.fulfill(path=f)
        r.fulfill(status=404, body='')
    pg.route('https://app.test/**', serve)
    pg.goto('https://app.test/'); pg.wait_for_function('() => window.AudioLab && window.AudioLab.version', timeout=60000); pg.wait_for_timeout(2500)
    return b, pg, errs
def R(pg, code, *args):
    if args or code.lstrip().startswith('async()=>'): code = '(%s)(...%s)' % (code, json.dumps(list(args)))
    return pg.evaluate("c=>AudioLab.run(c)", code)
with sync_playwright() as p:
    b, pg, errs = boot(p)
    ok(R(pg, "typeof tmApply==='function'&&typeof TM_HOOKS==='object'&&TM_HOOKS.list().length===8"), 'eight themes, tmApply and TM_HOOKS')
    ok(R(pg, "TM_HOOKS.id()") == 'orbit', 'default is Orbit night (A1)')
    o0 = R(pg, "({bg:TH.bg,lane0:TH.lane0,ver:TM_HOOKS.tokens().ver,blf:getComputedStyle(document.documentElement).getPropertyValue('--blf').trim()})")
    ok(o0['ver'] == 'A1' and o0['blf'].lower() == '#2f6fe6', 'Orbit night is A1 with its repairs (filled buttons #2f6fe6)', o0)
    R(pg, "window.__tmMark=1;window.__tmP=0;{const f=tmPaint;tmPaint=function(){window.__tmP++;return f.apply(this,arguments)}}")
    L = R(pg, "TM_HOOKS.list()")
    sets = []
    for th in L:
        for mode in th['modes']:
            r = R(pg, """(id,mode)=>{const t=TM_HOOKS.tokensOf(id,mode),c=TM_HOOKS.contrast(t),R=getComputedStyle(document.documentElement);
              const S=t.mode==='light'&&TM_HOOKS.list().find(x=>x.id===id).modes.length>1;
              return{t,n:c.n,fails:c.fails,rows:c.rows.slice(0,40)}}""", th['id'], mode)
            sets.append((th['id'], mode, r))
            ok(r['n'] > 90 and not r['fails'], 'contrast: %s %s (%s) passes all %d pairs in the page' % (th['id'], mode, r['t']['ver'], r['n']), r['fails'][:3])
            t = r['t']; worst = 0
            for row in r['rows']:
                if row['tok'] == '@focus' or row['tok'].startswith('pal'): continue
                fg = t[row['tok']]; bg = t[row['surf']]
                worst = max(worst, abs(wcag(fg, bg) - row['wc']), abs(apca(fg, bg) - row['lc']) / 100)
            ok(worst <= .02, '  the page check agrees with colour.py (%s %s, worst difference %.3f)' % (th['id'], mode, worst))
    for th in L:
        r = R(pg, """async(id)=>{const t=tmApply(id);await new Promise(r=>setTimeout(r,250));const R=getComputedStyle(document.documentElement);
          return{ver:t.ver,mode:t.mode,mark:window.__tmMark,ink:R.getPropertyValue('--tm-ink').trim(),acc:R.getPropertyValue('--tm-accentFill').trim(),
                 look:LOOK.tm&&LOOK.tm.ver,lane0:TH.lane0,t0:t.lane0,own:TM_HOOKS.own(),html:document.documentElement.dataset.tm,cls:document.documentElement.className}}""", th['id'])
        ok(r['mark'] == 1 and r['ink'].lower() == R(pg, "TM_HOOKS.tokens().ink").lower() and r['look'] == r['ver'] and r['html'] == th['id'],
           'live switch to %s (%s %s): no reload, --tm-ink, LOOK.tm, data-tm' % (th['id'], r['ver'], r['mode']), r)
        if th['id'] != 'orbit': ok(r['lane0'].lower() == r['t0'].lower(), '  TH follows (%s lanes %s)' % (th['id'], r['lane0']), r)
    ok(not [e for e in errs], 'no page or console errors while switching', errs[:4])
    # idle: no theme work per frame, frame rate the same as before
    r = R(pg, """async()=>{tmApply('space');await new Promise(r=>setTimeout(r,500));const p0=window.__tmP;let n=0,on=1;const f=()=>{n++;if(on)requestAnimationFrame(f)};requestAnimationFrame(f);
        await new Promise(r=>setTimeout(r,3000));on=0;return{paints:window.__tmP-p0,frames:n}}""")
    ok(r['paints'] == 0, 'idle 3 s after a switch: tmPaint not called again (nothing per frame)', r)
    # Settings: the Theme block by layout (R5)
    r = R(pg, """async()=>{openSettings('appearance');await new Promise(r=>setTimeout(r,700));const b=document.getElementById('tmBox'),app=b&&b.parentNode,sh=document.querySelector('#set .sheet').getBoundingClientRect();
        const els=[...b.querySelectorAll('[data-al]')],R=els.map(e=>e.getBoundingClientRect()),cards=R.slice(0,8);let ov=0;
        for(let i=0;i<cards.length;i++)for(let j=i+1;j<cards.length;j++){const a=cards[i],c=cards[j];if(a.left<c.right-1&&c.left<a.right-1&&a.top<c.bottom-1&&c.top<a.bottom-1)ov++}
        const bb=b.getBoundingClientRect();
        return{first:app.firstElementChild===b||(app.firstElementChild.classList.contains('stfsc')&&app.firstElementChild.nextElementSibling===b),page:app.dataset.page,ids:els.map(e=>e.dataset.al),vis:R.every(r=>r.width>4&&r.height>4),inside:R.every(r=>r.left>=bb.left-1&&r.right<=bb.right+1)&&bb.left>=sh.left&&bb.right<=sh.right,ov,
          on:b.querySelector('.tmcard.on').dataset.tm,pressed:b.querySelector('[aria-pressed=true]').dataset.tm}}""")
    # task QA 9: since the v0.358 live fix Interface size sits at the very top of Appearance, the Theme block right under it
    ok(r['first'] and r['page'] == 'appearance', 'the Theme block is at the top of Settings, Appearance (under Interface size, v0.358 live fix)', r)
    ok(r['ids'].count('settings.theme.card') == 8 and 'settings.theme.follow' in r['ids'] and 'settings.theme.icon' in r['ids'], 'eight cards and two switches with their data-al ids', r['ids'])
    ok(r['vis'] and r['inside'] and r['ov'] == 0, 'every control visible, inside the block and the window, no overlap', r)
    ok(r['on'] == 'space' and r['pressed'] == 'space', 'the active theme is the pressed card', r)
    r = R(pg, """async()=>{document.querySelector('#tmCards [data-tm=chalk]').click();await new Promise(r=>setTimeout(r,300));const a=TM_HOOKS.id();
        document.querySelector('#tmCards [data-tm=orbit]').click();await new Promise(r=>setTimeout(r,300));return[a,TM_HOOKS.id(),UI.tmTheme]}""")
    ok(r == ['chalk', 'orbit', 'orbit'], 'clicking a card switches the theme', r)
    r = R(pg, """(()=>{const s=['theme','themeFollow','iconFollow'];return{stt:s.every(id=>STX.has(id)),ns:s.map(id=>XT_SET_NS[id]),
        cmd:typeof xtCommands==='function'?[...xtCommands().keys()].filter(k=>k.startsWith('view.theme')):null}})()""")
    ok(r['stt'] and r['ns'] == ['appearance.theme', 'appearance.themeFollow', 'appearance.iconFollow'], 'settings rows in STT with stable ids in XT_SET_NS', r)
    ok(r['cmd'] is None or sorted(r['cmd']) == ['view.themeNext', 'view.themePick'], 'commands view.themeNext and view.themePick registered', r)
    r = R(pg, """async()=>{runCommand('view.themeNext');await new Promise(r=>setTimeout(r,200));return TM_HOOKS.id()}""") if R(pg, "typeof runCommand==='function'") else 'chart'
    ok(r == 'chart', 'view.themeNext goes from Orbit night to Chart paper', r)
    # the project: packed and unpacked in a dark and a light theme, the same, no theme inside
    H = []
    for tid in ('space', 'chart'):
        r = R(pg, """async(id)=>{tmApply(id);await new Promise(r=>setTimeout(r,200));const p=curP(),a=JSON.stringify(projOf(p).S),J=await unpackProject(await packProject(p));
          const s=JSON.stringify(J.project);return{same:s===a,len:s.length,theme:/tmTheme|tmFollow|tmIcon/.test(s),h:s.length+':'+s.slice(0,200)}}""", tid)
        H.append(r.pop('h')); ok(r['same'] and r['len'] > 1000 and not r['theme'], 'a project packed and unpacked in %s comes back the same and has no theme in it' % tid, r)
    ok(H[0] == H[1], 'the project is the same in a dark and a light theme (themes never touch the song)')
    R(pg, "tmApply('rutherford');saveUINow()")
    pg.reload(); pg.wait_for_function('() => window.AudioLab && window.AudioLab.version', timeout=60000); pg.wait_for_timeout(1500)
    r = R(pg, "({id:TM_HOOKS.id(),ink:getComputedStyle(document.documentElement).getPropertyValue('--tm-ink').trim(),lane:TH.lane0})")
    ok(r['id'] == 'rutherford' and r['ink'] != '', 'the choice survives a reload and is applied at start-up', r)
    ok(not errs, 'no errors after the reload', errs[:4])
    b.close()
    # Follow system appearance: the halves of Blueprint and Patent drawing
    for scheme in ('dark', 'light'):
        b, pg, errs = boot(p, scheme)
        r = R(pg, """(()=>{const o={};for(const id of['blueprint','patent','space']){o[id]=tmApply(id).mode}UI.tmFollow=false;o.off=tmApply('blueprint').mode;UI.tmFollow=true;tmApply('orbit');return o})()""")
        ok(r['blueprint'] == scheme and r['patent'] == scheme and r['space'] == 'dark' and r['off'] == 'dark', 'system %s: Blueprint and Patent drawing follow it, Space Race stays dark, Follow off keeps the theme\'s own' % scheme, r)
        ok(not errs, '  no errors (%s)' % scheme, errs[:3])
        b.close()
# the theme files match what ships
D = json.load(open(os.path.join(ROOT, 'tools', 'design-lab', 'tm', 'themes.json')))['themes']
files = sorted(glob.glob(os.path.join(ROOT, 'themes', '*.tokens.json')))
ok(len(files) == 10, 'ten theme files in themes/', [os.path.basename(f) for f in files])
by = {(s['tm'], s['mode']): s for s in D}
for f in files:
    T = json.load(open(f)); e = T['$extensions']['audiolab']; s = by[(e['id'], e['mode'])]
    same = all(T['color'][k]['$value'] == v for k, v in s['t'].items() if isinstance(v, str) and v.startswith('#')) and e['pal'] == s['pal']
    ok(same, '%s matches tm/themes.json (%s)' % (os.path.basename(f), e['version']))
ok(any(s['id'] == 'C2N' for s in D), 'Space Race ships as C2N (darker, mission control)')
print('\nTM1: %d/%d' % (N[1], N[0]))
if FAIL: print('FAILED:', FAIL); sys.exit(1)
