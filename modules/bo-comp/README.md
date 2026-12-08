# bo Compressor

![bo Compressor](media/bo-compressor.png)

_Formerly **bo Comp**: the same module (same ID), renamed on 6 Dec 2026; saved projects keep working._

A VCA bus compressor for Bitwig's Grid (Poly Grid, FX Grid, Note Grid), in the manner of the SSL bus compressor. Feed-forward, stereo-linked, no latency. A square transfer curve with a dot for the current level, and a gain-reduction meter.

**Version 1.0** (2026-12-08, revision 14), safety: a NaN at the input or the sidechain left the detector dead (no more compression, with nothing to show it) and an infinite sample left the output muted, both for good. Bad samples are now replaced (anything beyond +40 dBFS is held there) and the detector restarts if it is ever out of range.

Made for and tested on Bitwig 6.1.10; also works in 6.1.7. Two sizes, the same compressor:

- **bo Compressor**: compact, 4 × 2 Grid cells, small knobs.
- **bo Compressor_large**: 6 × 3 cells, large knobs, a bigger graph.

**Download:** [bo-Compressor.zip](https://github.com/bo3k/bo-bitwig/releases/latest/download/bo-Compressor.zip) (both sizes)

## Controls

| Control | Range | |
|---|---|---|
| Threshold | −50 to 0 dB, −10 dB default | |
| Ratio | 1 – 20, 4 default | Continuous, log-scaled: 2, 4 and 10 sit at even steps |
| Makeup | 0 – +24 dB | |
| Attack | 0.1 – 30 ms, 10 ms default | Log-scaled: the SSL steps 0.1, 0.3, 1, 3, 10, 30 ms are evenly spaced |
| Release | 50 ms – 2 s, 300 ms default | Log-scaled |
| Knee | 0 – 36 dB, 6 dB default | Width of the soft knee around the threshold; 0 is a hard knee |
| Drive | off – +18 dB, 0 dB default | Input level, on the input jack as Bitwig's filters have it |
| SC In | jack | External sidechain; without a cable the module listens to its own input |
| SC Freq | 20 – 300 Hz | 12 dB/oct high-pass in the sidechain; 20 Hz is practically off |

Every control can also be modulated by Bitwig's modulators. Values show while you turn or hover a knob. The curve, dot and meter take the module's colour from the Inspector.

## How it works

The sidechain goes through the high-pass, then a peak detector in dB. The gain computer applies threshold, ratio and the soft knee; attack and release smooth the gain reduction in dB (the usual digital VCA design). Everything runs per sample at the Grid's rate (4 × the project's). The display's dot uses the same smoothing as the gain reduction, so it sits on the curve.

## Install

Put `bo Compressor.bwmodule` (and/or `bo Compressor_large.bwmodule`) in the folder of your bo devices (Patchbay: **Tools > Device Folders**) and restart Bitwig. It is in the Grid's module browser under **Level**.

## Building

`source/`: `build_bo_comp.py` (the module: parameters, panel, wiring; `--compact` builds bo Compressor, without it bo Compressor_large), `bo_comp.nitro` (DSP), `bo_comp_display.sksl` and `bo_comp_meter.sksl` (curve and meter), `reference.py` (the gain computer and timing in numpy). Shared helpers: `tools/device-gen/gridmod.py`. See [BUILDING.md](../../BUILDING.md#grid-modules).
