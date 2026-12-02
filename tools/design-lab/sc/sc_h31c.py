import re,sys
p='/home/claude/audio-lab-beta/index.html'
s=open(p,encoding='utf-8').read()
def rep(a,b,cnt=1):
    global s
    assert s.count(a)==cnt,(a[:60],s.count(a))
    s=s.replace(a,b)
blk=open('/home/claude/audio-lab-beta/tools/design-lab/sc/sc_h31c_block.js',encoding='utf-8').read()
# 1 kinds: the eight are the splash's random set; the old five stay for their other users
rep(" KINDS=['moons','harm','dipole','chart','spec'],"," KINDS0=['moons','harm','dipole','chart','spec'],KINDS=['fg1','fg2','fg3','fg4','fg5','fg6','fw1','fw2'],/* task SC H31 c: the eight Fortuan drawings are the splash's random set (KINDS0: the older five, still drawn by FN for the other places that name them) */\n")
# 2 the block after FN (before col())
rep(" /* one column of the spectrogram: kick, bass",blk+" /* one column of the spectrogram: kick, bass")
# 3 draw: progress and still for the Fortuan pictures
rep("FN[S.k](c,S.w,S.h,S.still?(S.k==='harm'?8:40+S.off):Math.max(0,(ts-S.t0)/1000)+S.off,PAL[S.k],S.d);S.fr++",
    "if(FS[S.k]){var dd=S.d;dd.dpr=S.sc;dd.still=S.still;dd.prog=fprog()}FN[S.k](c,S.w,S.h,S.still?(FS[S.k]?0:S.k==='harm'?8:40+S.off):Math.max(0,(ts-S.t0)/1000)+S.off,PAL[S.k],S.d);S.fr++")
rep("S={k:k,t0:performance.now(),off:k==='harm'||k==='spec'?0:Math.random()*60","S={k:k,t0:performance.now(),off:k==='harm'||k==='spec'||FS[k]?0:Math.random()*60")
rep("return{attach:attach,stop:stop,pick:pick,KINDS:KINDS,","return{attach:attach,stop:stop,pick:pick,KINDS:KINDS,KINDS0:KINDS0,FS:FS,retheme:retheme,bench:bench,")
# 4 CSS: no letters on the Fortuan splash
rep("#splash.ld.sp1.rdy>p{opacity:.9}","#splash.ld.sp1.rdy>p{opacity:.9}\n/* task SC H31 c: the Fortuan splash shows only the numbers 4 : 2 : 1 (drawn in the picture); the old name, lines and bar stay in place but are not seen */\n#splash.ld.sp1[data-sp^=\"f\"] .spw>b,#splash.ld.sp1[data-sp^=\"f\"] .spw .sdaw,#splash.ld.sp1[data-sp^=\"f\"] .spw .sver,#splash.ld.sp1[data-sp^=\"f\"] .spw>i{visibility:hidden}")
# 5 start screen: the splash's own picture is not carried into the start screen band (it keeps its 22 drawings)
rep("WS.spl=sp&&sp.k!=='spec'?sp:null;","WS.spl=sp&&sp.k!=='spec'&&!(SPLBG.FS&&SPLBG.FS[sp.k])?sp:null;")
open(p,'w',encoding='utf-8').write(s)
print('ok')
