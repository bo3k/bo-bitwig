# Interface: bo Master

https://github.com/user-attachments/assets/1be3e125-fb3e-419e-9922-86086e3542f7

Made for and tested on Bitwig 6.1.10 (Windows x64); compiled against Bitwig 6.1.4's names, which Patchbay translates, so it also runs on 6.1.4 and 6.1.7. Needs **Framework: Panels** 0.3.0-dev.6 or later, which comes with Patchbay (it brings Framework: Settings and Framework: Actions and Menus with it). Its meters come from the devices **bo LUFS**, **bo Spectrum** and **bo Scope**.

A panel with the master track's strip: a VU meter, fader, pan, peak and RMS meters with peak hold, and the master's inserts with their windows.

Its greys come from Bitwig's theme, so a custom theme changes them as it changes Bitwig's own panels; so do the orange (Bitwig's accent, also in the meters' orange range and the peak-hold lines), the meter colours and the text. Fixed on purpose: the VU's White and Vintage styles, the spectrum's blue, and the dark text on a bright track colour or a lit button.

![What's new in 0.4.0: large and small meters, readouts, arrangeable analyzers, the Stereo Tree, adjustable width, Mono / Stereo](media/bo-master-0.4.jpg)

![bo Master beside the Mixer, with bo Spectrum, bo Scope and bo LUFS in the device panel](media/bo-master.png)

## Where it appears

bo Master is a full-height **column of its own** between the main area and the **browser side** (the Browser, Project, Studio I/O and Mappings panels). It is shown by default; its width and whether it is shown are saved with the project.

- **Its button** sits with the browser side's buttons in the bottom bar, set apart from them by a divider. A click shows it alone, **Cmd/Ctrl-click** adds or removes it, and **right-click** gives its scale (75% to 200%, also in **Settings > User Interface > Panel Scale**).
- **Show bo Master** and **Add or Remove bo Master in the Split** are actions (Settings > Shortcuts, the Commander).
- **Toggle bo Master** shows or hides it with one key, as a click on its button does. It comes with the separate mod [bo Master Toggle](../master-bo-toggle), which belongs to bo Master's files: install both. Assign the key in Settings > Shortcuts > Panel Management.
- Drag the divider beside it for its width. In a narrow column the strip stacks: VU, header, inserts with the latency under the last one, then a separator and the fader section under it: pan, readouts, fader and meters. Drag the separator up or down to size the fader section (for example to start it level with the device panel's top); the height is kept in bo Master's settings, and a double-click on the separator goes back to the default. Made wider than it is tall, the VU, inserts and pan move to the left of the fader and meters.
- With **Panel: Choose Sides** putting the browser on the left, bo Master moves with it. With **Panel: Separate Browser Panels**, it is one more column after Bitwig's.
- A project saved with bo Master shown still opens in Bitwig without mods.

## Files

- **Everything in one:** [bo-master-complete.zip](https://github.com/bo3k/bo-bitwig/releases/latest/download/bo-master-complete.zip): `master-bo-<version>.zip`, `master-bo-toggle-<version>.zip` and the devices bo LUFS, bo Spectrum and bo Scope. Add the two mod zips with **Add Mod…**, put the devices in your device folder.
- **bo Master:** `master-bo-<version>.zip` (or `bo-master.zip`, the newest under a name that doesn't change).
- **bo Master Toggle:** `master-bo-toggle-<version>.zip` (or `master-bo-toggle.zip`): the Toggle bo Master shortcut. A mod of its own, so it can be left out.
- **Devices** for the meters: bo LUFS, bo Spectrum and bo Scope (`bo-master-devices.zip` holds all three).

## Fixes and improvements

**1.0.0** (2026-12-08)
- The big meters and the header line up with Bitwig's own on the mixer's master strip (checked at 100 % and 125 % interface scale): the same height, the same dB scale (0, 6, 12 … 60, 72, 84, +6 dB at the top) and the same header height. The height is worked out as Bitwig's is (what the strip's other parts leave, which changes with the scale and the master's devices), fitted to the mixer with the panel under it at its usual height: resize or hide that panel and the two differ. They still give way when the fader section needs the room.
- The meters' data streams stop when the panel is hidden or its window is rebuilt (before, they kept running unread, one more set per rebuild) and start again when it shows.
- The once-a-second searches for bo LUFS, bo Spectrum and bo Scope walk a device's objects only every tenth time while the same device is still there.
- More of the panel follows the theme: the meter gradient (Meter Normal, Meter Yellow, the accent, Meter Clipping; the code for this existed but was never called), the side signal's blue (Panel Blue), the solo button (Monitoring buttons color), the readout's value (Light Text). Fixed on purpose: the VU's Light and Vintage faces and the spectrogram's B/W and Magma gradients.
- The debug log is off by default, and limited when on. Before, every installation wrote `%LOCALAPPDATA%\Bitwig Studio\master-bo.log` without end (about two lines every 10 s). To turn it on, make an empty file `master-bo.debug` in that folder (or set the environment variable `BO_MASTER_DEBUG=1`); it is noticed within 5 s, no restart. At 512 KB the log becomes `master-bo.log.1` and a new one starts, so it never takes more than 1 MB. An old `master-bo.log` can be deleted.

**0.4.0** (2026-12-06)
- **Mono / Stereo** icons in place of the PAN label: they switch Bitwig's Studio Monitoring **Mono** (listening only, (L + R) / 2). The companion shortcut **Toggle Mono (Studio Monitoring)** is in bo Master Toggle 0.2.0.
- Every orange follows the theme's accent: the lit buttons, the meters' orange range and the peak-hold lines.
- The spectrogram is smoother: where Bitwig's analyser updates less often than the rows, the rows ease from one analyser frame to the next instead of repeating it, with twice as many colour steps.
- The spectrogram's first gradient is called **Bitwig** (was Orange).
- Removed: support for bo LUFS versions before its oscilloscope readout, and the Stereo Tree from older bo Scope revisions (it needs bo Scope revision 3).

**0.3.0-beta.1** (2026-12-05, beta)
- **Stereo Tree**, a second mode of the goniometer: the stereo picture per frequency (pan line and width band). Needs bo Scope revision 3.
- The goniometer's mode and bo Scope's Mode buttons are one setting.
- **Readout** on hover over the spectrum, the spectrogram and the Stereo Tree: frequency, note and level.

**0.2.0-dev.3** (2026-11-29)
- The spectrum and the spectrogram have an equalizer's frequency grid: lines at 20, 30 … 90 Hz, 100, 200 … 900 Hz, 1k … 9k, 10k and 20k, the decades (100, 1k, 10k) brighter, labelled 20, 50, 100, 200, 500, 1k, 2k, 5k, 10k, 20k. The spectrogram's lines are faint, so the picture stays readable, in both orientations.
- New companion mod **bo Master Toggle**: a shortcut that shows or hides bo Master.

## The strip

- **VU:** at the top, the master's level on VU needles, with a VU meter's ballistics: a needle reaching 99% of a step in 300 ms, with about 1.3% overshoot. Its deflection is proportional to the level, as on an analogue VU (0 VU at about 71% of the arc, +3 VU at its end, the red zone from 0 to +3).
  - **PRE** (the default) reads the master's input: its device chain's input meter, before the inserts, so the VU shows what arrives at the master. **POST** reads the mixer's meter, after the inserts and the fader (the value Bitwig's controller API gives its VU meter observers). Click **PRE** / **POST** on the strip at the bottom of the VU to switch; the choice is kept. PRE? means the chain's input meter isn't available, and the VU shows POST.
  - Its faces are in Bitwig's theme greys: the darkest grey for the face, the theme's text for the printing and needle, the theme's clipping red for the red zone, and a lighter grey for the strip at the bottom with the channel and the reference. A custom theme follows.
  - Left and right have a face each; where there is room for one face only, both needles share it (left in the text colour, right in Bitwig's orange), labelled L/R.
  - **Click the reference's value** (orange, on the strip) to choose 0 VU: -18 dBFS (the default), -14, -12, -9 or -20 dBFS. -9 dBFS is +4 dBu on an interface where 0 dBFS = +13 dBu. The choice is kept in bo Master's settings.
- **Spectrogram:** with **bo Spectrum** on a track, the master's spectrum over time, between the spectrum and the goniometer: 20 Hz to 20 kHz from left to right, the newest sound at the top. It uses bo Spectrum's stereo signal and stands still while the audio engine is off.
  - Its strip: **Slope** (0, 3 or 4.5 dB per octave, apart from the spectrum's), **Speed** (1x to 8x: 15 to 120 rows a second; between rows each frequency keeps its highest level, and where Bitwig's analyser updates less often than the rows, the rows ease from one analyser frame to the next) and the colours: **Bitwig** (from the strip's grey through the theme's accent to white, the default), **B/W** and **Magma** (matplotlib's colour map of that name). **Down** / **Left** chooses its orientation: the newest sound at the top, scrolling down, with the frequencies across; or at the right, scrolling left, with the frequencies upwards. Click a value for the next one; the choices are kept.
  - A click on the picture folds it to a bar; a click on the bar opens it again.
- **Goniometer / Stereo Tree:** with **bo Scope** on a track. Click **Gonio** / **Tree** at the left of its strip to switch. The choice is kept, and it is the same setting as bo Scope's own Mode buttons: a change on either side shows on the other.
  - **Gonio:** L and R as a cloud of points, mid up and side across, with the correlation (-1 .. +1) on the strip.
  - **Tree:** the stereo picture per frequency, from bo Scope's own spectrum analysers (bo Scope revision 3 or later). Frequency goes up (20 Hz at the bottom, 20 kHz at the top), the pan across (L, C, R). A line runs up the centre; each frequency pulls it to where it sits between L and R (its equal-power pan, from the levels of L and R there), and a filled band shows how wide it is (from the L/R correlation: mono or panned material is a thin line, uncorrelated stereo spreads to about 70 % of each side). Values are averaged over about 250 ms and across about a sixth of an octave.
  - Only what stands out counts: an analyser spreads every tone into the other frequencies (about 24 dB below it, falling quickly above it and hardly below it), so a frequency pulls the line only where it is louder than what its louder neighbours leak there. Leakage, content more than 60 dB below the loudest frequency and near silence stay on the centre line. Where L and R stay out of phase (correlation below -0.4) the band turns red.
  - A click on the picture folds it to a bar; a click on the bar opens it again.
- **Readout:** hover over the spectrum, the spectrogram or the Stereo Tree for the frequency under the pointer, its nearest note (A4 = 440 Hz) and its level in dB (white; M and S in M/S mode). The spectrogram also shows how long ago that row was, the tree the pan and width.
- **Header:** the master's colour and name. Click it to select the master track, so the device panel shows its chain.
- **Inserts:** the master's devices in chain order.
  - The dot switches a device on (yellow, as on Bitwig's device headers) or off (grey).
  - On a plug-in (of any format), Bitwig's window button (the one on a plug-in's device header) on the right opens or closes the plug-in's window. It is orange while the window is open. Bitwig's own devices have no window, so no button.
  - Click a name to select the insert: it is highlighted, as in Bitwig's device panel, and **Delete** or **Backspace** deletes it (one undo step). A click anywhere else in bo Master ends the selection.
  - **Double-click** a name to show the insert in Bitwig's device panel (the panel opens if it is hidden).
  - Drag a name up or down to move the insert in the chain.
  - When they don't all fit, the last row says how many more there are.
- **Latency:** under the last insert, the master's latency in ms, as the device panel shows it.
- **Pan:** a bar from the centre in Bitwig's orange, with the value (C, L23, R40...).
  - Drag sideways; hold **Shift** for fine steps.
  - **Double-click** or **Alt-click** resets it to the centre.
- **Mono / Stereo:** where the PAN label was, two icons: one circle (mono) and two overlapping circles (stereo); the one in effect lights in Bitwig's accent. They switch the **Mono** button of Bitwig's Studio Monitoring panel (it follows that button, and the button follows them; the setting belongs to the audio setup, so it stays when the project changes): Bitwig's own mono for listening, L and R summed to (L + R) / 2, never in a bounce or export.
- **Folding the VU:** a click anywhere else on the VU folds it to a bar labelled VU Meter, in the MASTER header's grey, giving its room to the inserts; a click on the bar opens it again. The state is kept.
- **Fader and meters,** in Bitwig's mixer style and on its scale: labels 0, 6, 12, 18, 24, 36 and ∞ (dB below 0), +6 dB at the top, at the same heights as in Bitwig's mixer.
  - **The fader** is a bar in Bitwig's orange (the theme's accent), darkened, filled up to its level, with a line in the full orange on top. The level in dB is over it, in orange.
  - Drag up or down from anywhere on the bar: it moves with the pointer, without jumping to the click. Hold **Shift** for fine steps.
  - **Double-click** or **Ctrl-click** (Cmd on macOS) resets it to 0 dB. A drag is one undo step, as a controller's touch, move and release.
  - **The meters** are the two thin strips, left and right, in the theme's meter colours (normal, yellow from -9 dB, clipping above 0 dB). The lighter bar is the peak; the solid bar in it is the RMS. The line above is the peak hold: it stays 1.5 s, then falls at 20 dB/s.
  - The light over each meter turns to the clipping colour when that channel has gone above 0 dBFS. The readout over the meters is the highest peak since the last reset.
  - **Click the readout or a clip light** to reset the clips, the hold and the highest peak.

## What is kept

Nothing goes into the project: the panel reads and sets the master track as Bitwig's own controls do. Its place and size are kept by Framework: Panels with the project's view settings, as Bitwig's own panels' are. Peak readings start again when the panel is built again (a new window or project).

## Limits

- The meters and the VU read Bitwig's display-rate peak and RMS values: the VU's ballistics are bo Master's, on top of the RMS Bitwig sends. LUFS loudness needs the audio itself and is planned with a meter device on the master.

## Moving the VU and the LUFS section

Each has a small orange triangle at its right end (the VU: in its bottom strip, or in the folded bar), pointing where a click moves it:
- **VU**: three places: **top** (right under MASTER, above the big meters), **middle** (under the big meters; two triangles, up and down) and **bottom** (right above the fader section, above the LUFS section when that is at the bottom too). Without big meters, top and middle are the same place. 
- **LUFS**: under the VU (triangle down) or right above the fader section (triangle up).

The VU's bottom strip (L/R, PRE/POST, 0 VU = ...) uses a font 2 smaller than the rest.

## Big meters

The three bars at the right end of the MASTER header are Bitwig's **Show Big Meters**: a click shows or hides them (orange while shown, grey while hidden). Where they sit, above or below the VU, is set with the VU's triangles (see above).

The MASTER header stays on top either way. The big meters have their own height (about a third of the panel, at most 320 at 100%). When the separator is dragged up so far that the fader section needs their room, they get shorter (down to 60) and the inserts, the VU and the rest above keep their size and move up with it; only then do the inserts give up rows. They show the peak lighter, the RMS solid and the peak hold as a line, on Bitwig's big-meter scale: +6 dB at the top, 0 to -30 dB in even steps, then -36, -42, -48, -60 and -inf, with marks beside the digits and right of the meters. While they are shown, the fader section has the fader and its scale only (no meters and no peak readout). The state is kept. A click on the big meters resets the peaks.

