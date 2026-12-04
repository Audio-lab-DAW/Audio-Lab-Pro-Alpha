#!/usr/bin/env python3
"""Task P1G: Ableton Push 1, second round (brightness sliders, touch read-outs, song position, a MIDI controllers tab in Settings).
   Anchored, re-runnable on a fresh index.html:  python3 tools/feature-lab/ft/p1g.py [index.html] [version]
   It takes out task P1F's 1.5 s tempo and master hold (6) and its pad-only brightness (7), which P1G replaces; the rest of P1F stays."""
import sys, os, re
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
VER = sys.argv[2] if len(sys.argv) > 2 else None
H = os.path.dirname(os.path.abspath(__file__))
s = open(F, encoding='utf-8').read()
if '(task P1G)' in s: sys.exit('already applied')
blk = open(os.path.join(H, 'p1g_block.js'), encoding='utf-8').read().rstrip('\n')
m = re.search(r"const VERSION='(\d\.\d{3})'", s); cur = m.group(1)
if not VER: VER = '0.%03d' % (int(cur[2:]) + 1)
blk = blk.replace('/* v0.600 (task P1G)', '/* v%s (task P1G)' % VER, 1)
a = "const VERSION='%s'" % cur
assert s.count(a) == 1; s = s.replace(a, "const VERSION='%s'" % VER)
for need in ("function p1Line(d,i,txt){", "const P1B={CC:{play:85,", "const p1cOn=d=>", "const ST5P=[", "function ctlPage(host){", "const p1fMapped=(d,type,ch,num,any)=>",
             "const ctlLabel=id=>", "function barPos(b){"):
    assert s.count(need) == 1, need[:60]
i0 = s.index('(task P1F)'); i1 = s.index("FT_HOOKS.push1Use=name=>", i0); i1 = s.index('\n', i1) + 1
P = s[i0:i1]
def cut(a, b='', n=1):
    global P
    assert P.count(a) == n, (P.count(a), a[:80]); P = P.replace(a, b)
def cut_lines(prefix):
    global P
    L = P.split('\n'); k = [j for j, x in enumerate(L) if x.startswith(prefix)]
    assert len(k) == 1, (len(k), prefix); del L[k[0]]; P = '\n'.join(L)
# P1F 6: the tempo, master and swing overlay with its 1.5 s hold (P1G shows them only while touched)
for pre in ("const p1fSwing=d=>", "function p1fOv(d,k,hold){", "  if(!hold&&!P.tch.has(k))P.ovT=setTimeout(", "function p1fOvTxt(d,i,txt){",
            "  if(o.k==='tempo')s=i===0?'Tempo  '", "  else if(o.k==='master'){const C=CT.get('ms')", "  else{const m=p1fSwing(d)", "  s=s.slice(0,33).padEnd(34);return o.k==='master'",
            "{const _l=p1Line;p1Line=function(d,i,txt){try{if(d&&d.p1f&&d.p1f.ov", "/* 6. tempo, master (and swing when mapped) on the display */"):
    cut_lines(pre)
cut_lines("  if((c===0x90||c===0x80)&&a[1]>=8&&a[1]<=10&&!ML.on){const k=a[1]===10?'tempo'")
cut_lines("    if(k!=='swing'||p1fSwing(d)){if(on)P.tch.add(k)")
cut_lines("  if(c===0xB0&&(a[1]===P1B.TEMPO||a[1]===P1B.MASTER||a[1]===15)&&!ML.on){const k=")
cut_lines("    if(k==='swing'?!p1fSwing(d):p1fMapped(d,'cc',ch,a[1],true))return _m.apply(this,arguments);P.ov={k};")
# P1F 7: pad brightness (P1G's sliders cover the pads, both rows and the buttons)
for pre in ("/* 7. pad brightness */", "const p1fPb=()=>", "function p1fDim(c){", "function p1fBright(v){", "{const _s=ctlSend;ctlSend=function(d,bytes){try{if(d&&d.prof&&d.prof.id==='push1'&&bytes&&bytes.length===3&&bytes[0]===0x90",
            "  const w=b.querySelector('.p1set .cbar');if(w&&!w.querySelector('[data-p1f=\"pb\"]')){", "    const l=document.createElement('label');l.title=tip;l.innerHTML=`Pad brightness",
            "    l.querySelector('select').addEventListener('change',e=>{e.stopPropagation();p1fBright("):
    cut_lines(pre)
cut("   6. Tempo (touch note 10, CC 14) and master (touch note 8, CC 79) show their value on the display (swing, touch 9 and CC 15, when mapped),\n      back to the normal view 1.5 s after the last touch or turn.\n   7. Pad brightness (UI.p1.pb: full, med, low): the 64 pads in the darker shades of the same palette colours; buttons and display unchanged.\n   Event driven: nothing runs while the Push is still (one 1.5 s timer after a touch or turn of those knobs). */",
    "   6 and 7 (the tempo and master read-out with its 1.5 s hold, Pad brightness) were replaced by task P1G.\n   Event driven: nothing runs while the Push is still. */")
assert 'p1fOv' not in P and 'p1fDim' not in P and 'p1fSwing' not in P and 'p1fBright' not in P
s = s[:i0] + P + s[i1:]
# after task P1F's block, before FT-F1
a = "/* v0.255 (task FT-F1): linked clips."
assert s.count(a) == 1
i = s.index(a)
s = s[:i] + blk + "\n" + s[i:]
assert s.index('(task P1F)') < s.index('(task P1G)') < s.index(a)
open(F, 'w', encoding='utf-8').write(s)
print('ok', cur, '->', VER)
