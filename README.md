# bo-bitwig

Mods, devices and Grid modules for Bitwig Studio. They run with the Patchbay mod loader (BML) on Bitwig 6.1.4 and 6.1.7 for Windows.

<table>
  <tr>
    <td valign="top"><img src="mods/bo-master/media/bo-master-panel.png" alt="bo Master" height="530"></td>
    <td valign="top">
      <img src="devices/bo-safety/media/bo-safety.png" alt="bo Safety" height="293">
      <img src="mods/save-incrementally/media/file-menu.png" alt="Save Incrementally in the File menu" height="293"><br>
      <img src="devices/bo-curve/media/bo-curve.gif" alt="bo Curve" width="420">
    </td>
  </tr>
</table>

## Mods

### [bo Master](mods/bo-master)

<img src="mods/bo-master/media/bo-master.png" alt="bo Master beside the Mixer, with bo Spectrum, bo Scope and bo LUFS" width="720">

A demo video is on [bo Master's page](mods/bo-master).

The master track's strip pinned on the right side, solo or next to Bitwig's Browser: VU meter, loudness, spectrum, goniometer, fader, pan and the master's plug-ins.
Master is always visible, also in Edit or Arranger view. It supports the Insert FX handling, Track Remotes and display of the dedicated bo Bitwig devices for metering.
The devices have to be download and installed from the links below.

**Download:** [bo-master.zip](https://github.com/bo3k/bo-bitwig/releases/latest/download/bo-master.zip). It needs Framework: Panels 0.3.0-dev.6 or later, which comes with Patchbay (see Install). Its meters come from the devices [bo LUFS](devices/bo-lufs), [bo Spectrum](devices/bo-spectrum) and [bo Scope](devices/bo-scope).

**bo Master Toggle** belongs to bo Master's files: a shortcut that shows or hides bo Master with one key (Settings > Shortcuts > Panel Management > Toggle bo Master). It is a mod of its own: [master-bo-toggle.zip](https://github.com/bo3k/bo-bitwig/releases/latest/download/master-bo-toggle.zip).

**Fixes and improvements** in 0.2.0-dev.3: an equalizer's frequency grid in the spectrum and the spectrogram; the new Toggle bo Master shortcut ([details](mods/bo-master#fixes-and-improvements)).

### [Save Incrementally](mods/save-incrementally)

<img src="mods/save-incrementally/media/file-menu.png" alt="Save Incrementally in the File menu" width="260">

Saves the project as its next numbered version: `Mix_009` becomes `Mix_010`, if the name doesn't end on a digit it will add one.

**Download:** [save-incrementally.zip](https://github.com/bo3k/bo-bitwig/releases/latest/download/save-incrementally.zip)

### [Insert Device via Shortcut](mods/insert-device-via-shortcut)

<img src="mods/insert-device-via-shortcut/media/shortcuts.png" alt="The Insert Device actions in Settings > Shortcuts" width="520">

A shortcut for every Bitwig effect and instrument. You choose the keys.

**Download:** [insert-device-via-shortcut.zip](https://github.com/bo3k/bo-bitwig/releases/latest/download/insert-device-via-shortcut.zip)

## Devices

![bo Spectrum, bo Scope, bo LUFS and bo Safety](devices/media/master-fx-devices.png)

| Device | Type | What it does | Download |
|---|---|---|---|
| [bo Curve](devices/bo-curve) | Audio FX | 1st modding test, a custom saturator with three characteristics. It also has three skins | [bo-Curve.bwdevice](https://github.com/bo3k/bo-bitwig/releases/latest/download/bo-Curve.bwdevice) |
| [bo Safety](devices/bo-safety) | Audio FX | Safety limiter for the master. Protects speakers and ears from sudden loud peaks | [bo-Safety.bwdevice](https://github.com/bo3k/bo-bitwig/releases/latest/download/bo-Safety.bwdevice) |
| [bo LUFS](devices/bo-lufs) | Audio FX | Loudness meter: momentary, short-term, integrated, true peak. Required for bo Master | [bo-LUFS.bwdevice](https://github.com/bo3k/bo-bitwig/releases/latest/download/bo-LUFS.bwdevice) |
| [bo Spectrum](devices/bo-spectrum) | Audio FX | 31-band spectrum with an equalizer's frequency grid. Required for bo Master | [bo-Spectrum.bwdevice](https://github.com/bo3k/bo-bitwig/releases/latest/download/bo-Spectrum.bwdevice) |
| [bo Scope](devices/bo-scope) | Audio FX | Goniometer or Stereo Tree, and correlation meter. Required for bo Master | [bo-Scope.bwdevice](https://github.com/bo3k/bo-bitwig/releases/latest/download/bo-Scope.bwdevice) |

**Fixes and improvements** in bo Spectrum 1.1: an equalizer's frequency grid; no more dark vertical lines across the graph ([details](devices/bo-spectrum#fixes-and-improvements)).

**All five in one:** [bo-devices.zip](https://github.com/bo3k/bo-bitwig/releases/latest/download/bo-devices.zip) · ** Three bo Master meter devices** (LUFS, Spectrum, Scope): [bo-master-devices.zip](https://github.com/bo3k/bo-bitwig/releases/latest/download/bo-master-devices.zip)

## Grid modules

| Module | Category | What it does | Download |
|---|---|---|---|
| [bo EQ1](modules/bo-eq1) **(beta)** | Filter | One EQ band for the Grid: low shelf, bell, high shelf or tilt, with a curve display. Minimum phase, no latency | [bo EQ1.bwmodule](https://github.com/bo3k/bo-bitwig/raw/main/modules/bo-eq1/bo%20EQ1.bwmodule) |
| [bo Comp](modules/bo-comp) **(beta)** | Level | VCA bus compressor for the Grid in the manner of the SSL bus compressor, with a transfer curve and gain-reduction meter. No latency | [bo Comp.bwmodule](https://github.com/bo3k/bo-bitwig/raw/main/modules/bo-comp/bo%20Comp.bwmodule) |

## Install

**With [Patchbay Launcher](https://github.com/arius77R/patchbay-launcher):** in Sources → Mods → **+ Add**, type `bo3k/bo-bitwig` and click **Check**. The mods then show in its Mods tab, the devices in its Devices tab.

**By hand:**

1. **Patchbay (BML)** 0.36.0-dev.17 or later, with **Framework: Panels 0.3.0-dev.6** or later for bo Master. Until a Patchbay release includes that version, take `panel-management-framework-0.3.0-dev.6.zip` from [Patchbay's 0.36.0-dev.17 release](https://github.com/shaboogen-dev/Patchbay/releases) and add it with **Add Mod…**; it replaces the Panels already there.
2. **Mods:** on Patchbay's Mods page, click **Add Mod…** (or drop the zips on its window), then tick the mods.
3. **Devices:** put the `.bwdevice` files in a folder and add that folder under **Tools > Device Folders** in Patchbay.
4. **Grid modules:** put the `.bwmodule` files in the same folder and restart Bitwig; they show in the Grid's module browser.

All downloads are also on the [Releases](https://github.com/bo3k/bo-bitwig/releases) page.

---

Building from source: [BUILDING.md](BUILDING.md).

Licence: [MIT](LICENSE), © 2026 Bo.
