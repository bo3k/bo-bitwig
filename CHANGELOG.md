# Changelog

Each release on the [Releases](https://github.com/bo3k/bo-bitwig/releases) page is named after its date. Details for each item are on its own page.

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
