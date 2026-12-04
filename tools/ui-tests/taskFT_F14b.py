#!/usr/bin/env python3
# for: task FT-F14b
"""Task FT-F14b (MPE input and MIDI export of note slides).
   python3 tools/ui-tests/taskFT_F14b.py [index.html] [out dir]"""
import sys, os, json
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'taskFT_F14a.py'), encoding='utf-8').read()
head = src.split("with sync_playwright() as p:")[0]
exec(compile(head.replace('# for: task FT-F14a', ''), 'f14a_head', 'exec'))
with sync_playwright() as p:
    b, pg, logs, R = boot(p)
    J = lambda c: json.loads(R("JSON.stringify("+c+")"))
    M = lambda *x: pg.evaluate("a=>FAKEMIDI.msg('Fake MPE',a)", list(x))
    ok(R("typeof FT_HOOKS.mpe")=='object', 'hook FT_HOOKS.mpe exists')
    ok(R("SCA.some(a=>a.id==='midi.mpe')")==True, 'command midi.mpe in the registry')
    R("(()=>{const t=S.tracks.find(t=>t.kind==='inst');t.arm=true})()"); R('ctlStart()'); pg.wait_for_timeout(300)
    pg.evaluate("()=>FAKEMIDI.plug('Fake MPE')"); pg.wait_for_timeout(600)
    ok(R("!!UI.ftMpe")==False, 'MPE is off by default')
    # MPE off: a member-channel note leaves no gesture state
    M(0x92,60,100); M(0xE2,0,100); M(0x82,60,0); pg.wait_for_timeout(100)
    ok(R("FTMP.n")==0, 'MPE off: nothing is tracked')
    # zone message turns it on (RPN 6 on channel 1)
    for a in ([0xB0,101,0],[0xB0,100,6],[0xB0,6,15]): M(*a)
    ok(R("!!UI.ftMpe")==True, 'the MPE zone message turns MPE on')
    # member channel 3: note, pitch bend up, pressure, off
    M(0x92,60,100); pg.wait_for_timeout(60)
    ok(R("LIVE.has('m60')&&!!LIVE.get('m60').mpe")==True, 'the held note carries its gesture state')
    M(0xE2,0,96); pg.wait_for_timeout(40)   # +half range = +24 st
    M(0xD2,100); pg.wait_for_timeout(40)
    M(0xE2,0,127); pg.wait_for_timeout(40)
    M(0xD2,30); pg.wait_for_timeout(40)
    M(0x82,60,0); pg.wait_for_timeout(100)
    nx = J("FTMP.last")
    ok(nx is not None and 'ps' in nx and 'pp' in nx, 'note end builds nex with pitch and pressure', nx)
    ok(nx and max(q[1] for q in nx['ps'])>40, 'pitch path reaches about +47 st with the 48 st range', nx and nx['ps'])
    ok(nx and abs(nx['pp'][-1][1]-30/127)<.01, 'pressure path ends at the last pressure value', nx and nx['pp'])
    ok(nx and all(0<=q[0]<=1 for q in nx['ps']+nx['pp']) and nx['ps']==sorted(nx['ps'],key=lambda q:q[0]), 'times run 0 to 1 in order')
    # recording keeps nex on the recorded note
    res = R("""(()=>{const t=S.tracks.find(t=>t.inst)||S.tracks[0];const L={p:60,v:.8,b:2,hs:[{t}],mpe:{p:60,k:'mx',t0:performance.now()-200,pb:[[10,0],[100,3],[190,5]],pr:[[20,.5],[150,.9]]}};
      LIVE.set('mx',L);const was=[REC.on,play.on,REC.notes];REC.on=true;play.on=true;REC.notes=new Map();REC.notes.set(t.id,[{p:60,s:2,l:1,v:.8}]);
      // noteOff of the held note: the hs entry has no voice handle, so push the note like the real path does
      const _p=REC.notes.get(t.id);noteOff('mx');const n=_p[_p.length-1];REC.on=was[0];play.on=was[1];REC.notes=was[2];return n.nex||null})()""")
    ok(res and res.get('ps') and res.get('pp'), 'a recorded note gets nex', res)
    # export
    ex = R("""(()=>{const c=mkClip({start:0,len:4,name:'E',notes:[{p:60,s:0,l:1,v:.8,nex:{ps:[[0,0],[1,12]],pp:[[0,.2],[1,1]]}},{p:64,s:1,l:1,v:.8}]});
      const t=S.tracks.find(t=>t.inst)||S.tracks[0];const m=midiOfClip(t,c,false);const b=midiBytes([m],120);return Array.from(b)})()""")
    def events(bs):
        i=14; out=[]
        while i+8<=len(bs):
            if bytes(bs[i:i+4])!=b'MTrk': break
            ln=int.from_bytes(bytes(bs[i+4:i+8]),'big'); d=bs[i+8:i+8+ln]; j=0; st=None; t=0; ev=[]
            while j<len(d):
                v=0
                while True:
                    c=d[j]; j+=1; v=(v<<7)|(c&127)
                    if not c&128: break
                t+=v; s=d[j]
                if s==0xFF: ln2=d[j+2]; j+=3+ln2; continue
                if s&0x80: st=s; j+=1
                n=2 if (st&0xF0) not in (0xC0,0xD0) else 1
                ev.append((t,st,list(d[j:j+n]))); j+=n
            out.append(ev); i+=8+ln
        return out
    E = events(ex); tr = E[1]
    ok(any(s&0xF0==0xE0 and (s&15)>=1 for _,s,_ in tr), 'export writes pitch bend on a member channel')
    ok(any(s&0xF0==0xD0 for _,s,_ in tr), 'export writes channel pressure')
    ok(any(s==0xB0 and d[0]==101 for _,s,d in tr) and any(s==0xB0 and d[0]==6 and d[1]==15 for _,s,d in tr), 'export writes the MPE zone and range set-up')
    ons = [s&15 for _,s,d in tr if s&0xF0==0x90 and d[1]>0]
    ok(len(ons)==2 and len(set(ons))==2 and 0 not in ons, 'two notes on two different member channels', ons)
    pbs = [d for _,s,d in tr if s&0xF0==0xE0 and (d[0]|d[1]<<7)>8192+1500]
    ok(len(pbs)>=1 and max((d[0]|d[1]<<7) for d in pbs)>=10230, "a 12 st slide reaches 1/4 of the 48 st range up", pbs[:2])
    # plain clip: bit for bit as before (no MPE messages)
    pl = R("""(()=>{const c=mkClip({start:0,len:4,name:'P',notes:[{p:60,s:0,l:1,v:.8}]});const t=S.tracks.find(t=>t.inst)||S.tracks[0];return Array.from(midiBytes([midiOfClip(t,c,false)],120))})()""")
    P = events(pl)[1]
    ok(len(P)==2 and all((s&0xF0) in (0x80,0x90) for _,s,_ in P), 'plain notes export as before (note on and off only)', P)
    # command toggles
    R("SCM.get('midi.mpe').run()"); ok(R("!!UI.ftMpe")==False, 'the command turns MPE off')
    ok(not logs, 'no console errors', logs)
    b.close()
print('FAILED' if FAIL else 'all %d ok' % N[0]); sys.exit(1 if FAIL else 0)
