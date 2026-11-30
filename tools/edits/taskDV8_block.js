/* ===== v0.401: display-first devices, step 8 (task DV-8): dynamics and space =====
   docs/devices-display-first.md sections 7 and 10. Built on DV-7. The rule: eight controls or fewer: a newly added device starts closed with hover reveal
   (DV-4's bottom dock, handles carrying the controls On the picture); more, or pages and patterns: rail open, as today.
   - Transient Shaper (5), De-Esser (8), Resonance Suppressor (8), Blur (5), Convolution Reverb (8): closed + dock + On the picture (DVANC from their handle order).
   - Multiband Dynamics (18), Ducker (9), Timeless delay (9), Tape Stop / Stutter (pattern): rail open.
   No sound, parameter or stored value changes; only the starting state of a newly added device and where the controls are drawn. */
for(const ty of['trans','deess','reson','blur','conv']){DVDOCK.add(ty);DVSTART[ty]={open:false};DVPIC[ty]={lay:dvpAnchored};DVTXT[ty]={skip:[],clear:(w,h)=>[[4,0,130,18],[w-70,0,70,18],[0,h-16,w,16]]}}
for(const ty of['mband','duck','tdelay','tstop'])DVSTART[ty]={open:true};
DVANC.trans={attack:0,sustain:1};DVANC.deess={freq:0,q:0,thr:1};DVANC.reson={depth:0,lo:1,hi:2,sel:3};DVANC.blur={size:0,blur:0,hold:1,mix:2};DVANC.conv={pdel:0,decay:1,damp:2,lowcut:3,mix:4};
