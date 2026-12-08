# bo Scope

![bo Scope](media/bo-scope.png)

A goniometer (left and right as a cloud of dots) or a Stereo Tree, with a correlation meter under it. The audio passes untouched.

- **Gonio / Tree:** the panel's mode. **Gonio** shows the goniometer; **Tree** shows the stereo picture per frequency: frequency up (20 Hz to 20 kHz), pan across (L, C, R), a line where each frequency sits between L and R and a band for how wide it is. Here the tree comes from 22 band-pass filters half an octave apart, so it is coarser than bo Master's. A band only pulls the line where it stands above what the louder bands leak into it through its filter, so a pure tone stays a narrow spike.
- **Display:** off stops only this panel; bo Master's display goes on.

[bo Master](../../mods/bo-master) shows the same goniometer and a finer Stereo Tree, from this device's four spectrum analysers (L, R, mid, side; revision 3). Its Gonio / Tree switch and this device's Mode are one setting.

**Download:** [bo-Scope.zip](https://github.com/bo3k/bo-bitwig/releases/latest/download/bo-Scope.zip)

**Version 1.0** (2026-12-08, revision 4): a NaN or infinite input sample no longer sticks in the display; the Tree's filters are designed again when the sample rate changes; the device appears faster the first time it is shown; the red is the theme's Meter Clipping (its default value). Delete the device and insert it again.
