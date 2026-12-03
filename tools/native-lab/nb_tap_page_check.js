// for: task NB FX
// task NB FX run 47: the page side of the analysis devices (native/bridge/page-nb.js, block 'task NB FX run 47') in Node with
// stubs: the id goes to the engine; a meter line's readings reach the Loudness and Meter code as their worklet's would, and the
// web worklet's own (silence) are held back while the engine sounds; the devices' analysers answer from the engine's frames
// (time domain per channel, mid and side; the spectrum of a 1 kHz sine peaks at 1 kHz); Reset goes to the engine; engine off:
// the web data again.   node tools/native-lab/nb_tap_page_check.js
const fs = require('fs'), path = require('path');
const src = fs.readFileSync(path.join(__dirname, '../../native/bridge/page-nb.js'), 'utf8');
const blk = src.slice(src.indexOf('/* task NB FX run 47'), src.indexOf('/* end task NB FX run 47 */'));
const fft = src.slice(src.indexOf('function nbMFFT('), src.indexOf('function nbMSpec('));
let fails = 0, total = 0; const check = (ok, what, v) => { total++; if (!ok) fails++; console.log((ok ? 'ok   ' : 'FAIL ') + what + (v === undefined ? '' : '  ' + JSON.stringify(v))); };
class AnalyserNode { constructor(n) { this.fftSize = n; this.frequencyBinCount = n / 2; this.smoothingTimeConstant = 0; this.minDecibels = -100; this.maxDecibels = -30; }
  getFloatTimeDomainData(a) { a.fill(0.5); } getByteTimeDomainData(a) { a.fill(1); } getFloatFrequencyData(a) { a.fill(-123); } getByteFrequencyData(a) { a.fill(3); } }
const sent = [], handlers = [];
const env = { AnalyserNode, NBE: { on: true }, NODES: new Map(), MFXM: new Map(), performance: { now: () => Date.now() }, atob: s => Buffer.from(s, 'base64').toString('binary'), console,
  nbApi: () => ({ on: h => handlers.push(h), cmd: (c, a) => { sent.push([c, a]); return Promise.resolve({ ok: true }); } }), nbFxP: f => f.p || {} };
const fn = new Function(...Object.keys(env), fft + blk + '\nreturn {nbFxP, NBTP, nbTpIn};');
const R = fn(...Object.values(env));
check(R.nbFxP({ id: 'ab12', type: 'loud', p: { target: -14 } })._nbid === 'ab12' && R.nbFxP({ id: 'x', type: 'comp', p: {} })._nbid === undefined, "the analysis devices' id goes to the engine, other devices unchanged");
// the devices as the page builds them
const web = [];
const loud = { m: {}, cmd(c) { web.push(['loud', c]); } }; loud.got = []; loud.onmsg = m => loud.got.push(m);
const mw = { m: {}, cmd(c) { web.push(['meter', c]); } }; const meter = { w: mw, anM: new AnalyserNode(4096), anW: new AnalyserNode(4096), anS: new AnalyserNode(4096), anL: new AnalyserNode(2048), anR: new AnalyserNode(2048), got: [] }; mw.onmsg = m => meter.got.push(m);
const spec = { an: new AnalyserNode(8192) }, other = new AnalyserNode(2048);
env.NODES.set('t1', { fxm: new Map([['L1', loud], ['S1', spec]]) }); env.MFXM.set('M1', meter);
const SR = 48000, N = 8192, b = Buffer.alloc(N * 4);
for (let i = 0; i < N; i++) { const v = Math.round(0.5 * Math.sin(2 * Math.PI * 1000 * i / SR) * 32767); b.writeInt16LE(v, i * 4); b.writeInt16LE(Math.round(v / 2), i * 4 + 2); }
const s = b.toString('base64'), rd = { M: -12.5, S: -13, I: -14, LRA: 3, tpL: -1, tpR: -2, pkL: -1.5, pkR: -2.5, corr: 0.9, btL: -1, btR: -2, msL: 0.01, msR: 0.01, pts: [0.1, 0.1], wv: [-0.5, 0.5] };
handlers.forEach(h => h({ ev: 'meters', sr: SR, tap: { L1: { k: 1, n: N, m: [Object.assign({}, rd)] }, S1: { k: 2, n: N, s }, M1: { k: 4, n: N, m: [Object.assign({}, rd, { M: -9 })], s } } }));
check(loud.m.M === -12.5 && loud.got.length === 1 && loud.got[0].I === -14, "Loudness: the engine's reading reaches the device as its worklet's would", loud.m);
check(meter.got.length === 1 && meter.got[0].M === -9 && meter.got[0].btL === -1, "Meter: the engine's extended reading reaches the device", meter.got[0] && meter.got[0].M);
loud.onmsg({ M: -90, S: -90, I: -70 }); Object.assign(loud.m, { M: -90 }); mw.onmsg({ M: -90, btL: -90 });
check(loud.got.length === 1 && meter.got.length === 1, "the web worklets' readings (of silence) are held back while the engine sounds");
const td = new Float32Array(2048); spec.an.getFloatTimeDomainData(td);
const want = 0.5 * Math.sin(2 * Math.PI * 1000 * (N - 2048 + 37) / SR) * 0.75;
check(Math.abs(td[37] - want) < 2e-4 && Math.abs(want) > 0.1, "Spectrum's analyser: the last frames, the channels mixed as the browser mixes them", [td[37], want]);
const l = new Float32Array(2048), r = new Float32Array(2048), sd = new Float32Array(2048); meter.anL.getFloatTimeDomainData(l); meter.anR.getFloatTimeDomainData(r); meter.anS.getFloatTimeDomainData(sd);
check(Math.abs(l[100] - 2 * r[100]) < 2e-4 && Math.abs(sd[100] - (l[100] - r[100]) / 2) < 1e-6, "Meter's analysers: left, right and side", [l[100], r[100], sd[100]]);
const fq = new Float32Array(4096); spec.an.getFloatFrequencyData(fq); let k = 0; for (let i = 1; i < 4096; i++) if (fq[i] > fq[k]) k = i;
check(Math.abs(k * SR / 8192 - 1000) < 6 && fq[k] > -24 && fq[k] < -20, "Spectrum's analyser: a 1 kHz sine at 0.375 peaks at 1 kHz, -22 dB as the browser reads it (Blackman, |X|/N)", [k * SR / 8192, fq[k]]);
const o = new Float32Array(16); other.getFloatTimeDomainData(o);
check(o[0] === 0.5, "an analyser that is not a native device's keeps the web data");
loud.cmd('reset'); mw.cmd('reset');
check(sent.length === 2 && sent[0][0] === 'tap' && sent[0][1].id === 'L1' && sent[1][1].id === 'M1' && sent[0][1].reset && web.length === 2, "Reset goes to the engine and to the web worklet", sent);
env.NBE.on = false; spec.an.getFloatTimeDomainData(td); loud.onmsg({ M: -30 });
check(td[0] === 0.5 && loud.got.length === 2, "engine off: the web engine's data again");
console.log(`nb_tap_page_check: ${total - fails} of ${total}`); process.exit(fails ? 1 : 0);
