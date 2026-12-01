#!/usr/bin/env python3
"""Task SC-D1 edit script: W5 update moons, W6 export spectrogram (idempotent, anchors asserted unique). python3 tools/design-lab/sc/sc_d1.py [index.html]"""
import sys
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
s = open(F, encoding='utf-8').read()
if 'function scExpFeed' in s: print('already applied'); sys.exit(0)
blk = open('tools/design-lab/sc/sc_d1_block.js', encoding='utf-8').read()
def sub(a, b):
    global s
    assert s.count(a) == 1, ('anchor count', s.count(a), a[:60]); s = s.replace(a, b)
a = "/* W11: baseline with beat ticks in an empty lane"
sub(a, blk + a)
sub("let doneN=0,nextK=0;RB.on=true;", "let doneN=0,nextK=0;const scT0=performance.now();RB.on=true;")
sub("if(cnt>0){outL.set(buf.getChannelData(0).subarray(skip,skip+cnt),dst);outR.set(buf.getChannelData(1).subarray(skip,skip+cnt),dst)}",
    "if(cnt>0){outL.set(buf.getChannelData(0).subarray(skip,skip+cnt),dst);outR.set(buf.getChannelData(1).subarray(skip,skip+cnt),dst);try{if(typeof scExpFeed==='function')scExpFeed(outL,k,n,total,sr,buf,skip,cnt,scT0)}catch(e){}}")
sub(".sciv{position:absolute;inset:0;width:100%;height:100%;pointer-events:none;display:block}",
    ".sciv{position:absolute;inset:0;width:100%;height:100%;pointer-events:none;display:block}\n#scUpdC{flex:none;width:72px;height:46px;display:block;pointer-events:none}body.lite #scUpdC{display:none}\n#scExC{position:absolute;inset:0;width:100%;height:100%;pointer-events:none;display:block}body.lite #scExC{display:none}")
open(F, 'w', encoding='utf-8').write(s); print('applied')
