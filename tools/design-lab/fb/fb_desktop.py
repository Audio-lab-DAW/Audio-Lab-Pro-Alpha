#!/usr/bin/env python3
"""task FB: the desktop app's visible strings say Fortuan 4:2:1 (re-runnable, anchors asserted). Internal names (productName, appId, the settings folder,
file names, the update feed, code names) stay. python3 tools/design-lab/fb/fb_desktop.py"""
import os
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../desktop')
E = {
 'main.js': [("title: 'Load AudioLab from folder'", "title: 'Load Fortuan 4:2:1 from folder'"),
             ("label: 'Open the native AudioLab'", "label: 'Open the native Fortuan 4:2:1'"),
             ("label: 'Install the native AudioLab…'", "label: 'Install the native Fortuan 4:2:1…'"),
             ("label: 'AudioLab Pro',", "label: 'Fortuan 4:2:1',"),
             ("label: 'AudioLab Pro on GitHub'", "label: 'Fortuan 4:2:1 on GitHub'"),
             ("+ ' · AudioLab Pro'", "+ ' · Fortuan 4:2:1'"),
             ("used the next time you start AudioLab.'", "used the next time you start Fortuan 4:2:1.'")],
 'native-engine.js': [("so AudioLab asks first.", "so Fortuan 4:2:1 asks first."), ("serviceName: 'AudioLab sound feeder'", "serviceName: 'Fortuan sound feeder'")],
 'voice-ai.js': [("serviceName: 'AudioLab AI voices'", "serviceName: 'Fortuan AI voices'")],
 'lt-midi.js': [("<title>AudioLab MIDI notes</title>", "<title>Fortuan MIDI notes</title>")],
}
for f, L in E.items():
    p = os.path.join(R, f); s = open(p, encoding='utf-8').read()
    for a, b in L:
        if b in s and a not in s: continue
        assert s.count(a) == 1, (f, a, s.count(a)); s = s.replace(a, b)
    open(p, 'w', encoding='utf-8').write(s)
print('ok')
