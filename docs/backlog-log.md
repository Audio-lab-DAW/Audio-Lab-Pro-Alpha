

## 4 December 2026, v0.602: task NB N2 (native by default in the Native Test app; the user, 3 Dec 22:51: "Electron ... just a UI")
- Built: in the Native Test app 421Brain plays always, no switch: it starts with the page's sound (first click or key) and stays on; playback, export, recording, meters, live notes, VST3 and every device go through it. The web engine plays only when 421Brain cannot start or stops for good: one sentence why with Retry (card, command palette "Start 421Brain again", View > Start 421Brain Again). A chosen output that cannot be opened keeps 421Brain on, playing nowhere, in one sentence (N0: never another device). The Developer Release keeps its switch.
- Code: index.html block 'task NB N2' (`NBN2`, `nbN2Nt`, `nbN2Fail`, `nbN2Out`, `nbN2Retry`), nbSet/nbToggle/nbVbEng in NB's bridge block, desktop/main.js View menu; plan and the user's choices in docs/native-mac-build.md "Native only". Check: nb_electron_check (packaged app) 4 new N2 lines.
- For the scheduling chat: N2 needs the user's choices A to E in docs/native-mac-build.md "Native only" (Native Test app as the main app and when; its name, bundle id and feed; the browser version's engine; whether the web fallback stays).
- ci_local: PASS 12/12 checks + the packaged app 3/3 runs on 2 cores; lint clean, smoke ok. Native build requested (also retry 1 of v0.592: its request of 02:12 UTC had no tag after 60 minutes; ci_local passes here and the run list is not readable from this session, so the request goes again with N2 in it).
- Test on your Mac (after the next Native Test build):
  1. RL1 first: add Serum 2 into an open song: it sounds, the panel says "Plays in 421Brain."
  2. Start the app, click once: 421Brain plays without pressing any switch (Settings > Audio says "421Brain plays through <your output>").
  3. Choose the Zoom, play an instrument and a VST3; switch to the Gryphon and back while playing.
  4. View menu: "Start 421Brain Again" instead of the old on/off switch.
- Summary line: task NB N2: in the Native Test app 421Brain plays always (no switch); the web engine only when 421Brain cannot start, with one sentence and Retry (v0.602); ci_local PASS 12/12 + app 3/3.
