# Echo Tape: research (task SND, H30, lane L, 2 December 2026)

The user (2 Dec 02:10 Brussels): deep research on a well-known commercial echo plug-in (used by Tame Impala) first, then our own device **Echo Tape**, built by task NB straight in the native engine. This document is the research and the proposal; task NB builds from section 6 after the user's picks (pick page: see docs/backlog-log.md, 'task SND H30 research').

**Rule (scheduling chat, agreed by the user):** same set of functions and same signal flow, so it works and sounds the same way, but in AudioLab's own layout, look and names. Do not copy the plug-in's panel, graphics, style names, preset names or wording. The maker's and the artist's names appear only in this document as sources, never in the app, in preset names or in help text.

How to read it: `[S1]` etc. are sources (list at the end). **[guess]** = my own estimate or design choice, to be tuned by ear. **[derived]** = calculated from a source. Everything else is stated in the source. Honest gap: no source states the plug-in's internal algorithms (delay interpolation, filter orders, saturation curves); section 3 is therefore built from the DSP literature and from what the manual says the controls do.

---

## 1. What the plug-in does

### 1.1 Overview

An echo plug-in with a delay line whose repeats pass through an "echo style": a model of how a classic machine colours each repeat (saturation, bandwidth, EQ per repeat, wobble, diffusion). Everything it does to the echo happens to the wet signal only. [S1, S2]

Main-panel controls [S1, S2]:

| Control | What it changes |
|---|---|
| Echo Time | Time between the sound and its first echo. Free (ms) or synced (note, dotted, triplet; 1/2 down to 1/64). Turning it live gives an audible pitch shift (vari-speed). Reference ranges in the manual: 0 to 10 ms flange, 10 to 50 ms chorus/doubling, 100 to 200 ms slapback. |
| Feedback | How much of the echo goes back in. High values run away / self-oscillate and raise the level a lot. |
| Mix | 12 o'clock = 50/50; past it the dry signal fades until only the echo is left. Inline use: Mix. Send/return use: 100 % wet. |
| Saturation | Amount of tube/tape-like compression, emphasis and distortion on the echo; its kind depends on the style. |
| Input / Output | Echo-path level only; the dry signal is unchanged. An LED lights 6 dB below clipping. The input stage's tone depends on the style, so pushing it is a way to drive saturation. |
| Low Cut / High Cut | Echo band: High Cut darkens, Low Cut thins the bass; scaled per style. |
| Style | Chooses the model of a machine or a type of delay (list below). |
| Groove | Centre = 0; one way adds shuffle, the other swing; amount scales with the rhythm in use. |
| Feel | Moves the whole echo against the beat: "draggin'" = later (like pre-delay), "rushin'" = earlier (like negative pre-delay). |
| Prime Numbers (switch) | Nudges repeat times slightly so repeats do not line up and ring (less resonance); most audible in Dual and Rhythm. |
| Tempo | Tap tempo, host sync, MIDI clock. |

### 1.2 Echo modes [S1]

- **Single**: one echo time. Extras: **Width** (0 = centred mono; past 3 o'clock out-of-phase information spreads the echo beyond the speakers), **L/R Offset** (0 to 25 ms, default 8 ms; needs Width up; small = tight but phasey, large = loose and less phasey), **Accent** (bipolar: one way emphasises repeats 1, 3, 5, the other 2, 4, 6).
- **Dual**: two independent echoes, one left, one right, each with its own time (free or synced). Feedback, High Cut, Saturation shared. Extras: Balance, Width, L/R Offset, Accent 1 and 2, **FB Mix** (cross-feedback: at centre both echoes feed both sides equally, at max each takes all its feedback from the other) and **FB Bal**.
- **Ping Pong**: left (ping) first, right (pong) at ping + pong time; manual example: ping 500 ms, pong 250 ms gives repeats at 500, 750, 1250, 1500 ms. Input is summed to mono, output always stereo. Tweaks: Width, Balance.
- **Rhythm**: up to 16 taps on a grid (a tape echo with 16 heads), bar height = tap level, default 2 beats long (1 to 8), grid scale selectable, taps can sit between grid lines, a tap on the "one" is silent unless Feedback is up. **Repeats** sets how many taps repeat; Feedback repeats the whole pattern. **Shape** (Decay, Reverse, Swell, Fade, NonLin) bends the tap levels. Tweaks: Length, Rhythm Grid, Accent (even/odd taps) or **Warp** (clusters taps to start or end), Pan Shape (Double, Center, Alt 1/2/3, Sweep L/R, Pan). Pattern recall/save.

### 1.3 Echo styles and what each is modelled on [S1]

| Family | Styles named in the manual and the model |
|---|---|
| Tape, studio | Ampex ATR-102 at 30 ips and at 15 ips; a "modern tape echo" with tube tone; a Soundtoys original of consumer-grade tape stock |
| Tape echo machines | Echoplex EP-3 (solid-state tape echo); Roland RE-201 Space Echo; Binson Echorec-based original |
| Analog bucket-brigade | Electro-Harmonix Memory Man; Boss DM-2; BOSS CE-1 chorus; plain "Analog Delay"; Analog/Digital Chorus; Vibrato |
| Oil-can | Tel-Ray Adineko |
| Digital and clean | Digital Delay |
| Lo-fi and character | Telephone, AM Radio, FM Radio, Shortwave, Transmitter, Saturated, Fat, Distressed, Limited, Distorted, Queeked |
| Space | Ambient, Diffused, Splattered, Verbed (diffusion-heavy) |

The Style menu has 32 styles [S3]. The Style Editor (open the style and change it) holds: three-band EQ on the echo only (low shelf, semi-parametric mid, high shelf), each band with a **Gain** (first repeat) and a **Decay** (change per repeat; negative High Decay darkens each repeat, positive brightens; needs feedback), **Diffusion** (smears each repeat; can turn metallic) with **Size**, and a **Loop / Post** switch (diffusion inside the feedback loop = more diffusion each repeat; after the loop = equal per repeat), **Wobble** (depth, rate, shape: triangle, sine, square, random walk, random sample-and-hold; FB switch: applies to repeats too; Out switch: applies to wet only; Sync: all paths identical at centre, desynchronised one way, L/R out of phase the other way), and saturation: **Decay Sat** (echo only) and **Out Sat** (total), types Clean, Tape, Warm, Pump, Dirt, Hard Limit [S1].

Sound On Sound's reading [S3]: wobble varispeeds the delayed signal, so pitch and delay time change together; it covers tape wow and flutter, chorus and swept flange; per-band Decay is cumulative, which the reviewer links to tape generation loss; Diffusion plus Size gives reverb-like space and stereo spread on a mono source; the plug-in is processor-hungry.

### 1.4 What is not in the manual [S1]

No Link control, no separate Ducking, no noise or bandwidth knobs, no control named Flutter (wobble covers it). Our device may add some of these (section 5), but they are ours, not copied.

---

## 2. Signal flow (in words)

The manual does not publish a block diagram. This order is assembled from what the controls are said to do [S1, S3] and from how the machines it models are built [S4, S5, S6]; the order of saturation and filters inside the loop is **[guess]** (the manual says only that Decay Sat is "delay only" and Out Sat the total).

```
dry in ──────────────────────────────────────────────────────────┐
  │                                                              │
  ├─ Input level (echo path only) ── input tone (per style)      │
  │                                                              │
  ▼                                                              │
 sum with feedback return ◄───────────────────────────┐          │
  │                                                   │          │
  ▼                                                   │          │
 Decay saturation (record side: tape, tube, clip)     │          │
  │                                                   │          │
  ▼                                                   │          │
 DELAY LINE  ◄── time (free or tempo), Feel offset,   │          │
  │              Groove, wobble (vari-speed), prime   │          │
  │              offsets, L/R offset, per-tap pattern │          │
  ▼                                                   │          │
 playback filters: Low Cut, High Cut, 3-band style EQ │          │
  │   (band "Decay" = extra change on every pass)     │          │
  ▼                                                   │          │
 [Diffusion, Loop position] ──► feedback gain ────────┘          │
  │      (soft limiter in the loop)                              │
  ▼                                                              │
 [Diffusion, Post position]                                      │
  │                                                              │
  ▼                                                              │
 Out saturation (total) ── Width / L/R offset / Balance ── Output│
  │                                                              │
  ▼                                                              │
 Mix  ◄──────────────────────────────────────────────────────────┘
  ▼
 out
```

Modes change only the "delay line" box: Single = one line (stereo through), Dual = two lines, left and right, with FB Mix cross-feed; Ping Pong = mono sum into a ping line whose output feeds a pong line whose output feeds back to ping (alternating pan); Rhythm = one line read at up to 16 taps, with feedback around the pattern.

---

## 3. How to reproduce the sound in our own DSP

All numbers are starting values for tuning by ear unless a source is given. Our native engine (task NB) uses float32 processing at the project rate, one block at a time. The existing web "Timeless delay" (`tdelay`: time, feedback, mix, lowcut, highcut, drive, wow, rate, width, ping) is the nearest thing we have; Echo Tape replaces nothing there (native only; the web engine shows a plain note).

### 3.1 Delay line and interpolation

- Circular buffer, 4 s at the project rate per channel plus headroom (longest note sync at 40 BPM, 1/2 note = 3 s) [guess].
- **Interpolation:** wobble and time changes read at fractional positions. Linear interpolation gave audible aliasing in full-range sweeps in a Space Echo model, which switched to a first-order all-pass interpolator [S5, Sec. 6]. Use **4-point cubic Hermite** for modulated reads (good enough, no state, safe when the delay changes every sample) [guess]; use the first-order all-pass only when the delay is static or slow (it has a transient when the delay jumps) [S5, guess on the limit].
- Keep the fractional read position as a double; never snap to integer samples.
- Minimum delay 1.5 ms so feedback can never be shorter than one block of smoothing [guess].

### 3.2 Time changes without clicks: two methods

1. **Tape-style glide (vari-speed).** Smooth the delay time in the log domain with a one-pole (or slew limiter); the read head moves faster or slower than real time, so pitch glides, like a tape echo's motor [S1: "audible pitch shift"; S6: tape speed change is an effect]. A real Space Echo's motor took about 1 to 2 s to settle (time constants measured 1.89 s going longer and 1.07 s going shorter [S5, Sec. 3.2]); too slow for knobs. Offer the glide **time** as a control: 20 ms (fast) to 1.5 s (motor-like), default 150 ms [guess].
2. **Crossfade (digital).** Two read pointers; when the target changes by more than a set amount, start a second read at the new time and crossfade equal-power over 30 to 50 ms [guess]. No pitch artefact. Used by the clean family and by tempo changes while playing.

Rule: knob turns and wobble use method 1; tempo/sync changes and jumps use method 2 (so a tempo change does not dive the pitch of every repeat).

### 3.3 Wow and flutter (the wobble)

- Definition: wow = speed fluctuation 0.1 to 10 Hz; flutter 10 to 100 Hz [S5, Sec. 3.1]. A measured transport's drift spectrum cut off sharply near 1 Hz and was modelled as white noise through a 1 Hz low-pass [S5, Sec. 3.1]. A measured 7.5 ips deck's head-to-head delay (about 160 ms) varied by about 1 to 2 ms [S7]. A modelled tape plug-in has separate flutter depth, wow depth, wow variance and drift controls, and flutter can sync to tape speed or tempo [S8].
- Our model: delay modulation `d(t) = d0 + depth * (a_wow * W(t) + a_flut * F(t))`, in milliseconds so the **pitch deviation** is the derivative: `dev = dd/dt`.
  - **W(t)** (wow): sine 0.4 to 1.2 Hz plus filtered noise (one-pole, 1 Hz) at 40 % of the amplitude.
  - **F(t)** (flutter): sine 7 to 13 Hz plus filtered noise (one-pole, 30 Hz) at 30 % of the amplitude.
  - Start with a total of ±0.15 % speed deviation at "Drag" 30 % (about 10 cents), up to ±1.5 % (26 cents) at 100 %, and an extreme "warble" range to ±5 % [all guess, to be tuned].
  - Convert speed deviation to delay modulation: for a sinusoid of frequency f and speed deviation ε, depth in seconds `= ε / (2π f)`. At 0.8 Hz, ε = 0.15 % gives 0.3 ms; at 10 Hz it gives 0.024 ms [derived].
- Shapes (a selector in the tweak panel): sine, triangle, square (stepped vibrato), random walk (noise through a one-pole), sample-and-hold with a smoothing of 5 ms to avoid clicks. These are the shapes the plug-in offers [S1]; they are standard LFOs.
- **Feedback path:** wobble applies to the read head, so repeats are re-wobbled on every pass automatically; a switch "repeats too" can instead apply it to the first echo only (needs a second read point) [S1: FB switch; the implementation is a guess].
- **Stereo:** L and R use the same phase (Sync centre), independent rates (spread), or opposite phase (wide) [S1].
- Cost: a few multiply-adds per sample per channel plus a cubic read; under 1 % of a core [guess].

### 3.4 Saturation (per style family)

The manual says the saturation "adds tube- or tape-like compression, emphasis and subtle distortion" and that its kind depends on the style [S1]. A Space Echo model used the Gaussian error function `erf(x)` as the tape nonlinearity and found the combination with bandwidth limits gives warmer repeats at high feedback [S5, Sec. 4]. A tape model has drive, saturation and bias controls [S8]; real tape magnetisation is hysteretic [S7, S8].

Recommended curves (all level-normalised so small signals pass at unity):

| Kind | Curve | Notes |
|---|---|---|
| Tape | `y = erf(g x) / (g * 0.886)` for small x, g = 1 + 3 * Warmth; plus a pre-emphasis shelf +3 dB at 6 kHz before and the matching de-emphasis after, so saturation bites on highs and the tape "compresses" the treble [guess; the idea of record/playback equalisation is in S7] | Soft compression. 2nd harmonic: add 0.5 % * Warmth of `x^2` minus its DC [guess] |
| Tube | `y = tanh(g x + 0.1 g x^2) - tanh(0.1 g x^2)`, asymmetric, g = 1 + 5 * Warmth | More 2nd harmonic, level-dependent |
| Clip | `y = clamp(g x, -1, 1)` softened by a 4th-order polynomial knee | For lo-fi and "hard" characters |
| Pump | Tape curve preceded by a 1:2 compressor, attack 5 ms, release 120 ms, side-chained from the input | The "echo breathes" feel [guess] |

- **Oversampling:** run the nonlinearity at 2x (4x for Clip) with a 2x half-band FIR (31 taps); inside a feedback loop the aliasing otherwise accumulates every pass [guess].
- Place the saturator **in the loop** (record side) so every repeat is saturated again and sinks in the mix (described for real units: "the echoes recede rather than just getting quieter" [S9]).
- Output saturation (total signal) is a second, gentler stage with the same curve; default clean.

### 3.5 Filters in the feedback path

- Every pass through a real unit loses highs: tape through head-gap, spacing and thickness losses [S7: tape loss parameters, S8: spacing, thickness, gap, speed]; a BBD loses highs because of its low-pass filters and charge transfer ("darker, more organic" with every repeat) [S10, S11].
- Our loop filter chain (stereo, per repeat): **high-pass** 1st order (Low Cut, 20 to 1000 Hz), **low-pass** 2nd order Butterworth, with the cutoff at the High Cut value (1 to 20 kHz), and a **tilt** (low shelf and high shelf) from the Tone control. Add the **per-repeat decay**: a high shelf at 4 kHz whose gain goes -0.8 dB per pass at "Fade" 50 % (this reproduces "each band has a Decay that changes per repeat" [S1] in a simple form) [guess].
- Filters run on the delayed signal before the feedback gain (so they act on the repeats), once per pass, so the repeat n has been through n filters [S1].
- **Tape bandwidth:** a 2nd-order band-pass built from cutoffs read off published tape curves is what a Space Echo model used [S5]; our reduction: Low Cut 80 Hz, High Cut 7 kHz for the Reel family.
- **Analogue (BBD) bandwidth:** the BBD's clock sets the bandwidth (higher delay = lower clock = narrower band; delay range of a pedal: about 20 to 300 ms [S9]). Model: High Cut follows the delay time: `fc = clamp(12 kHz * (0.05 / t)^0.5, 1.5 kHz, 10 kHz)` [guess], steep (4th order) low-pass plus a gentle pre-emphasis and de-emphasis pair around the delay (compander-like level dependence is optional).

### 3.6 Noise

- Tape hiss: white noise high-passed at 2 kHz and shaped as pink-ish above, level -66 dBFS at "Age" 100 %, off at 0, added **before** the loop so it recirculates and builds slowly at high feedback [guess; a tape-hiss diffusion model exists in S7 but is overkill].
- BBD clock noise: a low-level 10 to 15 kHz whine is real but disliked: do **not** model it by default [guess].
- Always add a 1e-9 DC-noise floor in the feedback to avoid denormals (and call `flush-to-zero`).

### 3.7 Feedback, limiting and self-oscillation

- Feedback range 0 to 120 % in the knob (like the "Intensity" that "self-oscillates" on the real machine [S4, S6, S9]); the loop gain is the feedback value; above 100 % the loop runs away unless limited.
- **Safe limiter in the loop:** after the feedback gain, `y = softclip(x, T)` where `T` = 0.9 and the soft clip is `x / (1 + |x/T|^p)^(1/p)` with p = 4 [guess], preceded by the loop saturator. At 100 % and above the loop settles at a stable level between -6 and -3 dBFS instead of growing, even for 10 minutes of input. Combine with a DC blocker (1st order high-pass at 5 Hz) in the loop.
- With the loop saturation and filters in the loop, runaway at 100 to 120 % turns into the dub "howl" of a real machine; an Escape button "Kill the loop" (empties the buffer with a 10 ms fade) should be a command [guess].
- **Click-free feedback changes:** smooth the feedback with a one-pole of 8 ms (section 6 glide rule).
- Hard safety: if the loop output peaks above +6 dBFS for more than 200 ms (a bug), pull the feedback to 80 % with a 50 ms ramp and flash a warning [guess].

### 3.8 Tempo sync, Feel, Groove, accent, prime offsets

- **Note values:** 1/2, 1/4, 1/8, 1/16, 1/32, 1/64, each plain, dotted (x 1.5), triplet (x 2/3) [S1].
- **Feel:** a shift in ms added to every echo time: `shift = feel * 0.25 * beatLength` (feel -1 to +1; negative = early [rushin'], positive = late [draggin']) [guess on scale]. Negative values need pre-delay: reserve 100 ms of lookahead in the dry path or shift only the wet to a minimum of 1.5 ms [guess]; the manual compares it to pre-delay / negative pre-delay [S1].
- **Groove:** swing: delay every second echo by `amount * 0.5 * note` (up to a triplet swing of 66 %); shuffle: the opposite direction (every second echo earlier) [guess; the manual only says swing/shuffle, scaled by the rhythm].
- **Accent:** gain on odd repeats `+a`, on even `-a`, up to 6 dB, bipolar [S1: emphasises 1, 3, 5 or 2, 4, 6]. Implementation: a repeat counter carried through the loop (a second, parallel "gate" signal) or approximate with two taps (odd/even) [guess].
- **Prime offsets:** multiply the two channels' times by 1 and 1.0063 and the third echo of Dual by 1.0127, i.e. tiny irregular offsets that stop repeats from aligning [guess; the manual only says repeat timing is "slightly altered to reduce resonance" [S1]].
- **L/R offset:** 0 to 25 ms, default 8 ms [S1].
- **Ping pong:** `ping = t1, pong = t2`; repeats at `t1, t1+t2, 2t1+t2, ...` (manual example [S1]). Implement as two delay lines in a cross-feedback loop (L line output feeds the R line; R line output feeds the L line).
- **Tempo:** read the transport tempo each block, smooth with method 2 (crossfade) of 3.2.

### 3.9 Width, diffusion, ducking

- **Width:** mid/side on the wet: side gain 0 to 2 (past 1 = "beyond the speakers"). Plus the L/R offset. [S1: out-of-phase information past 3 o'clock; the implementation is a guess.]
- **Diffusion** (reverb-like smear): a chain of 4 all-pass filters with delays 5, 7.3, 11.1, 13.7 ms scaled by Size (x 0.3 to x 2), gain 0.5 to 0.7 [guess; standard Schroeder diffuser], modulated 0.3 Hz, ±0.2 ms to avoid metallic ringing [guess]. Two placements: **in the loop** (diffuses more each repeat) or **after** (equal) [S1].
- **Ducking** (not in the plug-in's manual [S1]; our addition): reduce the echo by up to 12 dB while the input is loud, release 200 to 600 ms, so the echo fills the gaps. Detector: peak follower on the input (10 ms attack, release as set) [guess].

### 3.10 What each style family needs (starting values)

| Family | Our name (proposed) | Delay | Saturation | Loop filters | Wobble | Noise | Time change |
|---|---|---|---|---|---|---|---|
| Studio tape | **Reel** | 0.02 to 2.5 s | Tape curve, Warmth 35 % | LC 60 Hz, HC 9 kHz, high decay -0.6 dB/pass | 0.1 % at 0.7 Hz + flutter 0.03 % at 9 Hz | none | glide 150 ms |
| Tape echo (3-head machine) | **Loop** | 70 to 490 ms (3 heads at ratio 1 : 1.9 : 2.8, from the real head times 69-177 / 131-337 / 189-489 ms [S4]) | Tape + tube pre-stage, Warmth 55 % | LC 120 Hz, HC 5.5 kHz, tone mid-scoop 2 dB at 500 Hz | 0.25 % at 0.5 Hz + flutter 0.08 % at 11 Hz | -72 dBFS hiss | glide 600 ms (motor-like) |
| Worn tape | **Worn** | 0.03 to 1.5 s | Tape, Warmth 70 %, asymmetric | LC 150 Hz, HC 3.5 kHz, high decay -1.5 dB/pass | 0.6 % at 0.4 Hz + random walk 0.3 % | -60 dBFS | glide 300 ms; occasional dropouts (optional) |
| Analogue BBD | **Bucket** | 20 to 600 ms | Soft clip at the input, Warmth 40 % | steep HC following time (3.5 kHz at 300 ms, 8 kHz at 50 ms), LC 100 Hz, high decay -1 dB/pass | chorus-like: sine 0.4 to 3 Hz, ±0.3 ms (this is the bucket's clock modulation) | none | glide 80 ms (clock changes pitch) |
| Digital | **Clean** | 1 ms to 4 s | none (Out sat off) | HC 18 kHz, LC 20 Hz, no decay | off (can be turned on) | none | crossfade 40 ms |
| Lo-fi | **Grit** | 0.02 to 2 s | Clip, Warmth 65 % | band-pass 400 Hz to 3 kHz, pre/de-emphasis none | 0.4 % random S/H | -50 dBFS crackle optional | glide 100 ms |
| Space | **Haze** | 0.05 to 2 s | Tape, Warmth 25 % | HC 6 kHz, decay -0.4 dB/pass | 0.15 % | none | glide 200 ms; diffusion in the loop, Size 70 % |

Names are ours, not the plug-in's and not the machines'. The user picks the names and which families go in the first version (pick page).

### 3.11 CPU cost (estimates, [guess] until NB measures)

Per stereo block of 512 frames at 48 kHz, one echo, Loop family with 2x oversampled saturation: two cubic reads (about 20 flops each), two biquads and one 1st-order filter per channel, one 2x half-band oversampler pair, one noise source: about 120 to 180 flops per frame, which is under 2 % of one 3 GHz core. Rhythm mode with 16 taps: 16 cubic reads (320 flops/frame) plus the same filters: about 4 %. Diffusion in the loop adds 4 all-passes (about 20 flops/frame). Budget: **under 5 % of one core in any mode**; this is the pass criterion in section 6.

---

## 4. How Tame Impala uses it

Facts, with sources. The sources say little about exact settings, so settings below are my reading, marked.

- Kevin Parker has said he uses this echo plug-in for vocal delay; he describes its stereo image as "interesting" and one he "can't quite put a finger on", and that the setting is "just the way you want your vocal delay" (interview with the podcast Tape Notes, reported by We Rave You, 11 Sep 2026) [S12]. In the same report: the vocals are left undoubled on one song, with hard-panned whispery layers that "you almost can't hear", "a pop trick" for width and "ASMR texture in either ear" [S12]; spring reverb "on most tracks" [S12].
- A MusicTech guide to the Tame Impala vocal effect (by a producer reproducing it, not by Parker) describes using the same plug-in on words sent to two audio channels, panned hard left and right, each with its own mono delay, a half-note time synced to tempo, **different saturation styles on each side**, and the right side's **Feel moved toward "draggin'"** (behind the grid) [S13]. This is a recipe, not a Parker quote.
- Parker's drums go through tape machines (Revox B77, Ampex ATR-700, TEAC A2340R): "probably half of the drums on the album" [S14], and a TR-707 "driven through a tape machine with reverb on it" [S14]. So the "tape" colour is part of his sound beyond the echo.
- The recipe-style blog posts that say "short, dirty, analogue delays smear transients rather than long trails" are authors' characterisations, not Parker quotes [S15]; a 100 to 130 ms slapback, no feedback, parallel under a dry vocal is another third-party recipe [S16]. I treat both as plausible, not as fact about Parker.
- I found **no** interview in which Parker names his EchoBoy settings (time, feedback, style). The presets below are therefore an interpretation of the sound (wide, warm, behind-the-beat, doubled by a hard-panned pair), built in our own parameters.

### Six starting presets in that spirit (our names, our parameters from section 5)

| Preset (our name) | Mode | Family | Time | Repeats | Warmth | Tone | Drag | Lean | Blend | Spread | Other |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **Behind the beat** | Two (left/right) | Loop (L), Bucket (R) | L 1/2, R 1/2 | 30 % | 45 % / 60 % | -2 | 25 % | R side +15 % behind, L 0 | 28 % | 70 % | Cut low 140 Hz, high 5 kHz |
| **Whisper pair** | Two | Reel / Reel | L 1/8 dotted, R 1/4 | 25 % | 35 % | 0 | 15 % | R +10 % behind | 22 % | 100 % | Smear 20 % (post) |
| **Slap and smear** | One | Bucket | 110 ms | 8 % | 50 % | -3 | 30 % | 0 | 30 % | 40 % | Ducking 40 % |
| **Swim** | One | Worn | 1/4 dotted | 50 % | 60 % | -4 | 55 % | 0 | 32 % | 80 % | Smear 35 % (loop), high decay -1.2 dB |
| **Drum glue** | One | Reel | 1/16 | 20 % | 70 % (Pump type) | 0 | 10 % | 0 | 18 % | 30 % | Cut low 200 Hz, parallel use (send) |
| **Falling away** | Bounce | Haze | L 1/4, R 1/8 | 62 % | 30 % | -2 | 20 % | 0 | 30 % | 100 % | Ducking 60 %, Smear 55 % (loop) |

---

## 5. A proposal for "Echo Tape" (our own layout, look and names)

Same functions, same signal flow (section 2); different surface. The device frame follows docs/devices-display-first.md (lane I's frame: title strip, eye, rail, hover reveal; the display fills the device; the echo device's recommended layout there is the dock, DD1, for narrow effects with few knobs).

### 5.1 Our names

| Their function | Our control name | Our mode / style names |
|---|---|---|
| Echo Time | **Time** (ms or note) | |
| Feedback | **Repeats** | |
| Mix | **Blend** | |
| Saturation (+ Decay/Out sat) | **Warmth** (and in Tweak: Loop heat, Out heat, Warmth type) | types: Tape, Tube, Clip, Pump |
| Wobble (depth, rate, shape) | **Drag** (depth), **Drag rate**, **Drag shape** (tweak) | |
| Low Cut / High Cut | **Cut low / Cut high** | |
| Style | **Machine** (chooser: families) | Reel, Loop, Worn, Bucket, Clean, Grit, Haze (names to be picked by the user) |
| Echo Mode: single | | **One** |
| dual | | **Two** (two lines, left and right) |
| ping pong | | **Bounce** |
| rhythm | | **Pattern** (up to 16 taps) |
| Groove | **Swing** (one dial, both directions: shuffle / swing) | |
| Feel | **Lean** (back / forward) | |
| Width + L/R Offset | **Spread** (+ Offset in tweak) | |
| Accent | **Pulse** (odd/even emphasis) | |
| Prime Numbers | **Unlock** (irregular repeats), a toggle in tweak | |
| Diffusion + Size + Loop/Post | **Smear**, **Smear size**, **Smear place** (loop/after) | |
| Style EQ band decay | **Fade** (how much darker each repeat gets), **Tone** (tilt) | |
| FB Mix / FB Bal | **Cross feed**, **Cross bias** (tweak, Two mode) | |
| Input/Output | **Drive in**, **Level out** | |
| Tempo | **Sync** (Free / Note / Dotted / Triplet) | |
| (new, ours) | **Duck** (echo steps back when you play), **Glide** (time change style), **Age** (hiss), **Kill loop** (button) | |

### 5.2 The display (display-first)

Main display, one picture that works for every mode: **"Echo trail"**. A horizontal time axis (ms or beats). The dry hit is a bar at 0; each repeat is a vertical bar whose height is its level (Repeats and Fade), whose colour warmth shows its brightness (Cut high, Fade, Warmth), and whose sideways shape (a faint smear to the right) shows Smear and Drag. Left/right bars are drawn above and below the axis in Two and Bounce; Pattern mode draws its taps there and they are edited by clicking. The user drags the first bar to set Time, drags the bar's height to set Repeats, drags colour (up/down in the bar) to set Cut high. A small wobble line under the axis shows Drag live. This is our own picture, not the plug-in's knob-and-LCD panel.

### 5.3 Three sketch layouts (picked on the pick page)

- **Sketch 1, "Dock":** display fills the device; one glass dock along the bottom holds Time, Repeats, Blend, Warmth, Drag, Cut low, Cut high; a small Machine chip and mode switch float top left; "More" opens a tray with the rest. Narrow (about 620 px wide device, same as Echo delay today).
- **Sketch 2, "Rail":** display on the left, a glass rail on the right with two columns of knobs (Time, Repeats, Blend, Warmth / Drag, Tone, Cut low, Cut high); tweak tray slides over the display.
- **Sketch 3, "On the picture":** controls sit at the things they shape: Time at the first bar, Repeats at the decay slope, Cut high at the bar colour, Drag at the wobble line, Blend and Level as slim faders at the edge.

### 5.4 Front panel versus tweak panel (my recommendation, the user picks)

- **Front:** Time, Repeats, Blend, Warmth, Drag, Cut low, Cut high, Machine, mode (One, Two, Bounce, Pattern).
- **Tweak:** Swing, Lean, Spread and Offset, Pulse, Smear (+ size, place), Fade, Tone, Cross feed and Cross bias, Drag rate and shape, Warmth type, Loop heat and Out heat, Drive in, Level out, Unlock, Duck, Glide, Age, Sync note type.

### 5.5 What NB should not do

Do not mimic the plug-in's graphics; do not use the plug-in's style, preset, or control names in labels, tooltips, help text, presets, release notes or log lines; do not mention the maker or the artist in the app.

---

## 6. What task NB needs

### 6.1 Processing order (per block)

1. Smooth parameters (one-pole 8 ms; sync times via method 2 crossfade).
2. Input level, input tone (per machine).
3. Sum the input with the feedback return of the previous pass (mono-sum for Bounce and Pattern).
4. Loop saturator (Warmth type, 2x oversampled), pre-emphasis around it for Tape.
5. Write to the delay line.
6. Read with the modulation of Drag (cubic Hermite), Lean, Swing, Unlock, Offset; per mode: One = 2 reads (L/R), Two = 2 independent lines, Bounce = ping/pong cross lines, Pattern = up to 16 taps.
7. Playback filters: Cut low (1st-order HP), Cut high (2nd-order LP, BBD: time-following 4th-order), Tone (tilt), per-repeat Fade shelf.
8. If Smear place = loop: diffuser.
9. Feedback: Repeats gain, DC blocker, soft limiter, Cross feed matrix, Pulse (odd/even), then back to step 3.
10. If Smear place = after: diffuser.
11. Out saturation, Spread (mid/side), Offset, balance, Duck gain.
12. Hiss (Age) before step 3 (so it recirculates), added to the sum only.
13. Level out, Blend, dry/wet mix (dry delayed to match nothing: the dry path is not latency-compensated and the device reports 0 latency, except the Lean pre-delay which is wet-only and bounded at 100 ms; see section 3.8).

### 6.2 Parameter table

Unit "x" = unitless. Smoothing: S = 8 ms one-pole, G = glide per Glide control, X = crossfade, N = none (switch, applied at block edge with 5 ms ramp).

| id | name | range | default | unit | curve | smoothing |
|---|---|---|---|---|---|---|
| mode | Mode | One, Two, Bounce, Pattern | One | enum | | N |
| mach | Machine | Reel, Loop, Worn, Bucket, Clean, Grit, Haze (first version: the user's picks) | Loop | enum | | N (5 ms ramp of the filter set) |
| sync | Sync | Free, Note, Dotted, Triplet | Note | enum | | X |
| time | Time (free) | 1.5 to 3000 | 350 | ms | log | G |
| timeR | Time right (Two, Bounce) | 1.5 to 3000 | 350 | ms | log | G |
| note | Note value | 1/2, 1/4, 1/8, 1/16, 1/32, 1/64 | 1/8 | enum | | X |
| noteR | Note right | same | 1/8 | enum | | X |
| rep | Repeats | 0 to 120 | 35 | % | linear, finer at the low end (x^1.3) | S |
| blend | Blend | 0 to 100 | 25 | % | equal-power | S |
| warm | Warmth | 0 to 100 | 35 | % | linear | S |
| wtype | Warmth type | Tape, Tube, Clip, Pump | Tape | enum | | N |
| lheat | Loop heat | 0 to 100 | 50 | % | linear | S |
| oheat | Out heat | 0 to 100 | 0 | % | linear | S |
| drag | Drag | 0 to 100 | 25 | % | log | S |
| drate | Drag rate | 0.1 to 12 | 0.7 | Hz | log | S |
| dshape | Drag shape | Sine, Triangle, Square, Walk, Hold | Sine | enum | | N |
| dlink | Drag stereo | -100 to 100 (L/R phase) | 0 | % | linear | S |
| lowc | Cut low | 20 to 1000 | 100 | Hz | log | S |
| highc | Cut high | 1000 to 20000 | 6000 | Hz | log | S |
| tone | Tone | -6 to +6 | 0 | dB | linear | S |
| fade | Fade | 0 to 100 | 30 | % | linear | S |
| swing | Swing | -100 (shuffle) to +100 (swing) | 0 | % | linear | S |
| lean | Lean | -100 (forward) to +100 (back) | 0 | % | linear | S |
| spread | Spread | 0 to 200 | 80 | % | linear | S |
| offset | Offset | 0 to 25 | 8 | ms | linear | S |
| pulse | Pulse | -100 to +100 | 0 | % | linear | S |
| unlock | Unlock | off, on | off | switch | | N |
| smear | Smear | 0 to 100 | 0 | % | linear | S |
| ssize | Smear size | 0 to 100 | 50 | % | linear | S |
| splace | Smear place | After, Loop | After | enum | | N |
| xfeed | Cross feed | 0 to 100 | 0 | % | linear | S |
| xbias | Cross bias | -100 to 100 | 0 | % | linear | S |
| duck | Duck | 0 to 100 | 0 | % | linear | S |
| duckr | Duck release | 50 to 1000 | 300 | ms | log | N |
| glide | Glide | 5 to 1500 | 150 | ms | log | N |
| age | Age (hiss) | 0 to 100 | 0 | % | linear | S |
| drive | Drive in | -12 to +18 | 0 | dB | linear | S |
| level | Level out | -24 to +12 | 0 | dB | linear | S |
| pat | Pattern taps | 16 slots: level 0 to 100 %, position in 1/64 steps | 4 taps | | | N |
| patlen | Pattern length | 1 to 8 | 2 | beats | | X |
| patshape | Pattern shape | Flat, Decay, Rise, Swell, Dip, Cluster | Flat | enum | | N |
| kill | Kill loop | trigger | | | | 10 ms fade |

Automation and presets must reach every id. Parameter values 0 must be able to start while a note or echo is sounding (a Repeats knob moved from 0 raises the loop at once; Age from 0 starts hiss).

### 6.3 Knob-glide rule (from the instruments, H20/H21)

Every knob change must reach the sounding signal within one audio block, smoothed by a one-pole of **4 to 10 ms** (use 8 ms; 4 ms for Level out and Blend, 10 ms for Cut low and Cut high), never only the next note or the next echo. The Time and Glide controls use their own glide (3.2). A zero-valued parameter must be able to start live.

### 6.4 Test signals and pass criteria

Tool: the native engine's offline test harness (Linux build), 48 kHz, float; sine-burst and impulse generators; no listening tests needed for these.

1. **Impulse response, Clean, One, Time 100 ms, Repeats 50 %, filters open, Warmth 0:** peaks at 100, 200, 300 ms with levels 0.5, 0.25, 0.125 (error under 0.1 dB); position error under 0.05 ms.
2. **Time accuracy per sync:** at 120 BPM, 1/4 = 500 ms, 1/8 dotted = 375 ms, 1/8 triplet = 166.67 ms: first peak within 1 sample of the calculated position; at 90.37 BPM within 1 sample as well.
3. **Sine burst (1 kHz, 20 ms, -12 dBFS) through each machine, Repeats 50 %:** repeat n has peak level ≤ the previous one in dB minus the expected loss; the second repeat is darker than the first (high shelf Fade) where Fade > 0; total harmonic distortion of repeat 1 below 3 % for Reel and 10 % for Worn/Grit at -12 dBFS, below -80 dB for Clean.
4. **Feedback stability:** continuous pink noise at -18 dBFS for 120 s at Repeats 100 %, 110 % and 120 %, in all four modes and all machines: the output stays below 0 dBFS (soft-clipped, under +1 dBFS true peak), no NaN or Inf, no denormal slowdown (CPU per block not above 2x the normal value), settles to a steady level within 20 s. After "Kill loop" the output falls under -90 dBFS within 100 ms.
5. **Self-oscillation safety:** silence input, Repeats 120 %, Age 100 %: output stays under 0 dBFS; level at 120 s is within 1 dB of the level at 60 s.
6. **Time change without clicks:** sine 440 Hz, Time sweeps 200 to 600 ms in 10 ms (knob jump) with Glide 150 ms: the largest sample-to-sample jump in the output is below 0.1 FS (no click), the pitch deviation follows the glide (reported frequency moves between about 0.67x and 1x and settles). With Sync tempo jump 120 to 90 BPM: crossfade, the largest jump below 0.05 FS, no pitch dive.
7. **Wobble depth:** Drag 100 % on a 1 kHz sine, Reel: the output's pitch deviation between ±1 % and ±2 % with a main rate at 0.7 Hz (measured by a Hilbert instantaneous frequency); at Drag 0 deviation under 0.01 %.
8. **Stereo:** Spread 0 gives a mono echo (side energy under -60 dB); Spread 200 gives side energy above mid energy -6 dB; Offset 8 ms places the right peak 8 ms after the left (within 0.1 ms).
9. **Bounce:** ping 500 ms, pong 250 ms: peaks at 500 (left), 750 (right), 1250 (left), 1500 (right).
10. **Pattern:** taps at 0.25 and 0.5 beat with levels 1.0 and 0.5 at 120 BPM: peaks at 125 and 250 ms with the right ratio.
11. **Knob glide:** step every parameter once while a loop is sounding (Repeats, Warmth, Cut high, Blend, Tone, Spread): no sample-to-sample jump above 0.05 FS; change reaches the output within 1 block.
12. **Determinism:** two exports of the same song in one version are byte-identical (random sources seeded from the project; Age hiss and random walk use a seeded generator).
13. **CPU:** at 48 kHz, 512-frame blocks: under 5 % of one core for every mode and machine; under 1 % for Clean/One.
14. **Automation:** every parameter in the table reaches the DSP through the parameter bus.

### 6.5 What the web engine shows

A plain note: "Echo Tape runs in the native app" with the existing Timeless delay as the working alternative. No Web Audio copy.

### 6.6 Presets for NB

The six starting presets of section 4 (our names). The user can change the names on the pick page.

---

## Sources

- **S1** The plug-in's own user's guide (version 5): https://www.soundtoys.com/wp-content/uploads/EchoBoy-Manual.pdf (controls, modes, Style Editor, Wobble, saturation types, Prime Numbers, Groove, Feel; list of modelled machines)
- **S2** The same guide, also at https://www.synthmanuals.com/manuals/soundtoys/echoboy/users_guide/echoboy-manual.pdf and the Jr. guide https://store.soundtoys.com/wp-content/uploads/EchoBoyJr-Manual.pdf
- **S3** Sound On Sound review: https://www.soundonsound.com/reviews/sound-toys-echoboy
- **S4** UA/Roland RE-201 Space Echo manual: https://help.uaudio.com/hc/en-us/articles/33538271334164-Roland-RE-201-Space-Echo-Manual (head times 69-177, 131-337, 189-489 ms; Intensity self-oscillation; tape speed change on Repeat Rate; Bass/Treble on the echo only)
- **S5** Downing and Terjesen, "Real-time digital modeling of the Roland Space Echo" (University of Rochester, ECE 472, 2016): https://hajim.rochester.edu/ece/sites/zduan/teaching/ece472/projects/2016/Downing_Terjesen_paper.pdf (wow 0.1-10 Hz, flutter 10-100 Hz, 1 Hz drift, delay ballistics 1.89 s and 1.07 s, erf saturation, Chebyshev band-pass, all-pass interpolation)
- **S6** BOSS article "Space Echo sounds and how to use them": https://articles.boss.info/space-echo-sounds-and-how-to-use-them/ ; MusicRadar "The FX files: Roland Space Echo": https://www.musicradar.com/news/the-fx-files-roland-space-echo ; Wikipedia, Roland Space Echo: https://en.wikipedia.org/wiki/Roland_Space_Echo
- **S7** "Differentiable tape model" paper (wow and flutter measurement, spacing, thickness and gap losses, hysteresis, hiss): https://arxiv.org/pdf/2305.16862v1.pdf
- **S8** ChowTape manual (wow, flutter, spacing, thickness, gap, drive, saturation, bias): https://ccrma.stanford.edu/~jatin/chowdsp/Products/ChowTapeManual.pdf ; paper https://dafx.de/paper-archive/details/Z5Ow_E5YHVxvndTAyeEuzA
- **S9** Guitar World, "Classic gear: Boss DM-2": https://www.guitarworld.com/features/classic-gear-boss-dm-2 (about 20-300 ms on the reissue, darker repeats, auto-oscillation); Wikipedia, Delay (audio effect): https://en.wikipedia.org/wiki/Delay_(audio_effect) (tape and BBD history, limiters on runaway, "receding" echoes)
- **S10** Raffel and Smith, "Practical modeling of bucket-brigade device circuits", DAFx 2010: https://dafx.de/paper-archive/details/JhVfAOFXD1lAtctkMTUODg ; https://colinraffel.com/software/bbdmodeling (BBD with low-pass filters and compander; the paper's PDF was not fetched, so filter orders and clock details are **not** taken from it)
- **S11** DAFx paper "A combined model for a bucket brigade device and its input and output filters": https://dafx.de/paper-archive/details/KbFTgvcTMmHQ2bHZvOUekw (listed, not read)
- **S12** We Rave You, "Seven production lessons from Kevin Parker on how Tame Impala made 'Deadbeat'" (Sept 2026; reports a Tape Notes interview): https://weraveyou.com/2026/09/kevin-parker-tame-impala-deadbeat-production-insights/
- **S13** MusicTech, "Learn how to create vocal effects like Tame Impala": https://musictech.com/guides/essential-guide/learn-how-to-create-vocal-effects-like-tame-impala/
- **S14** Sound On Sound, "Tame Impala: The psychedelic world of Kevin Parker" (Tom Doyle, July 2020), page 2: https://www.soundonsound.com/node/4921408?page=2
- **S15** Internet Tattoo, "The Tame Impala sound: all the plugins you need": https://www.internettattoo.com/blog/tame-impala-vst-plugins-guide-tutorial (author's characterisation, flagged as such)
- **S16** Nico Essig, "Tame Impala vocal chain and effects": https://www.nico-essig.com/post/tame-impala-vocal-chain-effects (third-party recipe)

Not obtainable: the gearspace thread on the vocal effect (the site blocks fetching); the full DAFx BBD paper PDF. If NB wants BBD clock and companding detail, it should read https://dafx.de/paper-archive/details/JhVfAOFXD1lAtctkMTUODg (PDF link on that page).
