#!/usr/bin/env python3
"""task FB: screenshots of the places with the logo (main, Settings, About, start screen, update window) at 2194x1139 at 1.75x,
dark and Light, plus a DOM text scan for visible 'AudioLab'. python3 tools/design-lab/fb/fb_shoot.py index.html OUTDIR [tag]"""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../test-songs')); from alsong import alsong
from playwright.sync_api import sync_playwright
SRC = open(sys.argv[1], encoding='utf-8').read(); OUT = sys.argv[2]; TAG = sys.argv[3] if len(sys.argv) > 3 else ''
os.makedirs(OUT, exist_ok=True)
SCAN = r"""()=>{const re=/audio ?lab|audiolab/i,hits=[];const vis=e=>{for(let p=e;p&&p.nodeType===1;p=p.parentElement){const s=getComputedStyle(p);if(s.display==='none'||s.visibility==='hidden'||p.hidden)return false}return true};
 const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let n;while(n=w.nextNode()){const p=n.parentElement;if(!p||/SCRIPT|STYLE/.test(p.tagName))continue;const t=(p.innerText||n.textContent);if(re.test(n.textContent)&&vis(p))hits.push(p.tagName+'#'+p.id+'.'+p.className+': '+n.textContent.trim().slice(0,80))}
 for(const e of document.querySelectorAll('[title],[aria-label],[placeholder],[alt]'))for(const a of['title','aria-label','placeholder','alt']){const v=e.getAttribute(a);if(v&&re.test(v)&&vis(e))hits.push(e.tagName+'#'+e.id+' @'+a+': '+v.slice(0,80))}
 const pt=[...document.querySelectorAll('.wm')].filter(vis).map(e=>e.textContent).filter(t=>/Audio\s*Lab/i.test(t.replace(/\s/g,'')));for(const t of pt)hits.push('wordmark: '+t);
 if(re.test(document.title))hits.push('title: '+document.title);return hits}"""
with sync_playwright() as p:
    b = p.chromium.launch(args=["--autoplay-policy=no-user-gesture-required", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
    for light in (False, True):
        ctx = b.new_context(viewport={'width': 1254, 'height': 651}, device_scale_factor=1.75)
        pg = ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:300]))
        pg.on('console', lambda m: errs.append('console: ' + m.text[:200]) if m.type == 'error' and 'fetching the script' not in m.text and 'Failed to load' not in m.text else None)
        pg.route('https://app.test/**', alsong(lambda r: r.fulfill(status=200, content_type='text/html', body=SRC) if r.request.url.endswith('.html') else r.fulfill(status=404, body='')))
        pg.add_init_script("if(!localStorage.getItem('audiolab-ui'))localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1}))")
        pg.goto('https://app.test/index.html'); pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version", timeout=120000); pg.wait_for_timeout(1500)
        try: pg.wait_for_function("()=>!document.getElementById('splash')", timeout=30000)
        except Exception: pass
        R = lambda c: pg.evaluate("c=>AudioLab.run(c)", c)
        k = ('light' if light else 'dark') + TAG; hits = {}
        R("(typeof pmSetOn==='function'&&pmSetOn(false),1)")
        if light: print('theme', R("(()=>{const ids=Object.keys(TM_THEMES);const id=TM_THEMES.orbit&&TM_THEMES.orbit.sets.light?'orbit':ids.find(i=>TM_THEMES[i].sets.light);lfTmPick(id,'light');return id+' '+TM_HOOKS.mode()})()"))
        pg.wait_for_timeout(800)
        try: R("(document.getElementById('wsClose')||{}).click&&0")
        except Exception: pass
        pg.screenshot(path=f'{OUT}/{k}_main.png'); hits['main'] = pg.evaluate(SCAN)
        R("openSettings('general')"); pg.wait_for_timeout(1500); pg.evaluate("()=>{const n=document.querySelector('#setNav');n.scrollTop=n.scrollHeight}"); pg.wait_for_timeout(600); pg.screenshot(path=f'{OUT}/{k}_settings.png'); hits['settings'] = pg.evaluate(SCAN)
        R("closeSettings&&closeSettings()") if R("typeof closeSettings==='function'") else pg.keyboard.press('Escape'); pg.wait_for_timeout(400)
        R("showAbout()"); pg.wait_for_timeout(1800); print('about frames', R("(()=>{const a=FBMK.n;return a})()"), end=' '); pg.wait_for_timeout(1000); print(R("FBMK.n+' vis '+FBMK.e.filter(e=>e.vis).length+' still '+fbmStill()")); pg.screenshot(path=f'{OUT}/{k}_about.png'); hits['about'] = pg.evaluate(SCAN)
        pg.keyboard.press('Escape'); pg.wait_for_timeout(600)
        try: R("wsOpen({})"); pg.wait_for_timeout(1800); pg.screenshot(path=f'{OUT}/{k}_start.png'); hits['start'] = pg.evaluate(SCAN); pg.keyboard.press('Escape'); pg.wait_for_timeout(500)
        except Exception as e: hits['start'] = ['ERR ' + str(e)[:200]]
        try: R("updOpen()"); pg.wait_for_timeout(1200); pg.screenshot(path=f'{OUT}/{k}_update.png'); hits['update'] = pg.evaluate(SCAN); pg.keyboard.press('Escape')
        except Exception as e: hits['update'] = ['ERR ' + str(e)[:200]]
        print(k, json.dumps(hits, indent=1)); print('errors', errs[:8])
        ctx.close()
    b.close()
