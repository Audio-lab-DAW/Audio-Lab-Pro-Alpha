# Streamlining to save usage (the user, 28 November 2026, 19:04 Brussels)

The user: "Let's go with your suggestions and rework the steps. We don't need to release check constantly if it takes so much. Let's streamline this, do the less important things for next week, and the things that save a lot, let's simplify those. And each step doesn't need one quick test. And let's keep the pick pages a little bit more simple. Let's streamline this a little bit more and use less usage."

The goal is to use less usage (a run out of usage stops everything), not raw speed.

## How every task works from now on (S1 to S5)
- **S1 Release check less often.** The release gate runs by itself on GitHub at 11:30 and 23:00 Brussels (task RG2; no freeze, nothing waits for it). Lanes keep releasing to main (the dev channel) between gate runs.
- **S2 No re-publishing after every step.** Do NOT publish index.html to the artifact and do NOT rewrite the project doc after each step. Once a day at most (the first release of a lane after 20:00 Brussels), or when the user asks.
- **S3 Lighter testing per step.** No dedicated test file and no long test run per step. Before a push run only the lint and the quick start-up smoke test of docs/release-gate.md (these stay: they stop a broken app like v0.250 from reaching main). Add a test only where a step changes audio, saving or a shared hook. The full suite runs in the release gate.
- **S4 Short logs.** One short backlog-log entry and one short notification per step; no long write-ups, no screenshots unless the user asks.
- **S5 Simple pick pages.** Few options, one short line each, the real-place mock-ups the user likes; no long text.

## Moved to next week (L1 to L7), do NOT build now
- **L1 Extensions (lane H):** everything about scripts and sharing: DL12 (sandbox), DL13, DL14, DL15, EX6 (script devices), EX9 (import card), EX10 (script instruments), DL11 (CSS snippets). Lane H finishes only what is not script-related (DL5 to DL8, DL10 without the console, EX2, EX3, EX5, EX7 if they need no scripts), then logs 'extensions paused for next week'.
- **L2 Lessons / Learn mode (lane M):** the whole task waits. Lane F still builds LM1 to LM3 only if they are already started; otherwise they wait too.
- **L3 Ideas (lane D):** the Assistant ideas (I17, I18, I31, I32) and the Time Machine ideas (I22, I23) wait.
- **L4 Sounds (lane L):** the new devices N3 FM6, N4 Comb and Resonator, N6 Clouds, wavetable import (B11, B14) and IR import (B33) wait. Improvements to existing devices continue.
- **L5 Controllers (lane C):** Push 1 stays; Mackie Control, HUI, Launchpad and APC wait.
- **L6 Science look (lane G):** the remaining decorative steps wait; finish the step in hand, then log 'science look paused for next week'.
- **L7 Features (lane C):** only the starred cards of docs/research-features-gap.md and Push 1 this week; the other cards wait.

A lane whose remaining work is all moved logs '<lane> paused for next week'; the scheduling chat counts that as done for this week's final builds.

## Milestone release before the native apps (the user, 28 November 2026, 21:26 Brussels)

The user: "Let's release a version on GitHub when all the important processes are ready, before you even start on the DMG and the Windows native app. After you finish all the new design, new sound engine and everything."
- When every lane is complete or paused for next week and the gate passes, a task **MR1** makes **one milestone release**: the gate's tested build promoted to installed apps, a git tag (for example `v0.4-milestone-1`), a GitHub Release with short plain release notes (what is new since v0.250, grouped by design, sound, workflow) and the tested index.html attached.
- The user tests it; the final Mac DMG and Windows installer (MB1) start only after the user's go. The native engine (NB) keeps working in parallel meanwhile.

- **Clarified 21:27 Brussels:** the milestone is a checkpoint, not a hold. Nothing waits for it: every lane and the native engine keep going the whole time; MR1 runs when the important lanes are done, so the user can install and see the pre-native version; the final Mac DMG and Windows installer follow when they are ready, without waiting for a go.

## More from the user (28 November 2026, 21:36 Brussels)
- **Push 1 waits:** "When it comes to the Push 1, let's do that later together." Lane C builds no more Push 1 or controller steps this week; the user does them together with a task next week.
- **X2 yes:** where two steps are small, do both in one run (fewer runs, each reading CLAUDE.md, the plan doc and index.html only once). Each still gets its own release and log line.

## The scheduling chat's choices (the user, 21:39 Brussels: "decide yourself what is actually important; if something is almost done, implement it anyway")
- **X1 native engine (NB):** this week port only the most-used devices: about 10 effects (EQ, Compressor, Limiter, Filter, Delay, Reverb, Saturation or Drive, Ducker, Gate, Utility/Gain) and 5 instruments (Kick, Psy Bass, Acid, al-poly or Analog, Sampler/Drum kit), plus VST3 hosting; the rest next week. Close in level and character, not bit for bit.
- **X3 ideas (D):** finish and release what is built or almost built (NI-31, NI-7b, NI-10a and the step in hand), then log 'ideas paused for next week'.
- **X4 extensions (H):** release what is built (XT-DL4 with the wsStart id fix, DL5), then log 'extensions paused for next week'. Own themes and colour files (EX2) next week too.
- **X5 features (C):** finish the kick and bass lab (F18) and at most the next two starred cards that are already started; Push 1 and controllers next week with the user; then log 'features paused for next week'.
- **X6 comfort modes (P):** finish the step in hand (CF-2), then 'comfort modes paused for next week'.
- **Kept to the end this week:** design round 2 (A), settings (B), instruments and meters (E), menus and dialogs (F), devices (I), live playing (J), mixing with Dual Path Latency (K), built-in sound improvements (L), sound quality (N), view engine (O), start screen with WS-3 (Q), themes (S), the icon (IC14), About Design and Sound engine (AB2), the faster gate (GT1).
- Any lane: a step that is almost done (built and tested) is released even if its area is paused.

## The user on native devices (28 November 2026, 21:43 Brussels): they just need to work

The user: "It's not important that they sound exactly the same. They just need to work. Older projects do not need to work, and it's just important that it works. You don't have to constantly check if the sound is identical. You can improve on the code, on the engine. You can improve on small things. It doesn't need to be exactly the same."
- Native devices no longer have to match the web devices at all (this replaces 'close in level and character' and the web-vs-native 0.5 dB rule of R4). No A/B matching renders.
- A device is done when it **works**: it makes sound, every main knob changes the sound as its name says, no clicks, NaN, denormal stalls or runaway levels, CPU within budget, presets and automation reach it. Write it fresh in clean C++ and improve it freely; it should sound good.
- Two native exports of one song in one version stay byte-identical (the deterministic-render check stays).

## Native streamlining, the user's yes (28 November 2026, 21:45 Brussels): N1 N3 N5 N6 N7 N8 N9
- **N1** port the shared DSP toolkit first (filters, saturation, envelopes, LFOs, oversampling, smoothing); devices then mostly wire it.
- **N3** several devices per build.
- **N5** only 'does it work' checks (sound out, main knobs act as named, no clicks, NaN, denormal stalls or runaway levels, CPU budget); no matching renders.
- **N6** write each device fresh in clean C++, simpler and better, not a line-by-line translation.
- **N7** use proven open-source DSP building blocks where the licence allows (MIT, BSD, ISC, zlib or similar; check each, write the licence next to the code and in docs/native-mac-build.md; no GPL code in the app).
- **N8** develop and test on a fast Linux build of the engine core (no UI), and build on the Mac runner only once per batch.
- **N9** the most-used knobs this week, the fine ones next week.
- This week's devices (X1): about 10 effects (EQ, Compressor, Limiter, Filter, Delay, Reverb, Drive, Ducker, Gate, Gain/Utility) and 5 instruments (Kick, Psy Bass, Acid, Analog, Drum kit), plus VST3 hosting.

- **Keep the work already done (the user, 21:45):** "You don't have to throw away the old work. Keep whatever you have already." The devices already ported (about 17 effects and the Kick hit) and the native code built so far stay as they are; N6 applies only to devices not yet ported, and a ported device is only reworked if it does not work.

## P1, P2, P3 (the user's yes, 28 November 2026, 21:53 Brussels)
- **P1 no waiting check-ins:** do not schedule new 'release after the freeze' check-ins (send_later reminders). The freeze is gone; release a built step in the same run. Check-ins already scheduled may run once and then stop.
- **P2 a short cheat sheet per lane:** each lane keeps `docs/lanes/<prefix>-next.md` (at most 40 lines: what is done, the next steps, the anchors and hooks it needs, open notes). At the start of a run read CLAUDE.md, this streamline doc and your cheat sheet; open the long plan and research docs only for the part the step needs. Update the cheat sheet at the end of each run. The first run writes it.
- **P3 lighter model for chores:** tasks that only finish, release or tidy (lanes C, D, G, H, P while they wind down, the icon shipping task IC14, the About tabs AB2) run on Sonnet; building lanes, the native engine, the gate and the Fable design pages stay as they are.

## Q1 to Q5 (the user's yes, 28 November 2026, 21:59 Brussels)
- **Q1** every task's stored prompt is now short; all rules live in CLAUDE.md, this doc and the lane's cheat sheet docs/lanes/<prefix>-next.md.
- **Q2 self-continue:** at the end of a run, a lane with steps left this week fires its own scheduled task again (fire_trigger on its own id, text 'next step'), at most 8 runs a day; if a run hit the usage limit or the area is done or paused, it does not refire. The hourly check is the safety net.
- **Q3** the scheduling chat moves to a fresh chat with docs/scheduling-handover.md.
- **Q4** the native engine runs as two tasks side by side: NB (shared toolkit, effects, VST3 hosting, packaging) and NB2 (instruments), in separate folders of native/, NB2 reusing NB's toolkit.
- **Q5** finished one-off tasks are switched off.
