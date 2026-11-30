/* ===== v0.384: display-first devices, step 7 (task DV-7): sampling, FX and the first dynamics =====
   docs/devices-display-first.md sections 7 and 10. Built on DV-6.
   - Limiter (5 controls), Soft Clipper (6) and OTT (8) are at or under the rule's eight: a newly added one starts closed with hover reveal, in DV-4's
     bottom dock, with their handles (ceiling, input gain, release; threshold, ceiling, asymmetry; the three band gains) carrying the controls On the
     picture. The Gate has ten controls: rail open, as today (its handles are still registered for On the picture).
   - Sampler, Emit and Vector Grain have pages and many controls: rail open (DVIRULE). FX has three controls: closed with hover reveal. Grid is a patch
     with no parameter side: no eye rule, nothing changes.
   No sound, parameter or stored value changes; only the starting state of a newly added device and where the controls are drawn. */
for(const ty of['limit','clip','ott'])DVDOCK.add(ty);
DVSTART.limit={open:false};DVSTART.clip={open:false};DVSTART.ott={open:false};DVSTART.gate={open:true};
DVTXT.limit={skip:['Ceiling'],clear:(w,h)=>[[4,0,130,18],[w-70,0,70,18],[0,h-16,w,16]]};
DVTXT.clip={skip:[],clear:(w,h)=>[[4,0,130,18],[w-70,0,70,18]]};
DVTXT.ott={skip:[],clear:(w,h)=>[[4,0,130,18],[w-70,0,70,18]]};
DVTXT.gate={skip:[],clear:(w,h)=>[[4,0,130,18],[w-70,0,70,18]]};
DVANC.limit={ceil:0,gain:1,rel:2};DVANC.clip={thr:0,ceil:1,bias:2};DVANC.ott={lo:0,mid:1,hi:2};DVANC.gate={thr:0,hyst:1,att:2,hold:3,rel:4};
for(const ty of['sampler','emit','vgrain'])DVIRULE[ty]={open:true};
DVIRULE.sfx={open:false};
