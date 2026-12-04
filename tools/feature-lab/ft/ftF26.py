#!/usr/bin/env python3
"""Task FT-F26 (export loudness target and presets). Anchored, re-runnable. python3 tools/feature-lab/ft/ftF26.py [index.html] [version]"""
import sys, os, re
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
VER = sys.argv[2] if len(sys.argv) > 2 else None
H = os.path.dirname(os.path.abspath(__file__))
s = open(F, encoding='utf-8').read()
if 'task FT-F26)' in s: sys.exit('already applied')
def rep(a, b):
    global s
    assert s.count(a) == 1, a[:60]
    s = s.replace(a, b)
A = "/* v0.346 (task FT-F18b): Kick and bass lab, part 2"
assert s.count(A) == 1
# html: presets row and two selects
rep('<h4>Export audio mixdown</h4>\n', '<h4>Export audio mixdown</h4>\n        <div class="row exps"><label>Preset<select id="exPre"></select></label><button type="button" id="exPreS" title="Keep the current export choices under a name, on this computer">Save as preset…</button><button type="button" id="exPreD" title="Delete the preset that is picked (your own only)">Delete</button></div>\n')
rep('      <label>Range<select id="exRange">', '      <label>Loudness target<select id="exLufs"><option value="off">Off (keep levels as mixed)</option><option value="-16">-16 LUFS (Apple Music, podcasts)</option><option value="-14">-14 LUFS (Spotify, YouTube)</option><option value="-11">-11 LUFS (loud streaming master)</option><option value="-9">-9 LUFS (club, festival)</option><option value="-7">-7 LUFS (very loud)</option></select></label>\n      <label>True-peak ceiling<select id="exTp"><option value="-1" selected>-1.0 dBTP</option><option value="-1.5">-1.5 dBTP</option><option value="-2">-2.0 dBTP</option><option value="-0.5">-0.5 dBTP</option></select></label>\n      <label>Range<select id="exRange">')
rep('    <label class="chk"><input type="checkbox" id="exLim" checked>', '    <p class="hint" id="exLufsH">Loudness target: the mix is measured (integrated, BS.1770) and turned up or down to land on it; peaks above the ceiling are caught by the limiter, so a very loud target can fall short, and export-info.txt says what was reached. Stems are not changed.</p>\n    <label class="chk"><input type="checkbox" id="exLim" checked>')
# postProc hook
rep("pk=Math.pow(10,+norm/20)}\n  if(bits<32){", "pk=Math.pow(10,+norm/20)}\n  try{const q=typeof ftlPost==='function'&&ftlPost(ch,buf.sampleRate);if(q)pk=q.pk}catch(e){}\n  if(bits<32){")
# limiter ceiling argument (lane N's function; default unchanged)
rep("function sqExLimit(ch,sr){const pre=sqTpScan(ch),ceil=-1;", "function sqExLimit(ch,sr,cdb){const pre=sqTpScan(ch),ceil=cdb==null?-1:cdb;")
# ids
rep('{"id":"exRange","l":"Export range"', '{"id":"exLufs","l":"Loudness target","pg":"export","b":"Format","sc":"app","k":"UI.ftExp.lufs","c":"#exLufs","t":"select","d":"off","h":"Turns the whole mix up or down so its integrated loudness lands on the target you pick, with the limiter holding the true-peak ceiling.","w":"loudness lufs target streaming club"},\n{"id":"exTp","l":"True-peak ceiling","pg":"export","b":"Format","sc":"app","k":"UI.ftExp.tp","c":"#exTp","t":"select","d":"-1","h":"The highest true peak the loudness target may reach.","w":"true peak ceiling dbtp"},\n{"id":"exPre","l":"Export preset","pg":"export","b":"Format","sc":"app","k":"UI.ftExp.pre","c":"#exPre","t":"select","d":"","w":"export preset streaming club cd archive"},\n{"id":"exRange","l":"Export range"')
rep('"exNorm":"export.exNorm",', '"exNorm":"export.exNorm","exLufs":"export.exLufs","exTp":"export.exTp","exPre":"export.exPre",')
rep(" '#exStems':'Stems|", " '#exLufs':'Loudness target|Turns the whole mix up or down so its integrated loudness lands on the target you pick. The limiter holds the true-peak ceiling.',\n '#exTp':'True-peak ceiling|The highest true peak the loudness target may reach.',\n '#exPre':'Export preset|Picks a set of export choices in one go. Save your own with Save as preset.',\n '#exStems':'Stems|")
s = s.replace(A, open(os.path.join(H, 'ftF26_block.js'), encoding='utf-8').read() + A)
if VER:
    s, n = re.subn(r"const VERSION='[0-9.]+'", "const VERSION='%s'" % VER, s, count=1); assert n == 1
open(F, 'w', encoding='utf-8').write(s); print('F26 applied')
