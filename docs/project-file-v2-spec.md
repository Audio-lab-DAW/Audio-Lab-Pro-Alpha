# Project file v2 (`.421`): the spec (task DS H37, 3 December 2026)

For the Opus task that builds it. First read `docs/research-project-file.md` (the reasons and the sources). **An Opus task first reviews and corrects this spec, then builds it.** Where this text says "[guess]" or "[test]", measure before you rely on it. The page is `index.html`, desktop code is in `desktop/`; new top-level page functions use the prefix `pf` (check it is free: `grep -c "function pf" index.html`). The Time Machine functions (`tm*`) belong to lane D, the undo functions to the page's core; where this spec changes them it does so through small named hooks (`PF_HOOKS.<name>`) and the log says which lane should look.

## Opus review (task PF, 3 December 2026): changes to this spec, read these first

Each line: what changes, then why. Where a line below disagrees with a later section, this section wins.

1. **Container: keep the ZIP-compatible single file written by us.** Agreed with the research; one change: the `mimetype` entry and the `preview/*` entries are written with **no data descriptor and no zip64 extra** (plain local headers), so the 300 KB rule of section 11 holds for every reader. Entries after them may use zip64 freely.
2. **Temp file name (7.1 step 3): `.~<name>.<8 hex>.nosync`** instead of `.<name>.421.<hex>.tmp`. Dropbox ignores names that start with `.~`, iCloud Drive never uploads names ending in `.nosync` [memory, to test on the user's Mac, list 12], so a half-written temp file is never synced. The start-up sweep matches this pattern (and the old one).
3. **No `ReplaceFileW` and no `F_FULLFSYNC` helper (7.1 steps 5 and 8).** Node and Electron have neither, and a native module for one call is a build risk on both platforms. Instead: `fs.fsync` on the temp file, then `fs.rename(tmp, target)` (macOS/Linux: atomic `rename`; Windows: libuv uses `MoveFileExW` with replace, atomic on NTFS for a same-folder rename), then fsync the folder where the OS allows. Windows retries the rename for up to 3 s on `EPERM`/`EBUSY`/`EACCES` (antivirus, Dropbox and the search indexer hold files for a moment). The weaker flush on macOS is covered by the backup of the previous save. Written down as a known limit.
4. **Backups (7.1 step 7, open question 4 default):** the previous save goes into a visible `<song> backups` folder next to the song (last 3), with a setting "Keep backups in the app's folder" (`<appData>/AudioLab Studio/backups/<fileId>/`). Made with `fs.copyFile` (instant clone on APFS) **before** the rename, never `fs.link` (a hard link inside a cloud folder is uploaded as a full second file anyway and confuses some sync clients). In the browser: OPFS, last 2.
5. **After a Save the open file changes under the reader.** The page reads audio lazily from the open file; after the swap the old offsets are wrong. Rule: the `Source` of a song is swapped atomically with its new entry table at the end of Save, and lazy reads in flight retry once on the new source. A Save copies raw entries from the old file, so it must finish reading the old file before the rename (desktop: one main-process job holds both).
6. **Desktop open path (section 17, P0 instead of P6): the base64 `executeJavaScript` open is replaced in P0.** Main sends only the path (`audiolabHost.openPath(path)`); the page reads through new IPC `al:file-stat`, `al:file-read` (offset, length, at most 16 MB per call, returned as a transferable `Uint8Array`). **Security added:** the main process reads only paths it granted itself (picked in a dialog, passed on the command line or by `open-file`, a song's own backups and journal, linked samples after the user agreed), never any path the page names. Old `.audiolab` files opened this way are read through the same IPC.
7. **Autosave journal (7.3): agreed**, default per open question 2 (only the journal; "also save the file every 10 minutes", off). One addition: the journal's encoded audio is the same bytes the next Save copies raw, so a Save after autosave encodes nothing.
8. **History (section 6): each undo step is hashed once.** Give every `UNDO` entry its `uid` when it is pushed; the worker caches `uid -> node root`, so a Save hashes only the steps added since the last Save or autosave (80 steps of a 50-track song are parsed once each, not at every Save). Pruning (6.5) agreed. Lane D is paused (X3): every Time Machine change stays a `PF_HOOKS` hook with a fallback, and the history import works even if lane D never picks it up.
9. **Audio ladder (section 5):** FLAC is written by **our own small JavaScript encoder and decoder** (fixed predictors orders 0 to 4 plus Rice coding, about 500 lines, no WASM, no licence question; any FLAC tool and libFLAC read the result, which the test checks with `flac -t` where installed). WavPack float: only if a BSD WASM build of the official sources fits in P2 (about 150 KB, licence text next to it); otherwise 32-bit float stays `f32z` and the log says so (open question 3 default). **`f32z` improved:** planar channels, each sample's bytes split into 4 planes after a first-order delta on the integer bit pattern, then deflate. Lossless for every bit pattern (NaN, -0, denormals) because the delta is on `Uint32` with wrap-around.
10. **Derived audio is not stored.** Rendered voice-edit buffers (`VXRB`, made again from the recording and the notes, same id) and other caches are left out of the file, as today. Searched `BUFS.set` and `copyToChannel`: no other place writes new samples under an existing id, so "audio is immutable by id" holds; the writer still checks the sample count and a CRC of the first 64 KB against the stored row and writes a new part if they differ.
11. **Limits (section 15): agreed, plus two:** an entry's local header must agree with the central directory (name, sizes, CRC) or the entry is damaged; and the reader never follows the local header's sizes beyond the next entry's offset (overlapping entries, the "zip bomb by overlap" trick, are refused).
12. **Memory for big songs:** the browser and the desktop page never hold the whole file: reads are `File.slice` (browser) or IPC ranges (desktop); Save in the browser concatenates `Blob` slices of the old `File`; Save on the desktop streams 4 MB chunks to the main process. Decoded audio stays in memory as today (one float copy per buffer); peaks are drawn from the stored waveforms before decode.
13. **Browser version: agreed.** Firefox and Safari keep the download path; the journal lives in IndexedDB everywhere.
14. **Part order changed slightly:** P0 = `pfZip` reader and writer, `Source` (browser and desktop IPC), limits, repair scan **and the new desktop open path** (item 6). P6 then only does dialogs, recent documents and associations. P7 (Quick Look and the Windows thumbnail DLL) stays last and nothing depends on it (open question 1 default).
15. **Engine (task NB):** the native engine reads no song file today; nothing for NB to change now. When it needs audio from a `.421`, it reads parts by offset (FLAC with libFLAC; `f32z` is 30 lines of C with zlib).
16. **P2 as built (v0.550):** no WavPack (no small BSD build to ship today): 32-bit float stays `f32z` (open question 3 fallback), part names `audio/<id>.flac` and `.f32z`, `required:['flac']` when a FLAC part is in the file. Songs open with every recording decoded in parallel in the worker pool and the stored waveforms used as they are; the lazy loader (song visible while audio decodes) waits until the audio readers use `pfBuf(id)` (lanes K and A): placing silent buffers in `BUFS` early would let caches and the export read silence.
17. **P3 as built (v0.553): the journal lives in IndexedDB on both sides** (`fortuan-journal`: `jobj` pieces by hash, `jaudio` encoded new recordings by id, `jstate` per song with its last 20 nodes), not in files under `<appData>/journal/`. In the desktop app IndexedDB is already inside the app's data folder and its transactions are atomic, so one code path serves both and no new IPC is needed; a node and its pieces are written in one transaction. The recovery sheet shows when a `.421` opens and its journal (same file id and save number, or newer than the file) differs from the file. A Save drops that song's journal. Autosave never touches the song file; "Also save the song file every 10 minutes" is a new setting `UI.pfAsFile` (off), the old `UI.asFile` (on by default) is no longer read. The old IndexedDB store `auto` is no longer written; its copies stay listed for 14 days, then are removed.
18. **P4 as built (v0.556): history in the file.** `history/index.json` (deflated) = `{v:1, head, nodes, undo, redo, pa}`; `pa` lists, per piece hash, the recordings that piece uses, so a later Save knows which audio old versions need without reading their pieces. Nodes come from three places merged by id and by root: the file's own history, the Time Machine's versions of this song (a plain copy of a state already kept is folded into it), and the undo, redo and branch steps (each step string hashed once per session in one worker; the page checks the worker hashes exactly as it does). Undo steps keep their `'@time|json'` strings (many callers compare them), so the step string itself is the cache key, not a new `uid`. Kind `save` marks the head; `daily` is a `dy:'YYYY-MM-DD'` field on the first save node of a day, not a separate kind. Recordings only the history uses are stored with `h:1` in `manifest.audio`, not decoded at open, and decoded from the file when Undo, Redo or a Time Machine version needs them (`restore` wrapper). On open the nodes are written into the Time Machine's `snap` store under the new tab's `pid` with `fileId` and `fk` (the file kind); their pieces stay in the file and `tmLoad` reads them through `PF_HOOKS.objFromFile` (a wrapper, lane D's code is not edited). Undo is rebuilt fully at open (at most 80 steps, default 40), not lazily. Settings `UI.pfHist` (on), `UI.pfUndoKeep` (20, 40, 80; default 40), `UI.pfHistMB` (0 = Auto, no UI yet). Measured in the cloud: 40 steps of a 50-track song (416 KB of song text each) take 1.8 s of worker time at the first Save, 0.3 s at the next.
19. **P5 split in two releases.** P5a (v0.558): song info and cover, `info.json`, the pictures, Check file and the repair sheet. P5b (next run): samples (embed, link, smart), Collect All, missing-file finding. As built in P5a: `S.info` keeps only fields that are set (an empty sheet adds nothing to the song). The cover is stored once per song as `cover/cover.png` or `.jpg` and kept in the browser's `audio` store under `pfcov:<sha>` until saved, so a crash keeps it. Both pictures carry a PNG text chunk `Fortuan` with `{title, bpm, key, length, length_s, tracks}`: the gate and the later Quick Look / Explorer code can read the numbers without decoding pixels. `pfPreviewOf(src)` reads the pictures and `info.json` by walking local headers (no table), for the start screen and the recent list (P6). The key on the picture is only what the user typed (no key detection exists in the app). A repaired recording is marked `pfNoRaw`, so the next Save encodes it again and never copies the damaged bytes raw. A damaged track piece still opens without that track (not from the history yet: the sheet points to the Time Machine). Setting `UI.pfPics` (on). Measured in the cloud: pictures 0.1 to 0.5 s, icon 37 to 44 KB, wide 62 to 81 KB.
20. **P5b as built (v0.561): samples.** The mode is an app setting `UI.pfSamples` (smart, embed, link), not per song: a per-song switch is one more thing to get wrong when sending a song, and Collect All marks each sample (`emb`) instead. Where a sample came from lives in the song (`S.pfSrc[bufId]` = name, size, mtime, fingerprint = SHA-256 of the first 1 MB plus the size, sr/ch/len, `abs` on the desktop, `lib` = the Sample browser entry), so undo, the journal and the history carry it. Smart links a file under 8 MB from the Sample browser or inside the song's folder (desktop); everything the song made, repaired or replaced is embedded. A linked row has no audio part, keeps its stored waveform and sets `required:['links']`. A missing sample opens as a silent stand-in buffer (`pfMissing`) with its stored waveform: never saved as audio, never in the journal or the history, and Save keeps its link. Desktop security: `desktop/pf-files.js` reads a linked file only if it is audio and inside the song's folder, picked by the user (Locate), found in a folder he picked (Search a folder, name and size, then the page checks the fingerprint) or allowed in the main process's own question; allowed paths are kept in `pf-links.json`. The browser finds links through the Sample browser's folders (their permission asked from the sheet's Allow button). Not done: the clip's 'missing' mark is lane A's drawing (hook `PF_HOOKS.sampleMissing(id)`); a tab restored at start-up does not look for its missing links again until the song is reopened; samples loaded into the Sampler instrument stay inside the song (they are part of the device).
21. **P6 as built (v0.563):** the open path by IPC, the main-process save dialogs and the associations were already done in P0 and P1, so P6 is the visible part: every text says `.421`, the start screen's recent list shows the cover and the key (a wrapper on lane Q's `wsFill`), the desktop File menu has Open Song, Open Recent (macOS role), Save, Save As (`registerAccelerator:false`, the page keeps the keys), Save a Copy, and `openFileInApp` adds every song to the system's recent documents. No separate "Recent files" list of paths in the page: the start screen already lists every open and saved song, and the Dock and jump list cover files opened outside. Measured in the cloud: a 2 GB `.421` opens by path in 2.1 s, memory peak +14 MB over the small test song.
22. **P7 as built (v0.565): the picture outside the app.** Mac: two Quick Look extensions built with `swiftc` alone (no Xcode project): `FortuanThumb.appex` (thumbnail, `com.apple.quicklook.thumbnail`) and `FortuanPreview.appex` (space-bar preview, data-based, macOS 12+), ids `com.audiolab.studio.thumbnail` / `.preview` under the unchanged app id; `scripts/afterPack.js` copies them into `Contents/PlugIns` and signs them ad hoc **with the sandbox entitlement** after the app's `--deep` signing (which would strip it), then seals the app again. Windows: `pf-thumb.dll` (`IThumbnailProvider` + `IInitializeWithStream`, WIC), registered per user by `build/installer.nsh` under `HKCU\Software\Classes`; the file is named per version (`pf-thumb-<version>.dll`) because Explorer's thumbnail process may still hold the old one while an update installs. Both readers use one walk (`desktop/native/pf-thumb/pf_zip.h`, Swift copy in `mac/PFZip.swift`): first 1 MB, at most 8 local headers, mimetype must come first, stored parts only, CRC checked. Both are optional: the build steps are `continue-on-error`, the app runs and saves without them. Fallback (unsigned Macs that refuse the extension): after each Save the main process sets the song's own Finder icon (`desktop/pf-thumb.js`, NSWorkspace through `osascript`) when `pluginkit` does not list the extension; setting "Song icon in Finder" Automatic (default) / Always / Off, so question 1 stays easy to switch. "Also save the picture next to the song" writes `<song>.png` after the swap (off). **Found and fixed:** `pf-files.js` was missing from the build's file list since P0, so a packaged app had no save or open-by-path handlers (now packed; the P7 test checks every file `main.js` loads). Not testable in the cloud: whether Finder loads an ad hoc signed extension; the check workflow `pf-thumb.yml` tries it on a GitHub Mac and runs the DLL on a GitHub Windows machine; the user's Test list is the real proof.
23. **P8 as built (v0.567): the doors for DAWproject and stems (the features lane, cards FT-F32a/b, builds the features).** All on `PF_HOOKS`: `zipWriter` and `zipReader` (the song file's own ZIP code with a looser name rule for other apps' ZIPs, `pfNameLoose`: spaces and any language allowed, UTF-8 name flag written, still never `..`, a leading `/`, a backslash or a drive colon; a `.421` keeps the strict names), `zipPath` and `find` (a path from project.xml with `./`, backslashes or other case, never outside the ZIP), `xml` (DOMParser with no DOCTYPE or entities, size and element caps), `audioOf`, `encodeAudio` ('wav16', 'wav24' extensible header, 'wav32f' bit-exact with a fact chunk, 'flac16', 'flac24' through the worker pool), `decodeAudio` (WAV PCM 8 to 32, float 32/64, extensible, RF64; FLAC with LPC by our decoder; anything else through the browser, marked `resampled`), `addAudio`, `packStems` (padded to one length, stored, `stems.json`), `songInfo`, `coverOf` and `quantize` (plain rounding; lane N may set its dither there before the features lane uses it). Checked against `Project.xsd`: not done here, that stays with the features lane as section 14 says.

## 0. The user's picks and where each lives in this spec

| Pick (the user, 3 Dec 03:28) | Section |
|---|---|
| One single file `.421`, same on Mac, Windows, iCloud, Dropbox; old `.audiolab` open forever; own format id and version; a newer file is refused with a clear sentence | 1, 2, 3, 13 |
| Safe save: temp file, atomic swap, previous save kept as a backup | 7.1 |
| A checksum per part; one damaged part cannot break the rest; open with only that part missing, offer a repair | 3, 10 |
| Autosave versions (go back 10 or 30 minutes) | 7.3, 8 |
| Version history: named and daily snapshots | 8 |
| The forked undo history (Time Machine tree) saved in the file, compressed | 8 |
| FLAC inside; 32-bit float stays 32-bit float; save only what changed; fast open; stored waveforms | 5, 6, 7, 9 |
| Finder preview; embed or link samples, Collect All, missing files; DAWproject and stems; song info and cover | 11, 12, 14 |
| BPM, key, length and more drawn into the file's icon and thumbnail in Finder and Windows | 11 |

## 1. Names, ids, versions

- Extension `.421` (a user may type `.421` or not; the Save dialog adds it). Display name "Fortuan 4:2:1 song". MIME `application/x-fortuan-song`. macOS UTI `com.fortuan.song` conforming to `public.data` and `public.content` only (do NOT conform to `public.zip-archive`, or Finder offers to unpack it).
- Format id in the file: `fortuan-song`. `formatVersion` is an integer, starting at **2** (the old gzip format counts as 1). `minReader` is the lowest reader version that can open the file safely. `songSchema` is an integer the page bumps when the song object `S` changes incompatibly (there is none today: start at 1 and add a constant `PF_SONG_SCHEMA`).
- Refusal sentence, exact: "This song was saved by a newer Fortuan (it needs file format N; this app reads up to M). Update the app to open it." Shown in a dialog from lane F's sheet, never a crash. The same for `songSchema` and for an unknown entry in `required`.
- Unknown optional fields and unknown optional parts are kept and ignored (and written back unchanged on Save, so an older minor reader does not strip them: keep a `rest` object of unknown top-level manifest keys).
- Per CLAUDE.md rule R0 (old projects need not open): **no migration code for `S` is added**. "Old `.audiolab` files keep opening forever" means the old file container stays readable (section 13); the song inside opens as the current app opens it.

## 2. The container: a ZIP-compatible file written by us

- Standard ZIP (any unzip tool can list and test it; DAWproject is ZIP too). Reader and writer are our own small module `pfZip*` (about 400 lines [guess]); no library. It must support: stored (method 0) and deflate (method 8, through `CompressionStream('deflate-raw')` and `DecompressionStream('deflate-raw')`), CRC-32 (table implementation, 4 GB/s class is not needed; use a slice-by-8 or a WASM-free typed array loop [test]), zip64 (offsets, sizes, entry counts), and reading a central directory from the end of a `Source`.
- `Source`: an object `{size, read(offset, length) -> Promise<Uint8Array>}`. Browser: wraps a `File` (`file.slice(a,b).arrayBuffer()`). Desktop: wraps a path through new IPC `al:file-stat` and `al:file-read` (section 16); never base64 of a whole file.
- File layout, in this order (the front group is all stored, no data descriptor, so a Quick Look or Explorer extension can read the first 300 KB without the central directory; every local header has its real sizes and CRC):
  1. `mimetype` (stored) = `application/x-fortuan-song`
  2. `preview/icon.png` (stored, 512x512), `preview/wide.png` (stored, 1280x720)
  3. `info.json` (stored, at most 16 KB)
  4. `cover/cover.jpg` or `cover.png` (stored, at most 8 MB), if the song has a cover
  5. the body in any order: `obj/<sha256>` (deflated JSON pieces), `audio/<id>.<flac|wv|f32z>` (stored), `peaks/<id>.pk` (deflated), `history/index.json` (deflated)
  6. `manifest.json` (deflated) **last** among entries: if it is present, every part it names was written before it
  7. central directory, zip64 records if needed, end record.
- Entry names: only `[A-Za-z0-9._-]` and `/`, at most 200 characters, no empty or `.`/`..` segments, no leading `/`, no backslash. The reader never turns a name into a disk path (section 15).
- Limits for writing: at most 100,000 entries (history objects are the bulk), file size up to 64 GB (zip64 above 4 GB or 65,534 entries).

## 3. `manifest.json`

```
{
 "format":"fortuan-song", "formatVersion":2, "minReader":2, "songSchema":1,
 "required":[],                       // feature names a reader must know, else refuse; e.g. "wavpack" is NOT required (clips become missing)
 "writer":{"app":"Fortuan 4:2:1","version":"0.540","platform":"mac|win|web"},
 "fileId":"<uuid>",                   // stays the same for the life of the song; new on "Save a copy as"
 "saveSeq":17,                        // +1 on every Save
 "created":"2026-12-03T10:00:00Z", "saved":"2026-12-03T11:20:00Z", "name":"My song",
 "root":{"m":"<sha256>","t":["<sha256>", ...]},  // the saved song: meta piece + one piece per track (same shape as the Time Machine root)
 "view":"<sha256>|null",              // the view object (zoom, scroll, selection) as a piece
 "head":"<history node id>",          // the node that equals root
 "audio":[ {"id":"b12","sr":48000,"ch":2,"len":2880000,"enc":"flac24|flac16|wv32f|f32z","bytes":8123456,
            "crc32":"…","sha256":"…","part":"audio/b12.flac","peaks":"peaks/b12.pk","name":"Kick loop","src":"embed",
            "refs":"song|history"},      // refs: used by the saved song, or only by history nodes
          {"id":"b13", …, "src":"link","link":{"rel":"../Samples/kick.wav","abs":"/Users/…/kick.wav","size":123456,"mtime":1733200000000,"fp":"<sha256 of first and last 64 KB + size>","lib":"<library id|null>"}} ],
 "counts":{"tracks":50,"clips":812,"notes":40211,"audio":63,"nodes":412},
 "stats":{"audioBytes":…,"historyBytes":…,"objBytes":…},
 "rest":{}                            // unknown keys of a newer minor writer, copied through
}
```
- The song's data is **only** in `obj/*` through `root`; there is no second copy of `S` in the file (so nothing is stored twice). `info.json` and `preview/*` are derived and can be rebuilt.
- Integrity: ZIP CRC-32 on every entry (checked on every read); `obj/<name>` names are the SHA-256 of the uncompressed JSON bytes (checked on read); audio has `crc32` and `sha256` in the manifest (CRC checked on every decode, SHA-256 only in "Verify file" and Repair, [test cost]).

## 4. Pieces and the song

- A **piece** is the JSON text of one part of `S` exactly as the Time Machine already splits it (`tmPieces`: the song without `tracks` as `meta`, then one JSON text per track). Stored as `obj/<sha256 hex>`, deflate-raw. The same function (`tmHash`, SHA-256) is used, so a piece the Time Machine already has in IndexedDB has the same name in the file.
- Add to the split: the view object is its own piece (`view`), so moving the playhead does not rewrite the song.
- Reading a song = read `root`, fetch its pieces, `JSON.parse` each (with the key filter of section 15), assemble `{...meta, tracks:[...]}`.

## 5. Audio

### 5.1 Encodings ("the ladder", chosen per buffer when it is first written, then remembered by id)

1. **`flac24` / `flac16`**: if every sample of every channel is exactly `k / 2^23` (or `k / 2^15`) for an integer `k` in range, the float32 data converts to integers with no change and goes into FLAC (level 5 [test 3 to 8]). The check is one pass; test the round trip bit for bit on the encoder side before accepting (decode the first and last second and compare, and the whole buffer in the background). This covers audio imported from 16 or 24-bit files and unprocessed 24-bit recordings. Expected size 45 to 65 % of raw float32 [guess].
2. **`wv32f`**: WavPack lossless with 32-bit float for everything else (bounces, processed recordings, 32-bit float recordings, resampled audio). WASM build of WavPack (BSD licence [check, write it next to the code and in docs, per N7]). Expected 60 to 85 % [guess].
3. **`f32z`**: raw float32, channels planar, bytes shuffled (all first bytes, then all second bytes, ...), deflate. Always available, used when the WASM codecs are missing or a buffer is shorter than 2 seconds. 85 to 95 % [guess].
- The ladder never rounds: a buffer that is not exactly integer never goes to FLAC. Test: NaN, Infinity, -0, values above 1.0 and denormals survive `wv32f` and `f32z` bit-exact (compare `Uint32Array` views).
- FLAC supports at most 8 channels and 655,350 Hz; WavPack more. Buffers beyond `ch > 8` (rare) go to `wv32f` or `f32z`.
- Encoding and decoding run in a small pool of workers (`min(4, hardwareConcurrency-1)`), never on the main thread. WASM files are shipped in the app and the web build (`pf-flac.wasm`, `pf-wv.wasm`, about 100 to 200 KB each [guess]); the page works without them (falls back to `f32z`, and files with `flac`/`wv` parts then show those clips as "needs the audio decoder", which cannot happen in the shipped app).
- **Audio is immutable by id.** A buffer written once under an id is never rewritten; any edit that changes samples must create a new id. [test, first thing to check]: search for code that changes a `BUFS` buffer in place (destructive edits, reverse, normalize, warp bakes, `copyToChannel` on an existing id). If any exists, add a `rev` to the id or switch to a content hash of the samples at write time (SHA-256 of the raw samples costs about 1 s per GB [guess]).
- **Dedup** across the song and its history by id (and by `sha256` of the samples when two ids hold identical audio: reuse the part, two table rows).

### 5.2 Stored waveforms (peaks)

`peaks/<id>.pk`: deflate-raw of: bytes `PKS1`, `u16` version (1), `u8` channels (1 or 2), `u32` N (2000), `u32` length in frames, then `Int16` arrays in this order: the mixed min/max (2N), then each channel's min/max (2N each); value = round(sample * 32767). These are exactly the arrays `peaks(buf)` builds today (`P` and `C`); the loader makes a `BUFS` entry `{buf:null, peaks, state:'pending'}` straight from them, so every waveform draws before one sample is decoded. About 12 to 24 KB per buffer [guess].

### 5.3 Where audio is read

A decoded buffer becomes `ctx.createBuffer(...)` + `copyToChannel` as now. The 13 places that read `BUFS.get(id).buf` (grep `BUFS.get(`) go through one accessor `pfBuf(id)` that returns the buffer or `null` while pending/missing, and the audio engine treats `null` as silence. **Do not hold the compressed file in memory**: read parts with `source.read`.

## 6. History in the file: the forked undo tree

### 6.1 What it is

The same tree the Time Machine builds today: nodes with a parent, each pointing to a root (`{m, t[]}`) of piece hashes. Pieces are shared by hash, so two versions that differ in one track add one piece. The finer undo stack (`UNDO`/`REDO`) is saved as nodes of the same tree.

`history/index.json` (deflated; node count at most 3000):
```
{"v":1,"head":"<node id>","nodes":[
  {"id":"v1abc","p":"<parent id|null>","t":1733200000000,"k":"save|auto|named|daily|before|open|undo|branch","l":"before mixdown","fav":0,"st":3,
   "r":{"m":"<sha>","t":["<sha>",…]},"vw":"<sha|null>","s":{"tr":50,"cl":812,"no":40211,"bpm":170},"am":["<audio ids missing>"]?} ...],
 "undo":["<node id oldest>", … , "<head>"],     // the undo path: root to head, last 80 at most
 "redo":["<node id next>", …]                    // the redo path: from head forward (the most recently undone chain)
}
```
Kinds: `save` (each explicit Save), `auto` (autosave, section 7.3), `named` (the user typed a name: "before mixdown"), `daily` (first Save of each calendar day, automatic), `before` (before restoring an older version), `open` (when a song was opened), `undo` (one undo step turned into a node), `branch` (the tip of a redo chain that was abandoned by a new edit, see 6.3).

### 6.2 Relation of undo, autosave versions, named snapshots, saves: one store, one node each

- Every state that is kept is a node; nothing is stored twice because nodes hold only hashes and the pieces are named by hash.
- The song's current state is the node `head`; `manifest.root` equals `head`'s root (the manifest repeats it only for a fast open).
- "Autosave versions" are `auto` nodes; "named" and "daily" snapshots are nodes with more protection; the undo steps are `undo` nodes with the least. The Time Machine window (lane D) shows all of them from the one tree.
- A node whose root equals its parent's root is not created.

### 6.3 Capturing forks (the change to the page)

Today `pushUndo()` empties `REDO`. Change (small hook `PF_HOOKS.forkOnPush`): before `REDO=[]`, if `REDO.length>0`, move the abandoned entries (with their parent link) to a bounded in-memory list `PF.grave` (at most 10 chains of at most 80 steps; drop the oldest). At the next Save or autosave the grave chains are written as `undo` nodes with the tip marked `branch`, parented at the node that was the head when the user undid. Give every undo entry a stable `uid` (the existing `'@'+Date.now()` stamp plus a counter) and a `par` uid so the tree can be rebuilt; keep `undoSnap`/`undoBody` readable for old callers. Opus decides the exact representation inside these rules.

### 6.4 Writing and restoring

- Node roots are computed from the `UNDO` strings in a worker at Save and autosave time (parse, split into pieces, SHA-256, deflate; pieces already known by hash are skipped). Per-piece hashes are cached by the piece string. [test] 80 steps of a 50-track song: target under 1 s of worker time, never on the main thread; if over, save only the last 40 steps (setting "Undo steps kept in the file", default 40, up to 80).
- On open: `history/index.json` is read (small); nodes are imported into the Time Machine's IndexedDB `snap` store by id (add `fileId` to snap records; the project id `pid` is new each session, so import under the current `pid`); the **pieces are not copied** into IndexedDB: `tmLoad` gets a fallback provider `PF_HOOKS.objFromFile(hash)` that reads the piece from the open file (or journal) when `obj` has no copy. `UNDO` is rebuilt from `undo` (the last 20 steps first, the rest lazily), `REDO` from `redo`. Lazy entries are `{n:nodeId}` placeholders that `undo()`/`redo()` resolve (make those two functions able to await).
- Restoring a version (`tmRestore`) keeps working as today, including the `before` node.

### 6.5 Size limits and pruning (one pass at each Save)

1. Thinning exactly as `tmPrune` does today (last hour all; per 10 minutes for a day; hourly for a week; daily after), but `auto` nodes in the newest 20 are never thinned (20 x 2 minutes = 40 minutes back).
2. Always kept: `head`, `named`, `fav`/`stars`, nodes with two or more children (fork points), `branch` tips, the nodes on `undo` and `redo` paths, `daily` nodes for 30 days (then one per week for a year, then one per month).
3. `undo` nodes outside the paths are thinned like `auto`.
4. Budget: `obj` plus index at most 15 % of the audio size, minimum 32 MB, hard cap 256 MB (setting "History size in the file", default Auto). Over budget: drop oldest unprotected `auto`, then `undo`, then `branch` older than 30 days, then thin `daily`; `named` never. Typical load for reference: the native engine's own history held 8 to 27 MB after 800 random edits (`docs/native-state-protocol.md`) [read]; ours should be smaller because pieces are per track and deflated.
5. History-only audio (buffers no kept node and not the saved song uses once a node is dropped, and buffers only older nodes use): kept up to 25 % of the song's audio size or 512 MB, whichever is less; named and daily nodes may use up to 2 GB in total. Beyond that the oldest history-only audio parts are removed and the nodes that need them get `am:[ids]`; restoring such a node opens it with those clips silent and a sentence ("This version needs recordings that are no longer stored.").
6. Settings (lane B's hooks): Save history in the file (on), Undo steps kept (40), History size (Auto), Keep audio for old versions (on).

## 7. Saving

### 7.1 Save (Cmd+S) and Save As: write a new file, swap it in, keep the old one

Desktop (main process does the file work; the page streams parts to it over IPC in 4 MB chunks):
1. The page freezes the state (`S`, view, undo/grave), computes all nodes and pieces in workers, and encodes any audio that has no stored part yet (usually already done by autosave, section 7.3: the encoded parts are in the journal and are copied raw).
2. Main opens the old file's central directory, builds the list of live entries (those the new manifest keeps).
3. Main creates `<folder>/.<name>.421.<8 random hex>.tmp` in the same folder (same volume: required for an atomic swap). Optimisation on APFS: `fs.copyFile(old, tmp, COPYFILE_FICLONE)` makes an instant copy-on-write clone to append to; otherwise stream-copy the live entries raw (local header re-emitted, bytes copied, CRC taken from the old central directory, no decompression).
4. New parts are appended: front group (rewritten, small), new pieces, new audio, peaks, `history/index.json`, then `manifest.json`, then the central directory. If garbage (dropped entries) would exceed 25 % of the file, or every 20th save, write a fresh file by stream-copy instead of the clone (compaction).
5. Flush: `fsync` the file; on macOS `fcntl(F_FULLFSYNC)` (Node has no call for it: a 20-line native helper in the Electron main process, or accept `fsync` and document the weaker guarantee [open question 2]); on Windows `FlushFileBuffers` (`fs.fsync` does it).
6. Verify the temp file: read the end record and central directory, check the entry count, read `manifest.json` and CRC-check every entry written in this Save. A failure deletes the temp and shows "Could not save. Your song was not changed." with Retry and Save As.
7. Backup: before the swap, put the old file in the backup folder `<appData>/backups/<fileId>/<saveSeq>.421` with `fs.link` (instant, same volume) or `copyFile` (clone on APFS); keep the last 3 saves plus the last of each of the last 7 days. The folder is shown in the repair sheet and in File > "Open a backup...".
8. Swap: macOS/Linux `rename(tmp, target)` (atomic), then `fsync` the folder; Windows `ReplaceFileW(target, tmp, backupPath)` (a backup name on the same volume; if the backup path is another volume, link/copy first as in 7, then `ReplaceFileW` without a backup). If the target does not exist yet: plain rename.
9. Update the page: `p.file`, `p.path`, `savedAt`, `dirty=false`; write the `save` node (it is in the manifest already); drop journal entries older than this Save; delete stray `*.tmp` files this app made (name pattern above) older than one day on start.

Browser (Chromium with a file handle): read the old file once as a `File` (a stable snapshot), then `handle.createWritable()` (Chromium writes a swap file and replaces the target on `close()`, so the target is never half written [read: "Changes are not written to disk until the stream is closed"]) and write the new layout by concatenating `Blob` slices of the old file for unchanged entries plus the new parts. Copy the old file into OPFS `backups/<fileId>/` first (last 2). Safari and Firefox: the download path (no handle): full write every time, no backup, with a clear sentence once ("This browser cannot save over the file. A new file goes to Downloads.").

Failure points to test (test plan item 3): kill after the temp file is partly written; after it is complete but before the swap; after the backup link but before the swap; disk full; target locked.

### 7.2 Save a copy as, Collect All (see 12), Export for sharing

Same writer; "Save a copy" gets a new `fileId`, drops history if the user picks "Without history" (a smaller file to send: on by default for "Export for sharing", off for normal Save As), embeds all linked audio if the user picks "Include all samples".

### 7.3 Autosave (every 2 minutes, only when something changed): the journal, never the song file

- The song file is **not** touched by autosave. Autosave writes to the **journal**: desktop `<appData>/journal/<fileId or tempProjectId>/`, browser IndexedDB stores `jobj`, `jaudio`, `jnode`. Contents: `obj-<sha>` for pieces not already in the saved file, `audio-<id>.<ext>` (encoded once, never rewritten) for new audio, `peaks-<id>.pk`, one `node-<n>.json` per autosave (the `auto` node and any new `undo` and `branch` nodes), and `state.json` (replaced atomically with write-temp-then-rename) = `{fileId, baseSaveSeq, baseHead, nodes:[…], seq, at}`.
- Cost: hashing and deflating only pieces that changed (a track edited), encoding only new audio, in workers. With no change since the last autosave: nothing. Target: an autosave after editing one track of a 50-track song under 100 ms of main-thread time and under 300 ms total [guess, test].
- Retention: the newest 20 `auto` nodes in the journal (about 40 minutes at 2 minutes) are kept; older ones are thinned by the history rules at the next Save, not by autosave.
- Recovery on open (and on start for a project with no file): if a journal exists whose `fileId` matches and whose `baseSaveSeq` equals the file's `saveSeq` (or is newer than the file's `saved` time), the song opens as the saved file and a sheet says: "Fortuan found unsaved changes from 11:42 (the app did not close normally). Recover them / Keep the saved song / Look at versions". Recover = load the newest `auto` node. If `baseSaveSeq` is older than the file's, the journal belongs to an older save: offer it only through the Time Machine as extra versions.
- A project that was never saved has a journal under its temporary id; the existing crash check (`tmCrashCheck`, heartbeat in localStorage plus a Web Lock) decides whether to offer recovery.
- The setting "Autosave also saves into the project's file" (`asFile`, today on) becomes "Also save the song file itself every N minutes" (default off; N default 10). When on it runs the 7.1 algorithm silently. This changes today's default behaviour: [open question 2].
- The old IndexedDB store `auto` (packed blobs) is deleted at first start (no migration, R0).

## 8. Named and daily snapshots

- "Save version..." (menu and a button in the Time Machine, lane D) makes a `named` node with a label (default "Version 3"). It is a node only; it adds no bytes except new pieces. The Time Machine already has `manual` and `fav`; map `manual` to `named`.
- `daily`: at the first Save on a calendar day (local time) the new `save` node is also marked `daily`.
- The Open dialog shows "Open this version as a new song" for any node (the existing `tmCopy`).

## 9. Opening

1. Pick the reader by the first bytes of the file, never the extension: `PK\x03\x04` = v2; `1f 8b` = old format (section 13); else "not a Fortuan song".
2. v2: `Source.size`, read the last 66 KB, find the end-of-central-directory record (scan backwards up to 65,557 bytes; take the last valid one whose central directory offset and size fit the file), handle zip64, read the central directory (cap 64 MB), build the name map. If this fails: **repair scan** (section 10).
3. Read `mimetype`, check it; read `manifest.json` (CRC checked); check `format`, `formatVersion`, `minReader`, `songSchema`, `required`; refuse with the sentence in section 1 if needed.
4. Read `info.json` and the front picture only for lists (start screen, recent list).
5. Read the pieces named by `root` and `view` (CRC and SHA-256 checked), assemble and open: **the song appears now** (`withSplash(...)` as today), with audio stubs from `manifest.audio` and `peaks`.
6. Background loader: a queue of audio ids ordered by the clips nearest the playhead, then visible tracks, then the rest; a worker pool decodes each part (CRC checked), makes the `AudioBuffer`, fills `BUFS`, and tells the page (`CLC.clear` and a redraw as `bufRestore` does today). A small progress chip: "Loading audio 14 of 63". Playing before it finishes: unloaded clips are silent. Export, bounce, freeze and stem export call `await pfAudioReady()` first.
7. Then (idle): history import (6.4), journal check (7.3), start the file-level watcher for "file changed on disk" (a newer `saved` than ours: ask before overwriting).
8. Time targets [guess, test]: song visible and playable (with silent unloaded clips) within 1.5 s for a 50-track, 1 GB song on an SSD; all audio decoded in under 15 s on 4 workers.

## 10. Damage and repair

- **One damaged part never breaks the rest.** A failed CRC or hash marks only that part.
  - audio part: that buffer is `missing` (clips draw their stored waveform with a "damaged audio" mark, silent). Repair sheet lists them: "Use the copy from the last backup" (look in `backups/<fileId>` and the journal for the same id and `sha256`), "Replace with a file..." (the user picks one, for linked or lost audio), "Open without it".
  - a track piece: that track opens empty with its name, or, better, from the newest history node that still has an intact piece for that track (Repair offers "Use the version from 11:42"). The rest of the song opens.
  - `history/index.json`: the song opens without history; "Start a new history".
  - `manifest.json` or the end of the file: the **repair scan** reads from the start, walking local headers (signature `PK\x03\x04`, name, sizes; for entries whose sizes are in a data descriptor, scan for the next signature and test the CRC), rebuilds the table, and if it finds `manifest.json` uses it; otherwise it reconstructs from `history/index.json` (head node) and the `audio/` names (sr/ch/len come from the FLAC/WavPack headers; `f32z` parts have a 16-byte header with sr, ch, len, so add that header: `FZ01`, `u32 sr`, `u32 ch`, `u32 len`).
- After any repair the app offers "Save a repaired copy" (new file; the damaged one is not changed).
- Repair also runs from File > "Check file..." (reads every part, shows the list).

## 11. Song info, cover, preview and the file's picture

- `S.info` (new, in the song, so it is in history and undo): `{title, artist, album, key, tags:[], notes, coverId}`. BPM comes from `S.bpm`, length from the end of the last clip through the tempo map. Key: typed by the user, or filled from lane D's analysis when it exists, blank otherwise (never invented). The cover is an image the user picks (JPEG or PNG, resized to at most 2048 px, at most 8 MB) stored as `cover/cover.*`; `coverId` is its SHA-256.
- UI: a "Song info" sheet (lane F's sheet frame): fields above, cover picker, read-only line: length, tracks, file size, last saved. (Lane F builds the frame; the fields and the data are this task's.)
- `info.json` (derived, stored): `{title, artist, bpm, key, length_s, tracks, tags, notes(first 500 chars), saved, app, coverHash}`.
- **The picture** is drawn by the page at each Save and autosave of the song file's preview (only on Save; not in the journal) on an offscreen canvas by `pfDrawIcon()` and `pfDrawWide()`:
  - `preview/icon.png` 512x512: dark card in the app's current look (LOOK/theme tokens, but a fixed readable palette so it looks right in a light Finder): the title (two lines at most), big **BPM** and **key**, **length** (mm:ss), track count, a mini arrangement picture (one thin coloured bar per track with its clips; at most 24 tracks drawn, then a "+N"), the cover as a rounded square in a corner when the song has one, the "4:2:1" mark small at the bottom. Square, no padding (Windows pads itself).
  - `preview/wide.png` 1280x720: the same information in a wide layout with a larger arrangement picture, for the space-bar preview.
  - Both PNG, at most 150 KB and 500 KB [guess]; render time under 50 ms [test].
- **How the OS shows them** (see research section 7 for the evidence and what needs signing):
  - macOS: a Thumbnail extension (`QLThumbnailProvider`, Swift, an `.appex` in `Contents/PlugIns/` of the app) that opens the file, finds `preview/icon.png` in the first entries by walking local headers (no central directory needed), and answers with the image. A Quick Look Preview extension (`QLPreviewProvider`) answers with `preview/wide.png`. They contain no knowledge of the song format.
  - Windows: a small native DLL implementing `IThumbnailProvider` and `IInitializeWithStream`, same logic, decodes the PNG with WIC; the per-user NSIS installer registers it under `HKCU\Software\Classes\.421\ShellEx\{E357FCCD-A995-4576-B01F-234630154E96}` and `HKCU\Software\Classes\CLSID\...\InprocServer32` and calls `SHChangeNotify`.
  - **Signing:** the Mac app is not code signed today (`"identity": null`). A Quick Look extension is an app extension; Apple expects it signed with the host app's team. Treat "works on every user's Mac" as **requiring a Developer ID signature and notarization** [open question 1]; unsigned may work on the user's own Mac and not on others [test on his Mac; guess]. The Windows DLL does not need a signature to load [memory, test on a clean Windows install]; the installer download may show SmartScreen as it does today.
  - **Fallbacks that need no extension (build these first, they work unsigned):** (a) every list inside the app (start screen, recent list, Open dialog, Time Machine) shows `preview/icon.png` read from the file; (b) macOS: after Save, set the file's custom Finder icon from `icon.png` with `NSWorkspace setIcon:forFile:options:` through a tiny helper (JXA or the Swift helper) [test]; it survives on this Mac, is lost by email, zip and some cloud drives [guess, test iCloud and Dropbox]; setting off by default? (open question 1); (c) an option "Save a preview picture next to the song" writing `Song name.png`.
- The picture is only as fresh as the last Save, so the title, BPM, key and length in Finder are those of the last Save (the sentence in Settings: "The picture in Finder updates when you save").

## 12. Samples: embed or link, Collect All, missing files

- Per song `S.samples = 'embed'|'smart'|'link'` (default `smart`), per audio row `src`:
  - `embed`: bytes in the file (default for everything the song made: recordings, bounces, freezes, stems, sampled audio, resampled copies).
  - `link`: only a descriptor `{rel, abs, size, mtime, fp, lib}` in the manifest plus the stored peaks. `smart` = link files imported from the sample library or from disk when they are under 8 MB and sit in a known library folder, embed the rest. `embed` mode embeds everything; `link` mode links everything that came from a file.
- Reading a linked sample: desktop reads the file through IPC (`al:file-read`), checks `size` and the fingerprint, decodes with the page's decoder; the browser needs a directory handle the user granted (else the clip is `missing` until the user locates it).
- Resolution order: `rel` from the song's folder, `abs`, the library id (the sample browser's index), a name-and-size search in folders the user has told the app about.
- **Missing files:** the song opens; clips draw their stored waveform with a "missing" mark and play silence; the repair sheet lists them with "Locate...", "Search a folder..." (checks name, size, fingerprint, so a moved file is found), "Use the copy from the backup".
- **Collect All**: File > "Collect all samples" converts every `link` row to `embed` (reads the file, encodes by the ladder, adds a part) and saves; "Save a copy with all samples" does the same into a new file. The sentence "Everything is inside the file, so you can send it." with the file size.
- Security: a link outside the song's folder and the known library folders is never read until the user agrees in the repair sheet for that song (a file cannot read private files silently); links never fetch from the network.

## 13. Old `.audiolab` files

- Keep `unpackProject` as the v1 reader (`AUDIOLAB` header, `formatVersion:1`, gzip). Improve it to read the gzip stream incrementally: parse the 16-byte header and JSON first (song appears), then build each audio buffer as the bytes arrive, so memory is one buffer and not the whole file (an optional step of part P1).
- Opening a v1 file never writes it. The first Save asks nothing and saves `Name.421` next to it ("Saved as Name.421. The old file was not changed."); the old file stays in the recent list until the user removes it.
- File associations and drops accept both `.421` and `.audiolab`.
- The native migration export (`desktop/native-migrate.js`, writes projects as `.audiolab`) keeps the v1 writer (`packProject`, unchanged and renamed `packProjectV1`); the native engine reads no project files today (it gets the song from the page; `aldoc` has its own test file). When it needs audio from disk, it reads parts by offset with libFLAC and the WavPack library, using this spec's layout.

## 14. DAWproject and stems (lane I, cards FT-F32a and FT-F32b)

DAWproject 1.0 is a ZIP with `project.xml`, `metadata.xml`, XSD files and audio under paths the exporter chooses; plug-in states are embedded [read: https://github.com/bitwig/dawproject]. I only read its README; **the element names below must be checked against `Project.xsd` and `Reference.html` in that repository** before building. Lane I builds the export and import; the ZIP writer and reader of this spec (`pfZip*`) are shared, and neither feature touches the `.421` container.

| Song (`S`) | DAWproject (project.xml) |
|---|---|
| `S.bpm`, time signature | `Transport` (Tempo, TimeSignature) |
| tracks (audio, instrument, group/bus, master) | `Structure` with `Track` and `Channel` (volume, pan, mute, solo, role, sends) |
| clips on a track | `Arrangement` `Lanes` with `Clips`; audio clip = `Clip` containing `Audio` with a `File` path inside the zip, warps for time stretch; MIDI clip = `Notes` |
| automation lanes | `Points` with a target `Parameter`, per-segment curves become `Linear` or `Hold` points (the 7 curve shapes of FT-F3 approximate; say so in the report) |
| built-in devices with an equivalent (EQ, compressor, gate, limiter) | the generic built-in devices DAWproject defines (EQ, Compressor, Gate, Limiter) [read: the FAQ lists them] |
| our other devices and instruments | no equivalent: export is a **report** listing what was dropped, and an option "render those tracks to audio" using the stems path |
| markers, loops | `Markers`, loop range |
| audio buffers | exported as WAV 32-bit float (lossless, readable by every host) [guess: FLAC is not named in the README, so do not rely on it]; FLAC decoded first |
| cover and info | `metadata.xml` (title, artist, comment) |

Import is the reverse; unknown elements become a notes entry in the import report. **Stems export** (FT-F32b): one audio file per track and bus (and the master), same start (bar 1), same length, the song's sample rate, 24-bit or 32-bit float WAV or FLAC by choice, plus `stems.json` (names, tempo, markers) in a ZIP, all rendered by the existing offline renderer (`renderMix`); not part of the project container.

## 15. Untrusted input: limits and rules

A `.421` file is untrusted. Enforce in the reader before allocating:
- File: at most 64 GB; at most 100,000 entries; central directory at most 64 MB; reject two entries with the same name; reject entries not listed in sections 2 and 3 only for reading (unknown names are ignored, never opened).
- Names: section 2 rules; the reader maps a name to a part only by exact match with known prefixes `obj/`, `audio/`, `peaks/`, `history/`, `preview/`, `cover/`; no name ever becomes a disk path (Zip Slip).
- Sizes: each deflated entry at most 200:1 expansion unless the result is under 1 MB; `obj` pieces at most 64 MB each decoded; `manifest.json` at most 16 MB; `history/index.json` at most 32 MB; total decoded JSON at most 1 GB; cover at most 8 MB and 8192x8192 pixels (decode with `createImageBitmap` and a size check on the header first); icon and wide pictures at most 4 MB each.
- Audio rows: `ch` 1 to 64, `sr` 8,000 to 768,000, `len` such that `len*ch*4` at most 2 GB per buffer and a total of at most 16 GB of decoded audio (a setting caps it by the machine's memory), at most 20,000 buffers. A FLAC or WavPack header (STREAMINFO / block header) must match the row (sr, ch, len) before output is allocated; the decoder gets an output size limit; a mismatch marks the part damaged.
- JSON: `JSON.parse` with a reviver that drops the keys `__proto__`, `constructor` and `prototype`; objects are copied into fresh objects; depth at most 64; strings at most 8 MB. The song loader already validates `S` loosely; add checks for numbers that size arrays (track count at most 2,000, clips per track at most 100,000, notes per clip at most 1,000,000).
- No code in a file: devices, scripts, presets and user wavetables are data; a script device (lane H, paused) is loaded disabled and the app asks "This song contains a script. Run it?" every time for files that are not the user's own recent saves; nothing is `eval`ed; links per section 12.
- Browser: decoding runs in workers with the same limits; an out-of-memory failure is caught and reported as "This song is too big for this device".

## 16. The build, in parts (each part ends with a release; tests named `# for: task H37`)

| Part | What | What its test proves |
|---|---|---|
| P0 | `Source` (browser File and desktop IPC `al:file-stat`, `al:file-read`), `pfZip` reader and writer (stored, deflate-raw, CRC-32, zip64, repair scan), `pfLimits` | writes a ZIP that `unzip -t` and Python `zipfile` accept; reads it back; zip64 with a fake 5 GB `Source`; flipped byte detected; truncated tail found by the repair scan; limits reject crafted files |
| P1 | Container v2 with `f32z` audio only: manifest, pieces, `view`, save and open in browser and desktop (temp file, flush, verify, swap, backup), v1 reader kept (streaming), `.421` association, recent list with paths, the gate's test songs re-saved as `.421` (R0) | round trip of the three test songs (the loaded `S` JSON is identical, audio bit-identical); old `.audiolab` still opens; newer-format refusal sentence; kill-during-save tests leave the old file intact |
| P2 | Audio ladder: FLAC (exact integers) and WavPack float in workers, stored peaks, lazy loader with progress chip, `pfBuf` accessor | float audio bit-exact (NaN, -0, denormals, over 1.0); FLAC chosen only for exact integers; file size on a real song near half; song visible before audio finishes; waveform drawn before decode |
| P3 | Journal autosave, recovery sheet, backups, "Open a backup...", Save/Save As/Save a copy UI, settings | autosave with one edited track costs little and writes no song-file bytes; kill the app, reopen, recover; 20 autosave nodes back 10 and 30 minutes (fake clock) |
| P4 | History in the file: nodes, undo path, fork capture (`PF_HOOKS.forkOnPush`), pruning and budgets, `objFromFile` fallback in `tmLoad`, `tmCopy`/`tmRestore` check | the undo tree survives close and reopen with both branches; undo and redo work after reopening; no piece stored twice; budget and pruning rules hold on a long synthetic history |
| P5 | Song info sheet, cover, `info.json`, `pfDrawIcon`/`pfDrawWide`, preview pictures, embed/link/smart, Collect All, missing-file repair sheet, damaged-part repair, "Check file..." | picture contains the right BPM, key, length (read back from the PNG by the test and by eye in a screenshot); link moved folder found by fingerprint; damaged audio part opens with that part missing and the repair works |
| P6 | Desktop: `main.js` open path by IPC (no base64), save dialogs through the main process, `app.addRecentDocument`, `fileAssociations` and `CFBundleDocumentTypes` for `.421` and `.audiolab`, document icons (`build/doc.icns`, `doc.ico`), `native-migrate.js` | double-click opens a 2 GB test file without a memory spike; second instance opens a file; associations present in the built app (a check on the packaged `Info.plist`) |
| P7 | Thumbnail and preview: macOS extension (Swift) and Windows DLL + installer step, macOS custom-icon fallback, "preview PNG next to the song" option; needs the decisions of question 1 | in the gate: the icon PNG is the first stored entry and readable by the 300 KB rule; on the user's Mac and a Windows machine: Finder and Explorer show the picture (a manual test list for him) |
| P8 | DAWproject and stems (lane I, F32a/b) on the shared `pfZip` | a song exports to `.dawproject`, imports back, tempo, tracks, clips and notes equal; stems align sample-exactly |

Every part: lint, the start-up smoke test; a test where it changes saving (all of P1 to P5). Release only through `desktop/app-version-dev.json` as always; update `desktop/update-notes.txt` by one line.

## 17. Code places that change

`index.html` (line numbers of commit b8dc618, search by name):
- Save and open: `packProject`, `unpackProject`, `writeProject`, `openProjectFile` (the picker `accept` lists), `openProjectBlob`, `fileUI`, `FH` map and IndexedDB store `h` (file handles; add `p.path` on desktop), `saveProjects` (stores `file`, add `path`, `fileId`), `initProjects`, `askCloseProject` and the quit check (`quitCheck`, `beforeReload`), `withSplash`.
- Autosave and recovery: `autosaveOne`, `autoList`, `autoDel`, `asUI` and the Autosave block of the Files settings page (inputs `#asOn`, `#asMin`, `#asFile`; their entries in the settings table around lines 23940 and 27154 and the key map near 29564), the `data-asopen` click handler, `bufStore`/`bufRestore` (IndexedDB `audio` store: keep as the browser's crash cache for unsaved new audio, but never as the song's home), `tmCrashCheck`.
- Undo: `undoSnap`, `undoBody`, `undoTime`, `pushUndo`, `undo`, `redo`, `restore`, the 32 uses of `UNDO`, `changed()` (dirty counter).
- Time Machine (lane D, hooks only): `tmSnapRun` (add `fileId`), `tmLoad` (fallback provider), `tmPrune` (the new rules), `tmCopy`, `tmRestore`, `tmOpenWin` (a "Save version..." button, node kinds), `tmList`, `tmGetHead`.
- Audio: all 13 `BUFS.get(id).buf` readers, `peaks()`, the audio engine's handling of a missing buffer, `ensureCtx` use in loaders, export and bounce paths (`await pfAudioReady()`).
- Song data: `S.info`, `S.samples`, `PF_SONG_SCHEMA`; a Song info sheet (lane F frame); File menu items (Save version, Collect all, Check file, Open a backup, Save a copy); the start screen's recent list (`wsRecent`, lane Q) must show the picture and read `info.json`.
- Window host: `window.audiolabHost.open`/`openDialog` (about line 10774) take a path instead of bytes.

`desktop/`:
- `main.js`: `findAudiolabArg` (regex to `/\.(421|audiolab)$/i`), `openFileInApp` (no base64: send the path, the page reads through IPC), the `open-file` and `second-instance` handlers, the File menu's Open and a Save dialog (`dialog.showSaveDialog`), `app.addRecentDocument`, new IPC `al:file-stat`, `al:file-read`, `al:save-begin`, `al:save-write`, `al:save-commit` (temp, flush, verify, backup, swap), `al:journal-*`, `al:backup-list`, a startup sweep of old `*.tmp`.
- `preload.js`: expose them as `window.audiolabDesktop.files.*`.
- `lt-rec.js`: recordings stay WAV in the project folder while recording (crash safety); at Save they are encoded into the song (an `embed` row); after a successful Save the take is marked `recovered` (the existing `al:lt-rec-forget` call).
- `native-migrate.js`: uses `packProjectV1`.
- `package.json`: `build.mac.extendInfo.CFBundleDocumentTypes` (add `421`), `UTExportedTypeDeclarations` (add `com.fortuan.song`), `build.win.fileAssociations` (add `421`, keep `audiolab`), `build.files` and `extraFiles` (WASM codecs, the `.appex`, the DLL), `scripts/afterPack.js` (embed and sign the extension), `nsis` (register the DLL), `build/doc.icns` and `doc.ico` (a document icon for `.421`).
- `desktop/README.md` and `docs/native-mac-build.md`: the extension and the signing note.

## 18. Test plan

1. **Round trips:** the three test songs, a 50-track synthetic song, a song with only MIDI, an empty song; compare `JSON.stringify(S)` and the audio bit for bit (use `Uint32Array` views), also after Save, Save, Save (no growth, no duplicate entries: every `obj/` name unique and every audio part once).
2. **Damage:** flip one byte in each kind of part (audio, piece, peaks, `history/index.json`, `manifest.json`, `mimetype`, the central directory, the end record), truncate the tail by 1 byte, 1 KB, half; empty file; a text file named `.421`. Expect: only that part missing, a repair offer, the rest opens, never a hang or an exception dialog.
3. **Crash during save:** fault injection `PF_FAIL_AT=<step>` in the main process for each numbered step of 7.1 plus a hard kill of the process; the target file always opens and equals the previous save or the new one, never half; `*.tmp` swept next start; disk full and locked file give the sentence in 7.1.
4. **Big songs:** 50 tracks, 1 GB decoded audio, 30 minutes; measure and write the numbers into the log: first Save, second Save with no change (expected well under 1 s), Save after editing one track, autosave with and without a change, open until playable, open until all audio is ready, memory peak during open; a 5 GB fake file for zip64.
5. **Old files:** the shipped `Fractals_remake.audiolab` and a file saved by the previous build open; a file with `formatVersion:9` and one with a `required` feature we do not know show the refusal sentence; `minReader` honoured.
6. **Undo tree across reopen:** edit A, B, C; undo twice; edit D (fork); Save; close; reopen; the Time Machine shows both branches with the fork point; undo goes back through D, A and the saved state; redo does what it did before closing; restore the branch with C; both continue to work after another reopen; pruning keeps fork points and tips.
7. **Autosave versions:** with a fake clock make 25 autosaves 2 minutes apart; the newest 20 exist; "10 minutes back" and "30 minutes back" nodes restore the right state; after Save the thinning rule applies; kill the app, reopen, recovery sheet appears, "Recover" gives the last autosave; "Keep the saved song" discards it.
8. **No double storage:** a counter in the writer: each hash and each audio id appears once; named snapshot of an unchanged song adds no bytes; the history budget and audio budget rules; Save a copy "without history" is smaller.
9. **Security:** Zip Slip names (`../x`, `/etc/x`, `a\b`), 10,000-entry and 200,000-entry files, a deflate bomb (1 KB to 1 GB), duplicate names, a manifest claiming 10^12 samples, a FLAC part whose header disagrees with its row, `__proto__` in JSON, a link to `/etc/passwd`, a cover of 60,000 x 60,000 pixels: all rejected or marked damaged without allocating the claimed memory.
10. **Previews:** read `preview/icon.png` with the 300 KB rule from the first bytes; compare the drawn BPM, key and length with `S` (read the PNG through a text overlay test: render the same values to a second canvas and compare pixels, or add the numbers to the PNG's `tEXt` chunk and check those); manual list for the user's Mac and a Windows PC.
11. **Browser:** Chromium with a handle (swap on close), Firefox and Safari (download path), OPFS journal, a 1 GB song memory check.
12. **Cloud drives (manual, the user's machine):** save into an iCloud Drive and a Dropbox folder, edit and save five times, check that no stray temp file stays, no "conflicted copy" appears, and that opening on a second computer works.

## 19. Open questions for the user (short)

1. **Finder and Explorer pictures.** For the BPM, key and length picture to show on every Mac, the app needs an Apple Developer ID signature and notarization (about 99 US dollars a year). Without it the picture may work only on your own Mac, or not at all, and we fall back to the pictures inside the app plus an optional icon set on the file. Sign the app, or start without? (Windows needs no signature for this.)
2. **Autosave and your song file.** Safest: autosave only writes a safety copy next to the app's data and your song file changes only when you press Save (today autosave also overwrites the file). OK to switch? You can still turn on "also save the file every 10 minutes".
3. **32-bit float audio.** FLAC cannot store 32-bit float, so recordings with gain and bounces use WavPack (a small extra decoder, roughly half to 85 % of the size) and exact 24-bit audio uses FLAC. If WavPack is left out at first, those files are about 90 % of today's size instead. Include WavPack from the start?
4. **Backups.** Keep the last 3 saves hidden inside the app's own folder (neat, but not with the song if you move it), or in a visible "Song name backups" folder next to the song (easy to find and to send, but clutter in Dropbox)?
5. **Samples in new songs.** Carry everything inside (big but always works when sent), or link small library samples (smaller, but they go missing when the song is moved without them)? The spec defaults to "smart": carry what the song made itself, link small library samples. Keep that?
