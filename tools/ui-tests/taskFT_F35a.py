#!/usr/bin/env python3
"""Task FT-F35a (send bundle, notes per bar): add, edit, done, delete (one undo step each), saved in the project file, window.
   python3 tools/ui-tests/taskFT_F35a.py [index.html] [out dir]"""
import sys, os
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'taskFT_F25a.py'), encoding='utf-8').read()
head = src[:src.index('# for: task FT-F25a')]
exec(compile(head, 'taskFT_F25a_head', 'exec'))
# for: task FT-F35a
with sync_playwright() as p:
    b, pg, logs, R = boot(p, dsf=1.75)
    pg.set_viewport_size({'width': 2194, 'height': 1139}); pg.wait_for_timeout(500)
    ok(R("typeof FT_HOOKS.bundle.add==='function'&&SCA.some(a=>a.id==='file.bundle')"), 'hook and command exist')
    R("delete S.bnotes;changed(false)")
    ok(R("FT_HOOKS.bundle.add(4,'   ')")==None, 'an empty note is refused')
    n = R("FT_HOOKS.bundle.add(8,'Bass too loud','Ann')")
    R("FT_HOOKS.bundle.add(2,'Intro is long','Bo')")
    ok(R("FT_HOOKS.bundle.list().map(n=>n.bar).join()==='2,8'"), 'notes list by bar')
    R("undo()"); ok(R("FT_HOOKS.bundle.list().length===1"), 'one undo step removes one note')
    R("FT_HOOKS.bundle.add(8,'Bass too loud','Ann')")
    ok(R("FT_HOOKS.bundle.edit(FT_HOOKS.bundle.list()[1].id,'Changed')&&FT_HOOKS.bundle.list()[1].text==='Changed'"), 'edit works')
    id = R("FT_HOOKS.bundle.list()[0].id")
    ok(R("FT_HOOKS.bundle.done('%s',true)" % id) and R("FT_HOOKS.bundle.list()[0].done===true"), 'done ticks')
    ok(R("FT_HOOKS.bundle.done('%s',true)" % id)==False, 'no change is no undo step')
    ok('Bar' in R("FT_HOOKS.bundle.text()"), 'text export names the bar')
    sv = R("JSON.parse(JSON.stringify(S)).bnotes.length")
    ok(sv >= 1, 'notes travel with the song', sv)
    R("FT_HOOKS.bundle.open()")
    ok(R("document.querySelectorAll('#ftcoWin .ftcn').length===FT_HOOKS.bundle.list().length"), 'window lists the notes')
    R("document.querySelector('#ftcoWin [data-txt]').value='From the window';document.querySelector('#ftcoWin [data-add]').click()")
    ok(R("FT_HOOKS.bundle.list().some(n=>n.text==='From the window')"), 'Add note button pins a note')
    R("document.querySelector('#ftcoWin [data-rm]').click()")
    ok(R("FT_HOOKS.bundle.list().length===2"), 'delete button removes one')
    pg.screenshot(path=os.path.join(OUT, 'ft_f35a.png'))
    ok(not [l for l in logs if 'Failed to load resource' not in l], 'no console errors', logs)
    b.close()
print('%d checks, %d failed' % (N[0], len(FAIL))); sys.exit(1 if FAIL else 0)
