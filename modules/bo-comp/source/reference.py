"""Reference model of bo Comp (the gain computer and the attack/release of bo_comp.nitro) with checks.

Run: python reference.py
"""
import numpy as np

def gain_reduction(xdb, thr, ratio, knee=6.0):
    slope = 1 - 1 / ratio
    over = xdb - thr
    knee = max(knee, 0.01)
    if 2 * over > knee:
        return slope * over
    if 2 * over > -knee:
        t = over + knee / 2
        return slope * t * t / (2 * knee)
    return 0.0


def run(level_db, rate, thr, ratio, attack, release, knee=6.0):
    """Gain reduction over time for a detector level (dB) per sample."""
    a_att = np.exp(-1 / (attack * rate)); a_rel = np.exp(-1 / (release * rate))
    env = 0.0; out = np.empty(len(level_db))
    for n, x in enumerate(level_db):
        gr = gain_reduction(x, thr, ratio, knee)
        env = a_att * env + (1 - a_att) * gr if gr > env else a_rel * env + (1 - a_rel) * gr
        out[n] = env
    return out


def time_to(curve, rate, frac, start=0):
    """Seconds from start until the curve has covered frac of its way to its final value."""
    c = curve[start:]; target = c[0] + frac * (c[-1] - c[0])
    idx = np.argmax(c >= target) if c[-1] > c[0] else np.argmax(c <= target)
    return idx / rate


if __name__ == "__main__":
    print("static curve, threshold -20 dB, ratio 4:")
    for x in (-30, -23, -20, -17, -10, 0):
        print(f"  in {x:4d} dB -> out {x - gain_reduction(x, -20, 4):7.2f} dB")
    assert abs((0 - gain_reduction(0, -20, 4)) - (-15)) < 1e-9          # 20 dB over at 4:1 -> 5 dB over

    rate = 4 * 48000
    burst = np.r_[np.full(int(0.5 * rate), -10.0), np.full(int(2.0 * rate), -60.0)]   # 10 dB over for 0.5 s, then quiet
    gr = run(burst, rate, -20, 4, 0.01, 0.3)
    print(f"attack 10 ms: 63 % of the reduction after {1000 * time_to(gr[: int(0.5 * rate)], rate, 0.632):.1f} ms "
          f"(full: {gr[int(0.5 * rate) - 1]:.2f} dB)")
    rel = gr[int(0.5 * rate):]
    print(f"release 300 ms: 63 % recovered after {1000 * time_to(rel, rate, 0.632):.0f} ms")
    print("knee at the threshold (-20 dB in, ratio 4):",
          ", ".join(f"{k} dB knee -> {-20 - gain_reduction(-20, -20, 4, k):.2f} dB out" for k in (0, 6, 12, 36)))
