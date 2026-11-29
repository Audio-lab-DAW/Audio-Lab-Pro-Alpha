"""Task LT-5b part 1 (lane J): render ahead keeps tracks whose own devices are automated (L9). docs/latency-build.md
On the Fractals remake v6: a rendered track gets a ramp on one of its devices' knobs; it can still be rendered ahead; the automation is
in the rendered sound; two windows back to back equal one long render; an automation edit changes the signature (the track is given
back to live); instrument automation still leaves a track live; playing with render ahead on gives no page errors.
  python3 tools/ui-tests/taskLT_5b.py"""
# for: task LT-5b (lane J)
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'engine-lab', 'ae2'))
from common import start, fractals
N = [0, 0]; FAIL = []
def ok(c, m, info=''):
    N[0] += 1
    if c: N[1] += 1; print('ok   ', m, info if info != '' else '')
    else: FAIL.append(m); print('FAIL ', m, info)
al = start(); fractals(al); run = al.run
def arun(js):
    return al.page.evaluate("(c)=>AudioLab.run(c)", js)
SET = """(()=>{const out=[];for(const t of S.tracks.filter(t=>ltRaOk(t))){const nn=t.clips.reduce((a,c)=>a+(c.notes?c.notes.length:0),0);if(nn<4)continue;
 for(const f of t.fx){if(!f.on||LTRA_FXL.has(f.type))continue;const G=FXDEF[f.type];if(!G||!G.p)continue;const k=['out','cut','freq','drive','mix','amt','thr','gain'].find(k=>G.p[k]&&typeof f.p[k]==='number');if(!k)continue;
  const c0=t.clips.filter(c=>c.notes&&c.notes.length).sort((x,y)=>y.notes.length-x.notes.length)[0],s=Math.floor((c0.start+4)/4)*4,id='f:'+t.id+':'+f.id+':'+k;
  S.pauto=S.pauto||{};S.pauto[id]=[{b:s-16,v:.2},{b:s+64,v:.9}];out.push({t:t.id,name:t.name,dev:f.type,k,id,s});break}
 if(out.length>=2)break}return JSON.stringify(out)})()"""
A = json.loads(run(SET)); print(json.dumps(A))
ok(len(A) >= 1, 'rendered tracks with a device knob to automate', [a['name'] + ' ' + a['dev'] + '.' + a['k'] for a in A])
ids = json.dumps([a['t'] for a in A])
okk = json.loads(run("JSON.stringify(%s.map(id=>ltRaOk(trkById(id))))" % ids))
ok(all(okk), 'tracks with automated devices can still be rendered ahead', okk)
SEAM = """(async(A)=>{ensureCtx();await ctx.resume();const out=[];for(const a of A){const t=trkById(a.t),sr=ctx.sampleRate,s=a.s;
 const x=await ltRaRender(t,s,s+32,sr),y=await ltRaRender(t,s+32,s+64,sr),w=await ltRaRender(t,s,s+64,sr);const keep=S.pauto[a.id];delete S.pauto[a.id];const z=await ltRaRender(t,s,s+64,sr);S.pauto[a.id]=keep;
 const n1=ltRaFr(s+32,sr)-ltRaFr(s,sr),n2=ltRaFr(s+64,sr)-ltRaFr(s+32,sr);let d=0,p=0,az=0;
 for(let c=0;c<2;c++){const X=x.buf.getChannelData(c),Y=y.buf.getChannelData(c),W=w.buf.getChannelData(c),Z=z.buf.getChannelData(c);
  for(let i=0;i<n1;i++){d=Math.max(d,Math.abs(X[x.skip+i]-W[w.skip+i]));p=Math.max(p,Math.abs(W[w.skip+i]))}
  for(let i=0;i<n2;i++)d=Math.max(d,Math.abs(Y[y.skip+i]-W[w.skip+n1+i]));for(let i=0;i<n1+n2;i++)az=Math.max(az,Math.abs(W[w.skip+i]-Z[z.skip+i]))}
 const db=v=>p>0?+(20*Math.log10(Math.max(v,1e-12)/p)).toFixed(1):null;out.push([a.name,a.dev+'.'+a.k,+p.toFixed(4),db(d),db(az)])}return JSON.stringify(out)})"""
r = json.loads(al.page.evaluate("([c,a])=>AudioLab.run('('+c+')('+JSON.stringify(a)+')')", [SEAM, A])); print(json.dumps(r))
ok(all(x[4] is not None and x[4] > -60 for x in r), 'the automation is in the rendered sound (difference to no automation, dB below the peak)', [x[4] for x in r])
worst = max([x[3] for x in r if x[3] is not None] or [0])
ok(len(r) >= 1 and worst < -50, 'two automated windows back to back equal one long render (worst %.1f dB below the peak)' % worst)
SIG = """(()=>{const a=%s,t=trkById(a.t),s0=ltRaSig(t);S.pauto[a.id][1].v=.5;const s1=ltRaSig(t);S.pauto[a.id][1].v=.9;
 const I='i:'+t.id+':cut';S.pauto[I]=[{b:0,v:.3}];const live=ltRaOk(t);delete S.pauto[I];const td=S.tracks.find(u=>ltRaOk(u)&&u.fx.some(f=>f.on&&f.type==='tdelay'));let tdl=null;if(td){const f=td.fx.find(f=>f.on&&f.type==='tdelay'),J='f:'+td.id+':'+f.id+':drive';S.pauto[J]=[{b:0,v:.3}];tdl=!ltRaOk(td);delete S.pauto[J]}return JSON.stringify({moved:s0!==s1,inst_live:!live,back:ltRaOk(t),tdelay_live:tdl})})()""" % json.dumps(A[0])
g = json.loads(run(SIG)); print(json.dumps(g))
ok(g['moved'], 'an automation edit changes the signature of the track (it is given back to live)')
ok(g['inst_live'] and g['back'] and g['tdelay_live'] is not False, 'instrument automation and automated delays still leave a track live', g)
PLAY = """(async()=>{const w=ms=>new Promise(r=>setTimeout(r,ms));UI.ltRa=true;ensureCtx();await ctx.resume();pos=%f;start();await w(9000);const h=LT_HOOKS.renderAhead(),own=h.tracks.filter(id=>%s.includes(id)).length;stop();await w(300);delete UI.ltRa;
 return JSON.stringify({win:h.win,err:h.err,own,after:LTRA.T.size})})()""" % (max(0, A[0]['s'] - 8), ids)
p = json.loads(arun(PLAY)); print(json.dumps(p))
ok(p['win'] > 0 and p['err'] == 0 and p['after'] == 0, 'playing with automated tracks rendered ahead: windows %d, errors %d, automated tracks handed over %d' % (p['win'], p['err'], p['own']))
errs = list(getattr(al, 'errors', []))
ok(not errs, 'no page errors', errs[:3])
print('%d/%d' % (N[1], N[0]))
sys.exit(1 if FAIL else 0)
