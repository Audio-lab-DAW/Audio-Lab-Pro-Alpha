#!/usr/bin/env python3
"""fx_check (task NB, 29 Nov): 'does it work' checks (streamline N5) of the effects written fresh on the shared toolkit:
the Low-pass filter, the Echo delay, the Ducker (its trigger track through the bus graph's key input) and the Utility
(also as the track's own trim, width and phase). Rendered by albus; no references to match. Checks: sound comes out,
the main knobs act as named, nothing is NaN or runs away, faster than real time.
  python3 tools/native-lab/fx_check.py build/albus [outdir]
"""
import json, math, os, struct, subprocess, sys

ALBUS = sys.argv[1] if len(sys.argv) > 1 else 'build/albus'
OUT = os.path.abspath(sys.argv[2] if len(sys.argv) > 2 else 'out/fx')   # task NB: absolute, songs name their clips by full path
os.makedirs(OUT, exist_ok=True)
SR = 48000

def wav_write(path, L, R=None):
    R = L if R is None else R
    n = len(L); data = struct.pack('<%df' % (2 * n), *[v for p in zip(L, R) for v in p])
    hdr = b'RIFF' + struct.pack('<I', 36 + len(data)) + b'WAVEfmt ' + struct.pack('<IHHIIHH', 16, 3, 2, SR, SR * 8, 8, 32) + b'data' + struct.pack('<I', len(data))
    open(path, 'wb').write(hdr + data)

def wav_read(path):
    d = open(path, 'rb').read(); i = 12
    while i < len(d):
        cid, sz = d[i:i + 4], struct.unpack('<I', d[i + 4:i + 8])[0]
        if cid == b'data':
            x = struct.unpack('<%df' % (sz // 4), d[i + 8:i + 8 + sz]); return list(x[0::2]), list(x[1::2])
        i += 8 + sz + (sz & 1)
    return [], []

def sine(hz, secs, a=0.5): return [a * math.sin(2 * math.pi * hz * i / SR) for i in range(int(secs * SR))]
def rms(x, a=0, b=None):
    s = x[a:b]; return math.sqrt(sum(v * v for v in s) / max(1, len(s)))
def db(v): return 20 * math.log10(max(v, 1e-12))

checks = []
def check(name, ok, value): checks.append({"check": name, "ok": bool(ok), "value": round(value, 4) if isinstance(value, float) else value})

n_render = [0]
def render(nodes, frames, inputs=None, bpm=120, master_fx=None):
    n_render[0] += 1; name = 'scene%d' % n_render[0]
    sc = {"sr": SR, "quantum": 128, "bpm": bpm, "frames": frames, "master": 1, "masterFx": master_fx or [], "nodes": nodes,
          "inputs": inputs or {"@master": [{"from": n["id"]} for n in nodes]}}
    p = os.path.join(OUT, name + '.json'); w = os.path.join(OUT, name + '.wav')
    json.dump(sc, open(p, 'w'))
    r = subprocess.run([ALBUS, p, w], capture_output=True, text=True)
    if r.returncode: raise SystemExit('albus failed on %s: %s' % (name, r.stderr))
    L, R = wav_read(w); info = json.loads(r.stdout)
    fin = all(math.isfinite(v) for v in L + R)
    if not fin: check(name + '_finite', False, 0)
    return L, R, info

def track(i, src, fx, **kw):
    d = {"id": i, "kind": "audio", "in": src, "vol": 1, "pan": 0, "fx": fx}; d.update(kw); return d

# test signals
wav_write(os.path.join(OUT, 'sin100.wav'), sine(100, 1)); wav_write(os.path.join(OUT, 'sin8k.wav'), sine(8000, 1))
imp = [0.0] * (SR * 2)
for i in range(480): imp[i] = 0.8 * math.sin(2 * math.pi * 1000 * i / SR)   # a 10 ms burst
wav_write(os.path.join(OUT, "imp.wav"), imp)
loud = [0.9 * math.sin(2 * math.pi * 220 * i / SR) for i in range(SR)] + [0.0] * (SR * 9); wav_write(os.path.join(OUT, 'loud.wav'), loud)
pad = sine(300, 2, 0.3); wav_write(os.path.join(OUT, 'pad.wav'), pad)
kick = [0.0] * (SR * 2)
for b in range(4):                                   # four hits, 0.5 s apart, 60 ms long
    for i in range(int(0.06 * SR)): kick[b * SR // 2 + i] = 0.9 * math.sin(2 * math.pi * 60 * i / SR) * math.exp(-i / (0.02 * SR))
wav_write(os.path.join(OUT, 'kick.wav'), kick)
st_l = sine(440, 1, 0.4); st_r = sine(660, 1, 0.4); wav_write(os.path.join(OUT, 'stereo.wav'), st_l, st_r)

# ---- Low-pass filter ----
F = lambda fr, q=1: [{"type": "filter", "p": {"freq": fr, "q": q}}]
L, _, info = render([track("a", "sin100.wav", F(1000))], SR)
check("filter_passes_100Hz_dB", abs(db(rms(L, SR // 4)) - db(rms(sine(100, 1), SR // 4))) < 1, db(rms(L, SR // 4)) - db(rms(sine(100, 1), SR // 4)))
L, _, _ = render([track("a", "sin8k.wav", F(1000))], SR)
check("filter_cuts_8kHz_at_1kHz_dB", db(rms(L, SR // 4)) - db(rms(sine(8000, 1), SR // 4)) < -30, db(rms(L, SR // 4)) - db(rms(sine(8000, 1), SR // 4)))
L2, _, _ = render([track("a", "sin8k.wav", F(16000))], SR)
check("filter_freq_knob_opens_8kHz_dB", abs(db(rms(L2, SR // 4)) - db(rms(sine(8000, 1), SR // 4))) < 1.5, db(rms(L2, SR // 4)) - db(rms(sine(8000, 1), SR // 4)))
wav_write(os.path.join(OUT, 'sin1k.wav'), sine(1000, 1))
La, _, _ = render([track("a", "sin1k.wav", F(1000, 0))], SR); Lb, _, _ = render([track("a", "sin1k.wav", F(1000, 12))], SR)
check("filter_q_knob_raises_the_peak_dB", db(rms(Lb, SR // 4)) - db(rms(La, SR // 4)) > 8, db(rms(Lb, SR // 4)) - db(rms(La, SR // 4)))
check("filter_faster_than_real_time", info["timesRealTime"] > 20, info["timesRealTime"])

# ---- Echo delay ----
D = lambda **p: [{"type": "delay", "p": dict({"time": 0.25, "feedback": 50, "mix": 50, "lowcut": 20, "highcut": 20000, "sync": "free"}, **p)}]
L, R, info = render([track("a", "imp.wav", D())], SR * 2)
def peak_near(x, at, w=200): return max(abs(v) for v in x[max(0, at - w):at + 480 + w])
e1, e2 = peak_near(L, int(0.25 * SR)), peak_near(L, int(0.5 * SR))
check("delay_first_echo_at_time_level", 0.35 < e1 < 0.45, e1)            # 0.8 * mix 50 %
check("delay_feedback_50_second_echo_dB", -8 < db(e2) - db(e1) < -4.5, db(e2) - db(e1))
check("delay_nothing_between_echoes", max(abs(v) for v in L[int(0.1 * SR):int(0.2 * SR)]) < 1e-3, max(abs(v) for v in L[int(0.1 * SR):int(0.2 * SR)]))
L, R, _ = render([track("a", "imp.wav", D(sync="1/8"))], SR * 2, bpm=120)
check("delay_sync_1_8_at_120bpm_is_0.25s", peak_near(L, int(0.25 * SR), 50) > 0.3, peak_near(L, int(0.25 * SR), 50))
L, R, _ = render([track("a", "imp.wav", D(ping=True))], SR * 2)
check("delay_ping_first_echo_left_only", peak_near(L, int(0.25 * SR)) > 0.1 and peak_near(R, int(0.25 * SR)) < 1e-3, peak_near(R, int(0.25 * SR)))
check("delay_ping_second_echo_right", peak_near(R, int(0.5 * SR)) > 0.05 and peak_near(L, int(0.5 * SR)) < 1e-3, peak_near(R, int(0.5 * SR)))
L, R, _ = render([track("a", "imp.wav", D(feedback=0, mix=0))], SR)
check("delay_mix_0_is_dry", max(abs(v) for v in L[600:]) < 1e-6, max(abs(v) for v in L[600:]))
L, R, info = render([track("a", "loud.wav", D(feedback=95, mix=100, time=0.5, lowcut=20, highcut=20000))], SR * 10)
pk = max(abs(v) for v in L + R)
check("delay_feedback_95_no_runaway_peak", pk < 2.5, pk)
check("delay_feedback_95_still_rings_at_9s", rms(L, SR * 9) > 1e-3, rms(L, SR * 9))
check("delay_faster_than_real_time", info["timesRealTime"] > 20, info["timesRealTime"])

# ---- Ducker (trigger track 'k', ducked 'p') ----
def duck(**p): return [{"type": "duck", "p": dict({"src": "k", "amt": 100, "th": -30, "gain": 0, "at": 1, "hd": 30, "rl": 150, "cv": 0, "la": 0, "ff": 120, "fo": "all"}, **p)}]
DUCK_IN = {"@master": [{"from": "p"}]}   # the trigger track plays into nothing: only the pad is heard (the key is the trigger's output)
def duck_scene(fx):
    return [track("k", "kick.wav", []), track("p", "pad.wav", fx)]
on_hit = lambda x: rms(x, SR // 2 + 200, SR // 2 + 2400)                  # 4 .. 50 ms after the second hit
between = lambda x: rms(x, int(0.9 * SR), int(0.98 * SR))
L, _, info = render(duck_scene(duck()), SR * 2, inputs=DUCK_IN)
check("duck_amt_100_on_the_hit_dB", db(on_hit(L)) - db(between(L)) < -30, db(on_hit(L)) - db(between(L)))
check("duck_comes_back_between_hits_dB", abs(db(between(L)) - db(rms(pad, int(0.9 * SR), int(0.98 * SR)))) < 0.5, db(between(L)) - db(rms(pad, int(0.9 * SR), int(0.98 * SR))))
L, _, _ = render(duck_scene(duck(amt=50)), SR * 2, inputs=DUCK_IN)
check("duck_amt_50_about_6dB", -8 < db(on_hit(L)) - db(between(L)) < -4.5, db(on_hit(L)) - db(between(L)))
L, _, _ = render(duck_scene(duck(amt=0)), SR * 2, inputs=DUCK_IN)
check("duck_amt_0_untouched_dB", abs(db(on_hit(L)) - db(between(L))) < 0.3, db(on_hit(L)) - db(between(L)))
L, _, _ = render(duck_scene(duck(th=0)), SR * 2, inputs=DUCK_IN)
check("duck_threshold_above_the_kick_no_duck_dB", abs(db(on_hit(L)) - db(between(L))) < 0.5, db(on_hit(L)) - db(between(L)))
Lf, _, _ = render(duck_scene(duck(rl=50, hd=0)), SR * 2, inputs=DUCK_IN); Ls, _, _ = render(duck_scene(duck(rl=600, hd=0)), SR * 2, inputs=DUCK_IN)
mid = lambda x: rms(x, SR // 2 + int(0.15 * SR), SR // 2 + int(0.2 * SR))
check("duck_release_knob_slower_comes_back_later_dB", db(mid(Ls)) < db(mid(Lf)) - 3, db(mid(Ls)) - db(mid(Lf)))
# look-ahead: the pad is held back by la (reported as latency), so the kick track is held back as much and they stay aligned
L, _, _ = render([track("k", "kick.wav", []), track("p", "pad.wav", duck(la=5), vol=0)], SR)
first = next(i for i, v in enumerate(L) if abs(v) > 0.01)
check("duck_lookahead_5ms_compensated_frames", 230 <= first <= 250, first)
L, _, _ = render([track("k", "kick.wav", []), track("p", "pad.wav", duck(ls=True))], SR * 2, inputs=DUCK_IN)
check("duck_hear_the_trigger", rms(L, SR // 2, SR // 2 + 2400) > 0.05, rms(L, SR // 2, SR // 2 + 2400))
L, _, _ = render(duck_scene(duck(fo="high", ff=4000)), SR * 2, inputs=DUCK_IN)
check("duck_listen_to_highs_ignores_a_kick_dB", db(on_hit(L)) - db(between(L)) > -3, db(on_hit(L)) - db(between(L)))
L, _, _ = render(duck_scene(duck(fo="low", ff=120)), SR * 2, inputs=DUCK_IN)
check("duck_listen_to_lows_hears_a_kick_dB", db(on_hit(L)) - db(between(L)) < -20, db(on_hit(L)) - db(between(L)))
check("duck_faster_than_real_time", info["timesRealTime"] > 20, info["timesRealTime"])

# ---- Utility ----
U = lambda **p: [{"type": "util", "p": p}]
L, R, info = render([track("a", "stereo.wav", U(gain=6))], SR)
check("util_gain_+6dB", abs(db(rms(L, 1000)) - db(rms(st_l, 1000)) - 6) < 0.1, db(rms(L, 1000)) - db(rms(st_l, 1000)))
L, R, _ = render([track("a", "stereo.wav", U(width=0))], SR)
check("util_width_0_is_mono", max(abs(a - b) for a, b in zip(L[2000:], R[2000:])) < 1e-6, max(abs(a - b) for a, b in zip(L[2000:], R[2000:])))
L, R, _ = render([track("a", "stereo.wav", U(mono=True))], SR)
check("util_mono", max(abs(a - b) for a, b in zip(L[2000:], R[2000:])) < 1e-6, 0.0)
L, R, _ = render([track("a", "stereo.wav", U(phl=True))], SR)
check("util_phase_left_flipped", max(abs(a + b) for a, b in zip(L[2000:], st_l[2000:])) < 1e-6, 0.0)
L, R, _ = render([track("a", "stereo.wav", U(pan=1))], SR)
check("util_pan_right_left_silent", rms(L, 2000) < 1e-6 and abs(db(rms(R, 2000)) - db(rms(st_r, 2000))) < 0.1, rms(L, 2000))
L, R, _ = render([track("a", "stereo.wav", [], trim=-6, width=0, phase=True)], SR)
mid_ref = [-(a + b) / 2 * 10 ** (-6 / 20) for a, b in zip(st_l, st_r)]
check("util_track_trim_width_phase", max(abs(a - b) for a, b in zip(L[2000:], mid_ref[2000:])) < 1e-4, max(abs(a - b) for a, b in zip(L[2000:], mid_ref[2000:])))
check("util_faster_than_real_time", info["timesRealTime"] > 20, info["timesRealTime"])

# ---- Echo Tape (task NB H30): the native-only echo through the engine's bus graph; its own checks: build/aletapecheck ----
ET = lambda **p: [{"type": "etape", "p": dict({"mach": "Clean", "mode": "One", "sync": "Free", "time": 250, "rep": 50, "blend": 100, "lowc": 20, "highc": 20000, "warm": 0, "fade": 0, "drag": 0, "spread": 0}, **p)}]
L, R, info = render([track("a", "imp.wav", ET())], SR * 2)
e1, e2 = peak_near(L, int(0.25 * SR)), peak_near(L, int(0.5 * SR))
check("etape_first_echo_at_time", e1 > 0.6, e1)
check("etape_repeats_50_second_echo_dB", -6.3 < db(e2) - db(e1) < -5.7, db(e2) - db(e1))
check("etape_blend_100_no_dry", max(abs(v) for v in L[0:480]) < 1e-3, max(abs(v) for v in L[0:480]))
L, R, _ = render([track("a", "imp.wav", ET(sync="Dotted", note="1/8", rep=0))], SR * 2, bpm=120)
check("etape_dotted_1_8_at_120bpm_is_375ms", peak_near(L, int(0.375 * SR), 50) > 0.6, peak_near(L, int(0.375 * SR), 50))
L, R, _ = render([track("a", "imp.wav", ET(mode="Bounce", time=500, timeR=250, rep=70, spread=100))], SR * 2)
check("etape_bounce_left_then_right", peak_near(L, int(0.5 * SR)) > 0.3 and peak_near(R, int(0.5 * SR)) < 1e-3 and peak_near(R, int(0.75 * SR)) > 0.2, peak_near(R, int(0.75 * SR)))
L1, R1, info = render([track("a", "loud.wav", ET(mach="Worn", mode="Two", rep=115, age=60, drag=70, note="1/8", noteR="1/4", sync="Note"))], SR * 10)
L2, R2, _ = render([track("a", "loud.wav", ET(mach="Worn", mode="Two", rep=115, age=60, drag=70, note="1/8", noteR="1/4", sync="Note"))], SR * 10)
check("etape_repeats_115_bounded", max(abs(v) for v in L1 + R1) < 1.12, max(abs(v) for v in L1 + R1))
check("etape_two_renders_bit_identical", L1 == L2 and R1 == R2, L1 == L2 and R1 == R2)
check("etape_faster_than_real_time", info["timesRealTime"] > 20, info["timesRealTime"])

ok = all(c["ok"] for c in checks)
# ---- Pro EQ (task NB run 34: lane L's SND-4 matched filters and Butterworth cuts, ported) ----
def EQ(*bands, **kw):
    p = {"bands": [dict({"on": True, "q": 1, "g": 0, "sl": 12, "pl": "st"}, **b) for b in bands], "out": 0}; p.update(kw)
    return [{"type": "eq", "p": p}]
def gain_db(hz, fx, a=0.25):
    nm = 'eqs%d.wav' % int(hz)
    if not os.path.exists(os.path.join(OUT, nm)): wav_write(os.path.join(OUT, nm), sine(hz, 1, a))
    L, _, inf = render([track("a", nm, fx)], SR)
    return db(rms(L, SR // 2)) - db(rms(sine(hz, 1, a), SR // 2)), inf
g, inf = gain_db(12000, EQ({"t": "peaking", "f": 12000, "g": 6}))
check("eq_bell_12kHz_+6dB_lands_at_+6 (dB)", abs(g - 6) < 0.3, g)
g, _ = gain_db(17000, EQ({"t": "peaking", "f": 17000, "g": 6}))
check("eq_bell_17kHz_+6dB_no_droop (dB)", abs(g - 6) < 0.5, g)
for sl in (12, 24, 48):
    g, _ = gain_db(100, EQ({"t": "highpass", "f": 100, "q": 0.7071, "sl": sl}))
    check("eq_highpass_%ddB_handle_is_-3dB (dB)" % sl, abs(g + 3.01) < 0.3, g)
g24, _ = gain_db(25, EQ({"t": "highpass", "f": 100, "q": 0.7071, "sl": 24}))
g48, _ = gain_db(25, EQ({"t": "highpass", "f": 100, "q": 0.7071, "sl": 48}))
check("eq_highpass_24dB_two_octaves_below_under_-40 (dB)", g24 < -40, g24)
check("eq_highpass_48dB_two_octaves_below_under_-80 (dB)", g48 < -80, g48)
g, _ = gain_db(2000, EQ({"t": "highpass", "f": 100, "q": 0.7071, "sl": 48}))
check("eq_highpass_pass_band_flat_at_2kHz (dB)", abs(g) < 0.1, g)
g, _ = gain_db(50, EQ({"t": "lowshelf", "f": 300, "g": -6}))
check("eq_low_shelf_-6dB_at_50Hz (dB)", abs(g + 6) < 0.5, g)
Lz, _, _ = render([track("a", "pad.wav", EQ({"t": "peaking", "f": 1000, "g": 0}, {"t": "highshelf", "f": 8000, "g": 0}))], 2 * SR)
check("eq_bands_at_0dB_change_nothing (max diff)", max(abs(a - b) for a, b in zip(Lz, pad)) < 1e-7, max(abs(a - b) for a, b in zip(Lz, pad)))
side_l = sine(440, 1, 0.3); side_r = [-v for v in side_l]; wav_write(os.path.join(OUT, 'side.wav'), side_l, side_r)
Ms, Rs, _ = render([track("a", "side.wav", EQ({"t": "peaking", "f": 440, "g": -12, "pl": "m"}))], SR)
check("eq_mid_only_band_leaves_a_side_signal (dB)", abs(db(rms(Ms, SR // 2)) - db(rms(side_l, SR // 2))) < 0.05, db(rms(Ms, SR // 2)) - db(rms(side_l, SR // 2)))
Mm, _, _ = render([track("a", "sin1k.wav", EQ({"t": "peaking", "f": 1000, "g": -12, "pl": "m"}))], SR)
check("eq_mid_only_band_cuts_a_mono_signal (dB)", db(rms(Mm, SR // 2)) - db(rms(sine(1000, 1), SR // 2)) < -11, db(rms(Mm, SR // 2)) - db(rms(sine(1000, 1), SR // 2)))
big = [dict(t="peaking", f=100 * (k + 1), g=(3 if k % 2 else -3)) for k in range(8)] + [dict(t="highpass", f=30, sl=48), dict(t="lowpass", f=18000, sl=48)]
Lb, _, inf = render([track("a", "pad.wav", EQ(*big))], 2 * SR)
check("eq_ten_bands_finite_and_faster_than_real_time (x)", all(math.isfinite(v) for v in Lb) and inf["timesRealTime"] > 20, inf["timesRealTime"])

print(json.dumps({"tool": "fx_check", "ok": ok, "passed": sum(c["ok"] for c in checks), "of": len(checks), "checks": checks}, indent=1))
sys.exit(0 if ok else 1)
