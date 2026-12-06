"""Reference model of bo EQ1: the DSP in bo_eq1.nitro and the curve in bo_eq1_display.sksl, in numpy.

Checks:
  1. each type reaches its target gain (bell peak, shelf plateaus, tilt ends and 0 dB pivot)
  2. the digital filter against the analog prototype at the Grid's 4x rate (the SVF's warping)
  3. the display's curve against the DSP (the display uses the same warping, so they agree exactly)

Run: python reference.py
"""
import numpy as np

TYPES = ["low shelf", "bell", "high shelf", "tilt"]


def coeffs(t, fc, db, q, rate):
    """SVF coefficients and output mix (v0 input, v1 band-pass, v2 low-pass), as bo_eq1.nitro."""
    a = 10 ** (db / 40); g = np.tan(np.pi * fc / rate); k = 1 / q
    if t == 0:   g /= np.sqrt(a); m = (1, k * (a - 1), a * a - 1)
    elif t == 2: g *= np.sqrt(a); m = (a * a, k * (1 - a) * a, 1 - a * a)
    elif t == 3: g *= np.sqrt(a); m = (a, k * (1 - a), (1 - a * a) / a)     # high shelf of G, scaled by 1/A
    else:        k = 1 / (q * a); m = (1, k * (a * a - 1), 0)               # constant-Q bell
    return g, k, m


def dsp_db(t, fc, db, q, rate, f):
    """Response of the trapezoidal SVF (bilinear map, normalised to its g)."""
    g, k, (m0, m1, m2) = coeffs(t, fc, db, q, rate)
    z = np.exp(1j * 2 * np.pi * f / rate)
    s = (z - 1) / (z + 1) / g
    d = s * s + k * s + 1
    return 20 * np.log10(np.abs(m0 + m1 * s / d + m2 / d))


def _analog(t, db, q, s):
    a = 10 ** (db / 40); sa = np.sqrt(a)
    if t == 1: return (s * s + s * a / q + 1) / (s * s + s / (a * q) + 1)
    if t == 0: return a * (s * s + s * sa / q + a) / (a * s * s + s * sa / q + 1)
    if t == 2: return a * (a * s * s + s * sa / q + 1) / (s * s + s * sa / q + a)
    return (a * s * s + s * sa / q + 1) / (s * s + s * sa / q + a)


def analog_db(t, fc, db, q, f):
    return 20 * np.log10(np.abs(_analog(t, db, q, 1j * f / fc)))


def display_db(t, fc, db, q, rate, f):
    """What the display draws: the analog prototype at the bilinear-warped frequency."""
    w = np.tan(np.pi * f / rate) / np.tan(np.pi * fc / rate)
    return 20 * np.log10(np.abs(_analog(t, db, q, 1j * w)))


if __name__ == "__main__":
    rate = 4 * 48000
    at = lambda t, f: round(float(dsp_db(t, 1000, 12, 0.71, rate, np.array([float(f)]))[0]), 2)
    print("+12 dB at 1 kHz, Q 0.71:")
    print(f"  bell peak {at(1, 1000)} dB, low shelf at 20 Hz {at(0, 20)} dB, high shelf at 20 kHz {at(2, 20000)} dB")
    print(f"  tilt at 20 Hz / 1 kHz / 20 kHz: {at(3, 20)} / {at(3, 1000)} / {at(3, 20000)} dB")

    f = np.geomspace(20, 20000, 400)
    grid = [(fc, db, q) for fc in (20, 200, 1000, 5000, 12000, 18000) for db in (-24, -6, 3, 24) for q in (0.1, 0.71, 3, 10)]
    print("DSP vs analog prototype, 20 Hz - 20 kHz, Grid rate 4 x 44.1 kHz:")
    for t, name in enumerate(TYPES):
        e = max(np.max(np.abs(dsp_db(t, *p, 176400, f) - analog_db(t, *p, f))) for p in grid)
        print(f"  {name:10s} worst {e:.2f} dB")
    e = max(np.max(np.abs(dsp_db(t, *p, 176400, f) - display_db(t, *p, 176400, f))) for t in range(4) for p in grid)
    print(f"display vs DSP: worst {e:.1e} dB")
