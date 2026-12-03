#!/usr/bin/env python3
"""task PF P6 edit script (re-runnable): the pf-p6 block (start screen recent list: cover and key) and the visible texts that still named
   .audiolab as the song file (Project file page, tips, quit and close questions, the autosave setting, the start screen's Open tile).
   python3 tools/engine-lab/pf/p6_edit.py [index.html]   (on a file that already has pf-p0 to pf-p5b)"""
import sys, os, re
D = os.path.dirname(os.path.abspath(__file__)); F = sys.argv[1] if len(sys.argv) > 1 else os.path.join(D, '../../../index.html')
s = open(F, encoding='utf-8').read()
def block(n, after):
    global s
    blk = open(os.path.join(D, n + '_page.js'), encoding='utf-8').read().rstrip('\n').replace('/* pf-' + n + ' end */', '').rstrip('\n')
    B0, B1 = '/* pf-' + n + ' begin */\n', '\n/* pf-' + n + ' end */\n'
    if B0 in s: s = re.sub(re.escape(B0) + r'[\s\S]*?' + re.escape(B1), lambda m: B0 + blk + B1, s, count=1)
    else:
        a = '/* pf-' + after + ' end */\n'; assert s.count(a) == 1, 'anchor ' + a
        s = s.replace(a, a + B0 + blk + B1, 1)
block('p6', 'p5b')
def rep(a, b, n=1):
    global s
    if b in s and a not in s: return
    assert s.count(a) == n, ('anchor', a[:90], s.count(a))
    s = s.replace(a, b)
# Settings, Export page link (lane B's page, text only)
rep('">Save the project as a .audiolab file: <button type="button" data-pmgo="files"', '">Save the song as a .421 file: <button type="button" data-pmgo="files"')
# Project file page (task PF's page)
rep('<h4>Inside a .audiolab file</h4>\n        <ul class="pfl"><li>Every track, clip, note, section and automation line</li><li>All instruments and effects with their settings, plus the mixer</li><li>The audio files and samples you imported, so the project opens complete on any Mac</li></ul>',
    '<h4>Inside a .421 file</h4>\n        <ul class="pfl"><li>Every track, clip, note, section and automation line</li><li>All instruments and effects with their settings, plus the mixer</li><li>Your recordings and samples, lossless (small library samples can stay linked, see Samples from files)</li><li>The undo history and the Time Machine\'s versions</li><li>Song info, the cover and a picture of the song for Finder, Explorer and the start screen</li></ul>\n        <p class="hint">Older .audiolab projects keep opening. Their first Save writes a .421 next to them and leaves the old file as it was.</p>')
rep('You can also drop a .audiolab file onto the arrangement to open it.</p>', 'You can also drop a .421 or .audiolab file onto the arrangement to open it.</p>')
rep("files:'save save as open audiolab project autosave file folder'", "files:'save save as open 421 song audiolab project autosave file folder'")
# tips
rep(" pfSave:'Saves the project into its .audiolab file (⌘S). A new project asks for a name and place first.',", " pfSave:'Saves the song into its .421 file (⌘S). A new song asks for a name and place first.',")
rep(" pfSaveAs:'Saves the project as a new .audiolab file with a name and place you choose (⇧⌘S).',", " pfSaveAs:'Saves the song as a new .421 file with a name and place you choose (⇧⌘S).',")
rep(" pfOpen:'Opens an .audiolab project file in a new tab (⌘O).',", " pfOpen:'Opens a .421 song, or an older .audiolab project, in a new tab (⌘O).',")
# questions (page core)
rep("save them as .audiolab files here and open them there.", "save them as .421 files here and open them there.")
rep("but not in your .audiolab file.',[{label:'Cancel',v:null}", "but not in your song file.',[{label:'Cancel',v:null}")
rep("'Save it as a .audiolab file first, or close it without saving.'", "'Save it as a .421 file first, or close it without saving.'")
rep("'Next you choose the folder and the file name for the .audiolab file. The tab closes afterwards.'", "'Next you choose the folder and the file name for the .421 file. The tab closes afterwards.'")
# the autosave setting's help (P3 changed what autosave does)
rep('"h":"On by default. Every few minutes, projects with changes are saved: a backup copy in this browser (the last 5 per project), and straight into the project\'s .audiolab file when you have saved it to a file before."',
    '"h":"On by default. Every few minutes, songs with changes are kept in a recovery journal on this computer (the last 20 versions per song). The song file itself changes only when you save, unless Also save the song file every 10 minutes is on."')
# lane B's song settings card and tags (text only)
rep("Kept in this project and its .audiolab file", "Kept in this project and its .421 file")
rep("it travels with the song and its .audiolab file", "it travels with the song and its .421 file")
# lane Q's start screen Open tile (text only, the user's rule: the start screen uses .421)
rep("<small>A .audiolab project from your computer.</small>", "<small>A .421 song (or an older .audiolab project) from your computer.</small>")
rep(" '#asOn':'Autosave|On by default. Every few minutes, projects with changes are saved: a backup copy in this browser (the last 5 per project), and straight into the project\\'s .audiolab file when you have saved it to a file before.',",
    " '#asOn':'Autosave|On by default. Every few minutes, songs with changes are kept in a recovery journal on this computer (the last 20 versions per song). The song file changes only when you save.',")
rep('title="Open a .audiolab project from your computer (${K}O)"', 'title="Open a .421 song or an older .audiolab project from your computer (${K}O)"')
open(F, 'w', encoding='utf-8').write(s); print('p6 edit ok')
