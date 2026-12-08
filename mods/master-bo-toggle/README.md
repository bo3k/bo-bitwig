# Interface: bo Master Toggle

Part of [bo Master](../bo-master)'s files.

Two shortcuts. **Toggle bo Master** shows or hides the **bo Master** panel, the same as clicking its button in the bottom bar: it shows bo Master alone, or hides it when it is already shown alone.

**Assign a key:** Settings > Shortcuts > **Panel Management** > **Toggle bo Master**. It has no key of its own. It is also in the Commander.

Framework: Panels' own **Show bo Master** only shows the panel; this one also hides it.

**Toggle Mono (Studio Monitoring)** switches the **Mono** button of Bitwig's Studio Monitoring panel, the same switch as bo Master's mono / stereo icons: Bitwig's own mono for listening, (L + R) / 2, never in a bounce or export. Also no key of its own: Settings > Shortcuts > **Panel Management** > **Toggle Mono (Studio Monitoring)**.

Needs **Interface: bo Master** (0.2.0-dev.2 or later), **Framework: Panels** and **Framework: Actions and Menus**. Made for and tested on Bitwig 6.1.10 (Windows); compiled against Bitwig 6.1.4's names, which BML's map pack translates, so it also runs on 6.1.4 and 6.1.7.

**How it works:** it calls Framework: Panels' own click handler for bo Master's button. That handler isn't part of the framework's API, so the mod reaches it by reflection. If a later framework version changes it, the shortcut does nothing and the mod's log says why; nothing else is affected.

**Download:** [master-bo-toggle.zip](https://github.com/bo3k/bo-bitwig/releases/latest/download/master-bo-toggle.zip)

## Fixes and improvements

**1.0.0** (2026-12-08): version 1.0, no change to the mod itself.

**0.2.0** (2026-12-06): new shortcut **Toggle Mono (Studio Monitoring)**.

**0.1.0-dev.1** (2026-11-29): first version.
