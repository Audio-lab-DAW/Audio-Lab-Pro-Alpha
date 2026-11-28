#!/usr/bin/env python3
"""Task IC14: the app icon picker block of index.html (prefix apic; new names ic*). Applies IC6's pending favicon edit first.
- the default is G3 'earth-moon' (icons.json default; APIC_DEF only the fallback)
- the 32 icons removed in round 5 are icons.json 'hidden': not shown; a browser that has one chosen keeps it (shown alone as "Your icon")
- APIC_HOOKS for lane S (themes, "Icon follows theme"): pick(id, by) loads the list when needed and picks; list() gives the shown ids;
  def() the default id; picked: listeners called (id, by) after every pick, by = 'hand' for a click on a tile, else the caller's word.
Unique, asserted anchors; re-running on a fresh file is safe (skips when applied).
   python3 tools/icon-lab/ic14/ic14_index_edit.py [index.html]"""
import os, subprocess, sys
p = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'ic6', 'ic6_index_edit.py'), p], check=True)
s = open(p, encoding='utf8').read()
if 'APIC_HOOKS' in s: print('IC14 already applied'); sys.exit(0)
for n in ('icKept', 'icEnsure'): assert n not in s, n
def rep(old, new):
    global s
    n = s.count(old); assert n == 1, (n, old[:90]); s = s.replace(old, new)
rep("/* App icon picker (v0.203, task V): J3 Dipole Field is the default since task IC4",
    "/* App icon picker (v0.203, task V): G3 Earth and Moon is the default since task IC14 (J3 Dipole Field from IC4)")
rep("const APIC_WEB='desktop/icon-assets/picker/',APIC_KEY='audiolab-app-icon',APIC_DEF='dipole-field',APIC_OLD='ocean-yellow';",
    "const APIC_WEB='desktop/icon-assets/picker/',APIC_KEY='audiolab-app-icon',APIC_DEF='earth-moon',APIC_OLD='ocean-yellow';")
rep("const def=j.default||APIC_DEF;if(!j.groups.some(g=>g.icons.some(i=>i.id===cur)))cur=def;return{groups:j.groups,def,cur,base:APIC_WEB,plat:'web'}}",
    "const def=j.default||APIC_DEF,gs=j.groups.slice();if(!gs.some(g=>g.icons.some(i=>i.id===cur))){const k=icKept(j,cur);if(k)gs.push(k);else cur=def}return{groups:gs,def,cur,base:APIC_WEB,plat:'web'}}\n"
    "/* task IC14: an icon removed from the picker (icons.json 'hidden') that is still the stored choice stays in use, shown alone */\n"
    "function icKept(j,id){const ic=id&&(j.hidden||[]).find(i=>i.id===id);return ic?{key:'kept',name:'Your icon',icons:[ic]}:null}")
rep("  toast('App icon: '+ic.name+'.')}",
    "  toast('App icon: '+ic.name+'.');icPicked(id,by)}\n"
    "/* task IC14: the hook for lane S (themes): APIC_HOOKS.pick(id,by) loads the list if the Colours page has not yet, then picks;\n"
    "   APIC_HOOKS.picked holds listeners called (id,by) after each pick ('hand' for a click on a tile) */\n"
    "function icPicked(id,by){for(const f of APIC_HOOKS.picked)try{f(id,by||'hand')}catch(e){}}\n"
    "function icEnsure(){if(apicData&&apicData.groups)return Promise.resolve(apicData);if(apicData&&apicData.loading&&apicData.p)return apicData.p;\n"
    "  const p=apicLoad().then(d=>{apicData=d;apicRender();return d}).catch(()=>{apicData={err:1};apicRender();return apicData});apicData={loading:1,p};return p}\n"
    "const APIC_HOOKS={picked:[],def:()=>(apicData&&apicData.def)||APIC_DEF,\n"
    "  list:()=>icEnsure().then(d=>d&&d.groups?d.groups.filter(g=>g.key!=='kept').flatMap(g=>g.icons.map(i=>i.id)):[]),\n"
    "  current:()=>apicData&&apicData.cur||null,pick:(id,by)=>icEnsure().then(d=>d&&d.groups?apicPick(id,by||'hook'):undefined)};")
rep("async function apicPick(id){const D=apicData;", "async function apicPick(id,by){const D=apicData;")
rep("const go=()=>{if(apicData)return;apicData={loading:1};apicLoad().then(d=>{apicData=d;apicRender()}).catch(()=>{apicData={err:1};apicRender()})};",
    "const go=()=>{if(apicData)return;icEnsure()};")
open(p, 'w', encoding='utf8').write(s); print('index.html: IC14 picker applied')
