// Saturation (task NB, N1): curves for drive and clipping, and a first-order antiderivative anti-aliasing (ADAA)
// wrapper (Parker, Zavalishin, Le Bivic, "Reducing the aliasing of nonlinear waveshaping using continuous-time
// convolution", DAFx 2016), which cuts aliasing without oversampling. Written fresh for AudioLab.
#pragma once
#include "al_dsp_base.h"

namespace al {
namespace dsp {
namespace sat {

inline double tanhS(double x) { return std::tanh(x); }
// cubic soft clip: linear near 0, flat at +-1 from |x| = 1.5
inline double soft(double x) { if (x > 1.5) return 1; if (x < -1.5) return -1; return x - (4.0 / 27.0) * x * x * x; }
inline double hard(double x) { return clampd(x, -1, 1); }
// asymmetric (tube-like even harmonics): a bias into tanh, its DC taken out
inline double asym(double x, double bias = 0.3) { return std::tanh(x + bias) - std::tanh(bias); }
// sine fold: folds back past +-1 (wavefolder)
inline double fold(double x) { return std::sin(x * kPi * 0.5); }

// antiderivatives of the curves above (for ADAA)
inline double tanhAD(double x) { const double a = std::fabs(x); return a > 20 ? a - 0.6931471805599453 : std::log(std::cosh(x)); }
inline double softAD(double x) {
    if (x > 1.5) return x - 1.5 + (1.5 * 1.5 / 2 - (1.0 / 27.0) * 1.5 * 1.5 * 1.5 * 1.5);
    if (x < -1.5) return -x - 1.5 + (1.5 * 1.5 / 2 - (1.0 / 27.0) * 1.5 * 1.5 * 1.5 * 1.5);
    return x * x / 2 - (1.0 / 27.0) * x * x * x * x;
}
inline double hardAD(double x) { const double a = std::fabs(x); return a <= 1 ? x * x / 2 : a - 0.5; }

}  // namespace sat

// first-order ADAA: y = (F(x) - F(x1)) / (x - x1), the curve itself when the step is tiny. Adds half a sample of delay.
struct Adaa {
    enum Curve { Tanh, Soft, Hard };
    double x1 = 0, F1 = 0; Curve c = Tanh;
    void setCurve(Curve cv) { c = cv; reset(); }
    void reset() { x1 = 0; F1 = AD(0); }
    double f(double x) const { return c == Tanh ? std::tanh(x) : c == Soft ? sat::soft(x) : sat::hard(x); }
    double AD(double x) const { return c == Tanh ? sat::tanhAD(x) : c == Soft ? sat::softAD(x) : sat::hardAD(x); }
    double tick(double x) {
        const double F = AD(x), dx = x - x1;
        const double y = std::fabs(dx) < 1e-6 ? f(0.5 * (x + x1)) : (F - F1) / dx;
        x1 = x; F1 = F;
        return y;
    }
};

}  // namespace dsp
}  // namespace al
