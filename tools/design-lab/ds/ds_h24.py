#!/usr/bin/env python3
"""task DS H24: a 12-column grid for the track header controls (real headers, the editor and the thumbnails share it).
Re-run on a fresh index.html: python3 tools/design-lab/ds/ds_h24.py index.html"""
import sys
F = sys.argv[1]; s = open(F, encoding='utf-8').read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:80])
    s = s.replace(a, b)

# 1. spans: each control takes some grid blocks (normal / three rows only / one-row headers)
rep("const HCZ={ctx:0,drag:null};",
"""const HCZ={ctx:0,drag:null};
/* task DS H24: the controls sit on a 12-column grid. [normal, three rows or fewer, one-row headers] blocks per control; the real headers, the editor and the thumbnails all use hczSp */
const HCZSP={vol:[7,5,5],pan:[5,3,3],mute:[2,2,2],solo:[2,2,2],arm:[2,2,2],edit:[2,2,2],read:[2,2,2],write:[2,2,2],lanes:[3,3,3],freeze:[2,2,2],byp:[2,2,2],out:[2,2,2],sends:[2,2,2],color:[2,2,2]};
function hczSp(e,k,pk,ms){const c=hczGet();pk=pk||c.pan;ms=ms||c.ms;let a=(HCZSP[k]||[2,2,2]).slice();
  if(k==='pan'&&pk==='round')a=[4,3,3];if((k==='mute'||k==='solo')&&ms==='large')a=[3,3,3];
  e.style.setProperty('--sp',a[0]);e.style.setProperty('--spc',a[1]);e.style.setProperty('--spt',a[2]);return e}
const HCZTH=114;/* the editing height: name row and four rows of controls */""")

# 2. real headers
rep("if(e)((k==='mute'||k==='solo')&&c.order.indexOf(k)<2?r1:zw).appendChild(e)}",
    "if(e){hczSp(e,k,c.pan,c.ms);((k==='mute'||k==='solo')&&c.order.indexOf(k)<2?r1:zw).appendChild(e)}}")
rep("w2.appendChild(ke);zw.appendChild(w2)}}", "w2.appendChild(ke);hczSp(w2,'pan',c.pan,c.ms);zw.appendChild(w2)}}")
rep("sl.classList.add('lfps');zw.appendChild(sl)}", "sl.classList.add('lfps');hczSp(sl,'pan',c.pan,c.ms);zw.appendChild(sl)}")

# 3. thumbnails and the editor's own copy: real name, icon and colour; the real fader design; spans
rep("hczCtlHtml(k,c){const B=", "hczCtlHtml(k,c){const B=")
rep("if(k==='vol')return ctl('hb','zz:vol','Volume',SPEC_VOL,()=>1,()=>{});", "if(k==='vol')return ctl('hb','hd:lfz','Volume',SPEC_VOL,()=>1,()=>{});")
rep("if(k==='pan')return ctl(c.pan==='half'?'hp':c.pan==='round'?'kn':'hb','zz:pan','Pan',SPEC_PAN,()=>0,()=>{});", "if(k==='pan')return ctl(c.pan==='half'?'hp':c.pan==='round'?'kn':'hb','hp:lfz','Pan',SPEC_PAN,()=>0,()=>{});")
rep("function hczMini(c,o){o=o||{};hczCss();const th=o.th||96,", """function hczReal(){const h=[...hdrin.querySelectorAll('.hdr')].filter(h=>{const t=trkById(h.dataset.id);return t&&(t.kind==='inst'||t.kind==='audio')})[0];if(!h)return{};const n=h.querySelector('.nm'),p=h.querySelector('.pic');return{name:n&&n.textContent.trim(),pic:p&&p.innerHTML,col:h.style.getPropertyValue('--c')||getComputedStyle(h).getPropertyValue('--c')}}
function hczMini(c,o){o=o||{};hczCss();const th=o.th||HCZTH,""")
rep("""<div class="hdr" style="--c:${o.col||'#4cc9f0'}">${o.bare?'':`<div class="tc"><b>1</b>${ICK}</div><div class="ms"><div class="pic">${ICK}</div></div>`}""",
    """<div class="hdr" style="--c:${o.col||RL.col||'#4cc9f0'}">${o.bare?'':`<div class="tc"><b>1</b>${ICK}</div><div class="ms"><div class="pic">${RL.pic||ICK}</div></div>`}""")
rep("""<span class="nm">${esc(o.name||'Track')}</span>""", """<span class="nm">${esc(o.name||RL.name||'Track')}</span>""")
rep("keys=o.keys||c.order;w.className=hczCls(", "keys=o.keys||c.order,RL=o.bare?{}:hczReal();w.className=hczCls(")
rep("e.dataset.zk=k;e.removeAttribute('title');zw.appendChild(e)}", "e.dataset.zk=k;e.removeAttribute('title');hczSp(e,k,c.pan,c.ms);if(k==='pan'&&c.pan==='half'){const sv=e.querySelector('svg');if(sv)sv.insertAdjacentHTML('beforeend',S1PZ+'<circle class=\"pbm\" r=\"2.1\" cx=\"24\" cy=\"0.7\"/>')}zw.appendChild(e)}")
rep("for(const e of w.querySelectorAll('[data-c]'))e.removeAttribute('data-c');CT.delete('zz:vol');CT.delete('zz:pan');",
    "for(const e of w.querySelectorAll('[data-c]'))e.setAttribute('data-c',e.getAttribute('data-c').split(':')[0]+':lfz');CT.delete('hd:lfz');CT.delete('hp:lfz');")
# painting needs the control registered while paintAll runs: hczCtlHtml registers hd:lfz / hp:lfz, paintAll paints, then they are removed above (same order as before)

# 4. editing height 114 everywhere the editor used 96
rep("th=th||96;d.style.width", "th=th||HCZTH;d.style.width")
rep("e.appendChild(hczThumb(hczGet(),e.clientWidth>20?e.clientWidth/216:.4,96))", "e.appendChild(hczThumb(hczGet(),e.clientWidth>20?e.clientWidth/216:.4,HCZTH))")
rep("n=hczThumb(HCZP[a[1]].c,.62,96)", "n=hczThumb(HCZP[a[1]].c,.62,HCZTH)")
rep("hczMini(c,{main:1,th:96})", "hczMini(c,{main:1,th:HCZTH})")
rep("if(!p||p.hidden){const th=96;", "if(!p||p.hidden){const th=HCZTH;")
rep("Opening it sets the tracks to 96 px, where every row shows;", "Opening it sets the tracks to 114 px (H24), where all five rows show;")

# 5. 'Everything' fills the rows
rep("all:{n:'Everything',s:'every control',c:{order:['vol','mute','solo','arm','edit','read','pan','write','lanes','freeze','byp','out','sends','color'],icon:'normal',pan:'slider',ms:'normal',meter:1}}",
    "all:{n:'Everything',s:'every control',c:{order:['mute','solo','vol','pan','arm','edit','read','write','lanes','freeze','byp','out','sends','color'],icon:'normal',pan:'slider',ms:'normal',meter:1}}")

# 6. the grid CSS (after the last #hdrin.hcz nano rule block)
anchor = "#hdrin.hcz.hcz.nano .hdr .zw .hpd,#hdrin.hcz.hcz.nano .hdr .zw .kn{height:11px}"
assert s.count(anchor) == 1
css = """/* task DS H24: the controls on a 12-column grid; --sp / --spc / --spt are the blocks each takes (normal, three rows or fewer, one-row headers). Rows beyond the height are cut, bottom first. The editor draws the grid faintly. */
html body #hdrin#hdrin.hcz.hcz .hdr.hdr .zm .zw{display:grid!important;overflow:hidden!important;height:auto!important;grid-template-columns:repeat(12,minmax(0,1fr));grid-auto-rows:calc(var(--zp,21px) - 3px);gap:3px;align-content:start;align-items:stretch;position:relative;max-height:calc(round(down,calc(var(--th) - 27px),var(--zp,21px)) - 3px)!important}
html body #hdrin#hdrin.hcz.hcz.noaut .hdr.hdr .zm .zw{grid-auto-flow:row dense}
html body #hdrin#hdrin.hcz.hcz.tiny .hdr.hdr .zm .zw{grid-auto-rows:min(15px,calc(var(--th) - 20px));max-height:min(15px,calc(var(--th) - 20px))!important}
html body #hdrin#hdrin.tiny .hdr.hdr .zr1{height:16px!important}
html body #hdrin#hdrin.tiny .hdr.hdr .zr1 button[data-a]{height:16px!important;min-height:16px!important;width:22px!important}
html body #hdrin#hdrin.hcz.hcz.micro .hdr.hdr .zm .zw{grid-auto-rows:var(--zm1,14px);max-height:var(--zm1,14px)!important}
html body #hdrin#hdrin.hcz.hcz.nano .hdr.hdr .zm .zw{grid-auto-rows:var(--zn1,11px);max-height:var(--zn1,11px)!important}
html body #hdrin.hcz.hcz .hdr .zw>*:not(#_a):not(#_b){grid-column:span var(--sp,2);min-width:0!important;width:auto!important;max-width:none!important;align-self:center}
html body #hdrin.hcz.hcz.noaut .hdr .zw>*:not(#_a):not(#_b){grid-column:span var(--spc,2)}
html body #hdrin.hcz.hcz.tiny .hdr .zw>*:not(#_a):not(#_b){grid-column:span var(--spt,2)}
html body #hdrin.hcz.hcz .hdr .zw>button:not(#_a):not(#_b){height:auto!important;min-height:0!important;align-self:stretch;flex:none!important}
html body #hdrin.hcz.hcz.small .hdr .zw>.lfpw:not(#_a):not(#_b){display:none!important}
html body #hdrin.hcz.hcz.huge .hdr .zw>.lfpf:not(#_a):not(#_b){grid-column:1/-1}
html body #hdrin.hcz.hcz .hdr .zw>.zb.zbyp:not(#_a):not(#_b),html body #hdrin.hcz.hcz .hdr .zw>.lnb:not(#_a):not(#_b){padding:0!important}
html body #hdrin.hcz.hcz.tiny .hdr .zw>*:not(#_a):not(#_b){font-size:var(--fs1)!important}
html body #hdrin.hcz.hcz .hdr .zw>.lfpf:not(#_a):not(#_b),html body #hdrin.hcz.hcz .hdr .zw>.lfps:not(#_a):not(#_b){align-self:stretch}
#hczEd .lfzlive .zw::before{content:'';position:absolute;inset:0;pointer-events:none;z-index:0;background-image:linear-gradient(90deg,rgba(255,255,255,.1) 1px,transparent 1px),linear-gradient(rgba(255,255,255,.1) 1px,transparent 1px);background-size:calc((100% + 3px) / 12) 100%,100% var(--zp,21px);box-shadow:inset -1px -1px 0 rgba(255,255,255,.07)}
#hczEd .lfzlive .zm .zw{min-height:calc(round(down,calc(var(--th) - 27px),var(--zp,21px)) - 3px)}
#hczEd .lfzlive.tiny .zm .zw{min-height:0}
#hczEd .lfzlive.tiny .zw::before{background-size:calc((100% + 3px) / 12) 100%,100% var(--zp1,18px)}
"""
rep(anchor, css + anchor)
# 7. live fix rules that laid .zw out with flex (folded into the grid above): removed
rep("html body #hdrin#hdrin.small .hdr.hdr .zw>.hpd,html body #hdrin#hdrin.small .hdr.hdr .zw>.kn,html body #hdrin#hdrin.small .hdr.hdr .zw>button{display:none!important}", "html body #hdrin#hdrin.small .hdr.hdr .zw>.lfpw:not(.lfpf){display:none!important}")
rep("html body #hdrin#hdrin.small .hdr.hdr .zw>.lfps{flex:0 0 54px!important;width:54px!important;height:10px!important;min-height:10px!important;align-self:center}", "html body #hdrin#hdrin.small .hdr.hdr .zw>.lfps{height:12px!important;min-height:12px!important;align-self:center}")
rep("html body #hdrin#hdrin .hdr.hdr .zw{display:flex!important;flex-wrap:wrap!important;align-items:center;gap:2px 4px;height:auto!important;max-height:none!important;overflow:visible!important;min-width:0}html body #hdrin#hdrin .hdr.hdr .zw>.hb:not(.pan){flex:1 1 calc(100% - 58px)!important;min-width:60px;width:auto!important;max-width:none!important}", "")
rep("html body #hdrin#hdrin .hdr.hdr .zw>.hpd,html body #hdrin#hdrin .hdr.hdr .zw>.kn{flex:none;width:50px!important}html body #hdrin#hdrin .hdr.hdr .zw>button{flex:1 1 16px;max-width:28px;min-width:0!important;position:static!important;transform:none!important;width:auto!important;height:18px!important;min-height:18px!important}html body #hdrin#hdrin .hdr.hdr .zw>button.lnb{flex:1 1 22px;max-width:38px;width:auto!important}", "html body #hdrin#hdrin .hdr.hdr .zw>.hpd,html body #hdrin#hdrin .hdr.hdr .zw>.kn{flex:none}html body #hdrin#hdrin .hdr.hdr .zw>button{position:static!important;transform:none!important}")
open(F, 'w', encoding='utf-8').write(s)
print('ok')
