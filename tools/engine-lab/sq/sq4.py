"""Task SQ4 (lane N): the Limiter style "True peak 4x" (Q13), the export safety limiter on it at -1 dBTP (Q14), the export report (Q15).
Inserts sq4.js after SQ3b part b's block, then small guarded hooks: al-limit runs SQTP for style 'tp4' (one line in the processor),
the style list gets 'True peak 4x', postProc runs the safety limiter and notes the report, doExport passes the checkbox to postProc
instead of renderMix (the old DynamicsCompressor stays for other callers) and adds the report to export-info.txt.
Re-runnable on a fresh file (the block is replaced; the hooks are applied once). Anchors asserted unique.
  python3 tools/engine-lab/sq/sq4.py [index.html]"""
import sys, os, re
H = os.path.dirname(os.path.abspath(__file__))
p = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
s = open(p, encoding='utf-8').read()
js = open(os.path.join(H, 'sq4.js'), encoding='utf-8').read().rstrip('\n') + '\n'
s = re.sub(r'/\* ===== lane N \(task SQ4\).*?/\* ===== end of lane N SQ4 ===== \*/\n', '', s, flags=re.S)
A = '/* ===== end of lane N SQ3b part b ===== */\n'
assert s.count(A) == 1, 'SQ3b part b is not in the file'
s = s.replace(A, A + js)
HOOKS = [
 # al-limit (inside WLSRC): the new style runs the SQ4 core
 ("let look=Math.max(1,Math.round((p.look||2)*sampleRate/1000));if(st==='aggressive')",
  "if(st==='tp4'&&typeof SQTP==='function'){const t=this.sqt||(this.sqt=new SQTP(sampleRate));t.run(L,R,oL,oR,n,p);this.c+=n;if(this.c>=1024){this.c=0;this.port.postMessage({i:t.ip,o:t.op,g:t.mn});t.ip=t.op=0;t.mn=1}return true}\\n  let look=Math.max(1,Math.round((p.look||2)*sampleRate/1000));if(st==='aggressive')"),
 # the style menu
 ("sel:[['style','Style',[['transparent','Transparent'],['punchy','Punchy'],['aggressive','Aggressive']]],['tp','True peak',null,'chk']],",
  "sel:[['style','Style',[['transparent','Transparent'],['punchy','Punchy'],['aggressive','Aggressive'],['tp4','True peak 4x']]],['tp','True peak',null,'chk']],"),
 # postProc: the safety limiter first, the report last
 ("function postProc(buf,bits,dith,norm){const ch=[buf.getChannelData(0).slice(),buf.getChannelData(Math.min(1,buf.numberOfChannels-1)).slice()];let pk=0;",
  "function postProc(buf,bits,dith,norm,lim){const ch=[buf.getChannelData(0).slice(),buf.getChannelData(Math.min(1,buf.numberOfChannels-1)).slice()];let pk=0;const sqL=lim&&typeof sqExLimit==='function'?sqExLimit(ch,buf.sampleRate):null;"),
 ("if(dith==='ns')e1=y-x;a[i]=y}}}\n  return{ch,pk}}",
  "if(dith==='ns')e1=y-x;a[i]=y}}}\n  if(typeof sqExNote==='function')sqExNote(sqL,ch,bits);return{ch,pk}}"),
 # doExport: the checkbox goes to postProc, the report into export-info.txt
 ("const buf=await renderMixChunked(sr,R0.b0,R0.b1,R0.tail,$('#exLim').checked,J.t&&J.t.id,",
  "const buf=await renderMixChunked(sr,R0.b0,R0.b1,R0.tail,typeof sqExLimit==='function'?false:$('#exLim').checked,J.t&&J.t.id,"),
 ("const{ch,pk}=postProc(buf,f==='mp3'?32:bits,$('#exDit').value,$('#exNorm').value);",
  "const{ch,pk}=postProc(buf,f==='mp3'?32:bits,$('#exDit').value,$('#exNorm').value,$('#exLim').checked);"),
 ("Peak: ${peakAll>0?(20*Math.log10(peakAll)).toFixed(2):'-inf'} dBFS\\nTempo: ${S.bpm} BPM\\n`;",
  "Peak: ${peakAll>0?(20*Math.log10(peakAll)).toFixed(2):'-inf'} dBFS\\nTempo: ${S.bpm} BPM\\n`+(typeof sqExReport==='function'?sqExReport(stems):'');"),
 # the checkbox's words
 ("Safety limiter on the export (stops overs above −1 dBFS)</label>", "Safety limiter on the export (true peak: catches peaks above −1 dBTP)</label>"),
]
for a, b in HOOKS:
    if s.count(b) == 1 and s.count(a) == 0: continue
    assert s.count(a) == 1, a
    s = s.replace(a, b)
open(p, 'w', encoding='utf-8').write(s)
print('SQ4 inserted')
