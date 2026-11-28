// Playing pre-rendered hits (task NB2): the Kick's hit and the Drum kit's kick pads. A hit is rendered once per
// setting (off the audio thread when the settings come as a whole, see Kick::setJson) and played back at every
// note; a new hit chokes the one before it with a 4 ms fade, as the app's kickPlay does.
#pragma once
#include <memory>
#include <vector>
#include "../engine/core/inst_kick.h"   // the Kick's hit, ported by task NB-N3j: kept as it is

namespace al {
namespace inst {

using Hit = std::shared_ptr<const std::vector<float>>;

inline Hit renderKickHit(const kick::KickParams& k, double sr, double tr) {
    return std::make_shared<const std::vector<float>>(kick::render(k, sr, tr));
}

struct HitPlayer {
    struct V { Hit buf; size_t pos = 0; double gl = 0, gr = 0; int fade = 0, fadeN = 0; bool on = false; };
    static constexpr int kVoices = 4;
    V v[kVoices];
    void clear() { for (V& x : v) { x.on = false; x.buf.reset(); } }
    // start a hit; the ones still sounding fade out in `chokeFrames`
    void start(const Hit& h, double gl, double gr, int chokeFrames) {
        if (!h || h->empty()) return;
        V* slot = nullptr;
        for (V& x : v) {
            if (x.on && x.fade == 0) { x.fade = std::max(1, chokeFrames); x.fadeN = x.fade; }
            if (!x.on && !slot) slot = &x;
        }
        if (!slot) {   // all busy: take the one nearest its end
            slot = &v[0];
            for (V& x : v) if (x.fade && x.fade < slot->fade) slot = &x;
        }
        slot->buf = h; slot->pos = 0; slot->gl = gl; slot->gr = gr; slot->fade = 0; slot->on = true;
    }
    bool active() const { for (const V& x : v) if (x.on) return true; return false; }
    // adds into L and R
    void add(float* L, float* R, int n) {
        for (V& x : v) {
            if (!x.on) continue;
            const std::vector<float>& b = *x.buf;
            for (int i = 0; i < n; i++) {
                if (x.pos >= b.size()) { x.on = false; break; }
                double s = b[x.pos++];
                if (x.fade) {
                    s *= (double)x.fade / (double)x.fadeN;
                    if (--x.fade == 0) { x.on = false; break; }
                }
                L[i] += (float)(s * x.gl); R[i] += (float)(s * x.gr);
            }
            if (!x.on) x.buf.reset();
        }
    }
};

}  // namespace inst
}  // namespace al
