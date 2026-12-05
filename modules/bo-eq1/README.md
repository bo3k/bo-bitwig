# bo EQ1 (beta)

One EQ band for Bitwig's Grid (Poly Grid, FX Grid, Note Grid): low shelf, bell, high shelf or tilt. Minimum phase, no latency. It looks and works like Bitwig's own filter modules, with a small display of the band's curve.

**Beta:** works in Bitwig 6.1.7; not in a release yet. Download: [bo EQ1.bwmodule](https://github.com/bo3k/bo-bitwig/raw/main/modules/bo-eq1/bo%20EQ1.bwmodule).

## Controls

| Control | Range | |
|---|---|---|
| Frequency | 20 Hz – 20 kHz | A pitch, as the cutoff of Bitwig's filters |
| Gain | −24 to +24 dB | |
| Q | 0.1 – 10 | Constant Q: boost and cut at the same settings are mirror images |
| Type | Low Shelf, Bell, High Shelf, Tilt | Tilt is 0 dB at Frequency, −½ Gain below and +½ Gain above; Q shapes its knee |
| Drive | off – +18 dB, 0 dB default | Input level, on the input jack as Bitwig's filters have it |
| Frequency In + amount | | The orange jack: modulates Frequency (amount ±1, as Bitwig's filters) |
| Key Tracking | 0 – 200 %, 100 % default | How far Frequency follows the pitch of the notes played |

Every control can also be modulated by Bitwig's modulators. The curve takes the module's colour from the Inspector.

## How it works

A trapezoidal state-variable filter (Simper / Zavalishin), stereo, at the Grid's rate (4 × the project's). The four types are mixes of its outputs. Its coefficients are updated every 4 samples, so audio-rate modulation stays cheap and click-free.

At the Grid's 4× rate the curve is the analog one up to the top of the audio range, except where Q is very high close to 20 kHz (a Q 10 shelf at 18 kHz is up to 2.4 dB off). The display draws the filter's own response, so it shows what you hear.

## Install

Put `bo EQ1.bwmodule` in the folder of your bo devices (Patchbay: **Tools > Device Folders**) and restart Bitwig. It is in the Grid's module browser under **Filter**.

## Building

`source/`: `build_bo_eq1.py` (the module: parameters, panel, wiring), `bo_eq1.nitro` (DSP), `bo_eq1_display.sksl` (display), `reference.py` (the DSP and display in numpy, with the checks above). See [BUILDING.md](../../BUILDING.md#grid-modules).
