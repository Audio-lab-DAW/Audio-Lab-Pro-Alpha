#!/usr/bin/env python3
"""Task FT-F32d (lane I2), desktop part: the app accepts a .dawproject from Finder or Explorer. Anchored, re-runnable.
   desktop/main.js: findAudiolabArg also takes .dawproject (Windows and Linux: Open With, a file given on the command line);
     openFileInApp grants it for this session only (no Open Recent, no kept grant).
   desktop/pf-files.js: the Open song dialog gets a second filter 'DAWproject'.
   desktop/package.json: the Mac's CFBundleDocumentTypes gets 'DAWproject' as Viewer with rank Alternate (Open With lists the app,
     Bitwig and other DAWs stay the default). No Windows file association (it would take .dawproject over from the DAW that made it).
   python3 tools/feature-lab/ft2/ftF32d_desktop.py [repo root]"""
import sys, os, json
R = sys.argv[1] if len(sys.argv) > 1 else '.'
def ed(rel, pairs):
    f = os.path.join(R, rel); s = open(f, encoding='utf-8').read(); n = 0
    for a, b in pairs:
        if b in s: continue
        assert s.count(a) == 1, rel + ': anchor ' + a[:60]
        s = s.replace(a, b, 1); n += 1
    open(f, 'w', encoding='utf-8').write(s); print(rel, n, 'edits')
ed('desktop/main.js', [
    ("return argv.find((a) => /\\.(421|audiolab)$/i.test(a) && fs.existsSync(a));",
     "return argv.find((a) => /\\.(421|audiolab|dawproject)$/i.test(a) && fs.existsSync(a));   // task FT-F32d: a DAWproject opens through the import"),
    ("    if (pfFiles.grantSaved) pfFiles.grantSaved(file); else pfFiles.grant(file);",
     "    if (/\\.dawproject$/i.test(String(file))) pfFiles.grant(file);   // task FT-F32d: read once for the import, not kept\n"
     "    else if (pfFiles.grantSaved) pfFiles.grantSaved(file); else pfFiles.grant(file);"),
])
ed('desktop/pf-files.js', [
    ("filters: [{ name: 'Fortuan 4:2:1 songs', extensions: ['421', 'audiolab'] }] });",
     "filters: [{ name: 'Fortuan 4:2:1 songs', extensions: ['421', 'audiolab'] }, { name: 'DAWproject', extensions: ['dawproject'] }] });   // task FT-F32d"),
])
f = os.path.join(R, 'desktop/package.json'); J = json.load(open(f, encoding='utf-8'))
D = J['build']['mac']['extendInfo']['CFBundleDocumentTypes']
if not any('dawproject' in d.get('CFBundleTypeExtensions', []) for d in D):
    D.append({'CFBundleTypeName': 'DAWproject', 'CFBundleTypeRole': 'Viewer', 'LSHandlerRank': 'Alternate',
              'CFBundleTypeExtensions': ['dawproject'], 'CFBundleTypeIconFile': 'doc.icns'})
    open(f, 'w', encoding='utf-8').write(json.dumps(J, indent=2, ensure_ascii=False) + '\n'); print('package.json: DAWproject document type added')
else:
    print('package.json: already in')
