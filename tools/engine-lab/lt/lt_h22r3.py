"""Task LT H22 R3 and R4 (lane J): input monitoring per track (Off / Auto / In) and pre-roll before recording.
The block comes from tools/engine-lab/lt/lt_h22r3.js (after lane J H22 R7). Safe to re-run.
Run from the repository root: python3 tools/engine-lab/lt/lt_h22r3.py"""
import os,sys,re
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../../..'))
p=os.path.join(ROOT,'index.html');s=open(p,encoding='utf-8').read()
if 'end of lane J H22 R3 =====' in s:print('H22 R3 already in index.html');sys.exit(0)
def rep(s,a,b,n=1):
    c=s.count(a);assert c==n,(c,a[:100]);return s.replace(a,b)
blk=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'lt_h22r3.js'),encoding='utf-8').read()
s=rep(s,"/* ===== end of lane J H22 R7 ===== */\n","/* ===== end of lane J H22 R7 ===== */\n"+blk)
# R4: the take starts at the record point, not where a pre-roll started playback
s=rep(s,"function ltRecGo(fromStop){if(!LTR.takes.length)return;const Bs=fromStop?play.b0:curDisp();","function ltRecGo(fromStop){if(!LTR.takes.length)return;const Bs=LTPR.pre&&LTPR.at!=null?LTPR.at:fromStop?play.b0:curDisp();")
# R4: no red recording box during the pre-roll (lane A's arrangement, one condition)
s=rep(s,"    if(REC.on&&t.arm&&play.on&&!play.counting){const b=curDisp(),a=REC.b0<=b?REC.b0:loopA()","    if(REC.on&&t.arm&&play.on&&!play.counting&&!ltPreNow()){const b=curDisp(),a=REC.b0<=b?REC.b0:loopA()")
# R3: t.mon is now 'off' | 'auto' | 'in': the "is this track live" checks of other lanes ask ltMonOn(t)
s=rep(s,"||!!t.rec||!!t.mon||","||!!t.rec||ltMonOn(t)||",2)
s=rep(s,"t.arm||t.rec||t.mon","t.arm||t.rec||ltMonOn(t)",4)
# R4: the pre-roll row in the metronome menu
s=rep(s,'<button id="ciUp" aria-label="More bars">+</button></div></div>\n','<button id="ciUp" aria-label="More bars">+</button></div></div>\n      <h4>Pre-roll</h4>\n      <div class="row" title="Record from a stopped song plays this many bars before the record point; the take starts at the point."><span>Play before recording</span><div class="seg" id="ltPrSeg"><button data-pr="0">Off</button><button data-pr="1">1 bar</button><button data-pr="2">2 bars</button></div></div>\n')
# R3: the monitor button's look (next to the arm button)
s=rep(s,".hdr button.arm.on{background:#e8413c!important;color:#fff!important;box-shadow:0 0 8px rgba(255,60,60,.6)}\n",
 ".hdr button.arm.on{background:#e8413c!important;color:#fff!important;box-shadow:0 0 8px rgba(255,60,60,.6)}\n"
 "/* task LT H22 R3: input monitoring button (Off / Auto / In) */.hdr button.ltmon svg{width:11px;height:11px;display:block}"
 ".hdr button.ltmon.on{background:linear-gradient(#ffb45e,#e0861f)!important;color:#1b1004!important;border-color:#8a4f0e!important;box-shadow:0 0 7px 1px rgba(255,160,60,.8)!important}.hdr button.ltmon.ltau{color:#ffb45e!important;box-shadow:inset 0 0 0 1px rgba(255,170,80,.75)!important}\n")
open(p,'w',encoding='utf-8').write(s);print('H22 R3 written')
