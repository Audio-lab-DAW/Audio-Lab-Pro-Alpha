# task OV H12 + H13 (lane F): mixer view picker (#w9m) on the glass, tiles, icons, Fun sub-menu, hover tip; notifications drop-down on the real glass
import re
p='index.html';s=open(p,encoding='utf8').read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:70],s.count(a));s=s.replace(a,b)
# ---- CSS: drop the old #w9m rules (lines of the old picker), add the new ones
lines=s.split('\n');out=[];dropped=0
for l in lines:
    if re.match(r'#w9m (\.w9h|\.w9g|button\{|\.w9t|\.w9s|\.w9p|\.w9f)',l) or l.startswith('#w9m button:hover'):dropped+=1;continue
    out.append(l)
assert dropped==10,dropped
s='\n'.join(out)
rep("#w9m{position:fixed;z-index:9790;padding:6px;border-radius:11px;background:rgba(22,24,31,.95);border:1px solid rgba(255,255,255,.11);box-shadow:0 14px 38px rgba(0,0,0,.55);",
    "#w9m{position:fixed;z-index:9790;padding:7px;border-radius:14px;background:rgba(var(--gtr),var(--ga));border:1px solid rgba(255,255,255,.14);box-shadow:0 14px 38px rgba(0,0,0,.5),inset 0 1px 0 rgba(255,255,255,.1);")
rep("body.fxmin #w9m{background:#181a20}",
"""body.fxmin #w9m{background:#181a20}
/* task OV H12: the picture picker. Big square tiles, icons for pan and channel actions, the Fun tile has an arrow to its illustrated sub-menu. Glass comes from the engine (#w9m is a menu face), no backdrop-filter. */
#w9m .w9h{display:flex;align-items:center;justify-content:space-between;gap:10px;padding:1px 3px 6px;min-height:20px}#w9m .w9h b{font-weight:var(--fw6);font-size:var(--fs2);color:#f0f2f6;max-width:170px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
#w9m .w9h i{font-style:normal;font-size:var(--fs1);color:#9cc0ff;background:rgba(76,141,255,.16);border-radius:8px;padding:1px 7px}
#w9m .w9h .w9bk{display:flex;align-items:center;gap:4px;border:0;background:none;color:#f0f2f6;font:inherit;font-size:var(--fs2);font-weight:var(--fw6);padding:2px 6px 2px 2px;border-radius:6px;cursor:pointer}#w9m .w9h .w9bk svg{width:14px;height:14px}
#w9m .w9g{display:grid;grid-template-columns:repeat(3,84px);gap:5px}
#w9m button{font:inherit;color:inherit;cursor:pointer;border:1px solid rgba(255,255,255,.08);background:rgba(255,255,255,.035);border-radius:9px;margin:0;min-height:0;padding:0}
#w9m button:hover{background:rgba(255,255,255,.09)}#w9m button.on{border-color:rgba(76,141,255,.95);box-shadow:0 0 0 1px rgba(76,141,255,.5),0 0 10px rgba(76,141,255,.25)}
#w9m .w9tw{position:relative;width:84px;height:84px}
#w9m .w9t{position:relative;display:block;width:84px;height:84px;overflow:hidden}#w9m .w9t canvas,#w9m .w9t svg.w9il{position:absolute;left:0;top:0;width:100%;height:100%;display:block;border-radius:8px;background:#07080b}
#w9m .w9t span{position:absolute;left:0;right:0;bottom:0;padding:11px 4px 4px;font-size:var(--fs1);font-weight:var(--fw6);line-height:1;text-align:center;color:#fff;background:linear-gradient(transparent,rgba(5,6,10,.82));white-space:nowrap;pointer-events:none}
#w9m .w9ar{position:absolute;right:3px;top:3px;width:22px;height:20px;display:grid;place-items:center;border-radius:6px;background:rgba(10,11,16,.72);border-color:rgba(255,255,255,.2);color:#e6ecfa}#w9m .w9ar svg{width:12px;height:12px}
#w9m .w9s{font-size:var(--fs1);font-weight:var(--fw6);color:#8c92a2;padding:7px 3px 3px}
#w9m .w9p{display:grid;grid-template-columns:repeat(4,1fr);gap:5px}#w9m .w9p button{display:flex;flex-direction:column;align-items:center;gap:3px;padding:5px 2px 4px}#w9m .w9p svg{width:40px;height:24px;color:#cfd6e4}#w9m .w9p button.on svg{color:#fff}#w9m .w9p span{font-size:var(--fs1);white-space:nowrap;color:#c9ceda}
#w9m .w9f{display:flex;gap:5px;margin-top:7px}#w9m .w9f button{flex:1;display:flex;align-items:center;justify-content:center;gap:6px;padding:6px 8px;font-size:var(--fs1);white-space:nowrap}#w9m .w9f svg{width:18px;height:18px;flex:none;color:#cfd6e4}#w9m .w9hint{font-size:var(--fs1);color:#7f8596;padding:2px 3px;max-width:252px;line-height:1.25}""")
# ---- H13: the notifications drop-down on the real glass (no CSS blur; the engine face under #ctxm gives the frosting and the bend)
rep("html body #ctxm.ovnLogM{background:rgba(28,30,38,.62)!important;backdrop-filter:blur(18px) saturate(1.4)!important;-webkit-backdrop-filter:blur(18px) saturate(1.4)!important;border:1px solid rgba(255,255,255,.14)!important;",
    "html body #ctxm.ovnLogM{background:rgba(var(--gtr),var(--ga))!important;border:1px solid rgba(255,255,255,.14)!important;")
# ---- JS: the picker
a=s.index("const W9PAN=[");b=s.index("function w9Close()")
s=s[:a]+r'''const W9PAN=[['auto','Auto','Slider, or a half dial when the channels are thin','<path d="M2 17h17"/><circle cx="9" cy="17" r="2.4" fill="currentColor"/><path d="M23 18a6.5 6.5 0 0 1 13 0"/><path d="M29.5 18l2.6-4.6"/>'],
 ['slider','Slider','A slider from left to right','<path d="M3 13h34"/><path d="M3 9v8M20 10v6M37 9v8" opacity=".55"/><circle cx="20" cy="13" r="3.4" fill="currentColor"/>'],
 ['half','Half','A half dial, like a gauge','<path d="M5 19a15 15 0 0 1 30 0" opacity=".55"/><path d="M20 19 26 9"/><circle cx="20" cy="19" r="2" fill="currentColor"/>'],
 ['full','Full','A round knob','<circle cx="20" cy="12" r="9" opacity=".55"/><path d="M20 12 24.5 5.5"/><circle cx="20" cy="12" r="2" fill="currentColor"/>']];
/* H12: pictures of the Fun view's animations, for its sub-menu (small, flat, no ids) */
const W9FUN={fly:'<g fill="#4cc9f0"><circle cx="18" cy="22" r="5" opacity=".3"/><circle cx="18" cy="22" r="2"/><circle cx="46" cy="16" r="6" opacity=".3"/><circle cx="46" cy="16" r="2.4" fill="#fff"/><circle cx="34" cy="40" r="5" opacity=".3" fill="#3ecf8e"/><circle cx="34" cy="40" r="2" fill="#3ecf8e"/><circle cx="14" cy="46" r="3" opacity=".3"/><circle cx="50" cy="46" r="1.6"/></g>',
 liq:'<path d="M0 30q8-7 16 0t16 0 16 0 16 0v34H0z" fill="#4c8dff" opacity=".75"/><path d="M0 30q8-7 16 0t16 0 16 0 16 0" fill="none" stroke="#dceaf8" stroke-width="2"/><circle cx="20" cy="46" r="2" fill="#dceaf8" opacity=".6"/><circle cx="42" cy="52" r="1.6" fill="#dceaf8" opacity=".6"/>',
 kal:'<g fill="none" stroke="#b583ff" stroke-width="2" stroke-linecap="round"><path d="M32 8v14M32 56V42M8 32h14M56 32H42M15 15l10 10M49 49 39 39M49 15 39 25M15 49l10-10"/><circle cx="32" cy="32" r="6" fill="#4cc9f0" stroke="none"/><circle cx="32" cy="32" r="14" stroke="#4c8dff" opacity=".6"/></g>',
 ball:'<g><path d="M10 52h44" stroke="#3a3f4d" stroke-width="2"/><circle cx="14" cy="44" r="5" fill="#4c8dff"/><circle cx="26" cy="24" r="5" fill="#3ecf8e"/><circle cx="38" cy="34" r="5" fill="#f2c14e"/><circle cx="50" cy="16" r="5" fill="#ff7a6b"/></g><path d="M26 31v10M50 23v22M38 41v6" stroke="#fff" stroke-width="1" stroke-dasharray="2 2" opacity=".4"/>',
 fount:'<g fill="#7fd8ff"><circle cx="32" cy="12" r="2.4"/><circle cx="24" cy="18" r="2.2"/><circle cx="41" cy="19" r="2.2"/><circle cx="17" cy="30" r="2"/><circle cx="47" cy="31" r="2"/><circle cx="32" cy="26" r="2.2"/><circle cx="12" cy="46" r="1.8"/><circle cx="52" cy="46" r="1.8"/></g><path d="M32 54V30M32 54q-8-34-18-8M32 54q8-34 18-8" fill="none" stroke="#7fd8ff" stroke-width="1.4" opacity=".4"/><path d="M8 54h48" stroke="#3a3f4d" stroke-width="2"/>'};
const W9ICO={back:'<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 3 5 8l5 5"/></svg>',
 down:'<svg viewBox="0 0 12 12" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2.5 4.5 6 8l3.5-3.5"/></svg>',
 all:'<svg viewBox="0 0 18 18" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round" aria-hidden="true"><rect x="2" y="3" width="3.6" height="12" rx="1"/><rect x="7.2" y="3" width="3.6" height="12" rx="1"/><rect x="12.4" y="3" width="3.6" height="12" rx="1"/></svg>',
 rst:'<svg viewBox="0 0 18 18" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 7.5a5.5 5.5 0 1 1-.6 4"/><path d="M4 3.5v4h4"/></svg>'};
'''+s[b:]
a=s.index("/* the picture menu: id = a track id");b=s.index("function w9VwLabel()")
s=s[:a]+r'''/* the picture menu: id = a track id or 'master' (this channel only) or null (every channel). H12: big square tiles, a Fun tile with an arrow to its sub-menu */
function w9Menu(x,y,id){w9Close();const one=id!=null,t=one&&id!=='master'?S.tracks.find(q=>q.id===id):null;if(one&&id!=='master'&&!t)return;
  const cur=one?w9VOf(id):(UI.mxView||'wave'),own=one&&(id==='master'?!!S.mxvM:!!t.mxv),n=w9Own(),ps=mxsO().panst||'auto',an=mxOpt('fun','anim')||'fly',nm=one?esc(id==='master'?'Master':t.name):'Every channel';
  const m=document.createElement('div');m.id='w9m';m.setAttribute('role','menu');
  const main=`<div class="w9h"><b>${nm}</b>${own?'<i>own</i>':''}</div>
<div class="w9g">${Object.entries(MXVI).map(([k,v])=>`<div class="w9tw"><button class="w9t${k===cur?' on':''}" data-w9v="${k}" title="${esc(v.l)}: ${esc(v.d)}. Right-click for colours."><canvas class="w9pc" data-id="master" data-hk="w9:${k}" data-v="${k}" aria-hidden="true"></canvas><span>${esc(v.l)}</span></button>${k==='fun'?`<button class="w9ar" data-w9o="fun" aria-label="Fun views" title="Choose the animation">${W9ICO.down}</button>`:''}</div>`).join('')}</div>
<div class="w9s">Pan</div><div class="w9p">${W9PAN.map(([k,l,d,ic])=>`<button class="${k===ps?'on':''}" data-w9p="${k}" title="Pan control: ${esc(l)}. ${esc(d)}. Applies to every channel."><svg viewBox="0 0 40 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" aria-hidden="true">${ic}</svg><span>${esc(l)}</span></button>`).join('')}</div>
<div class="w9f">${one?`<button data-w9a="all" title="Show this picture on every channel and drop the channels' own choices">${W9ICO.all}All channels</button>${own?`<button data-w9a="reset" title="This channel follows the mixer again">${W9ICO.rst}Like mixer</button>`:''}`:(n?`<button data-w9a="clear" title="Channels with their own picture follow this choice again">${W9ICO.rst}Reset ${n}</button>`:'<span class="w9hint">Right-click a strip’s picture for one channel</span>')}</div>`;
  m.innerHTML=main;document.body.appendChild(m);W9.m=m;W9.id=id;W9.pv=[...m.querySelectorAll('canvas.w9pc')];
  const place=()=>{const Z=ZOOM||1,r=m.getBoundingClientRect();m.style.left=clamp(W9.x,4,innerWidth-r.width-6)/Z+'px';m.style.top=clamp(W9.y,4,innerHeight-r.height-6)/Z+'px'};W9.x=x;W9.y=y;place();
  const sub=()=>{/* the illustrated sub-menu of Fun: replaces the tiles (the menu stays one glass face) */
    m.innerHTML=`<div class="w9h"><button class="w9bk" data-w9o="back" aria-label="Back">${W9ICO.back}Fun</button></div><div class="w9g">${MXFUN.map(([k,l,d])=>`<div class="w9tw"><button class="w9t${cur==='fun'&&an===k?' on':''}" data-w9f="${k}" title="${esc(l)}: ${esc(d)}"><svg class="w9il" viewBox="0 0 64 64" aria-hidden="true"><rect width="64" height="64" fill="#0b1222"/>${W9FUN[k]||''}</svg><span>${esc(l)}</span></button></div>`).join('')}</div>`;W9.pv=[];place()};
  m.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;
    if(b.dataset.w9o){if(b.dataset.w9o==='fun')sub();else{m.innerHTML=main;W9.pv=[...m.querySelectorAll('canvas.w9pc')];place()}return}
    if(b.dataset.w9f){const k=b.dataset.w9f;mxSet('fun','anim',k);if(one){if(id==='master')S.mxvM='fun';else t.mxv='fun';changed(false)}else{UI.mxView='fun';saveUI();w9VwLabel()}w9Close();return}
    if(b.dataset.w9v){const k=b.dataset.w9v;if(one){if(id==='master')S.mxvM=k;else t.mxv=k;changed(false)}else{UI.mxView=k;saveUI();w9VwLabel()}w9Close();return}
    if(b.dataset.w9p){mxsSet('panst',b.dataset.w9p);for(const q of m.querySelectorAll('[data-w9p]'))q.classList.toggle('on',q===b);return}
    const a=b.dataset.w9a;if(a==='all'){UI.mxView=cur;saveUI();delete S.mxvM;for(const q of S.tracks)delete q.mxv;changed(false);w9VwLabel();w9Close()}
    else if(a==='reset'){if(id==='master')delete S.mxvM;else delete t.mxv;changed(false);w9Close()}
    else if(a==='clear'){delete S.mxvM;for(const q of S.tracks)delete q.mxv;changed(false);w9Close()}});
  m.addEventListener('contextmenu',e=>{e.preventDefault();e.stopPropagation();const b=e.target.closest('[data-w9v]');if(!b)return;const k=b.dataset.w9v;openMenu(e.clientX,e.clientY,mxMenuItems(k));ctxm.classList.add('mxvm','mxvo')})}
'''+s[b:]
# pan right-click menu: same clearer icons (viewBox 40x24)
rep('ic:`<svg viewBox="0 0 28 16" width="28" height="16" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" aria-hidden="true">${ic}</svg>`,check:ps===k','ic:`<svg viewBox="0 0 40 24" width="30" height="18" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" aria-hidden="true">${ic}</svg>`,check:ps===k')
# ---- hover tip on a strip's picture, with a small illustration (TV key w9v)
rep("const TV={\n","""const TV={
 w9v:'<svg viewBox="0 0 130 44"><rect x="6" y="6" width="34" height="32" rx="4" fill="#0b1222" stroke="#2c3550"/><path d="M10 22 14 14 18 30 22 18 26 26 30 20 36 22" fill="none" stroke="#cfd6e4" stroke-width="1.4"/><path d="M48 12l3 20 4-6 5 8 3-3z" fill="#e6e8ee"><animate attributeName="opacity" values="1;1;.2;1" dur="2.6s" repeatCount="indefinite"/></path><g><animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;.35;.5;.9;1" dur="2.6s" repeatCount="indefinite"/><rect x="66" y="6" width="58" height="32" rx="5" fill="#1d2230" stroke="#3a4260"/><rect x="70" y="10" width="14" height="14" rx="2" fill="#4c8dff"/><rect x="87" y="10" width="14" height="14" rx="2" fill="#3ecf8e"/><rect x="104" y="10" width="14" height="14" rx="2" fill="#b583ff"/><rect x="70" y="27" width="48" height="6" rx="2" fill="#2c3550"/></g></svg>',
""")
rep("const TIPS={\n","const TIPS={\n '#mixWin canvas.mxv':'Strip picture|Right-click to change the view|w9v',\n")
open(p,'w',encoding='utf8').write(s)
print('ok')
