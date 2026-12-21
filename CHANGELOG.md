# Changelog

Each release on the [Releases](https://github.com/bo3k/bo-bitwig/releases) page is named after its date. Details for each item are on its own page.

## 2026-12-21

**Fixed: bo Master's goniometer and loudness readings on macOS**
- **bo Scope 1.1** (revision 5) and **bo LUFS 1.1** (revision 3): on macOS (Apple Silicon) bo Master showed no goniometer and no M, S, I and TP values, while the two devices' own panels worked. Both reach bo Master through Bitwig's oscilloscope component, and the devices had left its time base and trigger unconnected. An unconnected time base reads 0. On Windows (x64) the oscilloscope then still records one sample per column, which is why it worked there; on Apple Silicon a single column then takes 8,388,608 samples, almost three minutes at 48 kHz, so nothing arrived. Both devices now set the time base from their code (one sample per column at every sample rate) and the trigger to Free. Windows was not affected and shows what it showed before.
- **Updating:** replace `bo Scope.bwdevice` and `bo LUFS.bwdevice` in your device folder and restart Bitwig. Keep each of them in one device folder only: where a second folder holds a copy (Patchbay Launcher's, for example), Patchbay registers the first one it finds, which can be the old one. In the test on Windows a project saved with the old devices used the new ones at once; if bo Master still shows nothing, delete the two devices from the project and insert them again.
- Reported, traced to the oscilloscopes and tested on macOS by a user. Tested on Windows in Bitwig 6.1.10.

**Unchanged:** bo Master 1.0.0 (it needed no change) and the other mods, bo Artificial, bo Curve, bo Safety, bo Spectrum, the Grid modules. Their files are the ones of 2026-12-08.

## 2026-12-08

Full release after safety, security, stability, consistency, functional and cosmetic improvements and fixes. Everything is version 1.0 now; bo Curve and bo Spectrum, which were past 1.0, are 1.5. Made for and tested on Bitwig 6.1.10 (also runs on 6.1.4 and 6.1.7; the Grid modules on 6.1.7 and later).

**Safety (devices and Grid modules).** Delete each device or module and insert it again to get the new code.
- **bo Curve 1.5** (revision 3): no burst when the device starts (it could play at up to full scale for 5 ms after inserting it, loading a project or an engine restart).
- **bo Reverb 1.0** (revision 20): delay-line reads wrap instead of reading one element past the line.
- **bo Convolution 1.0** (revision 20): the pre-delay line is only read where it has been written (it played memory contents into the convolution after loading).
- **bo Artificial 1.0** (revision 3): the doubles only play what was recorded since the start or a reset; a little less CPU.
- **All of them**, with **bo EQ1 1.0** (revision 19, large 14), **bo Compressor 1.0** (revision 14), **bo LUFS 1.0** (revision 2), **bo Spectrum 1.5** (revision 3), **bo Scope 1.0** (revision 4) and **bo Safety 1.0** (revision 2): a NaN or infinite sample or knob value can no longer stay in the device and silence, blast or freeze it; the audio devices restart from silence if their output is ever NaN, the meters go on measuring.

**Mods**
- **bo ProjectPanelPlugins 1.0.0**: Delete All only in the Missing list. In Show All one click removed every plug-in device from the project.
- **bo Master 1.0.0**: the big meters and the header line up with Bitwig's own on the mixer's master strip (height, dB scale, header); the meters' data streams stop when the panel is hidden or rebuilt; more of the panel follows the theme (meter gradient, side signal, solo button, readout); the debug log is off by default and limited to 1 MB when on.
- **bo Master Toggle 1.0.0, Save Incrementally 1.0.0, Insert Device via Shortcut 1.0.0**: version 1.0, the mods themselves unchanged.

**Faster first display**
- **bo Spectrum, bo LUFS, bo Scope**: they appear much faster the first time they are shown (the first switch to the master took seconds). Their drawings' shaders were slow to compile; they are far smaller now. bo LUFS has three drawings instead of nine and seven-segment digits in its readouts; the others look the same.

**Colours**
- The drawings' accent, meter and clip colours are the default theme's own values in bo LUFS, bo Spectrum, bo Scope, bo Safety, bo Artificial and bo Curve's curve. A drawing can't read the theme, so these do not follow a changed theme; the greys do, as before.

## 2026-12-07

**Renamed**
- **bo ProjectPanelPlugins** 0.1.0-dev.8 (mod, in development) is the new name of **Plug-in Locations** (mod ID `used-plugins-paths`), now one name everywhere: mod ID `bo-project-panel-plugins`, files `bo-project-panel-plugins-<version>.zip` and `bo-project-panel-plugins.zip`. No other changes. Remove Plug-in Locations in Patchbay before adding it: both change the same panel. Plug-in Locations up to 0.1.0-dev.7 stays in the earlier releases.

**Fixed**
- **bo Artificial revision 2**: its displays and large Varispeed knob follow Bitwig's interface scale (they were misplaced at anything but 125 %).

**Unchanged:** bo Master 0.4.0, bo Master Toggle 0.2.0, Save Incrementally 0.1.0-dev.3, Insert Device via Shortcut 0.1.0-dev.3, bo Curve 1.1, bo Safety, bo LUFS, bo Spectrum 1.1, bo Scope revision 3, the Grid modules.

## 2026-12-06

**Fix (7 Dec, `bo-Artificial.zip` replaced):** bo Artificial revision 2: its displays and large Varispeed knob follow Bitwig's interface scale (they were misplaced at anything but 125 %).

Everything runs on **Bitwig 6.1.4, 6.1.7 and 6.1.10**.

**New**
- **bo Artificial** (device, beta): artificial double tracking after the Abbey Road tape method.
- **Grid modules** (all beta): **bo EQ1**, **bo Compressor**, **bo Reverb**, **bo Convolution**. Compact (2 Grid cells high) plus `_large` versions of EQ1, Compressor and Reverb. bo Reverb and bo Compressor were called bo Verb and bo Comp during development.
- **Plug-in Locations** 0.1.0-dev.7 (mod, in development): where each plug-in is used in the project, Delete Selected / Delete All.

**Updated**
- **bo Master 0.4.0**: Mono / Stereo for Bitwig's Studio Monitoring Mono, every orange follows the theme's accent, smoother spectrogram (its first gradient is now called Bitwig). New since the last release (0.3.0-beta.1): the **Stereo Tree** mode, readouts (frequency, gain, note) on the analysers, analysers you can configure and arrange, large and small meters, adjustable width.
- **bo Master Toggle 0.2.0**: new shortcut Toggle Mono (Studio Monitoring).
- **bo Scope revision 3**: Gonio / Tree switch; its mode is shared with bo Master.

**Unchanged:** bo Curve 1.1, bo Safety, bo LUFS, bo Spectrum 1.1, Save Incrementally 0.1.0-dev.3, Insert Device via Shortcut 0.1.0-dev.3.

## 2026-11-29
- bo Spectrum 1.1: an equalizer's frequency grid; no more dark vertical lines; the highest bands line up with the grid.
- bo Master 0.2.0-dev.3: the same grid in the spectrum and the spectrogram.
- New: bo Master Toggle 0.1.0-dev.1.

## 2026-11-26
- bo Curve 1.1: Vintage pointers and lamp follow the controls while bypassed, S/T/B buttons respond again, much faster loading.

## 2026-11-23
- bo Master 0.2.0-dev.2: spectrogram orientation Down or Left, gradient Default renamed Orange, tighter option strip.
- bo Curve: Vintage skin follows the controls while bypassed.

## 2026-11-22
- bo Master 0.2.0-dev.1 on the official Framework: Panels 0.3.0-dev.6, with the Spectrogram. The repo can be added as a source in Patchbay Launcher.

## 2026-11-21
- First release: bo Master, Save Incrementally, Insert Device via Shortcut, bo Curve, bo Safety, bo LUFS, bo Spectrum, bo Scope.
