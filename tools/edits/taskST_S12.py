"""Task ST-S12 (settings rebuild, step S12): the signal path read-out with the light. taskST_S12_block.js before askChoice,
taskST_S12_css.txt before .dacv, the version line. Every replacement asserted unique.
  python3 tools/edits/taskST_S12.py [index.html] [version]"""
import sys,os,re
H=os.path.dirname(os.path.abspath(__file__));P=sys.argv[1] if len(sys.argv)>1 else 'index.html';V=sys.argv[2] if len(sys.argv)>2 else '0.315'
B=open(os.path.join(H,'taskST_S12_block.js'),encoding='utf-8').read().replace("0.315",V)
C=open(os.path.join(H,'taskST_S12_css.txt'),encoding='utf-8').read().replace("0.315",V)
s=open(P,encoding='utf-8').read()
assert 'const STS12=' not in s and 'const STS11=' in s
def rep(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:80]);s=s.replace(a,b)
rep('function askChoice(title,text,btns,icon){',B.rstrip('\n')+'\nfunction askChoice(title,text,btns,icon){')
rep('.dacv{display:flex;',C.rstrip('\n')+'\n.dacv{display:flex;')
m=re.findall(r"const VERSION='([0-9.]+)'",s);assert len(m)==1
rep("const VERSION='"+m[0]+"'","const VERSION='"+V+"'")
open(P,'w',encoding='utf-8').write(s);print('ok',m[0],'->',V)
