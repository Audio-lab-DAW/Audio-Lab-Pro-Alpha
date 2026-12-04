# task UPD edit script: re-runnable on a fresh index.html
import sys
p='index.html'; s=open(p,encoding='utf-8').read()
blk=open('tools/feature-lab/upd/upd_block.js',encoding='utf-8').read()
if 'const UPDZ={' not in s:
    anchor="\n}\n\n{const u=document.querySelector('#bUndo')"   # the end of the app's big block: the page's consts live in it
    assert s.count(anchor)==1, s.count(anchor)
    s=s.replace(anchor, "\n"+blk+anchor)
a="else if(st==='current'){cls='ok';msg='You have the newest version.';"
if a in s: s=s.replace(a,"else if(st==='current'){cls='ok';msg='You are up to date.';")
assert "msg='You are up to date.'" in s
open(p,'w',encoding='utf-8').write(s)
print('edited')
