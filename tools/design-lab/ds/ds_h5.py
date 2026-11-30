#!/usr/bin/env python3
"""task DS H5 (with H18): at a much larger track height the header's pan becomes a full dial with the stereo field behind it, like the mixer's (class huge on #hdrin from 150 px)."""
import sys
P='index.html';s=open(P,encoding='utf-8').read()
if 'task DS H5' in s: print('already applied');sys.exit(0)
a="e=wr}/* live fix: the slider stays too, shown when the tracks are small */"
assert s.count(a)==1
b="e=wr;/* task DS H5: a full dial for very tall tracks (shown by CSS when #hdrin.huge) */{const fd=document.createElement('div');fd.innerHTML=ctl('kn','hp:'+t.id,'Pan',C.spec,C.get,C.set,C.after);const ke=fd.firstElementChild;ke.title='Pan: drag up or down, shift for fine, double-click to centre. The dot on the rim shows where the sound really sits: green when it is in the centre.';const sv=ke.querySelector('svg');if(sv){sv.setAttribute('viewBox','-2 -2 40 40');sv.insertAdjacentHTML('beforeend','<line class=\"pbz\" x1=\"18\" y1=\"3.2\" x2=\"18\" y2=\"7.8\"/><circle class=\"pbm\" r=\"1.9\" cx=\"18\" cy=\"-1.3\"/>')}paintCtl(ke);const w2=document.createElement('div');w2.className='lfpw lfpf';w2.dataset.k='kn';w2.dataset.id=t.id;const c2=document.createElement('canvas');c2.className='w9pf';c2.setAttribute('aria-hidden','true');ke.prepend(c2);w2._w9c=c2;w2.appendChild(ke);zw.appendChild(w2)}}/* live fix: the slider stays too, shown when the tracks are small */"
s=s.replace(a,b)
a2="hdrin.classList.toggle('big',V.th>=92);"
assert s.count(a2)==1
s=s.replace(a2,a2+"hdrin.classList.toggle('huge',V.th>=150);")
css="""/* task DS H5: very tall tracks: the pan is a full dial with the stereo field; the half dial steps aside */
html body #hdrin .lfpf{display:none}html body #hdrin#hdrin.huge .hdr.hdr .zw>.lfpw:not(.lfpf){display:none!important}html body #hdrin#hdrin.huge .hdr.hdr .zw>.lfpf{display:flex!important;flex:none}html body #hdrin#hdrin.huge .hdr.hdr .zw>.lfpf .kn{width:auto!important;flex-direction:row;gap:4px;align-items:center}html body #hdrin#hdrin.huge .hdr.hdr .zw>.lfpf .kn svg{width:min(64px,calc(var(--th) * .24))!important;height:min(64px,calc(var(--th) * .24))!important}html body #hdrin#hdrin.huge .hdr.hdr .zw>.lfpf .kn span{display:none}html body #hdrin .lfpf svg .pbz{stroke:rgba(255,255,255,.55);stroke-width:1.3;stroke-linecap:round}html body #hdrin .lfpf.pbok svg .pbm,html body #hdrin .lfpf.pbok svg .pbz{fill:#3ecf8e;stroke:#3ecf8e}html body #hdrin .lfpf svg .pbm{fill:#f5c84c;stroke:#07080b;stroke-width:.8}html body #hdrin .lfpf.pbs svg .pbm{fill:#6d7383}
"""
m="/* live fix (above): track header rows"
assert s.count(m)==1
s=s.replace(m,css+m)
open(P,'w',encoding='utf-8').write(s);print('ok')
