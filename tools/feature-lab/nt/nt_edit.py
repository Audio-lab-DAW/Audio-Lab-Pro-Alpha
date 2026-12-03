#!/usr/bin/env python3
"""task NT: clickable notifications. Re-runnable edit script with asserted anchors.
Run from the repository root on a fresh index.html: python3 tools/feature-lab/nt/nt_edit.py
Each anchor must be found the expected number of times; a second run on an edited file changes nothing."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
P = 'index.html'
s = open(P, encoding='utf-8').read()
MARK = '/* ===== task NT: clickable notifications.'
if MARK in s:
    print('task NT already applied'); sys.exit(0)

def rep(old, new, n=1):
    global s
    k = s.count(old)
    assert k == n, f'anchor found {k} times, expected {n}: {old[:120]}'
    s = s.replace(old, new)

# 1. toast(m, go)
rep("function toast(m){if(typeof notify==='function'){notify({text:String(m)});return}",
    "function toast(m,go){if(typeof notify==='function'){notify(go?{text:String(m),go}:{text:String(m)});return}")

# 2. notify: the card gets its target, the log keeps it
rep("x.addEventListener('click',()=>ovnDrop(c));row.appendChild(x);el.appendChild(row);",
    "x.addEventListener('click',()=>ovnDrop(c));row.appendChild(x);el.appendChild(row);if(typeof ntCard==='function')ntCard(c,o.go,el,row);")
rep("if(text){OVN.log.push({t:Date.now(),text,kind:k});",
    "if(text){OVN.log.push({t:Date.now(),text,kind:k,go:typeof ntKeep==='function'?ntKeep(o.go):null});")
# 3. the recent list: an entry with a target goes there (entries without one simply close the list)
rep("L.map(o=>({label:o.text.slice(0,90),sub:ovnTime(o.t)}))",
    "L.map(o=>({label:o.text.slice(0,90),sub:ovnTime(o.t)+(o.go&&typeof ntLabel==='function'?' · '+ntLabel(o.go):''),act:()=>{if(o.go&&typeof ntGo==='function')ntGo(o.go)}}))")

# 4. the code block, after lane F's notification centre
blk = open(os.path.join(HERE, 'nt_block.js'), encoding='utf-8').read().rstrip('\n')
rep("window.OV_HOOKS=window.OV_HOOKS||{};OV_HOOKS.notify=notify;OV_HOOKS.notifyLog=()=>{ovnEl();ovnLog()};",
    "window.OV_HOOKS=window.OV_HOOKS||{};OV_HOOKS.notify=notify;OV_HOOKS.notifyLog=()=>{ovnEl();ovnLog()};\n" + blk)

# 5. styles (theme tokens only)
rep("body.fxzero .ovn,body.fxmin .ovn{background:rgb(36,36,46)}",
    "body.fxzero .ovn,body.fxmin .ovn{background:rgb(36,36,46)}\n"
    "/* task NT: a notification that knows where it came from */\n"
    ".ovn.ntGo{cursor:pointer}.ovn.ntGo:hover{border-color:var(--ov-hi)}.ovn.ntGo:focus-visible{outline:2px solid var(--ov-hi);outline-offset:1px}\n"
    ".ovn .ntArr{flex:none;display:flex;color:var(--ov-hi);opacity:.75}.ovn .ntArr svg{width:14px;height:14px}.ovn.ntGo:hover .ntArr{opacity:1}\n"
    ".ntFl{animation:ntFl 1.5s ease-out}@keyframes ntFl{0%,30%{box-shadow:inset 0 0 0 2px var(--ov-hi)}100%{box-shadow:inset 0 0 0 2px transparent}}\n"
    "@media(prefers-reduced-motion:reduce){.ntFl{animation:none;box-shadow:inset 0 0 0 2px var(--ov-hi)}}")

# 6. targets at the call sites: (old call, new call, count)
CTL = [
 ("toast('Controller connected: '+d.name+(d.prof&&d.prof.id!=='generic'?' ('+d.prof.name+')':'')+'.')", "{ctl:d.name}"),
 ("toast('Controller unplugged: '+d.name+'.')", "{ctl:d.name}"),
 ("toast(M.name+': allow SysEx (full MIDI access) so Fortuan 4:2:1 can put it in programmer mode.')", "{ctl:d.name}"),
 ("toast(why==='loop'?'Fortuan 4:2:1 stopped listening to '+d.name+': what it sends there comes straight back (a MIDI loop). Turn it on again in Controllers.':'Fortuan 4:2:1 stopped listening to '+d.name+': it sends far too many messages. Turn it on again in Controllers.')", "{ctl:d.name}"),
 ("toast(d.name+' looks like '+(d.cand.id==='grid'?'a Launchpad or APC':'a '+d.cand.name)+'. To let it control Fortuan 4:2:1, open Controllers and tick Control surface.')", "{ctl:d.name}"),
 ("toast(stop?'All controllers stopped: Fortuan 4:2:1 ignores MIDI controllers and sends them nothing, also after a restart. Start them again in Controllers.':'Controllers on again.')", "{win:'ctlWin'}"),
 ("toast(n?G.dn+' is set up: '+n+' controls now work in Fortuan 4:2:1. Save it as your template to use it again.':'Nothing was set up.')", "{win:'ctlWin'}"),
 ("toast(d.name+': its knobs now move the selected device'+(T.slots.some(s=>s.target.startsWith('@pad:'))?' and its pads play the drum kit':'')+' ('+T.name+' template). Change it in Controllers.')", "{ctl:d.name}"),
]
TRK = [
 ("toast(`${t.name} is armed. Play it with your computer keyboard (Z–/ and Q–], ↑ ↓ for octave) or a MIDI keyboard. Press Record to capture.`)", "{track:t.id}"),
 ("toast(`${t.name} is armed and listening to your input. Press Record to capture.`)", "{track:t.id}"),
 ("toast(t.name+': Auto monitoring. Arm the track to hear its input.')", "{track:t.id}"),
 ("toast(t.name+' is unfrozen: it plays live and can be edited again.')", "{track:t.id}"),
 ("toast('Freezing '+t.name+' did not work ('+(e&&e.message||e)+'). Nothing was changed.')", "{track:t.id}"),
 ("toast(`${t.name} is frozen (${(R.buf.length*8/1048576).toFixed(0)} MB)${pre?', effects stay live':t.fx.length?', sidechain stays live':''}. Right-click the track › Unfreeze to edit again.`)", "{track:t.id}"),
 ("toast(`Bounced ${t.name} to a new audio track. The original is muted, not deleted.`)", "{track:nt.id}"),
 ("toast(t.name+' added. Double-click its lane to add a MIDI clip.')", "{track:t.id}"),
 ("toast(H.t.name+' is frozen. Right-click the track › Unfreeze track to edit it.')", "{track:H.t.id}"),
 ("toast(t.fxByp?'Effects on '+t.name+' are off for now: listen, then click again.':'Effects back on.')", "{device:[t.id,null]}", 2),
 ("toast(t.name+' now plays into '+mxOutName(t)+'.')", "{track:t.id}"),
 ("toast(t.name+': timing nudge '+(ltNgMs(t)?Math.abs(ltNgMs(t))+' ms '+(ltNgMs(t)<0?'early':'late'):'0 ms'))", "{track:t.id}"),
 ("toast(muteSrc?'Bounced to '+dst.name+'. The MIDI clip is muted.':'Bounce placed on '+dst.name+'.')", "{track:dst.id}"),
 ("toast(`Created a MIDI clip with ${A2M.notes.length} notes on ${dst.name}.`)", "{track:dst.id}"),
 ("toast('Made the track '+t.name+' with '+notes.length+' notes.')", "{track:t.id}"),
 ("toast('Pasted track '+t.name)", "{track:t.id}"),
 ("toast(`Captured ${C.G.length} note${C.G.length>1?'s':''} into ${t.name} at bar ${Math.floor(start/4)+1}${C.at!=null?', exactly where you played them':''}.`)", "{track:t.id}"),
 ("toast(`Placed ${D.C.G.length} captured notes on ${t.name} at bar ${Math.floor(D.b/4)+1}.`)", "{track:t.id}"),
 ("toast(`${t.name} is ${lw.db.toFixed(1)} dB lower. Undo puts it back. Measuring again…`)", "{track:t.id}"),
]
DEV = [
 ("toast(cp?`${FXDEF[f.type].name} copied to ${dst.name}.`:`${FXDEF[f.type].name} moved to ${dst.name}.`)", "{device:[dst.id,cp?null:f.id]}", 3),
 ("toast(FXDEF[type].name+' added after '+(f?FXDEF[f.type].name:t.inst?'the instrument':'it')+'.')", "{device:[t.id,x.id]}"),
 ("toast(`${t.name}: a gentle high-pass at ${NI_fmtHz(hz)} (12 dB per octave) on ${made?'a new Pro EQ':'its Pro EQ'}. Undo takes it back.`)", "{device:[t.id,null]}"),
]
EXP = [
 ("toast('Saved '+(q.filename||fn)+(q.wrapped?'. Unzip it to get '+fn+'.':'.'))", "{settings:'export'}"),
 ("toast(stems?`Saved ${files.length-1} stems in \"${name} stems\".`:`Saved ${name}.${ext}.`)", "{settings:'export'}"),
 ("toast(`The WAV was too large to save in one go, so it was saved as ${fn} (lossless, about half the size).`)", "{settings:'export'}"),
 ("toast(stems?`Exported ${files.length-1} stems (inside ${name} stems.zip).`:`Saved ${r0.filename||name+'.zip'}. Unzip it to get ${name}.${ext}.`)", "{settings:'export'}"),
 ("toast(f==='mp3'?'The MP3 encoder could not load. WAV and FLAC still work.':'Export failed: '+(err&&err.message||err))", "{settings:'export'}"),
 ("toast('The last export stopped at '+Math.round(r.p*100)+'% ('+r.t+'). Fortuan 4:2:1 restarted. Try again with Fast render off, or send me this message.')", "{settings:'export'}"),
]
REC = [
 ("toast((made?`Recorded ${made} clip${made>1?'s':''}.`:'Nothing was recorded.')+ltRecNote())", "ntArmed()"),
 ("toast('Nothing was recorded. Check Input: the microphone and its channel.')", "{settings:'dac'}"),
 ("toast('Recording latency offset set to '+Math.round(IFD.rt.ms)+' ms.')", "{settings:'dac'}"),
 ("toast(m==='int'?'Set for recording: 128 sample buffer.':'Set for listening: steadier playback, the engine follows the DAC\\'s rate.')", "{settings:'dac'}"),
 ("toast(id?'Input chosen. Tracks that are armed already keep their input until you arm them again.':'Inputs follow the system again.')", "{settings:'dac'}"),
 ("toast('Input chosen. Tracks that are armed already keep their input until you arm them again.')", "{settings:'dac'}"),
 ("toast('Input chosen. Armed audio tracks record from it now.')", "{settings:'dac'}"),
]
FIL = [
 ("toast('Opened '+name+'.')", "{settings:'files'}"),
 ("toast(dl?`Saved ${fn} to your Downloads folder.`:conv?`Saved as ${fn}. The old file was not changed.`:`Saved ${fn}.`)", "{settings:'files'}"),
 ("toast(`Saved a copy as ${fn}. You are still working on ${p.name}.`)", "{settings:'files'}"),
 ("toast(dl?`Saved ${fn} to your Downloads folder.`:`Saved ${fn}.`)", "{settings:'files'}"),
 ("toast(`Opened ${f.name}.`)", "{settings:'files'}"),
 ("toast('Opened '+q.name+'.')", "{settings:'files'}", 2),
 ("toast('Recovered the unsaved changes. Save to keep them in the file.')", "{settings:'files'}"),
 ("toast('Brought back that version. Save to keep it in the file.')", "{settings:'files'}"),
]
AUD = [
 ("toast('This output does not support that sample rate, so the automatic setting is used.')", "{settings:'audio'}"),
 ("toast('The audio engine keeps failing. Try Light mode, a larger buffer in Settings → Audio, or restart Fortuan 4:2:1.')", "{settings:'audio'}"),
 ("toast('⚠ Your audio output was disconnected. Playing through the default output for now.')", "{settings:'audio'}"),
 ("toast('Audio output reconnected.')", "{settings:'audio'}"),
 ("toast(`Dropouts heard, so the buffer went up to ${UI.abuf} samples (${(UI.abuf/(ctx?ctx.sampleRate:48000)*1000).toFixed(1)} ms) while playing. Settings → Audio → Buffer lets you set it yourself or turn Auto off.`)", "{settings:'audio'}"),
 ("toast(`Fortuan 4:2:1 heard ${n} dropouts, so it raised the buffer to ${UI.abuf} samples (${(UI.abuf/(ctx?ctx.sampleRate:48000)*1000).toFixed(1)} ms). Settings → Audio lets you pick it yourself.`)", "{settings:'audio'}"),
 ("toast('Output: '+d.label)", "{settings:'audio'}"),
 ("toast('Output changed')", "{settings:'audio'}"),
 ("toast('Output switched.')", "{settings:'audio'}"),
 ("toast('Could not switch to that output here.')", "{settings:'audio'}"),
 ("toast('This input could not be opened. Allow audio input for Fortuan 4:2:1 first.')", "{settings:'dac'}"),
 ("toast('The mix now plays from outputs '+(UI.outPair*2+1)+' and '+(UI.outPair*2+2)+'.')", "{settings:'dac'}"),
 ("toast('The live buffer crackled with the whole song, so Fortuan 4:2:1 went back to the song buffer while it plays. Your notes still use the live buffer when the song is stopped.')", "{settings:'audio'}"),
 ("toast(`A clean minute of playing, so the automatic buffer came back down to ${UI.abuf} samples (${(UI.abuf/(ctx?ctx.sampleRate:48000)*1000).toFixed(1)} ms).`)", "{settings:'audio'}"),
 ("toast(o.label.trim()+' is not in the list of outputs any more. Pick it in Settings, Audio.')", "{settings:'audio'}"),
 ("toast(`Your output runs at ${ctx.sampleRate/1000} kHz, the call mode of a headset with its microphone in use: music loses its highs and plays late. Pick a wired output in Settings, Audio.`)", "{settings:'audio'}"),
 ("toast(`Fortuan 4:2:1 will not warn about ${nm} again. Settings, Audio, Check the output device turns the check off.`)", "{settings:'audio'}"),
 ("toast('This browser cannot switch outputs itself. '+help)", "{settings:'audio'}"),
 ("toast('Output switched to '+outSel.selectedOptions[0].textContent+'.')", "{settings:'audio'}"),
 ("toast('The browser blocked the switch here. '+help)", "{settings:'audio'}"),
 # 421Brain
 ("toast('421Brain plays this song'+(u.length?' (not yet native, left out: '+u.slice(0,6).join(', ')+(u.length>6?' and '+(u.length-6)+' more':'')+')':'')+'.')", "{settings:'audio'}"),
 ("toast('421Brain could not take this song: '+((r&&r.error)||'no answer'))", "{settings:'audio'}"),
 ("toast('421Brain is in the Mac desktop app only.')", "{settings:'audio'}"),
 ("toast('421Brain did not start: '+((r&&r.error)||'no answer'))", "{settings:'audio'}", 2),
 ("toast('421Brain could not open the output: '+((o&&o.error)||'no answer'))", "{settings:'audio'}"),
 ("toast('421Brain stopped; the web engine plays again.')", "{settings:'audio'}"),
 ("toast('421Brain is still starting.')", "{settings:'audio'}"),
]
UPD = [
 ("toast(UI.updAuto?'Updates are now installed automatically when it is safe.':'Updates wait for your OK again.')", "{upd:1}"),
 ("toast('Restart Fortuan 4:2:1 to use the new version.')", "{upd:1}"),
 ("toast('The update could not be started. Try again, or restart Fortuan 4:2:1.')", "{upd:1}"),
]
n = 0
for grp in (CTL, TRK, DEV, EXP, REC, FIL, AUD, UPD):
    for it in grp:
        old, go = it[0], it[1]
        cnt = it[2] if len(it) > 2 else 1
        assert old.endswith(')')
        rep(old, old[:-1] + ',' + go + ')', cnt)
        n += cnt
open(P, 'w', encoding='utf-8').write(s)
print('task NT applied:', n, 'call sites')
