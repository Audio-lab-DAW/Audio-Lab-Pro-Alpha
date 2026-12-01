/* ===== v0.431: display-first devices, step 10 (task DV-10): modulation and stereo =====
   docs/devices-display-first.md sections 7 and 10. Built on DV-9. The rule: eight controls or fewer: a newly added device starts closed with hover reveal
   (DV-4's bottom dock, handles carrying the controls On the picture); more, or pages: rail open, as today.
   - Phaser (4), Chorus / Flanger (8), Frequency Shifter (6): closed + dock + On the picture. LFO Shaper (4, no handles: its curve editor is the picture): closed + dock only.
   - Vocoder (12), Fractal (23), Stereo Imager (10): rail open.
   No sound, parameter or stored value changes; only the starting state of a newly added device and where the controls are drawn. */
for(const ty of['phaser','chorus','fshift','shaper']){DVDOCK.add(ty);DVSTART[ty]={open:false};DVTXT[ty]={skip:[],clear:(w,h)=>[[4,0,130,18],[w-70,0,70,18],[0,h-16,w,16]]};if(ty!=='shaper')DVPIC[ty]={lay:dvpAnchored}}
for(const ty of['vocoder','crk','imager'])if(!DVSTART[ty])DVSTART[ty]={open:true};
DVANC.phaser={rate:0,depth:0,fb:1,mix:2};DVANC.chorus={rate:0,depth:0,delay:1,mix:2,fb:3};DVANC.fshift={shift:0,fb:1,lfoRate:2,lfoDepth:2};
