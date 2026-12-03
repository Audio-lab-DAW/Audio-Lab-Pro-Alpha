# Lane O, task PF (H37, project file v2 `.421`): cheat sheet

Spec: docs/project-file-v2-spec.md (the "Opus review" section at its top wins). Research: docs/research-project-file.md.
Edit scripts: tools/engine-lab/pf/ (re-runnable, asserted anchors; run p0_edit.py to p4_edit.py in order). Tests: tools/ui-tests/taskPF_*.py, tools/engine-lab/pf/p1_*.js, `# for: task H37`.
Prefix `pf` / `PF_`. Lane O's UV and MD work is finished: do not touch it.
Smoke here: `cd desktop && node scripts/sync-app.js` first, Electron 45.4.1 + playwright via npm in a scratch folder (binary: if install.js fails, curl the github release zip electron-v45.4.1-linux-x64.zip into node_modules/electron/dist and write path.txt = electron), ELECTRON and NODE_PATH set; lint needs `npm i --prefix tools/release-gate/.deps acorn@8.14.0`.

## Defaults until the user answers spec section 19 (keep easy to switch)
1 pictures inside the file + app fallback first, Quick Look / Windows DLL last (P7); 2 autosave = journal only, "also save the file every 10 min" off;
3 WavPack float only if a small BSD WASM fits, else f32z; 4 backups: last 3 in "<song> backups" next to the song, `UI.pfBakApp` for the app folder;
5 samples "smart".

## Done
- Review (3 Dec): written into the spec, 15 changes.
- P0 v0.545: pfZip block `/* pf-p0 begin/end */` (p0_page.js); desktop/pf-files.js read IPC; main.js opens by path.
- P1 v0.547: block `/* pf-p1 begin/end */` (p1_page.js): pfPack, pfUnpack, pfF32zEnc/Dec, pfCheckVer, pfOldOf (raw copy of unchanged obj and audio),
  pfWriteProject (desktop IPC, FS Access + OPFS backups, download), pfOpenDialog, pfOpenFail. Doors: unpackProject (pfIsV2), writeProject, openProjectFile,
  openProjectBlob (PF_EXT, J.pf, path), saveProjects (path, fileId, saveSeq, created), autosaveOne (never writes a .421), drop filters, menu subtitles.
  pf-files.js: al:save-dialog/open-dialog/save-begin/write/commit/abort/sibling/add-recent, verifyZip, backups, sweep, PF_FAIL_AT, pf-granted.json.
  package.json: .421 associations (UTI com.fortuan.song).

- P2 v0.550: block `/* pf-p2 begin/end */` = p2_lib.js (pfCodecLib: own FLAC enc/dec + f32z, runs in page and workers) + p2_page.js (pool, pfEncBuf, pfDecPart,
  pfPeaksEnc/Dec, pfBuf). pfPack encodes a few ahead in the pool, copies old parts raw; pfUnpack decodes all in parallel. Tests: taskPF_P2.py 14/14, p2_codec_node.js 21/21.
  Not done: WavPack (float stays f32z); lazy open (needs lanes K/A to read through pfBuf first; ask them in the log when P3 lands).

- P3 v0.553: block `/* pf-p3 begin/end */` (p3_page.js, p3_edit.py): journal in IndexedDB 'fortuan-journal' (jobj, jaudio, jstate; 20 nodes), pfJournalSave/Load/Check,
  pfAutosave (door in autosaveOne), recovery sheet via pfJournalOpened (door in openProjectBlob), PF_J.ask = test hook for askChoice, pfSaveCopy, pfBackupsOpen,
  UI.pfAsFile (off) and UI.pfBakApp; pfPack takes jaudio bytes (st.journal); a Save drops the journal. pf-files.js: al:backups-list. Test taskPF_P3.py 22/22.

- P4 v0.556: block `/* pf-p4 begin/end */` (p4_page.js, p4_edit.py; doors in p1_page.js: pfPack calls pfHistPack, pfUnpack skips h:1 rows and returns pfZ;
  openProjectBlob calls pfHistOpened). PF_HOOKS.forkOnPush (pushUndo wrapper), objFromFile (tmLoad wrapper), restore wrapper (pfHNeed), pfHPrune, pfHIdx.
  Test taskPF_P4.py 20/20 (P1 test now ignores history/index.json when comparing parts of two saves).

## Next
- P5 info/picture/samples/repair (song info sheet, cover, pfDrawIcon, embed/link/smart, Collect All, missing files, Check file...),
  P6 dialogs polish (Project file page still says ".audiolab" in its texts) + recent list + start screen, P7 thumbnails, P8 hooks for lane I.

## Anchors
packProject, unpackProject, writeProject, openProjectFile, openProjectBlob, autosaveOne (index.html ~10040-10330); audiolabHost (~10990);
desktop/main.js findAudiolabArg, openFileInApp (~370), pfFiles.setup (~628).
