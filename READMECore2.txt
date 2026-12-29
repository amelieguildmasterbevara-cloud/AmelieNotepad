# AmelieNotepad: guide for AI assistants

A notepad app written in Python with tkinter, built into an .exe with PyInstaller (`Build_Exe.bat`).

## Non-negotiable priorities (read before editing)
1. **Preserve the notepad as dogfood for future tests:** Treat the existing editor workflows (locking, markers, search, protected highlights, undo checkpoints, backups, IPC, tray restore) as live regression dogfood. Do not strip or "simplify" working features out of refactors unless explicitly asked.
2. **Respect the two-brain separation (switch vs. lights):**
   - **The switch (routing/state):** Switching between `C1` and `C2` owns core routing, tab ownership, slot snapshots, and focus/window behavior. It must work cleanly *without* relying on visual lamps.
   - **The lights (indicators/theme):** Lamps, button colors, core themes are a separate presentation layer—treat them as their own item/concern rather than super important Gods.
3. **Protect the cube in its essence:**
   - The 6-sided 3D cube (`FRONT`, `RIGHT`, `BACK`, `LEFT`, `TOP`, `BOTTOM`) is the evolving workspace/launcher mirror, with `README.md` anchored as the `FRONT` baseline.
   - Keep the 6-file/face capacity discipline and mirror sync from the notepad intact.
   - **Click contract on `C2`:** Left-click switches cores and refreshes lamps/state without popping the 3D cube window; right-click activates `C2` and opens the 3D cube window.
   - Keep state/routing seams clean enough that a future cube-first startup does not require rewriting editor internals.

4. **Always keep the return between cores:**
   - Switching C1 to C2 and back must bring you to where you left that core: the same file, cursor position, scroll position and protected highlight. This feeling of coming back is essential.
   - Each core is a frozen project, and both stay in sync with their files. `_remember_place` and `_restore_place` in `an_tabs.py` do this; keep the calls in core switching, tab switching and file loading.
   - After changing cube, tab or file-loading code, test it: leave a place in each core, switch both ways and check that both come back.

## The core: the notepad itself
The editor is the core of this app. The cube is built around it. It is used for fast programming and pasting AI-written code, so editing must stay quick and safe. This section describes what the code does today.

**Editing and selection**
- A mouse selection becomes a "protected highlight" (`protected_range`), the app's own selection. Typing, Tab, Enter or paste replaces it; Backspace/Delete removes it; Left/Right steps it; Escape clears it.
- Double-click, triple-click and right-click in the text are disabled on purpose.
- Ctrl+V pastes over a highlight or at the cursor. Ctrl+Shift+V forces an exact paste.
- Copy, cut and paste must respect the protected highlight, not only the normal tkinter selection.

**Keys**
| Key | Action |
|---|---|
| Ctrl+O / Ctrl+S | Open / save |
| Ctrl+R | Restore the version from when the file was opened |
| Ctrl+Z, Alt+Z | Checkpointed undo |
| Ctrl+F | Search (Enter and Shift+Enter in the search box move through results) |
| Ctrl+G | Go to line |
| Ctrl+A, Alt+A | Select all as a highlight |
| Ctrl+M / Ctrl+Shift+M | Toggle a marker / mark a range |
| F2 / Shift+F2 | Next / previous marked line |
| Ctrl+T | Pin (always on top) |

**Safety features**
- A locked file blocks typing, paste and restore. Its saved markers cannot be removed.
- Backups go to the `Backups` folder next to the app, on open and on save. The newest 40 are kept.
- Unsaved changes are saved when switching files and when closing. Closing hides the app to the tray.
- Settings are stored in `AmelieNotepad_settings.json` next to the app.
- A second launch hands its file to the window that is already running.

**Cube details to know before editing**
- After startup, `load_file` refuses to open a file until a core (C1 or C2) has been chosen.
- `FRONT` always holds `README.md` (`_pin_readme_front` in `an_cube.py`). It cannot be cleared or replaced. Keep it that way.
- The app looks for this file under the name `READMECore2.txt`, so keep that name.
- Because `READMECore2.txt` doubles as both the C2 spec/anchor and this AI guide, don't overwrite it with a bare note.
- After applying a split, verify that the named hooks (`_remember_place`, `_restore_place`, `_pin_readme_front`) actually exist in `an_tabs.py` and `an_cube.py` so the doc doesn't drift from the code.

## How it fits together
`AmelieNotepad.py` defines the `AmelieNotepad` class. It inherits from the mixin classes in the `an_*.py` files, so all of them share the same `self`. A method in one file can call a method or use a variable from any other. Most state is set up in `__init__` in the main file.

## Files
| File | What it does |
|---|---|
| `AmelieNotepad.py` | Entry point (`main`), startup (`__init__`), core theme colors. Run and build this one. |
| `an_common.py` | App and resource folders, optional Pillow import, passing a file to an already running window |
| `an_skins.py` | Theme data and constants (port, default theme, opacity steps) |
| `an_scrollbar.py` | `SkinScrollbar`, the themed scrollbar |
| `an_ui.py` | Builds the window layout and widgets |
| `an_window.py` | Icons, bear card, minimize and restore, focus, dragging, resizing |
| `an_theme.py` | Applying themes, theme menu, opacity, always-on-top (pin) |
| `an_settings.py` | Loading and saving settings, window geometry, fonts |
| `an_files.py` | Open, save, save as, backups, restore opened version, window title |
| `an_lock.py` | Per-file lock |
| `an_events.py` | Event bindings, focus in and out, Escape |
| `an_search.py` | Search bar, matches, go to line, pasting into search |
| `an_editing.py` | Key handling, undo, status bar, scrolling |
| `an_clipboard.py` | Copy, cut, paste, paste indentation |
| `an_protected.py` | Protected highlight, mouse selection, drag scrolling |
| `an_markers.py` | Marked lines, gutter, jumping between marks, cube status |
| `an_tabs.py` | Tab bar, switching, saving and closing tabs |
| `an_cube.py` | Cube (multi-file) state, cube indicators, adding programs to cube sides |
| `an_cube3d.py` | The 3D cube window |
| `an_bear.py` | Bear image and animation, return to last click, cube 2 row, workspace right-click |
| `an_system.py` | Tray icon, closing the app, single-instance server, save hint |

## Rules when changing code
- Keep the mixin structure. Put a new method in the file that matches its job.
- Method names must be unique across all mixins, or one silently replaces another.
- A new `.py` file needs an import in the program. A new mixin also goes in the class list in `AmelieNotepad.py`.
- A new image or other asset needs an `--add-data` line in `Build_Exe.bat`.
- Add any imports a changed file needs at the top of that file.
- Only return the files or methods you changed, and don't remove existing features.
- Before touching `an_cube.py`, `an_cube3d.py`, or `C2` bindings, verify that left-click switch, right-click open, `README.md` on `FRONT`, and the 6-side mirror still hold.
