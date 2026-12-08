# bo ProjectPanelPlugins

<img src="media/plug-ins.png" alt="Show All: where each plug-in is used" height="520"> <img src="media/missing.png" alt="Missing: Delete Selected / Delete All" height="520">

Extends the **Plug-ins** tab of Bitwig's Project panel (Settings · Info · Sections · Files · Plug-ins).

## Where is each plug-in used?

Every plug-in in the list gets a small triangle. Click it (or double-click the name) to unfold the plug-in: one line per device that uses it, with its place in the project:

`Drums › Drum Machine › Kick › Pro-Q 4`

Track, chains and container devices down to the device (the device's own name is added when it was renamed). Click a line to mark it (Shift- or Ctrl-click marks more), double-click it to go there: its track is selected and scrolled into view in the arranger, and the device is selected; nested chains (FX Layer layers, Chains, FX slots) on the way are opened, and the device panel scrolls to it. The number at the right of a plug-in says how many devices use it.

## Delete plug-ins

**Delete Selected** sits under the list in both views; **Missing** also has **Delete All**:

- **Delete Selected**: deletes every device of the selected plug-ins, and the device lines you marked (in Missing: only of missing plug-ins). Click a plug-in's name to select it; Shift-click or Ctrl-click (Cmd-click on macOS) to add or remove more.
- **Delete All** (Missing only): deletes every device whose plug-in is missing. Show All has no Delete All since 1.0.0: one click there removed every plug-in from the project.

Both are one undo step: Ctrl+Z brings the devices back.

## Notes

- Made for and tested on Bitwig 6.1.10; compiled against 6.1.4's names, which Patchbay translates, so it also runs on 6.1.4 and 6.1.7.
- Version 1.0.0 (2026-12-08). **Download:** [bo-project-panel-plugins.zip](https://github.com/bo3k/bo-bitwig/releases/latest/download/bo-project-panel-plugins.zip) (or `bo-project-panel-plugins-<version>.zip`).
- Until 0.1.0-dev.7 this mod was called **Plug-in Locations** (mod ID `used-plugins-paths`). Both change the same panel: remove the old one in Patchbay before adding this one.
- No frameworks needed.
