"""Task ST-S18 (settings step S18): export and import of the settings file with tick boxes. python3 tools/edits/taskST_S18.py [index.html] [version]"""
import sys,re
P=sys.argv[1] if len(sys.argv)>1 else 'index.html';V=sys.argv[2] if len(sys.argv)>2 else '0.442'
s=open(P,encoding='utf-8').read()
assert 'const ST18=' not in s and 'const ST17=' in s
def rep(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:80]);s=s.replace(a,b)
BLOCK=r'''/* ===== settings step S18 (task ST-S18, lane B), v@V@: export and import of the settings file with tick boxes =====
   General > card "Settings file": one tick box per Settings page (plus this computer's audio devices, off by default) writes a .json file; opening a file lists what
   differs from now with tick boxes, backs up first (ST7.backup) and applies the ticked ones through SETT.set. Only rows of the settings table (STT) with a default and
   scope app travel; projects are not in the file. */
const STS18={v:'@V@'};
const ST18={done:false,imp:null,DEV:['outDev','buffer','renderBlocks','rate','recOffset','playBuf'],
 rows(){return STT.filter(r=>ST7.ok(r)&&r.sc==='app'&&SETT.ctl(r.id)&&SETT.val(r.id)!==undefined)},
 groups(rows){const g=[],by={};for(const r of rows){const k=ST18.DEV.includes(r.id)?'dev':r.pg;(by[k]=by[k]||[]).push(r)}
  for(const p of ST5P.map(x=>x[0]))if(by[p])g.push([p,ST5.name(p),by[p]]);for(const k in by)if(k!=='dev'&&!ST5P.some(x=>x[0]===k))g.push([k,k,by[k]]);
  if(by.dev)g.push(['dev','This computer’s audio (device, buffer, rate, offsets)',by.dev]);return g},
 box(k,t,n,on){return '<label class="chk"><input type="checkbox" data-st18k="'+esc(k)+'"'+(on?' checked':'')+'> '+esc(t)+' <span class="hint" style="display:inline">('+n+')</span></label>'},
 paint(){const el=document.getElementById('st18Gr');if(!el||ST18.imp)return;el.innerHTML=ST18.groups(ST18.rows()).map(([k,t,a])=>ST18.box(k,t,a.length+' setting'+(a.length>1?'s':''),k!=='dev')).join('')},
 ticks(box){return [...box.querySelectorAll('input[data-st18k]:checked')].map(i=>i.dataset.st18k)},
 save(){const box=document.getElementById('st18Gr'),keys=ST18.ticks(box);if(!keys.length){toast('Tick at least one group to save.');return}
  const pages={};let n=0;for(const[k,t,a]of ST18.groups(ST18.rows()))if(keys.includes(k)){const o=pages[k]={};for(const r of a){const v=SETT.val(r.id);if(v!==undefined&&v!==null){o[r.id]=v;n++}}}
  const d=new Date(),p=x=>String(x).padStart(2,'0'),nm='AudioLab settings '+d.getFullYear()+'-'+p(d.getMonth()+1)+'-'+p(d.getDate())+'.json',b={kind:'audiolab-settings-file',app:'AudioLab Pro',v:VERSION,at:Date.now(),pages};
  try{const u=URL.createObjectURL(new Blob([JSON.stringify(b,null,1)],{type:'application/json'})),a=document.createElement('a');a.href=u;a.download=nm;document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(u),4000);toast(n+' settings saved as “'+nm+'”.')}catch(e){toast('The settings could not be saved as a file.')}},
 load(txt){let b;try{b=JSON.parse(txt)}catch(e){b=null}
  if(!b||b.kind!=='audiolab-settings-file'||!b.pages||typeof b.pages!=='object'){toast('That is not an AudioLab settings file.');return}
  const rows=ST18.rows(),by=new Map(rows.map(r=>[r.id,r])),list=[];
  for(const[k,t,a]of ST18.groups(rows)){const o=b.pages[k];if(!o)continue;const ch=[];for(const r of a)if(r.id in o&&JSON.stringify(SETT.val(r.id))!==JSON.stringify(o[r.id]))ch.push({r,v:o[r.id]});list.push({k,t,ch})}
  ST18.imp={list,v:b.v,at:b.at};ST18.drawImp()},
 drawImp(){const w=document.getElementById('st18Im'),g=document.getElementById('st18Gr'),I=ST18.imp;if(!w||!g)return;
  if(!I){w.hidden=true;w.innerHTML='';g.hidden=false;document.getElementById('st18Row').hidden=false;ST18.paint();return}
  const tot=I.list.reduce((a,x)=>a+x.ch.length,0);g.hidden=true;document.getElementById('st18Row').hidden=true;w.hidden=false;
  w.innerHTML='<p class="hint">File from AudioLab'+(I.v?' v'+esc(I.v):'')+(I.at?', '+esc(ST7.when({at:I.at})):'')+'. '+(tot?tot+' setting'+(tot>1?'s differ':' differs')+' from now. Tick what to take over:':'Every setting in it is the same as now.')+'</p>'+
   I.list.map((x,i)=>ST18.box(x.k,x.t,x.ch.length?x.ch.length+' differ':'same as now',x.ch.length>0&&x.k!=='dev').replace('<input','<input'+(x.ch.length?'':' disabled'))).join('')+
   '<div class="st5btns"><button type="button" id="st18Go"'+(tot?'':' disabled')+'>Apply ticked</button><button type="button" id="st18No">Cancel</button></div>'},
 apply(){const I=ST18.imp,keys=ST18.ticks(document.getElementById('st18Im'));if(!I)return;const todo=I.list.filter(x=>keys.includes(x.k)).flatMap(x=>x.ch);
  if(!todo.length){toast('Nothing ticked.');return}
  ST7.backup('before importing a settings file');let ok=0,miss=[];for(const{r,v}of todo){let g=false;try{g=SETT.set(r.id,v)}catch(e){}if(g)ok++;else miss.push(r.l)}
  ST18.imp=null;ST18.drawImp();try{ST7.mark()}catch(e){}
  toast(ok+' setting'+(ok===1?'':'s')+' taken over'+(miss.length?'; '+miss.length+' not possible here ('+miss.slice(0,3).join(', ')+(miss.length>3?', …':'')+')':'')+'. Your earlier settings are backed up.')},
 build(){if(ST18.done||document.getElementById('st18Fx'))return;const g=ST5.sec('general');if(!g||!document.getElementById('st7Bk'))return;ST18.done=true;
  const c=ST5.card('st18Fx','Settings file: export and import','<p class="hint">Save the settings you tick as one file to keep or carry to another computer, or open such a file and choose what to take over. This computer’s audio devices stay out unless you tick them. Projects are not in the file.</p><div id="st18Gr"></div><div id="st18Im" hidden></div><div class="st5btns" id="st18Row"><button type="button" id="st18Save" title="Writes the ticked groups to a .json file">Save file…</button><button type="button" id="st18Open" title="Reads a settings file and shows what differs from now">Open file…</button></div><input type="file" id="st18File" accept=".json,application/json" hidden>');
  document.getElementById('st7Bk').after(c);ST18.paint();
  c.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;if(b.id==='st18Save')ST18.save();else if(b.id==='st18Open')document.getElementById('st18File').click();else if(b.id==='st18Go')ST18.apply();else if(b.id==='st18No'){ST18.imp=null;ST18.drawImp()}});
  c.querySelector('#st18File').addEventListener('change',e=>{const f=e.target.files&&e.target.files[0];e.target.value='';if(!f)return;const r=new FileReader();r.onload=()=>ST18.load(String(r.result||''));r.onerror=()=>toast('That file could not be read.');r.readAsText(f)})}};
{const _o18=openSettings;openSettings=function(){const x=_o18.apply(this,arguments);try{ST18.build();ST18.paint()}catch(e){console.warn('Settings file (ST-S18)',e)}return x}}
{const _t18=ST5.tick;ST5.tick=function(){const x=_t18.apply(this,arguments);try{if(!ST18.done)ST18.build()}catch(e){}return x}}
'''.replace('@V@',V)
rep("/* ===== lane E (task IN-X17): band listen on any spectrum.",BLOCK+"/* ===== lane E (task IN-X17): band listen on any spectrum.")
m=re.findall(r"const VERSION='([0-9.]+)'",s);assert len(m)==1
rep("const VERSION='"+m[0]+"'","const VERSION='"+V+"'")
open(P,'w',encoding='utf-8').write(s);print('ok',m[0],'->',V)
