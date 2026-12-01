# S18: a thin progress line at the top of the window. ovProg(id, f|null|'end', label): visible within one frame; wired to export and project open.
p='index.html';s=open(p,encoding='utf-8').read()
def rep(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:60]);s=s.replace(a,b)
BLOCK='''/* ===== lane F (task OV7/S18): the progress line =====
   ovProg(id,f,label): f 0..1 = a filled bar, null = a moving stripe (unknown length), 'end' = done. Any lane can call it for work longer than ~100 ms:
   the line is on screen the next frame, so the click is answered at once. A line nobody updates for 20 s (8 s when f is null) closes itself. */
const OVP={m:new Map(),el:null};
function ovProg(id,f,label){try{if(f==='end'||f>=1){OVP.m.delete(id)}else OVP.m.set(id,{f:f==null?null:Math.max(0,+f||0),label:label||'',at:performance.now()});ovProgDraw()}catch(e){}}
function ovProgDraw(){const now=performance.now();for(const[k,v]of OVP.m)if(now-v.at>(v.f==null?8000:20000))OVP.m.delete(k);
  if(!OVP.el){if(!document.body)return;const d=document.createElement('div');d.id='ovp';d.setAttribute('role','progressbar');d.innerHTML='<i></i>';document.body.appendChild(d);OVP.el=d}
  const el=OVP.el,a=[...OVP.m.values()];el.classList.toggle('on',!!a.length);if(!a.length){clearTimeout(OVP.t);return}
  const known=a.filter(v=>v.f!=null),f=known.length?Math.min(...known.map(v=>v.f)):null,i=el.firstChild;el.classList.toggle('ind',f==null);i.style.width=f==null?'':(f*100).toFixed(1)+'%';
  const lab=(a[a.length-1].label)||'';el.title=lab;el.setAttribute('aria-label',lab||'Working');if(f!=null)el.setAttribute('aria-valuenow',Math.round(f*100));else el.removeAttribute('aria-valuenow');
  clearTimeout(OVP.t);OVP.t=setTimeout(ovProgDraw,2000)}
'''
CSS='''#ovp{position:fixed;left:0;top:0;right:0;height:2px;z-index:99999;pointer-events:none;opacity:0;transition:opacity 50ms ease-out;overflow:hidden}#ovp.on{opacity:1}
#ovp i{display:block;height:100%;width:0;background:var(--amber,#f5a524);box-shadow:0 0 6px rgba(245,165,36,.6);transition:width 120ms ease-out}
#ovp.ind i{width:30%;animation:ovpS 1s linear infinite}@keyframes ovpS{from{margin-left:-30%}to{margin-left:100%}}
body.lkm1 #ovp,body.lite #ovp{transition:none}body.lkm1 #ovp.ind i{animation:none;width:100%;opacity:.6}@media (prefers-reduced-motion:reduce){#ovp i{transition:none}#ovp.ind i{animation:none;width:100%;opacity:.6}}
'''
rep('function askChoice(',BLOCK+'function askChoice(')
i=s.index('</style>');s=s[:i]+CSS+s[i:]
rep('function exProg(p,t,det){exTop(p,t);','function exProg(p,t,det){try{ovProg(\'export\',p>=1?\'end\':p,t)}catch(e){}exTop(p,t);')
rep("async function openProjectBlob(f,h){const _ex=","async function openProjectBlob(f,h){try{ovProg('open',null,'Opening '+f.name)}catch(e){}const _ex=")
rep("withSplash(()=>{switchProject(id);toast(`Opened ${f.name}.`)})}","withSplash(()=>{switchProject(id);ovProg('open','end');toast(`Opened ${f.name}.`)})}")
open(p,'w',encoding='utf-8').write(s)
