# Lane O, task PF (H37, project file v2 `.421`): cheat sheet

Spec: docs/project-file-v2-spec.md (the "Opus review" section at its top wins). Research: docs/research-project-file.md.
Edit scripts: tools/engine-lab/pf/ (re-runnable, asserted anchors). Tests: tools/ui-tests/taskPF_*.py with `# for: task H37`.
Prefix `pf` / `PF_`. Lane O's UV and MD work is finished: do not touch it.

## Defaults until the user answers spec section 19 (keep easy to switch)
1 pictures inside the file + app fallback first, Quick Look / Windows DLL last (P7); 2 autosave = journal only, "also save the file every 10 min" off;
3 WavPack float only if a small BSD WASM fits, else f32z; 4 backups: last 3 in "<song> backups" next to the song, setting for the app folder;
5 samples "smart".

## Done
- Review (3 Dec): written into the spec, 15 changes.
- P0 v0.545: pfZip block in index.html between `/* pf-p0 begin */` and `/* pf-p0 end */` (source tools/engine-lab/pf/p0_page.js, script p0_edit.py);
  desktop/pf-files.js (al:file-stat, al:file-read, grant()); main.js openFileInApp -> audiolabHost.openPath. Tests taskPF_P0.py, p0_electron_open.js.

## Next
- P1 next: container v2 with f32z; save (desktop: al:save-* in pf-files.js, temp `.~name.hex.nosync`, fsync, verify, backup copy, rename);
  open .421 in openProjectBlob by first bytes; Save dialogs grant paths; re-save test songs (R0); round trip Fractals + 50-track song.
- P1 container v2 with f32z, P2 FLAC + peaks + lazy loader, P3 journal, P4 history, P5 info/picture/samples/repair,
  P6 dialogs and associations, P7 thumbnails, P8 hooks for lane I (DAWproject, stems).

## Anchors
packProject, unpackProject, writeProject, openProjectFile, openProjectBlob (index.html ~10040); audiolabHost.open (~10776);
desktop/main.js findAudiolabArg, openFileInApp (~370).
