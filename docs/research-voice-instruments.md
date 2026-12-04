# Voice instruments: research and design (task VX, lane V, 4 December 2026)

Two new instruments driven by the microphone, asked by the user on 4 Dec, 05:07 Brussels: a **voice synth** (hum or sing, hear a synth live, with a built-in pitch correction that keeps it in key) and a **beatbox kit** (beatbox kicks, snares, hats and more, all at once). This builds on `docs/voice-to-notes-research.md` (task FT-F41, Sing to notes, v0.589) and does not repeat it.

Working names in the app: **Sing Synth** and **Mouth Kit** (our own names; prefix `vx`).

## Summary

- **Pitch tracking stays classic (YIN family) for the live path.** Any detector needs about two periods of the lowest pitch (about 20 ms at 100 Hz), so the voice range sets the floor of the delay. The small neural trackers are accurate but use long windows (SwiftF0: 64 ms) or a GPU-sized model (FCPE: 10.6 M parameters, CREPE: 22 M), so none fits a live 20 to 40 ms budget. The F41 worklet `al-vc` (decimated YIN, 5 ms hop) is reused, with a shorter hop, parabolic refinement, a continuous pitch output and an octave guard.
- **The correction works like the known real-time tuners**, in our own words: snap to the nearest allowed note of a key and scale, a **retune speed** in ms (0 = hard robotic snap, 10 to 50 = natural), a **humanize** that slows the retune on the sustained part of long notes, a **strength** (how far toward the note) and a **vibrato** amount that keeps, shrinks or exaggerates the singer's own vibrato. These are the controls Auto-Tune, Waves Tune Real-Time and MAutoPitch expose.
- **The synth follows the corrected pitch curve, not only note numbers**, so slides and vibrato stay alive; loudness drives the amplitude and the filter, brightness drives the cutoff, breath drives the noise. Rolling bass at 140 to 150 BPM cannot be hummed note by note, so the rolling bass preset gates the held pitch on the 16th grid (as the Psy Bass does).
- **Live delay**: players accept roughly 10 to 40 ms; the voice synth reaches about 25 to 35 ms in Fast, 40 to 50 ms in Balanced, 70 ms in Steady, plus the audio buffer.
- **Beatbox**: a fast percussive onset detector (energy rise plus high-frequency content), then a **k-nearest-neighbour** classifier over short-time features of the first 12 to 30 ms, **trained by the user** (8 hits per sound). Classifying about 20 ms after the onset is markedly better than at 0 ms, and listeners still rate a drum delayed by 12 ms (909-style) to 35 ms (breakbeat) as good, so the kit **plays the sound at a fixed decision point** (12, 20 or 30 ms by the latency mode) and **back-dates the written MIDI** to the onset. No provisional sound.
- **Classes**: kick, snare, closed hat, open hat by default (what amateur beatboxers produce reliably, and Dubler 2 reviewers found 4 to 5 sounds the sweet spot); clap, rim and tom as extra pads that work once taught. Crash is left out (no separable mouth sound in the sources).
- **Native (421Brain)**: the synth, the correction and the drum kit run in 421Brain. The engine already opens the input device (`inputCmd`, input monitoring, alengine 0.17), so the trackers can move into the engine once it hands input blocks to an instrument; until then the page's worklet tracks and sends a small stream of pitch and level frames to 421Brain (NB needs, below).

## 1. Voice synth: findings

### 1.1 Pitch trackers and their delay
- **Two periods is the floor.** On the JUCE forum the consensus is that a detector needs about two periods of the lowest detectable frequency: "roughly 20 ms for 100 Hz, 2 ms for 1000 Hz"; YIN's delay is two periods of the minimum frequency; McLeod's MPM "outperforms YIN a bit, especially if you need low latency", though others find them close and differing mostly in peak picking. https://forum.juce.com/t/lowest-latency-real-time-pitch-detection/51741
- **pYIN** (probabilistic YIN) smooths with a hidden Markov model after the frame results are collected; Essentia's streaming version uses a 2048-sample frame (about 46 ms) and a 256 hop and hands the frames to a separate HMM step. The HMM wants future frames, so it suits recorded audio better than live monitoring. https://essentia.upf.edu/reference/streaming_PitchYinProbabilistic.html
- **SwiftF0** (2025): 95,842 parameters, 42 times faster than CREPE on CPU, best accuracy in noise (91.8 % vs CREPE 79.0 %, pYIN 80.0 %) and the best octave accuracy (93.5 % in noise), but it reads a 1024-sample window at 16 kHz (64 ms) with a 16 ms hop. https://arxiv.org/html/2508.18440v1
- **FCPE** (2025): 10.64 M parameters, real-time factor 0.0062 on a desktop GPU, close to RMVPE (90 M) and far ahead of CREPE in strong noise; the paper does not report latency or say whether it can stream. https://arxiv.org/html/2509.15140v1
- **CREPE** (22 M parameters) and **RMVPE** (90 M) are offline-grade models (figures from the two papers above).
- Not read: the McLeod and Wyvill MPM paper itself and the SWIPE paper (only cited through the forum and the SwiftF0 and SWIPE-kernel papers); the claims above rest on the sources linked.

**What it means here**: the live path keeps a YIN-family tracker in the worklet. A neural tracker (SwiftF0 is small enough) is an option later for **cleaning the recorded MIDI after a take**, where 64 ms windows do no harm.

### 1.2 Voiced, unvoiced and note starts
- F41 already gates on YIN's aperiodicity, a level gate (with a room-noise calibration) and a level dip-and-rise for repeated notes. Imitone's review notes that hummed notes slide more and that starting notes with a consonant ("Da", "Ma") makes them easier to detect, which is worth a hint line in the device. https://ask.audio/articles/review-imitone---mind-to-melody-software
- Auto-Tune's **Tracking** control trades "relaxed" (better for noisy or breathy input) against "choosier" (fewer clicks), default 50: the same trade as our aperiodicity threshold, so it becomes one knob (Tracking, 0 to 100). https://media.uaudio.com/support/manuals/dd/Auto-Tune%20Realtime%20Advanced%20Manual.pdf

### 1.3 How the real-time tuners snap to a scale
- **Auto-Tune (Realtime Advanced manual)**: Retune Speed in ms, "a zero setting will cause immediate changes", 10 to 50 ms typical for natural correction; **Humanize** applies a slower retune only to the sustained part of longer notes; **Flex-Tune** shrinks the correction zone around each scale note so expressive deviations pass; **Natural Vibrato** raises or lowers the existing vibrato (bipolar); Input Type (soprano, alto/tenor, low male, instrument) sets the tracking range; Target Notes via MIDI. https://media.uaudio.com/support/manuals/dd/Auto-Tune%20Realtime%20Advanced%20Manual.pdf
- **Antares on retune speed**: 0 to 10 ms robotic, 10 to 20 ms fast passages, 20 to 50 ms natural, 40 to 80 ms expressive; the pitch goes to the nearest note of the chosen scale, custom scales allowed. https://www.antarestech.com/blog/the-science-behind-auto-tune
- **Waves Tune Real-Time** (Sound On Sound): measured latency 0 to 4 ms depending on the note; Speed sets how fast correction applies at a note start (40 to 60 ms fairly aggressive, 0 = the robotic effect); **Note Transition** sets how fast correction moves between notes in a legato phrase; Cents and Time tolerate drift before correcting; vibrato can be reduced or exaggerated but not added; each key can be legal, illegal or bypass, grouped across octaves; Correction below 100 % keeps it natural. https://www.soundonsound.com/reviews/waves-tune-real-time
- **MAutoPitch**: Speed, Depth, Detune and Base; scales chromatic, major, minor, pentatonic. **Little AlterBoy**: Quantize to the nearest semitone and a Robot mode locked to one note, with a formant dial. https://www.soundonsound.com/reviews/creative-pitch-correction-plug-ins?amp
- **Graillon 3**: three pitch engines (fastest correction, a natural one about seven times slower), **Snap Min** keeps some natural timbre and vibrato. https://musictech.com/news/gear/auburn-sounds-graillon-3/
- **iZotope VocalSynth 2**: an Auto mode keeps vocals in key in real time; a MIDI mode lets played notes set the pitch; modules Biovox, Vocoder, Compuvox, Talkbox, Polyvox. https://www.izotope.com/en/products/vocalsynth/features
- Not read: Melodyne and Antares Harmony Engine pages (both offline or harmony-generation tools; nothing from them is used); Samplab's features page redirected elsewhere; Jamahook matches samples from a library and is not a voice-to-synth tool. https://sourceforge.net/app/jamahook/web-app/

### 1.4 Voice-to-synth tools
- **Dubler 2** (Sound On Sound): monophonic pitch with key or scale lock and a key suggestion, a **Stickiness** slider that smooths note changes, pitch bend 1 to 12 semitones and **Intellibend** (holds the note until you bend away on purpose), chords on another channel; three vowel trackers (aaa, ooo, eee) and an envelope tracker as controllers, which the reviewer mapped to filter cutoff and resonance; pitch has "a hint more latency" than the beatbox triggers. Criticism: hearing yourself is hard, closed headphones make it worse; the reviewer wanted some voice in the monitor mix. https://www.soundonsound.com/reviews/vochlea-dubler-2
- **Dubler 2** (MusicTech): lower stickiness is more agile but a wavering voice flits between notes and makes extra MIDI; pitch works best with a skilled singer, drums are "first-class". https://musictech.net/reviews/software-instruments/vochlea-dubler-2-review/
- **Imitone**: 6.6 ms measured latency in its own app, a pitch line showing bends and legato, Pitch Glide within a scale, a tone stabiliser. https://ask.audio/articles/review-imitone---mind-to-melody-software
- **Voice timbre to synth parameters**: Stowell's thesis maps voice timbre features to synth controls in real time with machine learning; Fasciani and Wyse (NIME 2012) tune the mapping automatically from vocal examples. Our mapping stays explicit (each source has an amount knob), which is easier to understand. https://qmro.qmul.ac.uk/xmlui/handle/123456789/412 , https://nime.org/proc/nime2012_fasciani/

### 1.5 What players accept as delay
- A 2024 study of just-noticeable audio latency (37 non-professional musicians) found a mean JND of 48.8 ms from zero base latency (range 10 to 129 ms), and summarises earlier work: musicians can notice about 10 ms in some cases (Finney 1997, Freed et al. 1997); Lester and Boley found accepted monitoring latency from 1.4 to 42 ms depending on instrument and monitoring; Lago and Kon: up to 30 ms common and acceptable; percussionists rate 0 and 10 ms alike. https://epub.uni-regensburg.de/59003/1/JND_Audio_Latency.pdf
- An informal test by High Fidelity: under about 10 ms one-way players could not tell; around 20 ms was "highly undesirable" for their trained players. https://www.highfidelity.com/blog/how-much-latency-can-live-musicians-tolerate-da8e2ebe587a
- Not read: the QMUL action-sound latency paper by Jack et al. (the page returned no readable text; its result is quoted only through the Regensburg summary above).

**Budget chosen**: Fast about 25 to 35 ms (analysis 15 to 20 ms + one confirm hop), Balanced about 40 to 50 ms, Steady about 70 ms, each plus the output buffer (a 128-sample buffer adds about 3 ms at 48 kHz). The device shows the measured total.

### 1.6 What fits a psytrance and EDM producer
- Psytrance sound design leans on resonant filters with envelopes, saws with unison, acid lines, ping-pong delays at dotted 1/8 or 1/4, and filter movement over a build; monotone 16th sequences with pitch jumps. https://www.bonedo.de/artikel/psytrance-produzieren-2-synths-melodien-und-sounddesign
- The user writes in a dark full-on, Electric Universe style: leads in Phrygian, Phrygian dominant and harmonic minor, so these scales are in the key list next to major and minor; the octave shift reaches -2 for basses and +2 for screams.

## 2. Beatbox kit: findings

### 2.1 Onsets
- **Online onset detection** (Böck, Krebs, Schedl, ISMIR 2012): a log-filtered spectral flux reaches 80.3 % F-measure online, close to a neural detector (81.7 %), with a 23 ms window and 10 ms hop, and online methods are only about 0.25 % worse than offline ones. https://archives.ismir.net/ismir2012/paper/000049.pdf
- **Hard real-time onsets of percussive sounds** (Turchet): the High Frequency Content function gave the best detection on unpitched percussion; a spectral detector needs at least 5.8 ms after the peak (256-sample window); a time-domain detector finds the physical onset more exactly and corrects the time in about half of the hits. https://iris.unitn.it/retrieve/e3835195-2e2d-72ef-e053-3705fe0ad821/HARD%20REAL-TIME%20ONSET%20DETECTION%20OF%20PERCUSSIVE%20SOUNDS.pdf
- **AVP dataset baseline**: HFC and complex-domain onsets reach F1 0.94 and 0.95 on amateur vocal percussion with an 11 ms frame, better than CNN and RNN detectors (0.89) and 27 to 38 times faster. https://ar5iv.labs.arxiv.org/html/2009.11737

### 2.2 Features and classifiers
- **ISMIR 2005, Sinyor et al.**: 5 classes (kick, open hat, closed hat, p-snare, k-snare), 1,192 hits, 24 features on 11.6 ms frames (centroid, rolloff, flux, compactness, RMS, zero crossings); AdaBoost trees 95.6 % (98.2 % on 3 classes), 1-NN with selected features 94.6 %. https://archives.ismir.net/ismir2005/paper/000126.pdf
- **AVP dataset** (Delgado et al. 2019): 28 amateur participants, 9,780 utterances, 4 classes (kick, snare, closed hat, open hat), one laptop microphone. https://ar5iv.labs.arxiv.org/html/2009.11737 ; dataset https://zenodo.org/records/3250230/latest
- **QMUL AES151** (Delgado, Saitis, Sandler 2021): the most robust mouth sounds for live transcription are /p/, /k/, /t/, /ts/, /tS/; 38 features (13 MFCCs, 8 band energies, roll-offs, spectral moments, flatness, RMS, zero crossings); k-NN is best for most frame types, about 84 % on amateurs; they take 35 ms as the perceptual delay limit. https://comma.eecs.qmul.ac.uk/assets/pdf/Alejandro_AES151.pdf
- **arXiv 2110.09223** (query by vocal percussion): per-user training with about 25 examples per class; on improvised beatboxing CNN 82.2 %, random forest 78.3 %, MLP 76.9 %; centroid and the first and third MFCC are the most useful features. https://ar5iv.labs.arxiv.org/html/2110.09223
- **arXiv 2204.04646**: small CNN embeddings plus k-NN beat an MFCC baseline (0.899 vs 0.840 per participant); best frame 46 ms, hop 12 ms. https://ar5iv.labs.arxiv.org/html/2204.04646
- **BaDumTss** (PAKDD 2022): a multi-task beatbox transcription model and a beatbox sample set (MIT licence on Hugging Face). https://huggingface.co/datasets/maxardito/beatbox
- Not read: the NIME 2015 paper (the PDF came back as unreadable binary). https://zenodo.org/records/1179112/files/nime2015_147.pdf

### 2.3 The delay trade-off
- **Stowell and Plumbley, delayed decision-making** (thesis chapter 4; JNMR 2010): 23 ms frames; a Naive Bayes classifier is poor at the onset and peaks at about 2 frames (about 23 ms) after it (75 %); stacking more frames adds little. In a listening test a 909 kit stayed good to excellent only at 12 ms of delay, a breakbeat kit up to 35 ms; a kit with instant attacks was poor at every delay. https://theses.eurasip.org/wp-content/uploads/stowell-dan-making-music-through-real-time-voice-timbre-analysis-machine-learning-and-timbral-control.pdf
- **Dubler 2 drums**: up to 12 examples per sound, up to 8 pads per profile, 4 pads reliable, more pads make false triggers; MusicTech's sweet spot was 5 triggers and found mistriggering above 3 beatboxed sounds. https://www.soundonsound.com/reviews/vochlea-dubler-2 , https://musictech.net/reviews/software-instruments/vochlea-dubler-2-review/
- **Ableton Live** Convert Drums to MIDI finds kick, snare and hi-hat only, offline, and names beatboxing as a use. https://www.ableton.com/en/live-manual/12/converting-audio-to-midi/

## 3. The design chosen

### 3.1 Sing Synth (preset key `vxsyn`)
- **Input**: the input device and channel of Settings > Audio (`inCons`, `UI.inDev`, `UI.inCh`), with a channel chooser on the device (1, 2, mono sum). Never plays the raw voice. A one-time headphones notice (stored in `UI`).
- **Tracker** (worklet `al-vxs`, sharing `vxCore` with `al-vc`): decimated YIN as F41 with a 2.5 ms hop in Fast, parabolic refinement, Range (low 70 to 400, mid 90 to 700, high 140 to 1100 Hz: the window is two periods of the lowest), Tracking knob (aperiodicity threshold), level gate with room calibration. Outputs every hop: raw pitch (MIDI float), voiced flag, level dB, brightness (high-frequency share), breath (aperiodicity while voiced).
- **Correction** (in the instrument, page and 421Brain alike): key = project key or chosen key and scale (chromatic, major, minor, Phrygian, Phrygian dominant, harmonic minor, Dorian, pentatonic minor); the target note is chosen on a lowpassed pitch (about 4 Hz) with a hysteresis of 0.2 semitones, octave jumps must hold twice as long; Strength 0 to 100 % (how far toward the note), Retune 0 to 200 ms (one-pole glide of the correction), Humanize 0 to 100 % (slower retune after 150 ms on one note), Vibrato -100 to +100 % (the fast part of the pitch, above about 4 Hz, scaled and added back), Transition (time between notes), Octave -2 to +2, Range clamp (lowest and highest note). Strength 100 % and Retune 0 = hard robotic snap.
- **Synth**: two oscillators (saw, square, sine, triangle, and wavetable positions from the shared kit when lane L's tables are reachable), sub (-1 oct sine or square), noise, unison 1 to 7 with detune, a 24 dB filter (low, band, high) with envelope and drive, amp envelope, glide, optional delay and reverb sends (1/8 dotted ping-pong default), legato or retrigger on new notes, and a 16th Gate (off, 1/16, 1/16 offbeat rolling pattern) synced to the tempo.
- **Voice controls** (each with an amount): Loudness to Volume, Loudness to Filter, Brightness to Cutoff, Breath to Noise.
- **Latency mode**: Fast, Balanced, Steady (hop, confirm frames and smoothing), with the measured total shown.
- **Presets**: Init, Psy lead, Acid line, Rolling bass (octave -2, 1/16 offbeat gate), Pad, Pluck, Screech.
- **Display** (display-first, rail open: more than eight controls and pages): the sung pitch line (thin) and the corrected line (bright) scrolling over a keyboard strip at the left with the scale's notes marked; the current note name and cents; a level meter; drawn only while the input runs.
- **Record**: when the track is armed and the transport records, the corrected notes are written as MIDI notes into a clip on the track (back-dated by the analysis delay, one undo step per take), reusing F41's note tracker.

### 3.2 Mouth Kit (preset key `vxkit`)
- **Input** as above.
- **Onset** (worklet `al-vxk`): time-domain energy rise (2.5 ms frames, a 9 dB rise over 7.5 ms) confirmed by high-frequency content, a re-trigger guard of 50 ms and a level gate with room calibration; the onset time is kept to back-date the MIDI.
- **Features** over the window from the onset to the decision point: log energies in 8 bands, centroid, roll-off, flatness, zero crossings, the low/high energy ratio, 8 cepstral coefficients; z-scored with the taught examples.
- **Classifier**: k-nearest neighbours (k = 3) over the user's taught hits (8 per sound, up to 12), with built-in starting examples for the four default sounds until taught; **confidence** = how much closer the best class is than the second; below a confidence floor the hit plays the most likely sound at lower velocity.
- **Decision point** by latency mode: Fast 12 ms, Balanced 20 ms, Accurate 30 ms after the onset. The sound plays at the decision point; the written MIDI is back-dated to the onset. Open versus closed hat: decided at the decision point; in the recorded take the class may be corrected after 80 ms from the hit's decay.
- **Classes**: kick, snare, closed hat, open hat; clap, rim, tom appear as pads that trigger once taught. Teach mode: pick a pad, make the sound 8 times, done; reset per pad or all. Saved per user in the user settings (`UI.vxk`), reused in every project.
- **Velocity**: peak level in the first 10 ms, mapped between the softest and loudest taught hit.
- **Sounds**: its own drum kit (the shared kit DSP, the Drum kit's engine) with kits Psytrance, Techno, 808, Acoustic-ish; per pad Tune, Decay, Level. Or **Play another drum track**: the hits go as notes to a chosen drum track instead.
- **Display**: the pads (kick, snare, closed hat, open hat, clap, rim, tom) light on a hit with the confidence as a ring, a small input meter, Teach and Reset.
- **Record**: hits written as MIDI pad notes into a clip (one undo step per take); with Play another drum track, into the target track's clip.

### 3.3 421Brain
- New native instruments `native/instruments/vx_synth.cpp` (synth, correction, gate) and `vx_kit.cpp` (the kit, reusing `drumkit.cpp`'s voices where possible), registered under `vxsyn` and `vxkit`.
- The trackers stay in the page's worklet for the first release: the page sends pitch and level frames (about 200 per second, a few bytes each) to 421Brain as control messages; 421Brain plays the synth and the kit. Cost: the message hop adds a few ms of jitter.
- Built in VX-5 (v0.626): frames go as live controllers (cc 102 pitch as MIDI/128, cc 103 loudness/brightness/breath packed in three bytes, cc 104 stop), every 2.5 ms; Mouth Kit hits as live notes.
- Later, when 421Brain hands input blocks to instruments (it already opens the input device for recording and monitoring), the trackers move into C++ (`native/instruments/vx_track.h`) and the page stream is dropped.
- NB needs (later step): an instrument hook to receive the input block of a chosen channel (`wantsInput`), and a message route for the page's pitch and level frames to a track's instrument until then.

## 4. Left out, and why
- **Neural pitch trackers live** (SwiftF0, FCPE, CREPE, RMVPE): windows or model sizes too large for a 20 to 40 ms live path; SwiftF0 is a candidate for cleaning recorded takes later.
- **pYIN's HMM smoothing live**: needs future frames; our hysteresis and octave guard do the same job causally.
- **Vowel trackers** (aaa, ooo, eee to controllers, as Dubler 2): a later step; brightness covers most of the filter use now.
- **Chords and harmonies** from the voice synth: F41's Sing to notes has chords; the voice synth stays monophonic (a lead and bass instrument).
- **Playing the corrected voice itself** (an Auto-Tune effect): the user asked for a synth, and the rule is never to play the raw voice.
- **Crash class and overlapping hits** (kick and hat at once): no separable mouth sound in the sources and the classifiers are trained on single hits; a taught combined sound can stand in for a pad later.
- **A provisional sound corrected later**: two sounds for one hit are worse than a 12 to 20 ms delay, which the listening test accepts for dance kits.
- **Per-project training**: the user asked for per-user training reused in every project.
