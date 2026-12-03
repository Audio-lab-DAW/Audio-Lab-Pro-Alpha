// The app's three built-in samples ('@choir', '@glass', '@rain': index.html sampleBuf's generators), made at the engine's
// rate once per name and rate and shared by every instrument that plays a sample (task NI: the Sampler, Emit, Vector Grain).
#pragma once
#include <cmath>
#include <cstdint>
#include <map>
#include <memory>
#include <mutex>
#include <string>
#include <vector>
#include "../dsp/al_dsp.h"

namespace al {
namespace inst {
namespace smp {
using Chan = std::shared_ptr<const std::vector<float>>;
struct Buf { Chan L, R; };

// the app's generated samples (index.html sampleBuf), made at `sr`, normalised to a peak of 1 / 1.1 as there
inline Buf makeBuiltIn(const std::string& id, double sr) {
    uint32_t rs = 0x51A3F00Du;
    auto rnd = [&rs]() { rs ^= rs << 13; rs ^= rs >> 17; rs ^= rs << 5; return (double)rs / 4294967296.0; };
    const double sec = id == "@choir" ? 2.6 : 3.0;
    const size_t n = (size_t)std::floor(sr * sec);
    std::vector<double> L(n, 0.0), R(n, 0.0);
    if (id == "@choir") {
        // a 220 Hz "ahh": harmonics under three formants, 5.2 Hz vibrato, the right side 0.3 % sharp
        const double F[3][3] = {{700, 1, 110}, {1220, .5, 120}, {2600, .25, 160}}, f0 = 220;
        for (int h = 1; h < 40; h++) {
            const double fh = f0 * h;
            double a = 0;
            for (auto& f : F) a += f[1] * std::exp(-((fh - f[0]) / f[2]) * ((fh - f[0]) / f[2]) / 2);
            if (a < .003) continue;
            for (int c = 0; c < 2; c++) {
                std::vector<double>& b = c ? R : L;
                const double dt = c ? 1.003 : 1;
                double ph = rnd() * 6;
                for (size_t i = 0; i < n; i++) {
                    const double t = i / sr, vib = 1 + .006 * std::sin(dsp::kTau * 5.2 * t);
                    const double e = std::min(1.0, t / .25) * std::min(1.0, (2.6 - t) / .4);
                    b[i] += a * e * std::sin(ph);
                    ph += dsp::kTau * fh * dt * vib / sr;
                }
            }
        }
    } else if (id == "@glass") {
        // a struck glass at 261.6 Hz: six slightly inharmonic partials, the upper ones dying faster
        const double f0 = 261.6, P[6][2] = {{1, 1}, {2.01, .5}, {3.02, .25}, {4.17, .3}, {5.4, .2}, {6.8, .12}};
        for (auto& pr : P)
            for (int c = 0; c < 2; c++) {
                std::vector<double>& b = c ? R : L;
                const double ph = rnd() * 6, df = 1 + (rnd() - .5) * .002;
                for (size_t i = 0; i < n; i++) {
                    const double t = i / sr;
                    b[i] += pr[1] * std::sin(dsp::kTau * f0 * pr[0] * df * t + ph) * std::exp(-t * (.6 + pr[0] * .25)) * std::min(1.0, t / .003);
                }
            }
    } else {
        // rain: two soft noises and single-sample drops (about 40 a second on each side)
        double l1 = 0, l2 = 0;
        const double k = 1 - std::pow(1 - .08, 44100.0 / sr), pd = .0009 * 44100.0 / sr;
        for (size_t i = 0; i < n; i++) {
            l1 += k * ((rnd() * 2 - 1) - l1); l2 += k * ((rnd() * 2 - 1) - l2);
            const double dl = rnd() < pd ? (rnd() * 2 - 1) * .8 : 0, dr = rnd() < pd ? (rnd() * 2 - 1) * .8 : 0;
            L[i] = l1 * .6 + dl; R[i] = l2 * .6 + dr;
        }
    }
    double pk = 1e-9;
    for (size_t i = 0; i < n; i++) pk = std::max({pk, std::fabs(L[i]), std::fabs(R[i])});
    auto l = std::make_shared<std::vector<float>>(n), r = std::make_shared<std::vector<float>>(n);
    for (size_t i = 0; i < n; i++) { (*l)[i] = (float)(L[i] / (pk * 1.1)); (*r)[i] = (float)(R[i] / (pk * 1.1)); }
    return {l, r};
}
// made once per name and rate in this process (a song with several Samplers shares them)
inline Buf builtIn(const std::string& id, double sr) {
    static std::mutex m;
    static std::map<std::string, Buf> cache;
    std::lock_guard<std::mutex> lk(m);
    const std::string key = id + "@" + std::to_string((long)sr);
    auto it = cache.find(key);
    if (it != cache.end()) return it->second;
    return cache[key] = makeBuiltIn(id, sr);
}

}  // namespace smp
}  // namespace inst
}  // namespace al
