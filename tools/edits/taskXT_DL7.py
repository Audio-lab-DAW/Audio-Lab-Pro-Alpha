"""task XT-DL7: control ids part 2. Re-runnable: python3 tools/edits/taskXT_DL7.py [index.html]"""
import sys, re, os
P = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
s = open(P, encoding='utf-8').read()
BLK = open(os.path.join(os.path.dirname(__file__), 'taskXT_DL7_block.js'), encoding='utf-8').read()
if 'task XT-DL7 (lane H)' in s:
    print('already applied'); sys.exit(0)
def rep(old, new):
    global s
    assert s.count(old) == 1, ('anchor', old[:60], s.count(old)); s = s.replace(old, new)
rep("const CONTROL_AREAS={transport:'#tr',track:'#hdrin',mixer:'#mixWin'};", "const CONTROL_AREAS={transport:'#tr',track:'#hdrin',mixer:'#mixWin',pianoroll:'#pr'};")
T = ['tool.draw','tool.paint','tool.delete','tool.mute','tool.slice','tool.select','tool.move','tool.zoom','tool.scrub']
rows = [("track.inputMonitor","button.ltmon","Input monitoring button"),
 ("mixer.strip.nudgeEarlier",".ltng .ltngE","channel Nudge earlier button"),("mixer.strip.nudgeLater",".ltng .ltngL","channel Nudge later button"),
 ("mixer.strip.throw",".mx .ftth","channel Throw button"),
 ("mixer.master.guard",".mdhg .mdhgS","Headroom guard switch"),("mixer.master.guardReset",".mdhg .mdhgR","Headroom guard Reset button"),
 ("mixer.master.fitHeadroom",".fhrow button:not([data-ft27]):not([data-ftsn])","Fit to headroom button"),
 ("mixer.master.vca",".fhrow [data-ft27]","VCA faders button"),("mixer.master.snapshots",".fhrow [data-ftsn]","Mix snapshots button")]
for n in ['draw','paint','delete','mute','slice','select','move','zoom','scrub']:
    rows.append(("pianoroll.tool."+n, "[data-tool=%s]" % n, "piano roll %s tool" % n))
for n in ['timing','length','shape']:
    rows.append(("pianoroll.edit."+n, "[data-fm=%s]" % n, "piano roll %s edit button" % n))
for i, sel, nm in [('snap','#prSnap','Snap box'),('scaleRoot','#prRoot','Scale root box'),('scale','#prScale','Scale box'),('scaleLock','#prLock','Scale lock button'),
  ('chord','#prChord','Chord box'),('ghost','#prGhost','Ghost notes button'),('noteChance','#prNp','Note chance button'),('generators','#prGen','Generators button'),
  ('slide','#prNx','Slide and pressure button'),('sing','#prVc','Sing to notes button'),('feel','#prFeel','Feel button'),('devices','#prDev','Show devices button'),
  ('float','#prFloat','Floating window button'),('fullscreen','#prFull','Full screen button'),('close','#prClose','Close piano roll button')]:
    rows.append(('pianoroll.'+i, sel, 'piano roll '+nm if not nm.startswith('piano') else nm))
txt = ",".join("['%s','%s','%s']" % r for r in rows)
rep("['mixer.master.monoLoss','.mx.master [data-niml]','Mono loss button']];", "['mixer.master.monoLoss','.mx.master [data-niml]','Mono loss button'],\n "+txt+"];")
rep("setTimeout(()=>{for(const a in CONTROL_AREAS)xtTagSoon(a)},0);", "setTimeout(()=>{for(const a in CONTROL_AREAS)xtTagSoon(a)},0);\n"+BLK)
m = re.search(r"const VERSION='(\d+)\.(\d+)'", s); v = int(m.group(2)) + 1
rep(m.group(0), "const VERSION='%s.%d'" % (m.group(1), v))
open(P, 'w', encoding='utf-8').write(s)
# docs/ids.md rows
d = open('docs/ids.md', encoding='utf-8').read()
if 'XT-DL7' not in d:
    ver = "%s.%d" % (m.group(1), v)
    d = d.replace("- Still without ids (DL7, control ids part 2): devices and their knobs, the piano roll, menus, Settings rows.",
      "- DL7 (control ids part 2, v%s): the piano roll is the fourth area (`pianoroll`, root `#pr`); device controls get `data-al` from the code (below); menus are commands (docs/commands.md), Settings rows have ids from DL3 (docs/settings-ids.md)." % ver)
    d += "\n## Added by XT-DL7 (v%s)\n\n| Id | Control | Selector inside the area | Since |\n|---|---|---|---|\n" % ver + "\n".join("| `%s` | %s | `%s` | %s |" % (i, n, sel, ver) for i, sel, n in rows)
    d += "\n\n## Device controls (written by the code, XT-DL7)\n\n- Effects: `device.<type>.<param>` with the `FXDEF` type and parameter key in camelCase (`device.compressor.ratio`), plus `device.<type>.power`, `.remove`, `.params` and `.<name of a select>` in the header.\n- Instruments: `device.inst.<preset>.<control>`; the track's own device: `device.track.<control>` (`device.track.vol`, `device.track.pan`).\n- The ids the `FXDEF` table can make are kept in `docs/ids-devices.txt`; `python3 tools/ui-tests/taskXT_DL7.py` fails when one of them disappears. Retire an id the same way as the others (`CONTROL_ALIAS`).\n"
    open('docs/ids.md', 'w', encoding='utf-8').write(d)
print('applied', len(rows), 'rows, version', m.group(1), v)
