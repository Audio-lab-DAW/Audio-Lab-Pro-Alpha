# Task FB (Fortuan branding, the rest, prefix fbm): status
- Done v0.610: visible AudioLab text gone (index.html, desktop/); animated 4:2:1 marks (Settings card, About with splash W1 gravity circles, start band, update tile, A0 marks).
- Tools: tools/design-lab/fb/fb_edit.py (index.html, asserted anchors, re-runnable; block source fb_block.js, fbmTilt copied from ovLgMark), fb_desktop.py, fb_shoot.py (screens + DOM scan); test tools/ui-tests/taskFB.py.
- Loop: FBMK (entries, IntersectionObserver, 30 fps cap, blur/hidden pause, fbmStill); places are found by fbmLand (body MutationObserver, About via #splash, start screen #wsS subtree for A0).
- Open: native C++ null device names and the VST3 test app still say AudioLab (need NB and a native build); the transport Settings button is task B9's.
