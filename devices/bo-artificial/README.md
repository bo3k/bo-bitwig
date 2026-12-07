# bo Artificial (beta)

![bo Artificial](media/bo-artificial.png)

Artificial double tracking (ADT) after the Abbey Road tape method. A double of the input plays slightly early or late, and its delay moves the way a varispeed tape machine moves. The result sounds like a second take.

bo Artificial reports 20 ms of latency to Bitwig, which delays the other tracks to match. That lets a double play **ahead** of the source (Varispeed below 0) while the source stays in time.

**Download:** [bo-Artificial.zip](https://github.com/bo3k/bo-bitwig/releases/latest/download/bo-Artificial.zip)

## Controls

| Section | Controls |
|---|---|
| Movement | **Shape** (Sine, Triangle, Random, Modulator), **Sync** with **Cycle** (1/4 bar … 16 bars) or **Speed** (0.02 … 10 Hz), **Wow**, **Flutter**, **Mod** (Modulator shape: put a Bitwig modulator on it) |
| Source | **Source** level, **Src Pan**, **Src Drive** (tape compression and saturation), Ø, M |
| Double | **Double** level, **Dbl Pan**, **Dbl Drive**, Ø, M |
| Centre | **1 Double / 2 Doubles** (the second one moves half a cycle apart and takes the opposite pan), **Varispeed** (−20 … +40 ms), **Range** (0 … 20 ms of movement), **Warp** (skews the cycle) |
| Output | **Output**, **Mono** check, input **L+R / L / R / Stereo**, **Bass Freq.** and **Bass Mono** (lows summed to mono) |

The time display shows where the doubles sit, from −20 to +60 ms around the source (the white line). A moving delay bends the pitch as a varispeed does.

Click the logo to switch between the two layouts: **Vari** (a large Varispeed in the centre, the default) and **Tape** (with a turning spool).

## Notes

- Beta: works in Bitwig 6.1.4, 6.1.7 and 6.1.10.
- Revision 2 (7 Dec 2026): the displays and the large Varispeed knob follow Bitwig's interface scale. Before, they were drawn for 125 % only and were misplaced at 100 % and other scales. Delete the device and insert it again to get the new drawings. Presets keep the drawings of the device they were saved from, and loading one brings them back: to update a preset saved with revision 1, set its values on a freshly inserted device and save it under the same name.
- A plain version with no latency is planned.

## Building

`source/build_bo_artificial.py` writes `out/bo Artificial.bwdevice` with the repo's `tools/device-gen` (see [BUILDING.md](../../BUILDING.md)). The DSP is `bo_artificial.nitro`, the drawings are the `.sksl` files, and the logo is `art/logo.png`.
