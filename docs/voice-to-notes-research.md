# Sing to notes: research (4 December 2026, task FT-F41)

What was looked at and what Fortuan 4:2:1 took from it.

- **Essentia Pitch2Midi** (pitch and voiced flag in, note on and off out): a vote over a short buffer, then guard times before an event is sent: about 30 ms to accept a note change, 75 ms for an onset, 200 ms for an offset; events carry a time compensation to back-date them. Taken: onset check, shorter change check, release hold (default 80 ms, 30 to 300 ms), and back-dating by the analysis delay. https://essentia.upf.edu/reference/std_Pitch2Midi.html
- **Vochlea Dubler 2** (MusicRadar review): key snapping with a key finder, chord mode, beatbox sounds that trigger samples (you teach it your sounds), vowels to controllers, a clean/raw switch, "very sensitive and takes practice". Taken: stay in key (project key or chosen key), chords from the sung root, beatbox drums with a teach step. Vowels to controllers is left for later. https://www.musicradar.com/reviews/vochlea-dubler-2
- **Ableton Live** (Convert Melody to MIDI) and **Melodyne**: offline tools that need a finished recording; the live path here is what they lack. The app's Voice editor already holds a YIN pitch finder (de Cheveigne and Kawahara 2002), so that same code is reused live in a worklet (5 ms hop, 4x lower rate copy).
- **Beatbox classification papers** (QMUL AES151, NIME 2015, ISMIR 2005 and arXiv 2110.09223 turned up in the search; the PDFs could not be read here): short-time features at the onset (zero-crossing rate, spectral centroid, band energies) separate kick, snare and hi-hat well, and per-user examples beat fixed thresholds. Taken: three features averaged over the first 15 ms after an onset (zero crossings per sample, high-frequency share of the energy, low-pass share), nearest sound of three, with "Teach kick/snare/hat" (four hits each) replacing the standard sounds.
- **McLeod** (pitch thesis) and the DAFx 2014 very low latency pitch paper: any detector needs about two periods of the lowest pitch, so the voice range setting (low, middle, high) trades octave safety against delay.

## How it works here
- Worklet `al-vc`: decimated YIN every 5 ms, plus level, zero crossings, high-frequency and low-pass shares; it posts them with the analysis delay.
- Note tracker (page): steady pitch for the response time starts a note (fast 20, balanced 40, steady 70 ms), a changed pitch must hold 20 to 50 ms (double for octave jumps), a pause for the release hold ends it, a level dip of 8 dB followed by a rise of 7 dB writes a repeated note; hysteresis stops vibrato from flipping notes; notes are back-dated by the delay and quantized if asked.
- Monitoring: the track's own instrument plays the note at once (headphones advised; the voice itself is never played back).
- Recording: notes are written into the open clip while the transport runs (count-in and metronome as set), the growing note shows in the roll, one undo step per take.
- Typical delay between voice and sound: the analysis window (about 20 to 30 ms) plus the response time plus the audio output latency, so roughly 60 to 100 ms on balanced; "Fast" is lower and flickers more.
