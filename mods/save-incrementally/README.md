# Project: Save Incrementally

**File > Save Incrementally**, right after Save as. Its icon is Save as with a second plus.

![Save Incrementally in Bitwig's File menu](media/file-menu.png)

It saves the project as a new file in the same folder:

- If the name ends in a number, the number goes up by one and keeps its digits: `Mix_009` → `Mix_010`, `Mix_3` → `Mix_4`.
- Otherwise `_001` is appended: `Mix` → `Mix_001`.

A name that is already taken is skipped. The project continues under the new file, as with Save As. A project that was never saved opens Bitwig's Save dialog.

It is also an action in the **File** category of Settings > Shortcuts, where you can give it a key.

## Requirements

- Version 1.0.0 (2026-12-08; the mod itself is unchanged since 0.1.0-dev.3).
- Made for and tested on Bitwig Studio 6.1.10 (Windows x64); compiled against 6.1.4's names, which Patchbay translates, so it also runs on 6.1.4 and 6.1.7.
- Framework: Actions and Menus (`action-menu-composition-framework`) 0.7.0-dev.1 or later.
