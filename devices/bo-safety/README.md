# bo Safety

![bo Safety](media/bo-safety.png)

Protects speakers and ears. The sound passes unchanged until a peak goes over the limit; then the output is muted at once, on that very sample. After 4 seconds of clean signal the volume comes back over 2 seconds. No latency.

- **Limit dB:** -18 to +10 dB, default 0.
- **TP Margin:** trips 1 dB lower, to catch peaks between samples. On by default.
- **Meter:** the output level, with its state: green passing, red muted, orange coming back.

Put it last on the master.

**Download:** [bo-Safety.zip](https://github.com/bo3k/bo-bitwig/releases/latest/download/bo-Safety.zip)

**Version 1.0** (2026-12-08, revision 2): the meter's colours are the default theme's own (Meter Normal, Meter Yellow, the accent, Meter Clipping; the state lamp Activation Green). The protection is unchanged. Delete the device and insert it again.
