/* ===== v0.417: display-first devices, step 9 (task DV-9): delays, tone and colour =====
   docs/devices-display-first.md sections 7 and 10. Built on DV-8. The rule: eight controls or fewer: a newly added device starts closed with hover reveal
   (DV-4's bottom dock, handles carrying the controls On the picture); more, or pages: rail open, as today.
   - Bounce Delay (8, no handles: dock only), Low-pass filter (2), Drive (2), Pitch & Formant (3), Pitch Correction (3 and its note dots): closed + dock; the four with handles also On the picture.
   - Vector Delay (37, pages), Auto Filter (9), Bitcrusher (9): rail open.
   No sound, parameter or stored value changes; only the starting state of a newly added device and where the controls are drawn. */
for(const ty of['bdelay','filter','drive','pshift','pcorr']){DVDOCK.add(ty);DVSTART[ty]={open:false};DVTXT[ty]={skip:[],clear:(w,h)=>[[4,0,130,18],[w-70,0,70,18],[0,h-16,w,16]]};if(ty!=='bdelay')DVPIC[ty]={lay:dvpAnchored}}
for(const ty of['vdelay','afilt','crush'])DVSTART[ty]={open:true};
DVANC.filter={freq:0,q:0};DVANC.drive={drive:0,mix:0};DVANC.pshift={pitch:0,formant:0};DVANC.pcorr={speed:12};
