"""bo Verb in Python: the same engine as bo_verb.nitro at the project rate (the module downsamples the Grid's
4x signal before it and interpolates after it). Damping: a first-order high shelf per line (turnover 1 .. 8 kHz from Tone).
Checks: stability, decay time (T30 from the energy decay curve),
loudness per mode, L/R correlation, and Size / Mode changes without blow-ups.

python reference.py
"""
import math
import numpy as np

from profiles import *  # noqa: F401,F403

CTL = 16                     # control-rate interval (samples)


class Verb:
    def __init__(self, fs):
        self.fs = fs
        self.LINE_MAX = 175 * fs // 1000 + 8
        self.PRE_MAX = 360 * fs // 1000 + 8
        self.AP_MAX = 15 * fs // 1000 + 4
        self.lines = np.zeros((8, self.LINE_MAX))
        self.pre = np.zeros((2, self.PRE_MAX))
        self.ap = np.zeros((8, self.AP_MAX))
        self.pos = self.pre_pos = self.ap_pos = 0
        self.length = np.zeros(8)
        self.target = np.zeros(8)
        self.z = np.zeros(8)
        self.lps = np.zeros(8)
        self.k = np.zeros(8)
        self.b = np.zeros(8)
        self.phase = np.array(MOD_PHASE) * 2 * math.pi
        self.hp = np.zeros(2)
        self.er_lp = np.zeros(2)
        self.pre_d = 0.0
        self.ctl = 0
        self.mode = -1
        self.first = True
        self.p = dict(decay=1.5, size=0.5, predelay=0.02, tone=0.5, diffusion=0.7, width=1.0, mode=0)

    def control(self):
        p, fs = self.p, self.fs
        m = self.mode
        s = 0.5 + p["size"]
        self.target = np.array(LINE_MS[m]) * s * fs / 1000.0
        t60 = max(p["decay"], 0.05) * 2.0 ** (p["size"] - 0.5)   # Size also scales the decay
        t60_hf = t60 * min(1.0, 0.1 * 10.0 ** p["tone"] * HF_FACTOR[m])
        for i in range(8):
            d = self.target[i]
            g0 = 10 ** (-3 * d / (fs * t60))
            gn = 10 ** (-3 * d / (fs * t60_hf))
            self.k[i] = g0
            self.b[i] = gn / g0                      # high-shelf ratio
        self.er_t = [np.array([t for t, _ in ER_L[m]]) * s * fs / 1000, np.array([t for t, _ in ER_R[m]]) * s * fs / 1000]
        self.er_g = [np.array([g for _, g in ER_L[m]]), np.array([g for _, g in ER_R[m]])]
        self.ap_len = [[max(1, round(ms * fs / 1000)) for ms in AP_MS_L], [max(1, round(ms * fs / 1000)) for ms in AP_MS_R]]
        self.g_ap = p["diffusion"] * DIFFUSION_MAX[m]
        self.fc = 1000.0 * 8.0 ** p["tone"]
        gc = math.tan(math.pi * min(self.fc, .45 * fs) / fs)
        self.g_lp = gc / (1 + gc)
        lmean = float(np.mean(self.target))
        self.og = OUT_GAIN[m] * 0.45 * math.sqrt(lmean / (fs * 0.05)) * (1.0 / t60) ** 0.25
        self.er_a = 1 - math.exp(-2 * math.pi * ER_LOWPASS_HZ[m] / fs)
        self.mod_amp = MOD_DEPTH_MS[m] * fs / 1000
        self.mod_w = np.array(MOD_MULT) * MOD_RATE_HZ[m] * 2 * math.pi / fs

    def read_line(self, i, d):
        rp = self.pos - d
        if rp < 0:
            rp += self.LINE_MAX
        base = math.floor(rp)
        f = rp - base
        buf = self.lines[i]
        n = self.LINE_MAX
        ym1, y0, y1, y2 = buf[(base - 1) % n], buf[base % n], buf[(base + 1) % n], buf[(base + 2) % n]
        c1 = 0.5 * (y1 - ym1)
        c2 = ym1 - 2.5 * y0 + 2 * y1 - 0.5 * y2
        c3 = 0.5 * (y2 - ym1) + 1.5 * (y0 - y1)
        return ((c3 * f + c2) * f + c1) * f + y0

    def read_pre(self, c, d):
        rp = self.pre_pos - d
        if rp < 0:
            rp += self.PRE_MAX
        base = math.floor(rp)
        f = rp - base
        n = self.PRE_MAX
        return self.pre[c][base % n] * (1 - f) + self.pre[c][(base + 1) % n] * f

    def tick(self, x):
        """x: (L, R) at the project rate -> (L, R) wet."""
        fs, p = self.fs, self.p
        if p["mode"] != self.mode:           # (the module fades the wet signal out and flushes; here: switch)
            self.mode = p["mode"]
            self.control()
            self.length[:] = self.target
            self.lines[:] = 0
        if self.ctl == 0:
            self.control()
        self.ctl = (self.ctl + 1) % CTL
        a_len = 1 - math.exp(-1 / (0.1 * fs))
        self.length += (self.target - self.length) * a_len
        self.pre_d += (p["predelay"] * fs - self.pre_d) * (1 - math.exp(-1 / (0.05 * fs)))
        # input high-pass
        a_hp = math.exp(-2 * math.pi * INPUT_HP_HZ / fs)
        xin = np.array(x, float)
        y = xin - self.hp
        self.hp = self.hp * a_hp + xin * (1 - a_hp)
        # pre-delay buffer, pre-delay and early reflections
        self.pre[0][self.pre_pos], self.pre[1][self.pre_pos] = y
        d = [self.read_pre(c, self.pre_d) for c in (0, 1)]
        er = np.zeros(2)
        for c in (0, 1):
            for t, g in zip(self.er_t[c], self.er_g[c]):
                if g != 0.0:
                    er[c] += g * self.read_pre(c, self.pre_d + t)
        self.er_lp += (er - self.er_lp) * self.er_a
        # input diffusion: 4 allpasses per channel
        for c in (0, 1):
            v = d[c]
            for j in range(4):
                idx = c * 4 + j
                M = self.ap_len[c][j]
                wd = self.ap[idx][(self.ap_pos - M) % self.AP_MAX]
                w = v + self.g_ap * wd
                v = wd - self.g_ap * w
                self.ap[idx][self.ap_pos] = w
            d[c] = v
        # FDN
        r = np.zeros(8)
        for i in range(8):
            r[i] = self.read_line(i, self.length[i] + self.mod_amp * math.sin(self.phase[i]))
            self.phase[i] += self.mod_w[i]
            if self.phase[i] > 2 * math.pi:
                self.phase[i] -= 2 * math.pi
        v = (r - self.lps) * self.g_lp
        lp = v + self.lps
        self.lps = lp + v
        self.z = self.k * (self.b * r + (1 - self.b) * lp)
        h = self.z.copy()
        for span in (1, 2, 4):              # fast Hadamard, normalised
            for i in range(0, 8, 2 * span):
                for j in range(i, i + span):
                    a, bb = h[j], h[j + span]
                    h[j], h[j + span] = a + bb, a - bb
        h *= 1 / math.sqrt(8)
        for i in range(8):
            self.lines[i][self.pos] = h[i] + IN_SIGN[i] * d[i % 2]
        wl = float(np.dot(OUT_L, self.z)) * self.og + ER_LEVEL[self.mode] * self.er_lp[0]
        wr = float(np.dot(OUT_R, self.z)) * self.og + ER_LEVEL[self.mode] * self.er_lp[1]
        mid, side = 0.5 * (wl + wr), 0.5 * (wl - wr) * p["width"]
        self.pos = (self.pos + 1) % self.LINE_MAX
        self.pre_pos = (self.pre_pos + 1) % self.PRE_MAX
        self.ap_pos = (self.ap_pos + 1) % self.AP_MAX
        return mid + side, mid - side


def run(v, x):
    return np.array([v.tick(s) for s in x])


def t30(ir, fs):
    e = (ir ** 2).sum(axis=1)
    edc = np.cumsum(e[::-1])[::-1]
    edc_db = 10 * np.log10(edc / edc[0] + 1e-30)
    i5, i35 = np.argmax(edc_db < -5), np.argmax(edc_db < -35)
    return 2 * (i35 - i5) / fs


if __name__ == "__main__":
    fs = 24000
    rng = np.random.default_rng(1)
    for m, name in enumerate(MODES):
        for decay in (0.5, 2.0):
            v = Verb(fs)
            v.p.update(mode=m, decay=decay, predelay=0.0)
            n = int(fs * (decay * 1.4 + 0.3))
            x = np.zeros((n, 2)); x[0] = (1, 1)
            ir = run(v, x)
            print(f"{name:5s} decay {decay:3.1f} s: T30 {t30(ir, fs):.2f} s, peak {np.abs(ir).max():.3f}, "
                  f"L/R corr {np.corrcoef(ir[:, 0], ir[:, 1])[0, 1]:+.2f}")
        v = Verb(fs); v.p.update(mode=m, decay=2.0)
        noise = rng.standard_normal((fs * 2, 2)) * 0.25
        y = run(v, noise)[fs:]
        print(f"{name:5s} noise 0.25 rms -> wet rms {np.sqrt((y ** 2).mean()):.3f}")
    # stress: 20 s decay, size swept, bright, max diffusion: must stay bounded
    v = Verb(fs); v.p.update(mode=2, decay=20.0, tone=1.0, diffusion=1.0)
    peak = 0.0
    for blk in range(40):
        v.p["size"] = (blk % 10) / 9
        x = rng.standard_normal((fs // 10, 2)) * (0.25 if blk < 20 else 0.0)
        peak = max(peak, np.abs(run(v, x)).max())
    print(f"stress (Hall, 20 s, size swept): peak {peak:.2f}")
