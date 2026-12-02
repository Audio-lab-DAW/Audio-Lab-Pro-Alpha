# Fortuan 4:2:1: build brief (task SC, H31 c to g)

Copied from the scheduled task prompt of 2 Dec 2026 so lanes F and NB can read it. Source brief: the project docs claude/fortuan-implementation-brief.md, claude/fortuan-current-state.md, claude/fortuan-logo-decisions.md. Pictures: https://claude.ai/artifact/8ga2BTdPbAvx5ALfSf8Gss (pages Logo and Splash: grid).

The app is renamed "Fortuan 4:2:1" (also "Fortuan Pro" and "4:2:1"). Philosophy: mathematics and its beauty; everything real and correct math. (The user, 2 Dec 04:57 Brussels, yes at 04:58 and 05:00.)

## Rules (brief section 2)
1. Motion M3: ambient drawings move only at Motion "Ambient", never in Light mode, never while the window is hidden (the activity gate), one still picture with Reduce motion; the still is time 0, the logo's own arrangement.
2. Frame budget: at most 60 pictures a second (30 in the lighter looks); every existing drawing costs under 1 ms a picture; MEASURE the frame time of every splash drawing the same way and write the numbers in the log, splash W1 especially (it recomputes 10 circles of 91 points per picture).
3. Hairlines: grid lines are one device pixel through LOOK.hair(dpr) at 1x, 1.75x and 2x; only the mark's orbits have weight.
4. Amber units: the numbers 4:2:1 are a measurement, so lit signs are LOOK.unit (#ffb547), unlit signs the theme's quiet colour.
5. Theme tokens: colours come from --tm-* / LOOK.tm; subscribe with TM_HOOKS.applied, no polling; NO literal colours in new drawing code.
6. Glass from the GL engine only, never backdrop-filter.
7. Splash architecture (WS): drawings have the splash's function shape fn(c, w, h, t, P, d) with a palette like SPLBG.PAL; SPLBG paints before the app script runs; the splash card grows into the start screen as one picture (hand-over M1, 1000 ms); "Start screen drawings…" in Settings lists every drawing with a switch and "Only this one".
8. Typography: Inter for the interface, mono for read-outs.
9. Release: prefix every new top-level name; edit scripts with asserted anchors; index.html WAITS while desktop/release-freeze.json is on main (gone now, see CLAUDE.md); the release gate decides; register settings ids, control ids and commands; plain language, no em dashes. DO NOT change the bundle identifier, the update feed, the repo name, the project file extension or the settings folder.

Naming: the science look already has drawings W1 to W13; call the splash's two "splash W1" and "splash W2" (ids FW1, FW2).

Defaults for open questions: the start screen band keeps its 22 drawings, only the loading splash uses the eight; JetBrains Mono only for the numbers (Chakra Petch is not bundled yet); one outer orbit per 24 s; the icon's 16 and 32 px sizes wait for a design. Answered (2 Dec 04:59): the app icon's colours follow the chosen theme, with the theme's own correct colours (task e).

## Tasks, in order, each its own version with a 'Test:' list headed 'task SC H31 <letter>'
- c. The splash (SPLBG, the loading splash): only the numbers 4:2:1, no letters; the three moons move at 4:2:1; the five signs light up one after another as the loader (out.n, or real loading progress where the splash knows it); grid drawing G1 first.
- d. The other seven drawings: G2, G3, G4, G5, G6, splash W1, splash W2, each measured for frame time.
- e. Theme mapping and the contrast check (TM2: 3 : 1 or better for the mark against the ground) for the splash in all ten colour sets. Mapping: ground = bg; grid circles, spokes, sheet = grid (r, g, b) at the theme's gridK levels, as hairlines; orbits = ink; centre and gold moons = sel; third moon = accent; unlit side of a ball = bg at 60 % over the ball; shadow on an orbit = midway between bg and ink, toward bg; numbers lit / unlit = unit / dis. The app icon uses the same mapping per theme (tile ground from the theme's ground colour, orbits ink, centre and gold moons sel, third moon accent); the rule "the icon tile is always a coloured square, never a black ground" stays: where a theme's ground is near black, lift the tile to a visibly coloured tone of that theme. Write the table of icon colours per theme with contrast numbers below (icon files are task h). The seven tint sets of the design canvas are not shipped as a setting.
- f. The loader in the software, "the outer orbit fills", replacing the orbit loader of the measurement details: a tilted ellipse (tilt 0.42, turned 18 degrees, as the mark) drawn as a track in the quiet colour; an arc in the amber unit colour grows counter-clockwise from the right end in proportion to progress; a small sel dot rides its head. Minimum size about 60 x 26 px; below that a plain ring. Unknown progress: the dot circles alone, one lap per 2 s (Motion rules apply; still with Reduce motion).
- g. A0 and C2 placements: A0 (top view of the three orbits with the numbers) as the small mark inside the software (empty states, About rows, the logo menu); C2 (the projection drawing, two views) as a decorative element where it helps (About, Help, empty states), not as an icon. Add the eight splash drawings with their names to "Start screen drawings…" with the same switch and "Only this one" rules.
- Not mine: the rename of visible strings and the main logo in About (lane F), the update window (task NB), the app icon files and the "4:2:1" picker group (task h).

## The eight drawings
Common: the moving system, the numbers below it, one grid behind, all in the mark's projection. u is the unit (orbits at 3u, 5u, 7u); on the 1280 x 720 reference u = 29 px, centre (640, 250), numbers centred at y = 510; scale to the splash's size.
- G1: circles at 9u to 23u every 2u; spokes every 30 degrees from 7.7u to 23u.
- G2: circles at r = 1.5u * 1.25^j (j = 0 to 13) and 24 spokes, all lowered by Z = -6000/r px.
- G3: circles at 9u to 23u every 2u, fading outward; no spokes.
- G4: circles at 8u, 16u, 32u; four spokes at 0, 90, 180, 270 degrees.
- G5: G2's circles only.
- G6: circles at 9u, 13u, 17u, 21u; each moon carries a marker round its own circle (13u, 17u, 21u) at its own angle, with a 90 degree tail in three fading thirds and a thin hand from 7.7u.
- Splash W1: circles at 4, 6, 8, 10, 12, 14, 16, 18, 21, 24 u; height Z = -2500/r - sum m/sqrt(d^2 + (0.6u)^2), m = 1300, 1500, 1900, d = distance to each moon, every picture.
- Splash W2: circles at 8u to 26u every 2u; Z = 18 sin(2 (theta + outer moon's angle) - 2 pi r/(8u)).
Projection of a point (X, Y, Z): x = cx + X, y = cy + 0.42 Y - 0.9075 Z, then everything turned -18 degrees about the centre. Honest labels for Help text: splash W1's moon strengths and splash W2's wave strength are exaggerated so they can be seen; the layout of the three moons is a logo arrangement, not a real one.

## The mark (static parts)
Plane coordinates X right, Y towards the viewer, Z up; a point on an orbit at angle t is (R cos t, -R sin t, 0); screen x = X, y (down) = 0.42 Y - 0.9075 Z; depth d = 0.9075 Y + 0.42 Z; the whole drawing turned 18 degrees. Line width and dot radius are multiplied by D/(D - d) with D = 3 R3 (R3 = outer orbit radius); line width 4 on a 512 tile at the centre's depth. Light from the centre: the centre is a plain bright disc with a soft halo (two halo discs); each moon is drawn as a lit part and an unlit part bounded by the terminator (a half ellipse of half-width r cos(phase angle)); a point on an orbit is dark when the line from it to the centre passes through a moon between them (angular half-width arcsin(moon radius / its orbit radius)), so each moon darkens a short piece of every orbit outside its own.

## Reference code for the moving system (from the design canvas)
Returns positions, the unlit shape of each ball and the shadow pieces for a time t in seconds and an outer period P. Rewrite for the splash's canvas function shape; the numbers and formulas stay. Keys: b0..b2 / f0..f2 the three moons when behind / in front of the centre (x, y, r, d = the unlit shape); shB / shF shadow pieces on the back / front half of the orbits; n = how many of the five signs are lit; w0..w9 the splash W1 / W2 circles; h*, t* G6's markers and tails (mode 'H'). Do not build path strings per frame in the app: compute the points and draw them on the canvas directly.

```js
frame(t, P, mode) {
 var cx = 640, cy = 250, u = 29, k = 0.42, si = Math.sqrt(1 - k * k), w0 = 4;
 var R = [3 * u, 5 * u, 7 * u], S = [0.5 * u, 0.56 * u, 0.72 * u], A0 = [0, 240, 120], SP = [4, 2, 1];
 var Dc = 3 * R[2], rad = Math.PI / 180, out = {}, shB = '', shF = '';
 var pf = function (Y) { return Dc / (Dc - Y * si); };
 var n1 = function (v) { return Math.round(v * 10) / 10; };
 var ang = [];
 for (var i = 0; i < 3; i++) ang.push(A0[i] + 360 * SP[i] * t / P);
 for (i = 0; i < 3; i++) {
  var a = ang[i] * rad, X = R[i] * Math.cos(a), Y = -R[i] * Math.sin(a);
  var x = cx + X, y = cy + k * Y, r = S[i] * pf(Y);
  var ex = -Math.cos(a), ey = k * Math.sin(a), kph = Math.sin(a) * si, n = Math.sqrt(ex * ex + ey * ey);
  ex /= n; ey /= n; var nx = -ey, ny = ex, d = '';
  for (var j = 0; j <= 36; j++) { var p = Math.PI * j / 36; d += (j ? 'L' : 'M') + n1(x + r * (Math.cos(p) * nx - Math.sin(p) * ex)) + ' ' + n1(y + r * (Math.cos(p) * ny - Math.sin(p) * ey)); }
  for (j = 36; j >= 0; j--) { p = Math.PI * j / 36; d += 'L' + n1(x + r * (Math.cos(p) * nx - kph * Math.sin(p) * ex)) + ' ' + n1(y + r * (Math.cos(p) * ny - kph * Math.sin(p) * ey)); }
  d += 'Z';
  var back = Y < -1, on = back ? 'b' : 'f', off = back ? 'f' : 'b';
  out[on + i + 'x'] = n1(x); out[on + i + 'y'] = n1(y); out[on + i + 'r'] = n1(r); out[on + i + 'd'] = d;
  out[off + i + 'x'] = 0; out[off + i + 'y'] = 0; out[off + i + 'r'] = 0; out[off + i + 'd'] = 'M0 0';
  var hw = Math.asin(S[i] / R[i]) / rad;
  for (var q = i + 1; q < 3; q++) {
   for (var b = ang[i] - hw; b < ang[i] + hw - 0.01; b += 1) {
    var e = Math.min(b + 1, ang[i] + hw), pts = [], bs = [b, e];
    for (var m = 0; m < 2; m++) {
     var c = bs[m] * rad, tx = -Math.sin(c), ty = -k * Math.cos(c), tn = Math.sqrt(tx * tx + ty * ty);
     var qx = -ty / tn, qy = tx / tn, YY = -R[q] * Math.sin(c), w = w0 * pf(YY) / 2;
     var px = cx + R[q] * Math.cos(c), py = cy + k * YY;
     pts.push([px + qx * w, py + qy * w, px - qx * w, py - qy * w]);
    }
    var seg = 'M' + n1(pts[0][0]) + ' ' + n1(pts[0][1]) + 'L' + n1(pts[1][0]) + ' ' + n1(pts[1][1]) + 'L' + n1(pts[1][2]) + ' ' + n1(pts[1][3]) + 'L' + n1(pts[0][2]) + ' ' + n1(pts[0][3]) + 'Z';
    if (Math.sin((b + e) / 2 * rad) > 0) shB += seg; else shF += seg;
   }
  }
 }
 if (mode === 'W1' || mode === 'W2') {
  var RC = mode === 'W1' ? [4, 6, 8, 10, 12, 14, 16, 18, 21, 24] : [8, 10, 12, 14, 16, 18, 20, 22, 24, 26], MM = [1300, 1500, 1900], e2 = 0.36 * u * u;
  for (var c2 = 0; c2 < 10; c2++) {
   var rr = RC[c2] * u, wd = '';
   for (var j2 = 0; j2 <= 90; j2++) {
    var th = j2 * 4 * rad, PX = rr * Math.cos(th), PY = rr * Math.sin(th), Z = 0;
    if (mode === 'W1') {
     Z = -2500 / rr;
     for (var m2 = 0; m2 < 3; m2++) { var ma = ang[m2] * rad, ddx = PX - R[m2] * Math.cos(ma), ddy = PY + R[m2] * Math.sin(ma); Z -= MM[m2] / Math.sqrt(ddx * ddx + ddy * ddy + e2); }
    } else {
     Z = 18 * Math.sin(2 * (th + ang[2] * rad) - rr * 2 * Math.PI / (8 * u));
    }
    wd += (j2 ? 'L' : 'M') + n1(cx + PX) + ' ' + n1(cy + k * PY - si * Z);
   }
   out['w' + c2] = wd;
  }
 }
 if (mode === 'H') {
  var RM = [13, 17, 21];
  for (var h2 = 0; h2 < 3; h2++) {
   var ha = ang[h2] * rad, hr = RM[h2] * u;
   out['h' + h2 + 'x'] = n1(cx + hr * Math.cos(ha)); out['h' + h2 + 'y'] = n1(cy - k * hr * Math.sin(ha));
   for (var s2 = 0; s2 < 3; s2++) {
    var td = '';
    for (var q2 = 0; q2 <= 8; q2++) { var ta = ha - (s2 * 30 + q2 * 3.75) * rad; td += (q2 ? 'L' : 'M') + n1(cx + hr * Math.cos(ta)) + ' ' + n1(cy - k * hr * Math.sin(ta)); }
    out['t' + h2 + s2] = td;
   }
  }
 }
 out.shB = shB || 'M0 0'; out.shF = shF || 'M0 0';
 out.n = Math.min(5, Math.floor(6 * ((t % P) / P)));
 return out;
}
```

## Icon colours per theme
Task e (v0.490). Computed by `node tools/design-lab/sc/sc_h31e_table.js` from TM_THEMES (WCAG contrast ratios; TM2 asks 3 : 1 or better for the mark against the ground). Splash mapping is the one in `fpal` (ground bg, orbits ink, centre and gold moons sel, third moon accent, numbers lit unit and unlit dis, grid at the theme's grid colour and gridK). Icon rule: the tile ground is the theme's bg; where bg is near black (relative luminance under 0.01) the tile is lifted to 28 % of the theme's accent (of sel where the accent is neutral) over bg, so it stays a visibly coloured square; coloured dark grounds (Chalkboard green, Blueprint blue) stay as they are. Orbits ink, centre and gold moons sel, third moon accent. Every pair is 3 : 1 or better. The unit colour (numbers) is not part of the icon.

| Theme set | Splash ground | ink / ground | sel / ground | accent / ground | unit / ground | Icon tile | ink / tile | sel / tile | accent / tile |
|---|---|---|---|---|---|---|---|---|---|
| Orbit night (dark) | #101214 | 15.9 | 11.8 | 5.9 | 10.7 | #213456 (lifted) | 10.6 | 7.8 | 3.9 |
| Chart paper (light) | #E2D9C6 | 11.0 | 3.3 | 3.6 | 4.4 | #E2D9C6 | 11.0 | 3.3 | 3.6 |
| Space Race (dark) | #05080E | 16.7 | 12.6 | 8.1 | 11.4 | #27344c (lifted) | 10.4 | 7.9 | 5.0 |
| Chalkboard (dark) | #14211A | 13.3 | 10.6 | 8.2 | 8.8 | #14211A | 13.3 | 10.6 | 8.2 |
| Blueprint (dark) | #081E40 | 15.4 | 11.7 | 13.7 | 10.4 | #081E40 | 15.4 | 11.7 | 13.7 |
| Blueprint (light) | #DCE3EE | 10.9 | 3.8 | 5.5 | 4.9 | #DCE3EE | 10.9 | 3.8 | 5.5 |
| Nucleus (dark) | #10141B | 16.3 | 11.6 | 8.2 | 10.5 | #313f57 (lifted) | 9.4 | 6.7 | 4.7 |
| Rutherford scattering (dark) | #07090F | 16.7 | 12.1 | 10.8 | 9.8 | #463a21 (lifted) | 9.4 | 6.8 | 6.0 |
| Patent drawing (light) | #E9EAEB | 14.6 | 4.3 | 14.6 | 5.4 | #E9EAEB | 14.6 | 4.3 | 14.6 |
| Patent drawing (dark) | #0A0A0B | 16.7 | 13.0 | 16.7 | 11.3 | #4b4121 (lifted) | 8.5 | 6.6 | 8.5 |

The seven tint sets of the design canvas are not shipped as a setting. The icon files themselves are task h.

