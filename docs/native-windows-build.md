# 421Brain on Windows (task NB N3, 4 December 2026)

The user (3 Dec 22:51 to 22:55): fully native, 421Brain on Mac and Windows, Electron only the UI. He tests the real install on a
friend's Windows PC: a normal full installer, not a portable zip. Nothing here changes the Mac build or its behaviour: every
Windows piece is a new file or an `if(WIN32)` / `process.platform === 'win32'` branch next to the Mac one.

## What 421Brain uses today that is Mac or POSIX only
| Piece | Today (Mac) | On Windows |
|---|---|---|
| Sound out and in | `native/common/coreaudio.cpp` (Core Audio: devices, rates, buffer, hog mode, volume, watcher, `OutputStream`, `recordInput`) | a new `native/common/wasapi.cpp` with the same `coreaudio.h` interface (the functions and structs stay; `uint32_t dev` becomes an index into a table of endpoint ids) |
| Exclusive use of the device | hog mode (`setHog`) | WASAPI exclusive (event driven, `AUDCLNT_SHAREMODE_EXCLUSIVE`, the device's own format); shared mode is the default, like the Mac |
| Pro interfaces | Core Audio drivers | ASIO (part W5): Steinberg's ASIO SDK is free but not open source; it is downloaded at build time like the VST3 SDK, never committed |
| Real-time priority | the audio workgroup (`os_workgroup`) | MMCSS: `AvSetMmThreadCharacteristicsW(L"Pro Audio")` on the render thread, and on each worker thread of the parallel mix |
| The sound socket (page to engine) | `AF_UNIX` socket in `engine_main.cpp` | a named pipe `\\.\pipe\alengine-<pid>` (Node's `net` speaks named pipes; Windows' own `AF_UNIX` works too, but Node does not use it) |
| Plug-in scan in a child process | `fork` + `execl` in `native/host/scan.cpp` | `CreateProcessW` of the same exe with `--al-scan-one` |
| VST3 | `.vst3` bundles in `/Library/Audio/Plug-Ins/VST3`, `module_mac.mm` | `C:\Program Files\Common Files\VST3`, the SDK's `module_win32.cpp`; the SDK builds on MSVC as it is |
| Plug-in windows inside the app (N1) | `plug_ui_mac.mm` (`ALPlugPanel`, a borderless panel that follows the app's window) | `plug_ui_win.cpp`: a borderless owned window (`WS_POPUP`, owner = the app's HWND, passed by the shell) placed over the page's frame; a crashing plug-in still cannot take the app down (another process) |
| Keys from a plug-in window (N1 part 1) | NSEvent key monitor | a keyboard hook on the plug-in window's thread, the same `{ev:'key'}` line |
| Volume and mute of the device | Core Audio properties, `alvol.swift` | `IAudioEndpointVolume` (no helper exe needed) |
| The compiler | clang | clang-cl, LLVM's MSVC-compatible driver in Visual Studio 2022 (`-T ClangCL`; the vendored LLVM libc and the `__attribute__`s need clang). clang-cl IGNORES `-ffp-contract=off` (and would fuse), so the rule is passed as `/clang:-ffp-contract=off` (W1a) |

Everything else (the engine core, every device, the mixer, export, the project reader, the checks in `tools/native-lab`) is plain C++17
and should build as it is; the null device already runs it without a sound card on Linux and will on Windows too.

## The app side
- `desktop/native-engine.js`: `osOk()` accepts `win32`; `enginePath` finds `resources\bin\alengine.exe`; the bridge uses the pipe name.
- The page: the output list, the buffer rows and the latency line already come from 421Brain's answers; WASAPI and ASIO devices are named
  with their API ("Speakers (Realtek) - WASAPI", "Focusrite USB ASIO - ASIO"), the exclusive switch says "Exclusive (WASAPI)".
- Packaging: electron-builder `--win --x64` with the NSIS target (`desktop/package.json` already has one for the Developer Release), a
  normal full installer per user (no admin prompt), Start menu entry, uninstaller. The Native Test app keeps its own name, appId and
  settings folder (`<appData>\AudioLab Studio`); the installer file is named like the Mac zip with `-Setup.exe`.
- Not signed at first: Windows SmartScreen will say "Windows protected your PC": More info, Run anyway (one line in the release notes).
- The updater (H25): `native-test-manifest.json` gets a `win` entry (the Setup.exe, its size and sha256) next to the Mac one; a
  Windows app reads only its own entry. A full update downloads the installer and runs it after the user's click (never while playing,
  recording or exporting), the same rules as on the Mac. The manifest's existing fields and names do not change.

## The build machine
GitHub's hosted `windows-2025` runner (free for a public repository): a new job `windows` in `native-app.yml`, beside `mac`, never on
the Mac mini. It builds the engine with MSVC, runs `alengine selftest`, song_check and fx_check against the null device, packages the
installer, runs the packaged app's headless self-check (a temporary settings folder, no window) and hands the files to the same
publish job. A Windows failure never blocks the Mac build (separate job; publish takes what passed).

## Plan in parts
- **W1a (written 4 Dec; its first GitHub run decides)** the core, every device, the instruments, the mixer and their checks build with clang-cl; job `windows` in
  `native-ci.yml` runs dsp_check, the 13 device checks, Echo Tape, inst_check, song_check and fx_check. `common/win_mathfix.h` is
  forced into each Windows compile (math_errhandling), `convolver.h` asks Windows for AVX. alengine, aldoc, alnative and VST3 are
  left out on Windows until W1b, W2 and W4 (`if(NOT WIN32)` in native/CMakeLists.txt).
- **W1b (written 4 Dec, part 1)** alengine and aldoc build on Windows with the null device. `engine/plat_win.h/.cpp` keeps
  `<windows.h>` out of the engine: the sound socket is a local named pipe (`\\.\pipe\<name>`, overlapped, remote clients
  refused; any other path becomes `\\.\pipe\alengine-<path>`), the engine ends with its parent (it waits on the parent
  process). `doc.h` saves with FlushFileBuffers, a hard link (else a copy) for `.1` and MoveFileEx(REPLACE_EXISTING,
  WRITE_THROUGH), UTF-8 paths as UTF-16. The `windows` job runs alengine selftest, aldoc selftest and doc_sync_test (must
  pass) and engine_null_test through the pipe (for information first). Checked here with MinGW (builds and links); the
  runner's clang-cl decides. Still to do in W1b: CreateProcess for the VST3 scanner child (with W4).
- **W1** (whole part) CMake on Windows: the engine core, the checks and `alengine` (null device only) build with MSVC; a job `native-windows` in
  `native-ci.yml` (hosted Windows runner) runs selftest, song_check and fx_check. Socket to named pipe, fork to CreateProcess.
- **W2 (written 4 Dec, part 1)** `common/wasapi.cpp` implements coreaudio.h's API with WASAPI shared mode (only in Windows'
  `alengine`, AL_WASAPI): render and capture endpoints with numbers that stay put (uid = endpoint id), default output,
  IAudioClient3 periods for a smaller buffer (applied at the next start), event-driven output and input threads in MMCSS
  "Pro Audio", left/right on the first two channels, endpoint volume and mute, the watcher (IMMNotificationClient and the
  volume callback on the watcher's own thread: devices, default-output, alive, format, volume, mute), the playback thread
  joins "Pro Audio" in place of the Mac's workgroup. Rate and exclusive use answer "shared mode" (W3). `alengine_null`
  keeps the null device for the runner's checks; `alengine devices` prints what WASAPI sees (for information).
  Still to do in W2: a test on a real Windows PC (W8). The page's rate line naming Windows Sound settings: done in W9 (v0.655).
- **W2** WASAPI shared: device list, default output, open/close, rate and buffer reporting, the watcher (device added, removed,
  default changed), MMCSS on the render thread; recording input (R1 to R8) in shared mode.
- **W3** WASAPI exclusive: the device's own format, event-driven buffers, the same strict "exactly the chosen output" rule as N0.
- **W3 (written 4 Dec)** in `common/wasapi.cpp` ("task NB N3 W3"): the engine's existing `"exclusive":true` (setHog) opens
  the output in AUDCLNT_SHAREMODE_EXCLUSIVE, event driven (duration = periodicity, the BUFFER_SIZE_NOT_ALIGNED retry), in
  the first format the device takes at the rate (32-bit float, then 32, 24 in 32, packed 24, 16-bit integer; the device's
  channel count, then stereo). Exclusive makes the rate settable (rates probed with IsFormatSupported), the buffer any size
  from the device's shortest period to 8192 frames, and `"bits":"deepest","integer":true` the deepest integer depth.
  No fallback: a device held by another program, or with "Allow applications to take exclusive control" off, gives one
  sentence and plays nowhere. Inputs stay shared. Status json: transport "WASAPI exclusive", hogPid, rateSettable.
  Still to do: the test on a real Windows PC (W8). The page's switch "Exclusive (WASAPI)" (Mac: "Exclusive (hog mode)"): done in W9 (v0.655,
  Settings > DAC and audio interface > Exclusive use of the DAC, while 421Brain plays; UI.nbExcl, sent with every open).
- **W4** VST3 on Windows: scan, load, state, the in-app plug-in window (plug_ui_win.cpp), keys back to the page.
- **W4 part 1 (written 4 Dec)**: alhost and the engine's plug-in nodes build on Windows (`module_win32.cpp` from the SDK).
  The scanner and the probe children go through CreateProcess (`host/proc_win.*`: no window, below-normal priority, no
  error boxes, stdout in binary mode, killed after the time limit; an exit code from 0xC0000000 up or abort() = crashed).
  Folders: `%LOCALAPPDATA%\Programs\Common\VST3`, then `%CommonProgramFiles%\VST3`; presets in Documents, AppData and
  ProgramData "VST3 Presets". Both alengine and alengine_null host plug-ins; `alvst3` (the command line tool) stays Mac/Linux.
  native-ci.yml's windows job builds it in `build-vst3` with the SDK's examples and runs vst3_engine_check.py on the null
  engine (for information in its first runs). Still to do: paths with non-ASCII letters (getenv and std::string paths are the ANSI code page on Windows).
- **W4 part 2 (written 4 Dec)**: the plug-in windows (`engine/plug/plug_ui_win.cpp`, the Mac's plug_ui_mac.mm as the model).
  The engine's main thread runs the Windows message loop (per-monitor DPI aware, OLE for the plug-ins' drag and drop),
  the command loop a thread of its own; plugUiSync is a SendMessage to a hidden message-only window. A floating window
  (topmost, close and minimise buttons, centred on the screen with the pointer, cascading) and the in-app panel (borderless
  tool window, WS_EX_NOACTIVATE: a knob click leaves the app in front with the keyboard; hidden until the page's frame,
  hidden while Settings is open or the app is in the background). Places: the shell turns the frame's top-left corner into
  physical pixels (`screen.dipToScreenPoint`, desktop/native-engine.js); sizes go back in DIPs. Keys: scan codes to the
  Mac's key numbers (`plugKeyFromWinScan` in plug_keys.h, checked by alengine selftest: the key's place, so AZERTY works
  as in the browser), Control-W closes the window, keys typed into a Win32 text field stay with the plug-in. Still to do:
  the content scale for plug-ins at 150 % or 200 % (IPlugViewContentScaleSupport), JUCE text fields (not Win32 edits),
  the real test (W8).
- **W5** ASIO: devices, buffer sizes, the driver's own panel button; built only when the ASIO SDK download succeeds.
- **W6** The Windows Native Test app: shell changes, NSIS installer, headless self-check, `windows` job in native-app.yml, release asset.
  Part 1 (4 Dec): the shell finds `alengine.exe` and lets 421Brain run on Windows (only the Windows Native Test build carries
  it); `make_native_test_pkg.js` adds the Native Test NSIS installer (per user, choose the folder, `bin/alengine.exe` and its
  version file in resources, `AudioLab-Pro-Native-Test-Setup-<version>.exe`); native-ci.yml's `windows` job builds it for
  information and keeps it 7 days as the artifact `native-windows-installer`. Nothing published.
  Part 2 (4 Dec): `tools/native-lab/win_app_check.sh` installs the installer silently (per user, `/S /D=` a folder of the run),
  runs the installed app's headless self-check (AL_NATIVE_SELFCHECK, a temporary settings folder), 421Brain's selftest from
  the installed copy and the silent uninstall. native-app.yml has a `windows` job (GitHub's windows-2025, read access only,
  after linux-packaged, beside the Mac job) that builds alengine.exe with VST3, packages the installer, runs that check and
  keeps the installer; the publish job adds it to the pre-release as a second asset and one line in its notes. A failed
  Windows job never holds up the Mac release (published with the zip alone); the updater's feed stays the Mac's until W7.
  native-ci's `windows` job runs the same check for information. W5 (ASIO) waits for the user's yes on the SDK licence (below).
- **W7** The updater's `win` entry and a full update by installer. Done 4 Dec: the publish job adds `win` ({ platform, file, size,
  sha256, url } of the Setup.exe) to native-test-manifest.json (`native_manifest.js --win`); desktop/native-update.js on Windows reads
  only `win`, skips up to four newest releases without a Windows build, checks size and sha256, and after the click and the app's quit
  runs the installer silently (`/S --updated --force-run`, per user, PowerShell script `swap.ps1` in `<userData>/native-update`), which
  starts the new app. No Go back on Windows (the installer replaces the app in place). Tests: native_feed_test.js, native_install_test.js.
- **W8** The user's real install on his friend's PC: the 'Test on Windows' list below (written 4 Dec; nothing built for it).

### Test on Windows (W8: the user, on a friend's Windows 10 or 11 PC, 64-bit)
Take the newest native test pre-release on the Releases page that has a second file `AudioLab-Pro-Native-Test-Setup-<version>.exe`
(one without it had a failed Windows job: take the one below it). No administrator password is needed: the app installs for the
friend's user only, and its settings go to `%APPDATA%\AudioLab Studio`.
1. Install: run the Setup.exe. Windows shows "Windows protected your PC" (the installer is not signed yet): More info > Run anyway.
   Keep the folder or pick one, Install, Finish. The Start menu entry "AudioLab Pro Native Test" opens the app.
2. Start: the start screen opens; About shows Fortuan Pro Native Test <version> and 421Brain <engine version>.
3. Output: Settings > Audio lists the PC's outputs; pick each in turn and play a demo song: it plays on exactly that output.
   Unplug headphones while playing: playback stops with one sentence; nothing jumps to the speakers by itself.
4. Buffer and exclusive: change the buffer (128, 256, 512) while playing: it goes on, the latency line changes. Turn on the
   exclusive-use row: other programs' sound pauses while the song plays and comes back when you turn it off or quit.
5. Play: start screen > Genre starters > Psytrance, one minute: no clicks, the meters move, the CPU line stays low.
6. VST3: install one free VST3 (into `C:\Program Files\Common Files\VST3`), VST3 Plug-ins… (command palette), Rescan: it is listed;
   add it to a track: it sounds; open its window: it opens inside the app with the grab tab and the X; typing goes to the plug-in.
7. Record: when Windows asks, allow the microphone (Settings > Privacy > Microphone > let desktop apps use it); arm a track,
   record ten seconds: the take sits where it was played and plays back.
8. Export: File > Export (WAV): the file plays in Windows' media player and sounds like the song.
9. Save a .421, quit, start again, open it: everything is back, the VST3's settings too.
10. Update (once a newer native test build is out): About > Check for updates says FULL UPDATE; click it: the app closes,
    installs quietly and starts again on the new version; songs and settings are still there.
11. Uninstall: Windows Settings > Apps > AudioLab Pro Native Test > Uninstall: the app goes; `%APPDATA%\AudioLab Studio` and the
    saved songs stay (delete them by hand if the friend wants).
If a step fails: a phone photo of the screen, the step number, and the Performance report's text (it has a 421Brain line).

## Choices for the user (nothing changes without his yes)
- Whether to buy a code-signing certificate later (removes the SmartScreen warning; about 200 to 400 EUR a year).
- Whether the ASIO SDK's licence terms are fine for him (Steinberg's free licence; it asks for a credit line in the About box).

## Task RN (5 December 2026): the names on Windows
The installer is `Fortuan-4-2-1-Alpha-Setup-<version>.exe`; it installs "Fortuan 4:2:1 Alpha" (Apps list) with the Start menu and desktop shortcuts
"Fortuan 4-2-1 Alpha" (a ':' is not allowed in a file name) and the Fortuan icon; settings in `%APPDATA%\Fortuan 4-2-1 Alpha`, copied once from
`%APPDATA%\AudioLab Studio`. The updater reads `fortuan-manifest.json` (its `win` entry). The older names above are superseded.
