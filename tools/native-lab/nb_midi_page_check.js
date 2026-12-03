// for: task NB FX
// task NB FX run 48: the page side of the MIDI devices (native/bridge/page-nb.js nbMfx): the clips the engine gets carry the notes
// after the track's Arpeggiator, MIDI Toolkit and Bouncy Notes, exactly the web engine's own (mfxNotes); a Chord's settings go as
// the device's values (the engine plays the chord itself). Runs index.html in Chromium.
//   NODE_PATH=/tmp/pw/node_modules node tools/native-lab/nb_midi_page_check.js
const path = require('path'); const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const pg = await b.newPage();
  const errs = []; pg.on('pageerror', e => errs.push(String(e)));
  const SRC = require('fs').readFileSync(path.resolve(__dirname, '../../index.html'), 'utf8');
  await pg.route('https://app.test/**', r => r.request().url().endsWith('.html') ? r.fulfill({ status: 200, contentType: 'text/html', body: SRC }) : r.fulfill({ status: 404, body: '' }));
  await pg.goto('https://app.test/index.html'); await pg.waitForFunction(() => window.AudioLab && window.AudioLab.version, null, { timeout: 120000 }); await pg.waitForTimeout(2500);
  const r = await pg.evaluate(c => AudioLab.run(c), '(' + (() => {
    let t = S.tracks.find(x => x.inst && x.kind !== 'group' && x.kind !== 'return'); if (!t) { t = mkTrack('inst', 'pad', 'Pad'); S.tracks.push(t) } if (!t || !t.inst) return { err: 'no instrument track' };
    const notes = [{ p: 57, s: 0, l: 2, v: .8 }, { p: 60, s: 0, l: 2, v: .8 }, { p: 64, s: 0, l: 2, v: .8 }];
    t.clips = [mkClip ? Object.assign(mkClip({ start: 0, len: 4 }), { notes }) : { id: 'c1', start: 0, len: 4, off: 0, notes }];
    const out = {};
    for (const ty of ['arp', 'mutil', 'bnotes']) {
      t.fx = [Object.assign(mkFx(ty), { on: true })];
      if (ty === 'mutil') Object.assign(t.fx[0].p, { trans: 5 });
      const sc = nbScene().scene, n = sc.nodes.find(x => x.id === String(t.id)), want = mfxNotes(t, t.clips[0].notes);
      out[ty] = { same: JSON.stringify(n.clips[0].notes) === JSON.stringify(want), changed: JSON.stringify(want) !== JSON.stringify(notes), n: want.length, fx: n.fx.map(f => f.type) };
    }
    t.fx = [Object.assign(mkFx('chord'), { on: true })]; t.fx[0].p.notes = [0, 3, 7]; t.fx[0].p.strum = 30;
    const sc = nbScene().scene, n = sc.nodes.find(x => x.id === String(t.id));
    out.chord = { raw: JSON.stringify(n.clips[0].notes) === JSON.stringify(notes), p: n.fx[0].p };
    return out;
  }).toString() + ')()');
  let fails = 0; const check = (ok, what, v) => { if (!ok) fails++; console.log((ok ? 'ok   ' : 'FAIL ') + what + '  ' + JSON.stringify(v)); };
  if (r.err) { console.log('FAIL ' + r.err); process.exit(1); }
  for (const ty of ['arp', 'mutil', 'bnotes']) check(r[ty].same && r[ty].changed && r[ty].fx[0] === ty, ty + ': the engine gets the notes the web engine plays (changed by the device)', r[ty]);
  check(r.chord.raw && r.chord.p.strum === 30 && r.chord.p.notes.join() === '0,3,7', 'Chord: the clip notes go as written, the chord as the device\'s values', r.chord);
  check(!errs.filter(e => !/fetch|Failed to load/i.test(e)).length, 'no page errors', errs.slice(0, 3));
  await b.close(); console.log('nb_midi_page_check: ' + (fails ? 'FAIL' : 'PASS')); process.exit(fails ? 1 : 0);
})();
