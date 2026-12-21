# bo LUFS

![bo LUFS](media/bo-lufs.png)

A loudness meter after ITU-R BS.1770 and EBU R128. The audio passes untouched.

- **M:** momentary (400 ms). **S:** short-term (3 s). **I:** integrated, since the last reset. **TP:** true peak.
- **Click** a value to reset.

[bo Master](../../mods/bo-master) shows its readings under its VU meter.

**Download:** [bo-LUFS.zip](https://github.com/bo3k/bo-bitwig/releases/latest/download/bo-LUFS.zip)

**Version 1.1** (2026-12-21, revision 3): bo Master's loudness readings work on macOS (Apple Silicon), where they stayed empty. The values reach bo Master through two of Bitwig's oscilloscopes, whose time base and trigger the device had left unconnected; it now sets both. The device's own panel, the measurement and the audio are as before, and so is everything on Windows. Replace the file and restart Bitwig; if bo Master still shows no values in a project, delete the device and insert it again.

**Version 1.0** (2026-12-08, revision 2): a NaN or infinite input sample no longer leaves the meter dead (the audio passes untouched, as before); the filters are designed again when the sample rate changes; the device appears much faster the first time it is shown, for which the readouts have seven-segment digits now; the clip red is the theme's Meter Clipping (its default value). Delete the device and insert it again to get the new code.
