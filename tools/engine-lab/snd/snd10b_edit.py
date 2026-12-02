#!/usr/bin/env python3
"""task SND-10b (lane L): B11 + B14 second half: import wavetables (audio file) and edit them, shared by Wavetable and Venom, saved in the project (S.wtu).
Re-runnable: python3 tools/engine-lab/snd/snd10b_edit.py index.html"""
import sys, os
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
if 'SND10B-js' in s: print('already in'); sys.exit(0)
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:90], s.count(a)); s = s.replace(a, b)
blk = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'snd10b_block.js'), encoding='utf-8').read()
# Wavetable tables
rep("const H=n=>n;switch(name){", "const H=n=>n;{const U=wtuRec(name);if(U)return wtuFrame(U,i,WTF).a}switch(name){")
rep("const WTC=new Map();function wtTab(name){let T=WTC.get(name);if(T)return T;const A=[],W=[];for(let i=0;i<WTF;i++){const a=wtFrame(name,i);A.push(a);",
    "const WTC=new Map();function wtTab(name){let T=WTC.get(name);if(T)return T;const U=wtuRec(name),A=[],W=[],BB=[];for(let i=0;i<WTF;i++){const a=wtFrame(name,i),bb=U?wtuFrame(U,i,WTF).b:null;A.push(a);if(bb)BB.push(bb);")
rep("for(let n=1;n<64;n++)v+=a[n]*Math.sin(2*Math.PI*n*k/P);w[k]=v;", "for(let n=1;n<64;n++)v+=a[n]*Math.sin(2*Math.PI*n*k/P)+(bb?bb[n]*Math.cos(2*Math.PI*n*k/P):0);w[k]=v;")
rep("T={A,W,pw:new WeakMap()};WTC.set(name,T)", "T={A,W,B:U?BB:null,pw:new WeakMap()};WTC.set(name,T)")
rep("for(let n=1;n<WTH;n++)im[n]=T.A[i][n];m[i]=", "for(let n=1;n<WTH;n++){im[n]=T.A[i][n];if(T.B)re[n]=T.B[i][n]}m[i]=")
rep("for(let k=0;k<NP;k++){const c2=2*Math.cos(2*Math.PI*k/NP);let s1=Math.sin(2*Math.PI*k/NP),s0=0,v=0;for(let n=1;n<WTH;n++){v+=a[n]*s1;const t=c2*s1-s0;",
    "const bb=T.B&&T.B[f];for(let k=0;k<NP;k++){const c2=2*Math.cos(2*Math.PI*k/NP);let s1=Math.sin(2*Math.PI*k/NP),s0=0,u1=Math.cos(2*Math.PI*k/NP),u0=1,v=0;for(let n=1;n<WTH;n++){v+=a[n]*s1;if(bb){v+=bb[n]*u1;const q=c2*u1-u0;u0=u1;u1=q}const t=c2*s1-s0;")
# Venom: the table builder exposes its list; user tables are 16+k
rep("return{TS,NF,NM,NAMES,build}})();", "return{TS,NF,NM,NAMES,build,DEF}})();", 2)
rep("function vnTab(i){return VNTAB[i]||(VNTAB[i]=VT.build(i))}", "function vnTab(i){return VNTAB[i]||(VNTAB[i]=(i>=16&&wtuVnReg(i-16),VT.build(i)))}")
rep("const vnSel=(I,k,opts,cls)=>`<select data-vn=\"${k}\" class=\"${cls||''}\" aria-label=\"${k}\">${opts.map((n,i)=>`<option value=\"${i}\"${(vnV(I,k)|0)===i?' selected':''}>${esc(n)}</option>`).join('')}</select>`;",
    "const vnSel=(I,k,opts,cls)=>`<select data-vn=\"${k}\" class=\"${cls||''}\" aria-label=\"${k}\">${opts.map((n,i)=>{const v=Array.isArray(n)?n[0]:i,nm=Array.isArray(n)?n[1]:n;return`<option value=\"${v}\"${(vnV(I,k)|0)===v?' selected':''}>${esc(nm)}</option>`}).join('')}</select>`;")
rep("<label>A${vnSel(I,'aw',VNTN_)}</label><label>B${vnSel(I,'bw',VNTN_)}</label></div>", "<label>A${vnSel(I,'aw',wtuVnNames())}</label><label>B${vnSel(I,'bw',wtuVnNames())}</label><button data-wtued class=\"wtub\" title=\"Import or edit your own wavetables\">Tables…</button></div>")
rep("${vnSel(I,s+'w',VNTN_)}${vnSel(I,s+'wm',VNWRP)}", "${vnSel(I,s+'w',wtuVnNames())}${vnSel(I,s+'wm',VNWRP)}<button data-wtued class=\"wtub\" title=\"Import or edit your own wavetables\">Tables…</button>")
# Wavetable device
rep("${sel('wt',Object.entries(WTN))}", "${sel('wt',Object.entries(WTN).concat(wtuNames()))}<button data-wtued class=\"wtub\" title=\"Import or edit your own wavetables\">Tables…</button>")
rep("txt(g,(WTN[I.wt||'basic']||'')+", "txt(g,(WTN[I.wt||'basic']||(wtuRec(I.wt)||{name:''}).name)+")
# the block goes before the Wavetable presets
rep("const wt0={wt:'basic',pos:.2,", blk + "const wt0={wt:'basic',pos:.2,")
# the click handler of the editor button must find the Venom window's track
rep("const t=curT();if(t&&t.inst&&(t.inst.preset==='wtab'||t.inst.preset==='venom'))wtuEOpen(t);return}", "const t=bt.closest('#vnWin')?vnWinT():curT();if(t&&t.inst&&(t.inst.preset==='wtab'||t.inst.preset==='venom'))wtuEOpen(t);return}")
# styles (appended to the Wavetable styles)
rep(".wtks{display:flex;flex-direction:column;gap:8px;align-self:center}", ".wtks{display:flex;flex-direction:column;gap:8px;align-self:center}.wtub{min-height:22px;font-size:var(--fs1);padding:0 8px}.wtue{display:flex;flex-direction:column;gap:6px}.wtur{display:flex;gap:6px;flex-wrap:wrap;align-items:center}.wtue canvas{width:100%;border-radius:6px;background:rgba(127,127,127,.1);touch-action:none;cursor:crosshair}.wtuh{font-size:var(--fs1);color:var(--mut,#9aa0ad)}")
open(p, 'w', encoding='utf-8').write(s); print('ok')
