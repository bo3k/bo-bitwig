# Building from source

For people who want to change or rebuild the mods and devices. To just use them, take the files from the [Releases](https://github.com/bo3k/bo-bitwig/releases) page; see the [README](README.md).

## Layout

| Folder | What |
|---|---|
| `mods/<mod>/` | A mod: `mod.json`, `build.json`, `src/` (Java), `package/` (files copied into the mod), `media/` (pictures, shipped with the mod so Patchbay's README viewer shows them). |
| `devices/<device>/` | A device: the built `.bwdevice`, `media/`, and `source/` with its build script, Nitro DSP and SkSL drawings. |
| `modules/<module>/` | A Grid module: the built `.bwmodule` and `source/` with its build script, Nitro DSP, SkSL display and a numpy reference of the DSP. |
| `tools/mod-build/` | JDK 21 stand-ins for the BML mod kit. |
| `tools/device-gen/` | The device generator and helpers. |

## Mods

Built with `tools/mod-build`:

- `CompileJar` makes compile-only stubs from your installed `bitwig.jar`. The stubs and the jar stay on your machine; `.gitignore` keeps them out.
- `Finish` rewrites the stub package and lists the `opens` a mod needs.
- `build-mod.sh <mod folder> [framework …]` assembles the installable mod folder and a Patchbay zip (one top folder named after the mod's ID, as Add Mod… requires).

bo Master compiles against Framework: Panels 0.3.0-dev.6 (`build-mod.sh mods/bo-master panel-management-framework`, with that version's `helper.jar` from Patchbay); bo Master Toggle against Framework: Actions and Menus and Framework: Panels (`build-mod.sh mods/master-bo-toggle action-menu-composition-framework panel-management-framework`); Save Incrementally and Insert Device via Shortcut against Framework: Actions and Menus; bo ProjectPanelPlugins needs no framework (`build-mod.sh mods/bo-project-panel-plugins`).

bo Master Toggle calls Framework: Panels' click handler for bo Master's button (`Stack.clicked`), which isn't part of the framework's API, by reflection. If a framework version changes it, the shortcut logs why and does nothing.

`uses.tsv` (written by the build) lists the Bitwig names a mod uses; Patchbay translates only those to the installed Bitwig version, so a name missing from it fails when that code runs. Mods are built against Bitwig 6.1.4's names; Patchbay translates them to the other versions itself. They are made for and tested on 6.1.10.

Two things Patchbay's translation doesn't cover:

- **Override a Bitwig method only in the class that extends Bitwig's class directly.** Patchbay renames an override only there; in a subclass of the mod's own class (`Row extends MyWidget extends dve`) it keeps its 6.1.4 name and Bitwig never calls it, with nothing in the log. Put the override in the direct subclass and have it call a method of your own.
- **Call an inherited interface method through the interface that declares it** (`((OLR) device).K_()`, not `device.K_()` on a `jsd`): the version maps list a method under its declaring type only. Check `uses.tsv` against `maps/windows-<version>-map1/remap/windows-6.1.4__windows-<version>.tsv.gz`.

### For Patchbay Launcher

[Patchbay Launcher](https://github.com/arius77R/patchbay-launcher) finds the mods in this repo's releases ([its rules](https://github.com/arius77R/patchbay-launcher/blob/main/docs/PUBLISHING.md)):

- Each mod is one release file `<mod-id>-<version>.zip`, as `build-mod.sh` writes it (`master-bo-0.2.0-dev.1.zip`). A changed mod gets a new version; a released file is never replaced.
- The finished `mod.json` of each mod, copied from the build output, is at `<mod-id>/mod.json` at the top of the repo (`master-bo/`, `master-bo-toggle/`, `save-incrementally/`, `insert-device-via-shortcut/`, `bo-project-panel-plugins/`). The source stays in `mods/`. `used-plugins-paths/` is kept for the released versions of bo ProjectPanelPlugins under its old name, Plug-in Locations (up to 0.1.0-dev.7).
- Each mod's name starts with one of the Launcher's categories (`Interface: bo Master`, `Interface: bo Master Toggle`, `Project: Save Incrementally`, `Commands: Insert Device via Shortcut`, `Project: bo ProjectPanelPlugins`), and its frameworks are in `requires`.
- The devices are found as the `.bwdevice` files in the repo. The Launcher takes each one's type and description from the device table in the top README (`| [name](…) | Type | What it does |`), and its picture from `previews/<name>.png`.

## Devices

Each device stores its DSP as Nitro source in Bitwig's own syntax, and Bitwig compiles it when it loads the device. Bitwig 6.1.7 changed the precompiled form, so a precompiled device from one version doesn't load in the other; source loads in all of them (6.1.4, 6.1.7, 6.1.10).

Build scripts are in each device's `source/` folder: Python 3.10+, and [bitwig-nitro-tools](https://github.com/blakebratcher/bitwig-nitro-tools) installed with `pip install -e .` or named in `BITWIG_NITRO_TOOLS`.

- **bo Artificial:** `python build_bo_artificial.py` writes `out/bo Artificial.bwdevice` (the file in the repo; no theme-grey step). It strips the C2PA chunk some file transfers add to `art/logo.png`.
- **bo Curve:** `python build_bo_sat.py` writes `out/bo Curve.bwdevice`; then `python ../../../tools/device-gen/theme_greys.py curve "out/bo Curve.bwdevice" "../bo Curve.bwdevice"` gives the file in the repo. The Vintage skin's images are made from the renders in `satv5/` with `python make_sat_background.py satv5`.
- **bo Safety:** `python build_bo_safety_limiter.py`, then `theme_greys.py safety`.
- **bo Scope:** `python build_bo_scope.py`, then `theme_greys.py scope` and `scope_wiring.py <in> <out>`, in that order.
- **bo LUFS:** `python build_bo_lufs.py`, then `reset_buttons.py lufs`, `theme_greys.py lufs`, `lufs_scopes.py <in> "../../bo-scope/bo Scope.bwdevice" - <out>` and `scope_wiring.py <in> <out>`, in that order.
- **bo Spectrum:** `python build_bo_spectrum.py`, then `theme_greys.py spectrum`. Its face and grid are one drawing (`bo_spectrum_grid.sksl`) under the four band drawings (`bo_spectrum_bars.sksl`), which draw only the bars and curves: four translucent faces side by side overlapped by a pixel where Bitwig rounds their edges, which showed as dark lines.

`tools/device-gen` (since 2026-11-29) has everything these scripts use: trigger buttons, value readouts, Bitwig's scope and spectrum displays, label fonts, Inspector controls, the FFT size, the device's `revision`. With it, each script above rebuilds the `.bwdevice` in the repo byte for byte (checked for bo Curve, bo Safety, bo Scope and bo LUFS; bo Spectrum 1.1 is a new build).

A device's `revision` (metadata `revision_no`) is its version for Patchbay Launcher: raise it with each released change (bo Curve 1.1 and bo Spectrum 1.1 are revision 2).

### bo LUFS's values for bo Master

`tools/device-gen/lufs_scopes.py` gives bo LUFS two of Bitwig's oscilloscopes, fed by four audio outputs of its DSP (M and S, I and TP), which bo Master reads. It used to pass them through hidden readout parameters, but a value the DSP sends to a parameter is an undoable change in Bitwig, ten a second. Run it after `theme_greys.py`; the `.bwdevice` in the repo has both.

### The oscilloscopes' time base and trigger

`tools/device-gen/scope_wiring.py <in> <out>` is the last step for bo Scope and bo LUFS (since bo Scope revision 5 and bo LUFS revision 3). It connects each oscilloscope's Frequency input to the code's `sc_hz` output (sample rate / 100: one sample a column) and its Trigger Index to a constant holding 2 (Free). Without it both inputs read 0. On x64 the oscilloscope then still records one sample a column; on Apple Silicon a column then takes 8,388,608 samples, and bo Master's goniometer and LUFS meter stay empty. The script's header has what was measured.

### Reset buttons

No Bitwig button style draws nothing, and a hidden button takes no clicks (`tools/device-gen` has no test for it; it was checked in Bitwig with a test device). `reset_buttons.py lufs|spectrum <in> <out>` keeps bo LUFS's reset buttons only under its readouts, whose dark boxes cover them, and gives bo Spectrum an ordinary Reset button. `spectrum_layout.py <in> <new nitro> <out>` then lays out bo Spectrum's bottom rows (Hold label with Off, Plot / 1/3 Oct. under Stereo / M/S, a square Reset at the right) and changes its DSP to match.

### Theme greys

`tools/device-gen/theme_greys.py <device> <in> <out>` makes a built device's greys follow Bitwig's theme (`lufs`, `spectrum`, `scope`, `safety`, `curve`, `magnetic`). A drawing can't read the theme, so each grey is drawn as black or white over what Bitwig draws under it; in the default theme it looks exactly as before. bo Curve's Bitwig skin gets its own themed graph. Run it on a fresh build; the `.bwdevice` files in the repo are already patched.

## Grid modules

A Grid module (`.bwmodule`) is built like a device, with the same generator and the same Nitro and SkSL; Bitwig loads it from the device folders and lists it in the Grid's module browser. It differs from a device in:

- **The file:** document type `application/bitwig-module`, header document version 202 (`00ca`, a device's is 207), `device_id` `module:<uuid>` (without the `module:` prefix Bitwig's library indexer takes the file for a device and crashes), `sort_order` a byte, and one of the Grid's categories in `device_category` (I/O, Display, Phase, Data, Oscillator, Random, LFO, Envelope, Filter, Shaper, Delay/FX, Mix, Level, Pitch, Math, Logic).
- **The jacks:** `audio_destination_atom` (an input) and `audio_source_atom` (an output), channel count 6; drawn by port items on the panel's edges, an input's `related_attenuator` being the knob beside it.
- **Audio:** a Grid port carries four stereo frames per call, `f32<2>[4]`; the Grid's rate is `4 * EC.samplerate`.
- **Key tracking:** a device-input proxy (`PITCH_IN`) whose `amount_control` is the Key Tracking knob, as in Bitwig's SVF.
- **Panel expressions** (`DEVICE_NAME`, `<PARAM>_display`, `<JACK>_connected`, `KEYTRACK`) set the title, value readouts, enabled knobs and icons, as Bitwig's modules do.

- **Colour:** a drawing can't read the module's colour. Behind each display sit tiles of Bitwig's `blockade.svg` in the colour INHERIT; the drawing is opaque dark and lets them through where it draws (`gridmod.colour_fill`). The tiles are visible only while the input is connected (`IN_connected` on `is_visible`, 0x18A5): the browser's thumbnail runs no shaders and would show the bare colour. A boolean expression on opacity (0x1A70, a number) crashes Bitwig.
- **Sizes:** panel geometry is in whole units (about 5 px); a display item is drawn at least about 5 units wide whatever its rect, so a narrow meter has to live inside a wider drawing (bo Compressor). Labels have a font (0x1C14: NORMAL 0, BOLD 1, SMALL 2, ITALIC 3); choosers show icons with label style 1 (0x1871) and an icon file name from `resources/icons/device` per option (0x265F).
- **Compact and large:** every module's builder takes `--compact`. The compact module carries the plain name (`bo EQ1`), the large one `_large`; each keeps its own pinned UUID (`bo-modules/<module>-compact` and `bo-modules/<module>`).

- **Build:** in `modules/<module>/source`, `python build_bo_<module>.py --compact` and `python build_bo_<module>.py` write `out/<name>.bwmodule` and `out/<name>_large.bwmodule`, the repo's files byte for byte. bo EQ1's compact module draws the Tilt icon itself (two inline SVGs over the chooser, grey and red for selected), so nothing goes into Bitwig's folders; `icons/bo_tilt.svg` is the same icon as a file. Only the build of a device needs bitwig-nitro-tools' Nitro compiler; the Grid module builders import it but don't call it. `python reference.py` checks the DSP (and for bo EQ1 the display).

## Releases

Each release holds everything, in two forms:

- **For Patchbay Launcher:** each mod as `<mod-id>-<version>.zip` (above).
- **For the download links in the READMEs** (`releases/latest/download/<file>`), the same files under names that never change: every item as a zip: the mods as `bo-master.zip`, `master-bo-toggle.zip`, `save-incrementally.zip`, `insert-device-via-shortcut.zip`, `bo-project-panel-plugins.zip`; each device as `bo-<Name>.zip` (`bo-Artificial.zip`, `bo-Curve.zip`, `bo-Safety.zip`, `bo-LUFS.zip`, `bo-Spectrum.zip`, `bo-Scope.zip`, holding the `.bwdevice` with its real name); each Grid module as `bo-<Name>.zip` (`bo-EQ1.zip`, `bo-Compressor.zip`, `bo-Reverb.zip`, `bo-Convolution.zip`, with the compact and large `.bwmodule`). Groups: `bo-master-devices.zip` (bo LUFS, bo Spectrum, bo Scope), `bo-grid-modules.zip` (all modules) and `bo-master-complete.zip` (the bo Master and bo Master Toggle mod zips plus the three meter devices).

Old releases stay: Patchbay Launcher reads the versioned mod files from all of them.

A release must not be marked as a pre-release, or `latest` skips it.

## Not in this repo

- Bitwig's files: `bitwig.jar`, stubs or classes made from it, and Bitwig's own resources.
- Patchbay (BML), its frameworks and other people's mods.
- bo Magnetic.
