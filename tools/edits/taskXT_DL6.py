"""Task XT-DL6: move a control within its container, rules per layout, the picker and the file view (lane H). Needs XT-DL5.
Edits DL5's rule code in place (asserted anchors), inserts taskXT_DL6_block.js after 'if(xtRulesAll().length)xtRulesApply();', adds CSS before '.dacv{display:flex;',
a row to docs/commands.md and bumps VERSION.   python3 tools/edits/taskXT_DL6.py [index.html]"""
import sys, os, re
P = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(H))
s = open(P, encoding='utf-8').read()
assert 'task XT-DL6' not in s, 'already applied'
assert 'task XT-DL5' in s, 'DL5 first'
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:80]); s = s.replace(a, b)
rep("const XT_RL={hid:new Set(),ren:new Map(),bad:[],css:null,", "const XT_RL={hid:new Set(),ren:new Map(),mov:new Map(),mp:new Map(),movBad:new Map(),lay:'arrange',ghost:false,bad:[],css:null,")
rep("function xtRulesAll(){const r=UI.xtRules;return r&&r.layouts&&Array.isArray(r.layouts.all)?r.layouts.all:[]}",
    "function xtRulesIn(lay){const r=UI.xtRules;return r&&r.layouts&&Array.isArray(r.layouts[lay])?r.layouts[lay]:[]}\n"
    "function xtLayNow(){const m=document.getElementById('mixWin');return m&&!m.hidden?'mix':'arrange'}\n"
    "function xtRulesAll(){return xtRulesIn('all').concat(xtRulesIn(xtLayNow()))}\n"
    "function xtRulesStore(lay,L){const src=UI.xtRules&&UI.xtRules.layouts||{},o={};for(const k in src)if(k!==lay&&Array.isArray(src[k])&&src[k].length)o[k]=src[k];if(L.length)o[lay]=L;\n"
    "  if(Object.keys(o).length)UI.xtRules={audiolab:'ui-rules',version:1,layouts:o};else delete UI.xtRules}")
# check: before and after
rep("  if(o.rename!==undefined){if(typeof o.rename!=='string'",
    "  if(o.before!==undefined||o.after!==undefined){if(o.before!==undefined&&o.after!==undefined)return{ok:false,why:'use before or after, not both'};const raw=o.before!==undefined?o.before:o.after,t=xtRuleId(raw);\n"
    "    if(typeof raw!=='string'||!XTCI.has(t))return{ok:false,why:'no control has the id '+String(raw).slice(0,60)};if(t===id)return{ok:false,why:'a control cannot be moved next to itself'};\n"
    "    if(t.split('.')[0]!==id.split('.')[0])return{ok:false,why:'a control moves only inside its own area (transport bar, track headers or mixer)'}}\n"
    "  if(o.rename!==undefined){if(typeof o.rename!=='string'")
# apply
rep("function xtRulesApply(){const H=new Set(),R=new Map(),bad=[];", "function xtRulesApply(){const H=new Set(),R=new Map(),M=new Map(),bad=[];")
rep("if(o.rename!==undefined)R.set(id,xtRuleClean(o.rename))}\n  const old=XT_RL.ren;XT_RL.hid=H;XT_RL.ren=R;XT_RL.bad=bad;",
    "if(o.rename!==undefined)R.set(id,xtRuleClean(o.rename));\n    if(o.before!==undefined)M.set(id,{b:xtRuleId(o.before)});else if(o.after!==undefined)M.set(id,{a:xtRuleId(o.after)})}\n  const old=XT_RL.ren,oldM=XT_RL.mov;XT_RL.hid=H;XT_RL.ren=R;XT_RL.mov=M;XT_RL.bad=bad;XT_RL.movBad=new Map();")
rep("    XT_RL.css.textContent=[...H].map(id=>`[data-al=\"${id}\"]`).join(',')+'{display:none!important}'}",
    "    XT_RL.css.textContent=[...H].map(id=>`[data-al=\"${id}\"]`).join(',')+(XT_RL.ghost?'{opacity:.35!important;outline:1px dashed currentColor!important}':'{display:none!important}')}")
rep("  if(R.size||old.size)for(const a in CONTROL_AREAS)xtRenArea(a);return{hidden:H.size,renamed:R.size,bad:bad.length}}",
    "  if(R.size||old.size)for(const a in CONTROL_AREAS)xtRenArea(a);\n  if(M.size||oldM.size)for(const a in CONTROL_AREAS)xtMovArea(a,true);return{hidden:H.size,renamed:R.size,bad:bad.length}}")
rep("if(XT_RL.ren.size||(document.querySelector(CONTROL_AREAS[area]+' [data-xtren]')))try{xtRenArea(area)}catch(e){console.error('AudioLab rules',e)}return n}}",
    "if(XT_RL.ren.size||(document.querySelector(CONTROL_AREAS[area]+' [data-xtren]')))try{xtRenArea(area)}catch(e){console.error('AudioLab rules',e)}if(XT_RL.mov.size)try{xtMovArea(area)}catch(e){console.error('AudioLab rules',e)}return n}}")
# rule set
a = s.index("function xtRuleSet(id,ch){"); b = s.index("function xtRuleOf(id)")
s = s[:a] + """function xtRuleSet(id,ch,lay){lay=lay||'all';id=xtRuleId(id);const mine=xtRulesIn(lay),L=mine.filter(o=>xtRuleId(o.id)!==id),cur=mine.filter(o=>xtRuleId(o.id)===id).reduce((a,o)=>Object.assign(a,o),{});
  if(typeof ch.rename==='string'&&ch.rename.trim().length>XT_RL.MAX)return{ok:false,why:'a name is '+XT_RL.MAX+' characters at most'};const n=Object.assign({},cur,ch,{id});
  if(ch.before!=null)delete n.after;if(ch.after!=null)delete n.before;
  for(const k of Object.keys(n))if(n[k]===null||n[k]===false&&k==='hide')delete n[k];if(n.rename!==undefined)n.rename=xtRuleClean(n.rename);if(n.rename==='')delete n.rename;
  const c=xtRuleCheck(n);if(!c.ok&&Object.keys(n).length>1)return c;if(Object.keys(n).length>1)L.push(n);
  xtRulesStore(lay,L);saveUI();xtRulesApply();try{xtChgDraw()}catch(e){}try{xtCtlDraw()}catch(e){}return{ok:true,why:''}}
""" + s[b:]
# change list and undo
a = s.index("{const _l=xtChgList;xtChgList=function(stored)"); b = s.index("XT_HOOKS.rules={items:xtAdvItems")
new = """{const _l=xtChgList;xtChgList=function(stored){const out=_l.apply(this,arguments);if(stored){try{if(Array.isArray(JSON.parse(sessionStorage.getItem('al-safe-list')||'null')))return out}catch(e){}}
  const U=stored?(XT_SAFE.stored||{}):UI,LY=U.xtRules&&U.xtRules.layouts&&typeof U.xtRules.layouts==='object'?U.xtRules.layouts:{},LN={all:'',mix:' (with the mixer open)',arrange:' (with the mixer closed)'};
  for(const lay of Object.keys(LY)){const A=Array.isArray(LY[lay])?LY[lay]:[],seen=new Set();
    for(let i=A.length-1;i>=0;i--){const o=A[i];if(!o||seen.has(xtRuleId(o.id)))continue;seen.add(xtRuleId(o.id));const ck=xtRuleCheck(o),c=XTCI.get(xtRuleId(o.id));
      const nb=o.before!==undefined?o.before:o.after,nn=(XTCI.get(xtRuleId(nb))||[])[2]||String(nb).slice(0,40);
      const bd=ck.ok&&!stored&&lay in LN&&XT_RL.movBad.get(xtRuleId(o.id));
      const v=!(lay in LN)?'not used: no layout is called '+lay.slice(0,30):ck.ok?[o.hide?'hidden':'',o.rename?'named “'+xtRuleClean(o.rename)+'”':'',o.before!==undefined?'moved before '+nn:'',o.after!==undefined?'moved after '+nn:'',bd?'not used: '+bd:''].filter(Boolean).join(', '):'not used: '+ck.why;
      out.push({kind:'lay',id:'xtr:'+(lay==='all'?'':lay+'|')+String(o.id),l:(c?c[2].charAt(0).toUpperCase()+c[2].slice(1):String(o.id).slice(0,60))+(lay in LN?LN[lay]:' ('+lay.slice(0,20)+')'),v,d:'as it came',x:!stored,why:'a control rule'+(c?xtRuleWhere(c):'')})}}
  return out}}
{const _u=xtChgUndo;xtChgUndo=function(kind,id){if(kind==='lay'&&String(id).startsWith('xtr:')){let sid=String(id).slice(4),lay='all';const q=sid.indexOf('|');if(q>0){lay=sid.slice(0,q);sid=sid.slice(q+1)}
    xtRulesStore(lay,xtRulesIn(lay).filter(o=>o&&String(o.id)!==sid&&xtRuleId(o.id)!==xtRuleId(sid)));saveUI();xtRulesApply();return true}return _u.apply(this,arguments)}}
"""
s = s[:a] + new + s[b:]
# block
v = None
m = re.findall(r"const VERSION='(\d+)\.(\d+)'", s); assert len(m) == 1
v = '%s.%03d' % (m[0][0], int(m[0][1]) + 1)
blk = open(os.path.join(H, 'taskXT_DL6_block.js'), encoding='utf-8').read().replace('v0.000', 'v' + v)
A = "if(xtRulesAll().length)xtRulesApply();\n"; assert s.count(A) == 1
s = s.replace(A, A + blk)
css = """#xtWs .xtctl{display:none}#xtWs .xtwb.xtctlon>.xtfirst,#xtWs .xtwb.xtctlon>.xtbar,#xtWs .xtwb.xtctlon>.xtmain,#xtWs .xtwb.xtctlon>.xtchg{display:none!important}
#xtWs .xtwb.xtctlon>.xtctl{display:flex;flex:1;min-height:0;flex-direction:column}
#xtWs .xtkmain{display:flex;gap:12px;flex:1;min-height:0;padding:10px 12px}#xtWs .xtkl{flex:0 0 300px;display:flex;flex-direction:column;gap:10px;overflow:auto}#xtWs .xtkr{flex:1;min-width:0;display:flex;flex-direction:column;gap:6px}
#xtWs .xtkcard{border:1px solid rgba(255,255,255,.12);border-radius:10px;padding:10px;background:rgba(255,255,255,.04);display:flex;flex-direction:column;gap:8px}#xtWs .xtkno{color:var(--mut);font-size:var(--fs2)}
#xtWs .xtkh{display:flex;justify-content:space-between;align-items:baseline;gap:8px}#xtWs .xtkh code{font:var(--fs1) var(--ffm,monospace);color:var(--mut)}#xtWs .xtks{color:var(--mut);font-size:var(--fs2)}
#xtWs .xtksc{display:flex;flex-direction:column;gap:3px;font-size:var(--fs2)}#xtWs .xtkb{display:flex;gap:6px;flex-wrap:wrap}
#xtWs .xtkb button,#xtWs .xtcbar button[data-xk]{font:var(--fw6) var(--fs2) var(--ffu);padding:5px 10px;border-radius:8px;border:1px solid rgba(255,255,255,.14);background:rgba(255,255,255,.06);color:var(--ink)}#xtWs .xtkb button:disabled{opacity:.4}
#xtWs .xtcbar button.pri.on{outline:2px solid var(--acc,#ffb340)}#xtWs .xtkg{font-size:var(--fs2);color:var(--mut);display:flex;gap:6px;align-items:center}
#xtWs .xtkta{flex:1;min-height:140px;resize:none;font:var(--fs2) var(--ffm,monospace);background:rgba(0,0,0,.25);color:var(--ink);border:1px solid rgba(255,255,255,.12);border-radius:8px;padding:8px}
#xtWs .xtkmsg{min-height:1.4em;font-size:var(--fs2);color:var(--mut)}#xtWs .xtkmsg.ok{color:#3ecf8e}#xtWs .xtkmsg.no{color:#ff8a7a}
html.xtpicking,html.xtpicking *{cursor:crosshair!important}html.xtpicking [data-al]:hover{outline:1px dashed #ffb340;outline-offset:1px}
"""
C = ".dacv{display:flex;"; assert s.count(C) == 1
s = s.replace(C, css + C)
s = re.sub(r"const VERSION='\d+\.\d+'", "const VERSION='%s'" % v, s)
open(P, 'w', encoding='utf-8').write(s)
f = os.path.join(ROOT, 'docs/commands.md'); d = open(f, encoding='utf-8').read()
row = "| `view.whatIsChanged` | What is changed: every customisation, with reset |  |  | 0.328 |\n"; assert d.count(row) == 1
d = d.replace(row, row + "| `view.controlsPicker` | Workshop: pick a control to hide, rename or move |  |  | %s |\n" % v); open(f, 'w', encoding='utf-8').write(d)
print('ok', v)
