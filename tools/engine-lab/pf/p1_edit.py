#!/usr/bin/env python3
"""task PF P1 edit script (re-runnable): the .421 song file v2 (pf-p1 block) and its doors in the save and open functions.
   python3 tools/engine-lab/pf/p1_edit.py [index.html]   (run p0_edit.py first: it refreshes the pf-p0 block)"""
import sys, os, re
D = os.path.dirname(os.path.abspath(__file__)); F = sys.argv[1] if len(sys.argv) > 1 else os.path.join(D, '../../../index.html')
s = open(F, encoding='utf-8').read()
blk = open(os.path.join(D, 'p1_page.js'), encoding='utf-8').read().rstrip('\n')
B0, B1 = '/* pf-p1 begin */\n', '\n/* pf-p1 end */\n'
blk = blk.replace('/* pf-p1 end */', '').rstrip('\n')
if B0 in s: s = re.sub(re.escape(B0) + r'[\s\S]*?' + re.escape(B1), lambda m: B0 + blk + B1, s, count=1)
else:
    a = '/* pf-p0 end */\n'; assert s.count(a) == 1, 'anchor pf-p0 end'
    s = s.replace(a, a + B0 + blk + B1, 1)
def rep(a, b, n=1, done=None):
    global s
    if (done or b) in s and a not in s: return
    assert s.count(a) == n, ('anchor', a[:80], s.count(a))
    s = s.replace(a, b)
rep("async function unpackProject(f){let u=", "async function unpackProject(f){if(await pfIsV2(f))return pfUnpack(f.pfSrc||pfSrcBlob(f),f);let u=")
rep("async function writeProject(p,asNew){if(!p)return false;let h=", "async function writeProject(p,asNew){if(!p)return false;if(typeof pfWriteProject==='function')return pfWriteProject(p,asNew);let h=")
rep("async function openProjectFile(){if(window.showOpenFilePicker){try{const[h]=await showOpenFilePicker({id:'audiolab',types:[{description:'Fortuan 4:2:1 project',accept:{'application/x-audiolab':['.audiolab']}}]});",
    "async function openProjectFile(){if(await pfOpenDialog())return;if(window.showOpenFilePicker){try{const[h]=await showOpenFilePicker({id:'audiolab',types:[{description:'Fortuan 4:2:1 song',accept:{'application/x-fortuan-song':['.421'],'application/x-audiolab':['.audiolab']}}]});")
rep("inp.type='file';inp.accept='.audiolab';", "inp.type='file';inp.accept='.421,.audiolab';")
rep("let J;try{J=await unpackProject(f)}catch(e){toast(`${f.name} is not an Fortuan 4:2:1 project, or it is damaged.`);return}", "let J;try{J=await unpackProject(f)}catch(e){pfOpenFail(f,e);return}")
rep("PJ.list.push({openedAt:Date.now(),id,name:f.name.replace(/\\.audiolab$/i,''),S:J.project,view:J.view,file:f.name,savedAt:f.lastModified,dirty:false});",
    "PJ.list.push({openedAt:Date.now(),id,name:f.name.replace(PF_EXT,''),S:J.project,view:J.view,file:f.name,savedAt:f.lastModified,dirty:false,...(J.pf||{}),...(f.pfPath?{path:f.pfPath}:{})});")
rep("file:p.file,savedAt:p.savedAt,dirty:p.dirty,tOpen:", "file:p.file,path:p.path,fileId:p.fileId,saveSeq:p.saveSeq,created:p.created,savedAt:p.savedAt,dirty:p.dirty,tOpen:")
rep("if(UI.asFile!==false&&h&&p.file){", "if(UI.asFile!==false&&h&&p.file&&!/\\.421$/i.test(p.file)){")
rep("const al=files.filter(f=>/\\.audiolab$/i.test(f.name));for(const f of al)await openProjectBlob(f);files=files.filter(f=>!/\\.audiolab$/i.test(f.name));",
    "const al=files.filter(f=>/\\.(audiolab|421)$/i.test(f.name));for(const f of al)await openProjectBlob(f);files=files.filter(f=>!/\\.(audiolab|421)$/i.test(f.name));")
rep("const al=[...(e.dataTransfer?e.dataTransfer.files:[])].filter(f=>/\\.audiolab$/i.test(f.name));", "const al=[...(e.dataTransfer?e.dataTransfer.files:[])].filter(f=>/\\.(audiolab|421)$/i.test(f.name));")
rep("sub:'Choose an .audiolab file'", "sub:'Choose a .421 song'", 2)
rep("sub:'choose a folder and name for a .audiolab file'", "sub:'choose a folder and name for a .421 song'")
open(F, 'w', encoding='utf-8').write(s); print('ok')
