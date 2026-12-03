# Lane O, task PF (H37, project file v2 `.421`): cheat sheet

Spec: docs/project-file-v2-spec.md (the "Opus review" section at its top wins). Research: docs/research-project-file.md.
Edit scripts: tools/engine-lab/pf/ (re-runnable, asserted anchors; run p0_edit.py then p1_edit.py). Tests: tools/ui-tests/taskPF_*.py, tools/engine-lab/pf/p1_*.js, `# for: task H37`.
Prefix `pf` / `PF_`. Lane O's UV and MD work is finished: do not touch it.
Smoke here: `cd desktop && node scripts/sync-app.js` first (else the app shows nothing), Electron 45.4.1 + playwright via npm in a scratch folder, ELECTRON and NODE_PATH set.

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

## Next
- P2: FLAC (own JS encoder/decoder, exact 16/24-bit only), WavPack float only if it fits (else f32z), peaks/<id>.pk, lazy loader + chip, pfBuf, workers
  (encoding is on the main thread now: 7 s for 219 MB). Then P3 journal + recovery + "Open a backup" + Save a copy (newId option exists in pfPack),
  P4 history, P5 info/picture/samples/repair, P6 dialogs polish + recent list + start screen, P7 thumbnails, P8 hooks for lane I.
- Still on the old packer: window hand-offs, browser autosave list (IDB 'auto'), native-migrate (fine; P3 replaces autosave).

## Anchors
packProject, unpackProject, writeProject, openProjectFile, openProjectBlob, autosaveOne (index.html ~10040-10330); audiolabHost (~10990);
desktop/main.js findAudiolabArg, openFileInApp (~370), pfFiles.setup (~628).
