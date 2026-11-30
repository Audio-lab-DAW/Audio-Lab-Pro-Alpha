# Audio recording done right (task LT H22, lane J, 30 Nov 2026)

The user (30 Nov 17:56): recording stopped by itself after about 2 bars (takes of 2.1, 1.8 and 1.7 bars, gaps between them), and the clip only appeared afterwards. "This is very important, so do some deep research and let's make this work correctly."

## Summary
- Every serious DAW records **until you press Stop**, writes the audio **to disk while it records** (nothing lost on a crash), draws the **waveform live** while recording, and places the take where it was **heard** (input and output latency and plug-in delay taken off).
- In a **loop**, every DAW keeps **every pass**: Ableton Live 11/12, Cubase, Logic, Bitwig, Studio One and Reaper put them in **take lanes / take folders** and let you comp the best parts; the newest pass plays.
- **Count-in / pre-roll**, **punch in/out** (by locators), and **input monitoring** with an **Auto** mode (hear the input when armed and stopped or recording, hear the take on playback, tape-style) are standard.
- AudioLab v0.408 (part 2, released now) fixes the bugs; the options below (R1 to R8) are the user's picks for part 3.

## How the others do it (sources at the end)
| | Loop recording | Monitoring | Count-in / pre-roll | Punch | Disk / crash | Live waveform |
|---|---|---|---|---|---|---|
| Ableton Live 12 | each pass a take lane on the track, comp by painting ranges, newest on top | In / Auto / Off per track | count-in 1, 2, 4 bars | punch in/out from the loop brace | WAV written into the project's Samples/Recorded while recording | yes |
| Bitwig 5 | comping lanes per pass (audio and notes), swipe to comp | auto monitoring per track | pre-roll in bars, count-in | punch in/out | written while recording | yes |
| Logic Pro | cycle record → take folder, quick swipe comping; or "create tracks" | Auto Input Monitoring | count-in or pre-roll (bars, beats) | autopunch locators | written while recording | yes |
| Cubase / Nuendo | stacked lanes ("Keep history", "Cycle history + replace") | Auto / tape-machine style | pre-roll, count-in | punch in/out | written while recording; after a crash the files can be recovered from the Audio folder ("recovery of audio recordings") | yes |
| Pro Tools | loop record: each pass a playlist take, picked from the clip's take list | Auto Input / Input Only | pre-roll and post-roll | QuickPunch, TrackPunch | written while recording | yes |
| Reaper | each loop a take on the item (or overlapping items in fixed lanes) | Record monitoring On / Off / Auto (tape) | pre-roll, count-in | time selection auto-punch | written while recording (WAV/RF64), take kept on crash | yes |
| Studio One / Fender Studio | loop record: takes to layers, comp on layers | auto / input | pre-roll, count-in (precount) | punch in/out | written while recording | yes |

Common details: recording past the song's end simply goes on (the song grows); at the loop end the next pass starts a new take; the format is 24-bit or 32-bit float WAV at the project rate; low disk space is shown before recording and stops the take cleanly (keeping what is written); dropouts are counted and named after Stop, never stop the take.

## What AudioLab did before v0.408 (and its bugs)
- Audio was recorded with the browser's MediaRecorder (compressed Opus/WebM), decoded at Stop into one clip. **No live clip**; the take was placed at the beat read on the screen when recording began, **without input or output latency**, and in a loop it gave **one long clip running past the loop end**.
- **The take ended whenever the engine restarted** (`restartAudio` stops the song, which ends the recording, then plays on). Automatic restarts happen while playing: the Auto buffer raises itself after 3 dropouts in 8 s (`DBUF`), the watchdog restarts a frozen engine. With the input open on the Mac (more load, a second clock) this matches what the user saw: the take ends after 2 to 3 s, the song keeps playing, Record has to be pressed again. Not reproduced on the Mac itself (cloud only); the fix covers every restart path.
- Count-in (Metronome menu, Settings > Recording and metronome, lane B's S15) works; there is no pre-roll, punch, take lanes, input monitoring modes beyond Settings' "Monitor input", no writing to disk while recording (a crash loses the take), no disk-space check.
- Native engine (task NB, v0.400): records 32-bit float WAV per armed track, placed at the heard beat; no monitoring through the engine and one long take in a loop.

## Fixed in v0.408 (part 2, no picks needed)
- Takes are recorded in the audio thread (worklet `al-lt-rec`), every sample with its audio-clock frame: placed at the heard beat (output + input latency + delay compensation, or Settings' recording offset).
- Recording goes on until Stop: automatic restarts wait for Stop (dropouts are counted, the buffer goes up after Stop); a frozen engine or a setting changed by hand restarts and the take goes on as one take.
- The take appears at once and its waveform grows live (appended into small tiles; the arrangement repaints only when the take grew a pixel).
- Loop: one take holds every pass; the clip sits on the loop and plays the last full pass (Ableton 10 style) until take lanes come (R2).

## Options for part 3 (the user's picks)
- **R1 ★ Write to disk while recording** (desktop app: 32-bit float WAV in the project folder, written every second; after a crash the next start offers "Recover 1 unsaved take"). Web: kept in memory as now.
- **R2 ★ Loop recording into take lanes**: each pass a lane under the track, newest plays, comp by dragging over the best parts (like Ableton 12 / Logic). R2b: each pass a new clip on a new track. R2c: keep v0.408 (one take, last pass).
- **R3 ★ Input monitoring per track: Auto / In / Off** (Auto = hear the input when armed and stopped or recording, hear the take on playback), a button on the track header.
- **R4 ★ Pre-roll and count-in**: count-in 1, 2 or 4 bars (as now) plus pre-roll that plays the song 1 or 2 bars before the record point.
- **R5 Punch in/out** by the loop brace or the locators: records only between them.
- **R6 ★ Recording past the song end and on empty tracks**: the take goes on, the song grows (works now; keep).
- **R7 ★ Dropouts and errors shown, never stopping the take**: a small red count on the Record button, the message at Stop names what happened (input lost, disk low, engine restarted).
- **R8 Format**: 32-bit float WAV at the project rate (★), or 24-bit WAV to save space.

Line to paste: `H22 picks: R1 R2 R3 R4 R6 R7 R8 (32-bit)`

## Sources
- [Ableton Live 12 manual: Comping](https://www.ableton.com/en/live-manual/12/comping/), [Live 11 Comping](https://www.ableton.com/en/live-manual/11/comping/), [Comping in Live FAQ](https://help.ableton.com/hc/en-us/articles/360019092580), [Arrangement View](https://www.ableton.com/es/manual/arrangement-view), [SOS: Ableton Live recording tips](https://www.soundonsound.com/techniques/ableton-live-recording-tips)
- [Bitwig user guide: Recording Clips](https://www.bitwig.com/userguide/latest/recording_clips/), [SOS review Bitwig Studio 4 (comping)](https://www.soundonsound.com/reviews/bitwig-studio-4)
- [Logic Pro: Record multiple audio takes](https://help.apple.com/logicpro/mac/10.2.1/en.lproj/lgcpb19806af.html), [Logic Pro recording settings (iPad)](https://support.apple.com/guide/logicpro-ipad/lpip2825d179/ipados)
- [Cubase/Nuendo: Recovery of audio recordings after system failure](https://steinberg.help/nuendo/v12/en/cubase_nuendo/topics/recording/recording_audio_recovering_audio_recordings_after_system_failure_c.html), [Cubase 9: Recovering audio recordings](https://archive.steinberg.help/cubase_pro_artist/v9/en/cubase_nuendo/topics/recording/recording_audio_recovering_audio_recordings_c.html)
- [Pro Tools: Loop recording](https://www.avid.com/pro-tools/user-guide/loop-recording), [Record modes](https://www.avid.com/pro-tools/user-guide/record-modes), [Record enabling tracks](https://www.avid.com/pro-tools/user-guide/record-enable), [Auto Input vs Input Only (Sweetwater)](https://www.sweetwater.com/sweetcare/articles/what-difference-between-auto-input-monitor-input-monitor-only/)
- [Reaper: working with takes](https://reaper.blog/2015/05/working-with-takes-in-reaper), [layered loop recording](https://reaper.blog/2023/11/layered-loop-recording/), [SOS: Reaper takes and items](https://www.soundonsound.com/techniques/takes-items)
- [Studio One / Fender Studio: Loop recording on audio tracks](https://fenderstudiopromanual.fender.com/en/Content/Recording_Topics/Loop_Recording_on_Audio_Tracks.htm), [Comping](https://fenderstudiopromanual.fender.com/en/Content/Editing_Topics/Comping.htm), [Activating recording](https://fenderstudiopromanual.fender.com/en/Content/Recording_Topics/Activating_Recording.htm)
