# bo Reverb

![bo Reverb](media/bo-reverb.png)

_Formerly **bo Verb**: the same module (same ID), renamed on 6 Dec 2026; saved projects keep working._

A stereo reverb for Bitwig's Grid (Poly Grid, FX Grid, Note Grid) with three characters, **Plate**, **Room** and **Hall**, and a waterfall display of an impulse through the reverb with the current settings. No latency. The output is fully wet: mix it with the dry signal in the Grid (Blend, Mix).

**Version 1.0** (2026-12-08, revision 20), safety: a delay-line read could land one element past its line a few times per 10 minutes (wrong sample into the loop, for the last line past the buffer); it now wraps. A NaN or infinite input sample no longer circulates for good: bad samples are replaced, and the network restarts from silence if the wet signal is ever NaN (a Mode change could not clear it).

Made for and tested on Bitwig 6.1.10; also works in 6.1.7. Two sizes, the same reverb:

- **bo Reverb**: compact, 4 × 2 Grid cells.
- **bo Reverb_large**: 5 × 3 cells, a bigger display.

**Download:** [bo-Reverb.zip](https://github.com/bo3k/bo-bitwig/releases/latest/download/bo-Reverb.zip) (both sizes)

## Controls

| Control | Range | |
|---|---|---|
| Size | 0 – 100 %, 50 % default | Room size: scales the delay lines and the early reflections (0.5 – 1.5 ×) and the decay time (0.71 – 1.41 ×, 1 × at 50 %) |
| Diffusion | 0 – 100 % | How fast the first echoes smear into the tail (input allpasses) |
| Pre-Delay | 0 – 250 ms | |
| Tone | 0 – 100 % | Where the highs start to decay faster (1 – 8 kHz) and how much faster |
| Width | 0 – 200 % | Stereo width of the reverb |
| Decay | 0.1 – 20 s | Time to −60 dB below the Tone turnover (at Size 50 %) |
| Mode | Plate, Room, Hall | Plate: dense at once, bright, no room reflections. Room and Hall: early reflections, compact or long and spacious. Switching fades the reverb out and in |
| Drive | off – +18 dB | Input level, on the input jack |

Every control can also be modulated by Bitwig's modulators. The waterfall takes the module's colour from the Inspector (while the input is connected).

## The display

A cumulative spectral decay plot, as Bitwig's Wavetable draws its tables: the impulse at the back, later moments in front. First 8 slices every 25 ms (the early part, brighter), then 20 slices every 0.5 s up to 10 s. Each slice is the level over frequency (20 Hz – 20 kHz), 0 to −60 dB; where the reverb has died nothing is drawn. Sparse early echoes show as a comb ripple in the early slices: deeper with less Diffusion, finer with a bigger Size. The display is computed from the same formulas as the reverb, not measured.

## How it works

An 8-line feedback delay network with a normalised Hadamard matrix (fast transform), Hermite-interpolated, slowly modulated reads and a first-order high shelf per line for the frequency-dependent decay (Jot). In front of it a pre-delay, early-reflection taps (Room, Hall) and four allpasses per channel. It runs once per Grid call, at the project rate: the input is low-passed and decimated from the Grid's 4× rate, the wet signal interpolated back. The three modes are tables of line lengths, reflections and damping in `source/profiles.py`.

## Install

Put `bo Reverb.bwmodule` (and/or `bo Reverb_large.bwmodule`) in the folder of your bo devices (Patchbay: **Tools > Device Folders**) and restart Bitwig. They are in the Grid's module browser under **Delay/FX**.

## Building

`source/`: `build_bo_verb.py` (the module; `--compact` builds bo Reverb, without it bo Reverb_large), `bo_verb.nitro` (DSP; the builder writes the profile tables and the Hadamard transform into it), `bo_verb_display.sksl` (the waterfall), `profiles.py` (Plate, Room, Hall), `reference.py` (the reverb in numpy: decay times, stability, loudness per mode). See [BUILDING.md](../../BUILDING.md#grid-modules).
