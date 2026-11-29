/* ===== v0.300: display-first devices, step 6 (task DV-6): bass, acid and drums =====
   docs/devices-display-first.md sections 7 and 10. Built on DV-5.
   - Sub bass, Square bass and Reese bass draw the basic instruments' picture (duBasicDraw) and have its 8 controls: they join DVBASIC, so they get the
     same starting state (closed with hover reveal when the user adds one), two-row dock, values line and On the picture as the leads and pads.
   - Sub, Growl, Acid, Fractal (instrument), Drum kit and Percussion have pages or well over eight controls: rail open, as today (DVIRULE entries; no
     change of look). Closed, they show DV-1's revealed panel and On the picture falls back to hover reveal (no places for their controls yet).
   No sound, parameter or stored value changes; only the starting state of a newly added instrument and where the bass instruments' controls are drawn. */
for(const ty of['sub','bass','reese']){DVBASIC.add(ty);DVTXT[ty]=DVTXT.saw;DVANC[ty]=DVANC.saw;DVFILL.add(ty);DVPIC[ty]={lay:dvpBasic};DVIRULE[ty]={open:false}}
for(const ty of['sbass','growl','acid','crk','drums','perc'])DVIRULE[ty]={open:true};
