# bo Convolution

![bo Convolution: volume envelope](media/bo-convolution.png) ![bo Convolution: time range](media/bo-convolution-range.png)

A convolution reverb for Bitwig's Grid (Poly Grid, FX Grid, Note Grid): a stripped-down version of Bitwig's **Convolution** device, running on the same engine. The output is fully wet: mix it with the dry signal in the Grid (Blend, Mix), and shape the tail with other modules (filters for brightness, a stereo module for width).

**Version 1.0** (2026-12-08, revision 20), safety: the pre-delay line was read before it had been written: whatever was in memory went into the convolution after loading, and rang for the impulse's length. It is now read only where written. Bad input samples (NaN, infinite) are replaced, and what the convolution returns is checked before it reaches the Grid.

Made for and tested on Bitwig 6.1.10; also works in 6.1.7. Compact, 4 × 2 Grid cells. Download: [bo-Convolution.zip](https://github.com/bo3k/bo-bitwig/releases/latest/download/bo-Convolution.zip)

## Controls

| Control | Range | |
|---|---|---|
| Tune | −12 – +12 semitones | Pitch of the impulse; also changes its length (½× to 2×) |
| Pre-Delay | 0 – 500 ms | Delay before the reverb, smooth while turning |
| Volume | −∞ – 0 dB, −20 dB default | The engine's wet gain. Impulses are loud: 0 dB is as loud as the device at full wet |

All three can be automated and modulated.

## The display

As in the Convolution device:

- **Folder icon / name:** browse your impulses (`Library\Impulses` and Bitwig's packages); drag and drop `.wav` files onto the display.
- **Time range** (yellow button): the whole impulse, with **S** and **E** handles for its start and end.
- **Volume envelope** (red button): the selected part with a curve through **S**, **M** and **E** to fade it in, shape it or cut its tail, with a dB scale. A red dot on the button shows that the envelope changes the level.
- **Bottom line:** the impulse's channel count and the length that plays (with Tune applied; blue with * when Tune isn't 0).

The **Inspector** (select the module) has the same numbers as fields: Start and End (in ms), the envelope's Start, Mid (position and level) and End, and **Reduce to Stereo** for impulses with more than 2 channels. All of these can be automated and modulated too.

## Not included

Mix, Wet FX chain, Width and Brightness of the device: use Grid modules for them.

## Install

Put `bo Convolution.bwmodule` in the folder of your bo devices (Patchbay: **Tools > Device Folders**) and restart Bitwig. It is in the Grid's module browser under **Delay/FX**.

## Source

`source/`: `build_bo_conv.py` (the module: parameters, panels, wiring), `conv_down.nitro` (the Grid's 4 frames per call down to stereo at the project rate, with a 4th-order low-pass and the pre-delay; the engine's wet gain), `conv_up.nitro` (back to the Grid's rate). The convolution itself is Bitwig's `convolution_atom` with its panel item; the display and Inspector are built from Bitwig's own panel items (display, points, lines, number fields, expressions on `CONVOLUTION_DURATION`, `CONVOLUTION_CHANNELS`, `CONVOLUTION_LOADED`), laid out like the device. Shared helpers: `tools/device-gen/gridmod.py`. See [BUILDING.md](../../BUILDING.md#grid-modules).
