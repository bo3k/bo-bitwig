# bo Curve

![bo Curve](media/bo-curve.gif)

A saturator, from gentle warmth to hard clipping.

- **Curve:** soft to hard. **Asym:** adds even harmonics. **Drive** and **Output** in dB. **Tone:** saturates the lows more or less than the highs. **Mix:** dry and wet.
- **Link:** on, Output follows Drive, so the level stays about the same while you drive harder.
- **Modes:** Smooth, Triode and Bit.
- **Skins:** Bitwig, Modern and Vintage, in the device's inspector. In Vintage, the screw switches skins too.
- **Oversampling:** Off, 2x or 4x, in the inspector.

**Version 1.5** (2026-12-08, revision 3): safety. No burst when the device starts: before, the first 5 ms after inserting it, loading a project or an engine restart could play at up to full scale. A NaN or infinite input sample or knob value can no longer stay in the device, and a watchdog silences and restarts it if its output is ever NaN. The curve is drawn in the theme's accent (its default value). Delete the device and insert it again to get the new code.

**Version 1.1** (2026-11-26): in Vintage, the knob pointers and the S/T/B lamp follow the controls also while the device is bypassed; the S/T/B buttons respond under the keys again; the device loads and switches between tracks faster.

**Download:** [bo-Curve.zip](https://github.com/bo3k/bo-bitwig/releases/latest/download/bo-Curve.zip)
