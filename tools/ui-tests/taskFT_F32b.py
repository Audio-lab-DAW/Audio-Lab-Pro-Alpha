#!/usr/bin/env python3
"""Task FT-F32b (lane I2): DAWproject import. 1. Round trip: a song with an instrument, audio (exact float), a group, a return with a pre send,
   the standard devices, master effects, sections and automation is exported (F32a) and read back: everything must come back the same,
   the audio bit for bit. 2. A hand-written DAWproject as another app writes it (plug-ins, decibel volume, a seconds lane, a looped clip,
   clips inside clips, a tempo change, 7/8) must open with stand-ins and an honest report. 3. The opened project saves to .421 and reopens.
   python3 tools/ui-tests/taskFT_F32b.py [index.html] [out dir]"""
import sys, os, json, base64, io, zipfile, struct, math
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'taskFT_F25a.py'), encoding='utf-8').read()
head = src[:src.index('# for: task FT-F25a')]
exec(compile(head, 'taskFT_F25a_head', 'exec'))
# for: task FT-F32b
OUTD = sys.argv[2] if len(sys.argv) > 2 else '.'
SONG = r"""(()=>{ensureCtx();const sr=48000,b=new AudioBuffer({numberOfChannels:2,length:sr,sampleRate:sr});
  for(let c=0;c<2;c++){const d=b.getChannelData(c);for(let i=0;i<d.length;i++)d[i]=Math.sin(i*(c+1)*0.01)*0.5+(i===7?1.5:0)}const bid=addBuf(b);BUFS.get(bid).name='Vox take';
  const k=mkTrack('inst','pad','Pad','#b583ff');k.clips.push(mkClip({start:4,len:8,off:1,name:'Chords',notes:[{p:60,s:1,l:2,v:.75},{p:64,s:2,l:1,v:.5},{p:67,s:3,l:1,v:.6,m:true}]}));
  k.fx=[mkFx('eq'),mkFx('comp'),mkFx('gate'),mkFx('delay')];k.vol=.5;k.pan=-.5;
  const a=mkTrack('audio',null,'Vox','#4c8dff');a.clips.push(mkClip({start:8,len:2,off:.5,name:'Vox take',buf:bid,dur:1,gain:-3,fi:.25,fo:.5}));
  const g={id:rid(),kind:'group',name:'Bus',color:'#3ecf8e',vol:.9,pan:0,mute:false,solo:false,fx:[mkFx('limit')],clips:[]};a.grp=g.id;
  const r={id:rid(),kind:'return',name:'Verb',color:'#7fd0ff',vol:.7,pan:0,mute:false,solo:false,fx:[mkFx('reverb')],clips:[]};k.sends={[r.id]:.4};k.sendPre={[r.id]:true};
  S.tracks=[k,g,a,r];S.bpm=140;S.master=-6;S.mfx=[mkFx('limit')];S.sections=[{id:rid(),name:'Intro',start:0,len:16,color:'#4cc9f0'},{id:rid(),name:'Drop',start:16,len:16,color:'#ff6b6b'}];
  const cf=k.fx[1];S.pauto={['t:'+k.id+':vol']:[{b:0,v:0},{b:8,v:1,c:.5}],['f:'+k.id+':'+cf.id+':threshold']:[{b:0,v:.5},{b:4,v:1}],'m:master':[{b:0,v:1}],['i:'+k.id+':x']:[{b:0,v:.2}]};
  S.info={title:'Export test',artist:'Fortuan',key:'A minor',tags:['psytrance']};changed(true);window.__ft32={k:k.id,a:a.id,g:g.id,r:r.id,bid,cf:cf.id};return true})()"""
FOREIGN = """<?xml version="1.0" encoding="UTF-8"?>
<Project version="1.0"><Application name="Other DAW" version="5.1"/>
<Transport><Tempo id="tp" unit="bpm" value="128"/><TimeSignature id="tsg" numerator="7" denominator="8"/></Transport>
<Structure>
 <Track id="t1" name="Synth" contentType="notes" color="#ff0000"><Channel id="c1" role="regular" destination="cm" solo="true">
  <Devices><Vst3Plugin id="d1" deviceName="Serum" deviceRole="instrument" deviceID="abc"><State path="plugins/serum.vstpreset"/></Vst3Plugin>
   <Compressor id="d2" deviceName="Comp" deviceRole="audioFX" deviceVendor="Other"><Threshold id="d2t" unit="decibel" value="-12"/><Ratio id="d2r" value="3"/><Attack id="d2a" unit="seconds" value="0.02"/></Compressor></Devices>
  <Mute id="m1" value="true"/><Pan id="p1" unit="normalized" value="0.75"/><Sends><Send id="s1" destination="cf" type="post"><Volume id="sv1" unit="linear" value="0.5"/></Send></Sends>
  <Volume id="v1" unit="decibel" value="-6"/></Channel></Track>
 <Track id="tg" name="Group" contentType="tracks"><Channel id="cg" role="submix" destination="cm"><Volume id="vg" unit="linear" value="1"/></Channel>
  <Track id="t2" name="Drums" contentType="notes"><Channel id="c2" destination="cg"><Devices><Vst3Plugin id="d3" deviceName="Battery 4" deviceRole="instrument" deviceID="x"/></Devices><Volume id="v2" value="0.7"/></Channel></Track>
  <Track id="t3" name="Loop" contentType="audio"><Channel id="c3" destination="cg"><Volume id="v3" value="0.6"/></Channel></Track>
 </Track>
 <Track id="tf" name="FX" contentType="audio"><Channel id="cf" role="effect"><Volume id="vf" value="1"/></Channel></Track>
 <Track id="tm" name="Master" contentType="audio"><Channel id="cm" role="master"><Devices>
  <Equalizer id="e1" deviceName="EQ" deviceRole="audioFX"><Band type="lowCut"><Freq id="b0f" unit="hertz" value="40"/></Band><Band type="highPass" order="2"><Freq id="b1f" unit="hertz" value="35"/><Gain id="b1g" value="0"/><Q id="b1q" value="0.7"/></Band>
   <Band type="bell"><Freq id="b2f" unit="hertz" value="2500"/><Gain id="b2g" unit="decibel" value="-3"/><Q id="b2q" value="1.5"/><Enabled id="b2e" value="true"/></Band></Equalizer>
  <ClapPlugin id="d4" deviceName="Pro-L 2" deviceRole="audioFX" deviceID="y"/></Devices><Volume id="vm" unit="linear" value="0.5"/></Channel></Track>
</Structure>
<Arrangement id="ar"><Lanes id="l0" timeUnit="beats">
 <Lanes id="l1" track="t1"><Clips id="k1"><Clip time="0" duration="8" playStart="0" loopStart="0" loopEnd="4"><Notes id="n1"><Note time="0" duration="1" key="60" vel="0.5"/><Note time="2" duration="1" key="64" vel="0.9"><Points id="xp"/></Note></Notes></Clip></Clips>
  <Points id="pa"><Target parameter="v1"/><RealPoint time="0" value="-6"/><RealPoint time="4" value="0"/></Points>
  <Points id="pb"><Target parameter="zz"/><RealPoint time="0" value="1"/></Points>
  <Points id="pc"><Target parameter="d2t"/><RealPoint time="0" value="-24"/></Points></Lanes>
 <Lanes id="l2" track="t2"><Clips id="k2"><Clip time="4" duration="4" playStart="0"><Clips id="k2b"><Clip time="0" duration="2" playStart="0"><Notes id="n2"><Note time="0" duration="0.5" key="36" vel="1"/><Note time="3" duration="0.5" key="38" vel="1"/></Notes></Clip></Clips></Clip></Clips></Lanes>
 <Lanes id="l3" track="t3" timeUnit="seconds"><Clips id="k3"><Clip time="1.875" duration="1.875" contentTimeUnit="seconds" fadeTimeUnit="seconds" fadeInTime="0.46875"><Audio id="au" channels="1" sampleRate="44100" duration="1"><File path="audio/loop.wav"/></Audio></Clip>
  <Clip time="3.75" duration="1"><Audio id="au2" channels="1" sampleRate="44100" duration="1"><File path="/elsewhere/gone.wav" external="true"/></Audio></Clip></Clips></Lanes>
</Lanes>
<Markers id="mk"><Marker time="0" name="Intro"/><Marker time="8" name="Drop" color="#00ff00"/></Markers>
<TempoAutomation id="ta" unit="bpm"><Target parameter="tp"/><RealPoint time="0" value="128" interpolation="linear"/><RealPoint time="8" value="140" interpolation="hold"/></TempoAutomation>
</Arrangement></Project>"""
META = '<?xml version="1.0" encoding="UTF-8"?><MetaData><Title>Foreign song</Title><Artist>Someone</Artist><Genre>Techno, Dub</Genre><Comment>Key: F minor\nmade elsewhere</Comment></MetaData>'
def wav16(n, sr):
    d = b''.join(struct.pack('<h', int(12000 * math.sin(i * .05))) for i in range(n))
    return b'RIFF' + struct.pack('<I', 36 + len(d)) + b'WAVEfmt ' + struct.pack('<IHHIIHH', 16, 1, 1, sr, sr * 2, 2, 16) + b'data' + struct.pack('<I', len(d)) + d
zb = io.BytesIO(); Z = zipfile.ZipFile(zb, 'w', zipfile.ZIP_DEFLATED)
Z.writestr('project.xml', FOREIGN); Z.writestr('metadata.xml', META); Z.writestr('audio/loop.wav', wav16(44100, 44100)); Z.close()
FB64 = base64.b64encode(zb.getvalue()).decode()
SIG = r"""X=>JSON.stringify({bpm:X.bpm,master:X.master,mfx:(X.mfx||[]).map(m=>[m.type,m.on]),info:X.info,sec:(X.sections||[]).map(s=>[s.name,s.start,s.len]),
  tr:X.tracks.map(t=>[t.name,t.kind,t.inst&&t.inst.preset,+t.vol.toFixed(6),+(+t.pan).toFixed(6),!!t.mute,!!t.solo,Object.values(t.sends||{}),Object.values(t.sendPre||{}),!!t.grp,
   t.fx.map(f=>[f.type,f.on]),t.clips.map(c=>[c.start,c.len,c.off,c.notes?c.notes.map(n=>[n.p,n.s,n.l,n.v]):[c.dur,c.fi,c.fo]])])})"""
with sync_playwright() as p:
    b, pg, logs, R = boot(p, dsf=1.75)
    pg.set_viewport_size({'width': 2194, 'height': 1139}); pg.wait_for_timeout(500)
    ok(R("typeof FT_HOOKS.dawproject.read==='function'&&typeof FT_HOOKS.dawproject.import==='function'&&SCA.some(a=>a.id==='file.importDawproject')"), 'hook and command exist')
    ok(R(SONG), 'test song made')
    pg.wait_for_timeout(1500); before = R("JSON.stringify({t:S.tracks,b:S.bpm,a:S.pauto,s:S.sections,m:S.mfx},(k,v)=>k[0]==='_'?undefined:v)")
    rt = R("""(async()=>{const B=await FT_HOOKS.dawproject.build();const blob=await FT_HOOKS.dawproject.pack(B);const r=await FT_HOOKS.dawproject.read(new File([blob],'Rt.dawproject'));
      const X=r.S,O=S,id=n=>X.tracks.find(t=>t.name===n),io=n=>O.tracks.find(t=>t.name===n);window.__rt=r;
      const pad=id('Pad'),opad=io('Pad'),vox=id('Vox'),bus=id('Bus'),verb=id('Verb');
      const ob=BUFS.get(__ft32.bid).buf,nb=BUFS.get(vox.clips[0].buf).buf;let same=ob.length===nb.length&&ob.numberOfChannels===nb.numberOfChannels;
      for(let c=0;same&&c<2;c++){const a=new Uint32Array(ob.getChannelData(c).slice().buffer),z=new Uint32Array(nb.getChannelData(c).slice().buffer);for(let i=0;i<a.length;i++)if(a[i]!==z[i]){same=false;break}}
      const vk='t:'+pad.id+':vol',ovk='t:'+opad.id+':vol',thk=Object.keys(X.pauto).find(k=>k.startsWith('f:'+pad.id+':')&&k.endsWith(':threshold'));
      return{names:X.tracks.map(t=>t.name),kinds:X.tracks.map(t=>t.kind),grp:vox.grp===bus.id,bpm:X.bpm,master:X.master,mfx:X.mfx.map(m=>m.type),
        vol:pad.vol,pan:pad.pan,send:pad.sends&&pad.sends[verb.id],pre:pad.sendPre&&pad.sendPre[verb.id],preset:pad.inst&&pad.inst.preset,
        fx:pad.fx.map(f=>f.type),eqSame:JSON.stringify(pad.fx[0].p)===JSON.stringify(opad.fx[0].p),compSame:JSON.stringify(pad.fx[1].p)===JSON.stringify(opad.fx[1].p),
        delSame:JSON.stringify(pad.fx[3].p)===JSON.stringify(opad.fx[3].p),bfx:bus.fx.map(f=>f.type),rfx:verb.fx.map(f=>f.type),
        clip:[pad.clips[0].start,pad.clips[0].len,pad.clips[0].off],notes:pad.clips[0].notes.map(n=>[n.p,n.s,n.l,n.v]),
        aclip:[vox.clips[0].start,vox.clips[0].len,vox.clips[0].off,vox.clips[0].fi,vox.clips[0].fo,!!vox.clips[0].warp],same,
        auto:X.pauto[vk],oauto:O.pauto[ovk],th:thk&&X.pauto[thk].length,mauto:!!X.pauto['m:master'],
        sec:X.sections.map(s=>[s.name,s.start,s.len]),info:X.info,rep:FT_HOOKS.dawproject.importReport(r.report)}})()""")
    ok(rt['names'] == ['Pad', 'Bus', 'Vox', 'Verb'] and rt['kinds'] == ['inst', 'group', 'audio', 'return'] and rt['grp'], 'round trip: tracks, kinds and the group come back', rt['names'])
    ok(rt['bpm'] == 140 and abs(rt['master'] + 6) < 1e-6 and rt['mfx'] == ['limit'], 'tempo, master level and master limiter', [rt['bpm'], rt['master'], rt['mfx']])
    ok(abs(rt['vol'] - .5) < 1e-9 and abs(rt['pan'] + .5) < 1e-9 and rt['send'] == .4 and rt['pre'] is True, 'volume, pan and the pre send', [rt['vol'], rt['pan'], rt['send'], rt['pre']])
    ok(rt['preset'] == 'pad' and rt['fx'] == ['eq', 'comp', 'gate', 'delay'] and rt['eqSame'] and rt['compSame'] and rt['delSame'], 'instrument and devices with every setting', rt['fx'])
    ok(rt['bfx'] == ['limit'] and rt['rfx'] == ['reverb'], 'group and return devices')
    ok(rt['clip'] == [4, 8, 1] and rt['notes'] == [[60, 1, 2, .75], [64, 2, 1, .5]], 'MIDI clip and notes (the muted note was not exported)', rt['notes'])
    ok(rt['aclip'][:5] == [8, 2, .5, .25, .5] and not rt['aclip'][5] and rt['same'], 'audio clip with offset and fades, audio bit for bit, no warp needed', rt['aclip'])
    ok(rt['auto'] and len(rt['auto']) == 2 and all(abs(a['v'] - o['v']) < 1e-6 and a['b'] == o['b'] for a, o in zip(rt['auto'], rt['oauto'])), 'volume automation comes back', rt['auto'])
    ok(rt['th'] == 2 and rt['mauto'], 'device knob and master automation come back')
    ok(rt['sec'] == [['Intro', 0, 16], ['Drop', 16, 16]], 'markers become sections', rt['sec'])
    ok(rt['info'] and rt['info'].get('title') == 'Export test' and rt['info'].get('key') == 'A minor' and rt['info'].get('tags') == ['psytrance'], 'song info', rt['info'])
    aft = R("JSON.stringify({t:S.tracks,b:S.bpm,a:S.pauto,s:S.sections,m:S.mfx},(k,v)=>k[0]==='_'?undefined:v)"); ok(aft == before, 'reading leaves the open song alone', [x for x in zip(before.split(','), aft.split(',')) if x[0] != x[1]][:3])
    # a file from another app
    R("window.__fb='" + FB64 + "'")
    fr = R("""(async()=>{const u=Uint8Array.from(atob(__fb),c=>c.charCodeAt(0));const r=await FT_HOOKS.dawproject.read(new File([u],'Other.dawproject'));window.__fr=r;
      const X=r.S,id=n=>X.tracks.find(t=>t.name===n),sy=id('Synth'),dr=id('Drums'),lp=id('Loop'),g=id('Group'),fx=id('FX');
      return{names:X.tracks.map(t=>t.name),kinds:X.tracks.map(t=>t.kind),pre:[sy.inst.preset,dr.inst.preset],grp:[dr.grp===g.id,lp.grp===g.id,!sy.grp],
        vol:sy.vol,pan:sy.pan,mute:sy.mute,solo:sy.solo,send:sy.sends&&sy.sends[fx.id],comp:sy.fx.map(f=>[f.type,f.p.threshold,f.p.ratio,f.p.attack]),
        sn:sy.clips[0].notes.map(n=>[n.p,n.s]),dn:dr.clips.map(c=>[c.start,c.len,c.notes.map(n=>[n.p,n.s])]),
        lc:lp.clips.map(c=>[c.start,+c.len.toFixed(9),+c.fi.toFixed(9),+c.dur.toFixed(6),BUFS.has(c.buf)]),master:X.master,mfx:X.mfx.map(m=>[m.type,m.p.bands&&m.p.bands.map(b=>[b.t,b.f,b.g,b.sl])]),
        auto:X.pauto['t:'+sy.id+':vol'],vn:[SPEC_VOL.n(Math.pow(10,-6/20)),SPEC_VOL.n(1)],cauto:Object.keys(X.pauto).some(k=>k.startsWith('f:'+sy.id+':')&&k.endsWith(':threshold')),
        bpm:X.bpm,tempo:X.tempo,r0:!!X.tempoRamp0,sec:X.sections.map(s=>[s.name,s.start]),info:X.info,rep:FT_HOOKS.dawproject.importReport(r.report)}})()""")
    ok(fr['names'] == ['Synth', 'Group', 'Drums', 'Loop', 'FX'] and fr['kinds'] == ['inst', 'group', 'inst', 'audio', 'return'], 'other app: tracks, folder as group, effect channel as return', fr['names'])
    ok(fr['pre'] == ['saw', 'drums'] and all(fr['grp']), 'stand-in instruments (drum kit for Battery) and grouping', fr['pre'])
    ok(abs(fr['vol'] - 10 ** (-6 / 20)) < 1e-6 and abs(fr['pan'] - .5) < 1e-9 and fr['mute'] and fr['solo'] and fr['send'] == .5, 'decibel volume, normalised pan, mute, solo, send', [fr['vol'], fr['pan'], fr['send']])
    ok(fr['comp'] == [['comp', -12, 3, 20]], 'a standard Compressor becomes ours', fr['comp'])
    ok(fr['sn'] == [[60, 0], [64, 2], [60, 4], [64, 6]], 'a looped clip is unrolled', fr['sn'])
    ok(fr['dn'] == [[4, 4, [[36, 0]]]], 'a clip inside a clip is flattened and cut to its window', fr['dn'])
    ok(len(fr['lc']) == 1 and fr['lc'][0][:3] == [4, 4, 1] and fr['lc'][0][3] == 1 and fr['lc'][0][4], 'a seconds lane becomes beats, the 16-bit WAV is decoded, the external file is left out', fr['lc'])
    ok(abs(fr['master'] + 6) < .05 and fr['mfx'] == [['eq', [['highpass', 35, 0, 12], ['peaking', 2500, -3, 12]]]], 'master volume and the standard EQ', fr['mfx'])
    ok(fr['auto'] and len(fr['auto']) == 2 and abs(fr['auto'][0]['v'] - fr['vn'][0]) < 1e-6 and abs(fr['auto'][1]['v'] - fr['vn'][1]) < 1e-6 and fr['cauto'], 'decibel automation and device automation', fr['auto'])
    ok(fr['bpm'] == 128 and fr['tempo'] == [{'b': 8, 'bpm': 140, 'ramp': False}] and fr['r0'], 'tempo map', [fr['bpm'], fr['tempo']])
    ok(fr['sec'] == [['Intro', 0], ['Drop', 8]] and fr['info'] == {'title': 'Foreign song', 'artist': 'Someone', 'tags': ['Techno', 'Dub'], 'key': 'F minor', 'notes': 'made elsewhere'}, 'markers and song info', [fr['sec'], fr['info']])
    rep = ' '.join(fr['rep'])
    ok(all(x in rep for x in ('Serum (VST3)', 'Battery 4 (VST3)', 'Pro-L 2 (CLAP)', '7/8', 'gone.wav', 'automation lane', 'looped MIDI clip', 'EQ bands of an unknown type', 'expressions')), 'the report names what was left out', fr['rep'])
    # broken files are refused with a sentence
    bad = R("""(async()=>{try{await FT_HOOKS.dawproject.read(new File([new Uint8Array([80,75,5,6,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0])],'x.dawproject'));return 'opened'}catch(e){return String(e.message||e)}})()""")
    ok(bad != 'opened' and len(bad) > 5, 'an empty ZIP is refused with a sentence', bad)
    # open it as the user does, then save to .421 and reopen
    R("(async()=>{const u=Uint8Array.from(atob(__fb),c=>c.charCodeAt(0));window.__op=await FT_HOOKS.dawproject.import(new File([u],'Other.dawproject'))})();1")
    pg.wait_for_function("()=>window.__op!==undefined", timeout=30000); pg.wait_for_timeout(1500)
    ok(R("window.__op===true&&curP().name==='Foreign song'&&S.tracks.length===5"), 'opens as a new project')
    ok(R("[...document.querySelectorAll('*')].some(e=>e.children.length<3&&/DAWproject opened/.test(e.textContent||''))"), 'the report dialog opens')
    pg.screenshot(path=os.path.join(OUTD, 'ftF32b_dark.png'))
    pg.emulate_media(color_scheme='light'); R("(()=>{UI.tmFollow=true;try{tmApply('blueprint')}catch(e){}})()"); pg.wait_for_timeout(1500)
    pg.screenshot(path=os.path.join(OUTD, 'ftF32b_light.png'))
    pf = R("""(async()=>{const sig=""" + SIG + """;const{blob}=await pfPack(curP());const K=await unpackProject(new File([blob],'z.421'));
      return{same:sig(S)===sig(K.project),a:sig(S).length,tempo:JSON.stringify(K.project.tempo.map(q=>({b:q.b,bpm:q.bpm,ramp:q.ramp}))),src:K.project.ftDawproject}})()""")
    ok(pf['same'] and pf['tempo'] == '[{"b":8,"bpm":140,"ramp":false}]' and pf['src'] and pf['src']['from'] == 'Other DAW', 'the opened project saves to .421 and reopens the same', pf)
    errs = [l for l in logs if 'F32' in str(l) or 'ftF32' in str(l)]
    ok(not errs, 'no errors logged', errs)
    b.close()
print('%d/%d' % (N[0] - len(FAIL), N[0]))
sys.exit(1 if FAIL else 0)
