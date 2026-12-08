# bo Spectrum

![bo Spectrum](media/bo-spectrum.png)

A spectrum in 31 third-octave bands, 20 Hz to 20 kHz. The audio passes untouched.

- **Slope:** 0, 3 or 4.5 dB per octave.
- **Stereo** or **M/S** (mid in orange, side in blue).
- **Plot** or **Bars**.
- **Hold:** Off, or peak hold for 1, 3 or 10 seconds, or for ever (∞).
- **Reset:** the levels and the peak hold start again.

[bo Master](../../mods/bo-master) shows the same spectrum.

## Fixes and improvements

**1.5** (2026-12-08, revision 3): the device appears much faster the first time it is shown (its drawings were slow to compile; same picture, the Plot curve's soft edge differs by a few pixels); a NaN or infinite input sample no longer sticks in the bands; the bank is designed again when the sample rate changes; the side signal is drawn in the theme's Panel Blue (its default value). Delete the device and insert it again.

**1.1** (2026-11-29)
- The graph has an equalizer's frequency grid: lines at 20, 30 … 90 Hz, 100, 200 … 900 Hz, 1k … 9k, 10k and 20k, the decades (100, 1k, 10k) brighter, labelled 20, 50, 100, 200, 500, 1k, 2k, 5k, 10k, 20k.
- No more dark vertical lines across the graph. They came from the graph's four drawings overlapping by a pixel; the face and grid are now one drawing under them.
- The highest bands (5k to 20k) are spaced like the others and line up with the grid.

**Download:** [bo-Spectrum.zip](https://github.com/bo3k/bo-bitwig/releases/latest/download/bo-Spectrum.zip)
