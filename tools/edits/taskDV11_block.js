/* ===== v0.445: display-first devices, step 11 (task DV-11): MIDI and analysis =====
   docs/devices-display-first.md sections 7 and 10. Built on DV-10. The rule: eight controls or fewer: a newly added device starts closed with hover reveal
   (DV-4's bottom dock, handles carrying the controls On the picture); more, or pages: rail open, as today.
   - Arpeggiator (4), Spectrum (7), Loudness (2), Tuner (2): closed + dock + On the picture. Meter (7, no handles): closed + dock only.
   - Chord (2, no picture of its own: nothing to show under a closed rail), Bouncy Notes (13), MIDI Toolkit (17): rail open.
   No sound, parameter or stored value changes; only the starting state of a newly added device and where the controls are drawn. */
for(const ty of['arp','spec','loud','tuner','measure']){DVDOCK.add(ty);DVSTART[ty]={open:false};DVTXT[ty]={skip:[],clear:(w,h)=>[[4,0,130,18],[w-70,0,70,18],[0,h-16,w,16]]};if(ty!=='measure')DVPIC[ty]={lay:dvpAnchored}}
for(const ty of['chord','bnotes','mutil'])if(!DVSTART[ty])DVSTART[ty]={open:true};
DVANC.arp={len:0};DVANC.spec={top:0,floor:1,slope:2,smooth:3};DVANC.loud={target:0,tpmax:1};DVANC.tuner={ref:0};
