# bo-bitwig

Mods, devices and Grid modules for Bitwig Studio on Windows. They run with the Patchbay mod loader (BML) on **Bitwig 6.1.4, 6.1.7 and 6.1.10**.

**Downloads:** [Mods](#mods) · [Devices](#devices) · [Grid modules](#grid-modules) · [Install](#install) · [All releases](https://github.com/bo3k/bo-bitwig/releases) · [Changelog](CHANGELOG.md)

<table>
  <tr>
    <td valign="top"><img src="/mods/bo-master/media/bo-master.png" alt="bo Master 0.4.0" height="1200"></td>
    <td valign="top">
      <img src="modules/media/grid.gif" alt="bo Grid modules in an FX Grid" width="430"><br>
      <img src="devices/bo-artificial/media/bo-artificial.png" alt="bo Artificial" width="430"><br>
      <img src="devices/bo-curve/media/bo-curve.gif" alt="bo Curve" width="430"><br>
      <table>
        <tr>
          <td valign="top"><img src="mods/used-plugins-paths/media/plug-ins.png" alt="Plug-in Locations" height="460"></td>
          <td valign="top">
            <img src="devices/bo-safety/media/bo-safety.png" alt="bo Safety" height="225"><br>
            <img src="devices/bo-scope/media/bo-scope.png" alt="bo Scope" height="225">
          </td>
        </tr>
      </table>
    </td>
  </tr>
</table>

## Mods

| Mod | What it does | Download |
|---|---|---|
| [bo Master](mods/bo-master) 0.4.0 | The master track's strip, always visible beside Bitwig's browser: VU, loudness, spectrum, spectrogram, goniometer or Stereo Tree, fader, pan, Mono / Stereo and the master's plug-ins. Needs Framework: Panels 0.3.0-dev.6 (comes with Patchbay) and the devices bo LUFS, bo Spectrum and bo Scope | [bo-master.zip](https://github.com/bo3k/bo-bitwig/releases/latest/download/bo-master.zip) |
| [bo Master Toggle](mods/master-bo-toggle) 0.2.0 | Part of bo Master: shortcuts that show or hide bo Master and switch Mono | [master-bo-toggle.zip](https://github.com/bo3k/bo-bitwig/releases/latest/download/master-bo-toggle.zip) |
| [Save Incrementally](mods/save-incrementally) | File menu: saves the project as its next numbered version (`Mix_009` → `Mix_010`) | [save-incrementally.zip](https://github.com/bo3k/bo-bitwig/releases/latest/download/save-incrementally.zip) |
| [Insert Device via Shortcut](mods/insert-device-via-shortcut) | A shortcut for every Bitwig effect and instrument (plus Tool, Chain, Pro-Q 4). You choose the keys | [insert-device-via-shortcut.zip](https://github.com/bo3k/bo-bitwig/releases/latest/download/insert-device-via-shortcut.zip) |
| [Plug-in Locations](mods/used-plugins-paths) **(in development)** | The Project panel's Plug-ins tab shows where each plug-in is used (double-click goes there), plus Delete Selected / Delete All, also for missing plug-ins | [used-plugins-paths.zip](https://github.com/bo3k/bo-bitwig/releases/latest/download/used-plugins-paths.zip) |

**bo Master complete:** [bo-master-complete.zip](https://github.com/bo3k/bo-bitwig/releases/latest/download/bo-master-complete.zip) has the bo Master mod, bo Master Toggle (its shortcuts) and the three meter devices bo LUFS, bo Spectrum and bo Scope, all in one download.

<img src="mods/bo-master/media/bo-master.png" alt="bo Master beside the Mixer, with bo Spectrum, bo Scope and bo LUFS" width="720">

<img src="mods/used-plugins-paths/media/plug-ins.png" alt="Plug-in Locations" height="380"> <img src="mods/save-incrementally/media/file-menu.png" alt="Save Incrementally in the File menu" height="200">

## Devices

![bo Spectrum, bo Scope, bo LUFS and bo Safety](devices/media/master-fx-devices.png)

| Device | Type | What it does | Download |
|---|---|---|---|
| [bo Artificial](devices/bo-artificial) | Audio FX | Artificial double tracking after the Abbey Road tape method: a varispeed double that can play ahead of the source (beta) | [bo-Artificial.zip](https://github.com/bo3k/bo-bitwig/releases/latest/download/bo-Artificial.zip) |
| [bo Curve](devices/bo-curve) | Audio FX | 1st modding test, a custom saturator with three characteristics. It also has three skins | [bo-Curve.zip](https://github.com/bo3k/bo-bitwig/releases/latest/download/bo-Curve.zip) |
| [bo Safety](devices/bo-safety) | Audio FX | Safety limiter for the master. Protects speakers and ears from sudden loud peaks | [bo-Safety.zip](https://github.com/bo3k/bo-bitwig/releases/latest/download/bo-Safety.zip) |
| [bo LUFS](devices/bo-lufs) | Audio FX | Loudness meter: momentary, short-term, integrated, true peak. Required for bo Master | [bo-LUFS.zip](https://github.com/bo3k/bo-bitwig/releases/latest/download/bo-LUFS.zip) |
| [bo Spectrum](devices/bo-spectrum) | Audio FX | 31-band spectrum with an equalizer's frequency grid. Required for bo Master | [bo-Spectrum.zip](https://github.com/bo3k/bo-bitwig/releases/latest/download/bo-Spectrum.zip) |
| [bo Scope](devices/bo-scope) | Audio FX | Goniometer or Stereo Tree, and correlation meter. Required for bo Master | [bo-Scope.zip](https://github.com/bo3k/bo-bitwig/releases/latest/download/bo-Scope.zip) |

**The three bo Master meter devices** (LUFS, Spectrum, Scope): [bo-master-devices.zip](https://github.com/bo3k/bo-bitwig/releases/latest/download/bo-master-devices.zip)

## Grid modules

![bo Reverb, bo Compressor, bo Convolution and bo EQ1](modules/media/grid-all.png)

| Module | Category | What it does | Download |
|---|---|---|---|
| [bo EQ1](modules/bo-eq1) **(beta)** | Filter | One EQ band: low shelf, high shelf, peak or tilt, with a curve display. Minimum phase, no latency | [bo-EQ1.zip](https://github.com/bo3k/bo-bitwig/releases/latest/download/bo-EQ1.zip) |
| [bo Compressor](modules/bo-comp) **(beta)** | Level | VCA bus compressor in the manner of the SSL bus compressor, with a transfer curve and gain-reduction meter. No latency | [bo-Compressor.zip](https://github.com/bo3k/bo-bitwig/releases/latest/download/bo-Compressor.zip) |
| [bo Reverb](modules/bo-verb) **(beta)** | Delay/FX | Stereo reverb: Plate, Room and Hall, with a waterfall display. Fully wet, no latency | [bo-Reverb.zip](https://github.com/bo3k/bo-bitwig/releases/latest/download/bo-Reverb.zip) |
| [bo Convolution](modules/bo-conv) **(beta)** | Delay/FX | Convolution reverb on Bitwig's own engine: impulse browser and drag and drop, time range and volume envelope, Tune, Pre-Delay. Fully wet | [bo-Convolution.zip](https://github.com/bo3k/bo-bitwig/releases/latest/download/bo-Convolution.zip) |

Each module's zip has its compact and large versions. **All four in one:** [bo-grid-modules.zip](https://github.com/bo3k/bo-bitwig/releases/latest/download/bo-grid-modules.zip)

## Install

**With [Patchbay Launcher](https://github.com/arius77R/patchbay-launcher):** in Sources → Mods → **+ Add**, type `bo3k/bo-bitwig` and click **Check**. The mods then show in its Mods tab, the devices in its Devices tab.

**By hand:**

1. **Patchbay (BML)** 0.36.0-dev.17 or later, with **Framework: Panels 0.3.0-dev.6** or later for bo Master. Until a Patchbay release includes that version, take `panel-management-framework-0.3.0-dev.6.zip` from [Patchbay's 0.36.0-dev.17 release](https://github.com/shaboogen-dev/Patchbay/releases) and add it with **Add Mod…**; it replaces the Panels already there.
2. **Mods:** on Patchbay's Mods page, click **Add Mod…** (or drop the zips on its window), then tick the mods.
3. **Devices:** put the `.bwdevice` files in a folder and add that folder under **Tools > Device Folders** in Patchbay.
4. **Grid modules:** put the `.bwmodule` files in the same folder and restart Bitwig; they show in the Grid's module browser.

---

Building from source: [BUILDING.md](BUILDING.md). Licence: [MIT](LICENSE), © 2026 Bo.
