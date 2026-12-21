![The Notepad](https://github.com/amelieguildmasterbevara-cloud/AmelieNotepad/blob/main/AmelieNotepad.jpg)

# AmelieNotepad

An ultra-lightweight (~30 MB RAM) custom code and text editor CTRL-C and CTRL-V friendly all in purpose braindead slave to AI text editor. Floating bear trigger, skin-driven scrollbars, custom protected highlights, and exact focus-loss rules

## Key Features

* **Quick Find & Edit:** Press (`Ctrl+V`) in the search box to paste copied text. If exactly one match is found, the search bar closes and you can instantly edit that text in your document, If you tab out you still have the highlight when you come back in.
* **Strict, Misclick-Proof Highlighting:** Mouse double-clicks and triple-clicks never accidentally select words or rows. Selections only happen when you explicitly trigger them (`Ctrl + Q` for 1 word, `Ctrl + A` / `Alt + A` for the whole file, or an intentional click-and-drag) and are immediately locked, so clicking inside a highlight never clears it or moves your cursor until you click outside or press `Esc`.
* **Alt-Tab Focus Protection:** Opening the Search (`Ctrl + F`) or Go-To Line (`Ctrl + G`) bar lets you jump through code quickly, and losing window focus (such as Alt-Tabbing back into a game) automatically
dismisses the bars so your editor view is never obstructed when you return.
* **Don't make extra spaces when you copy things from websites:** Search a block and then tab out to copy a text to replace it with then hop back on or if you have pin activated click to activate the notepad then paste.
* **Duplicate / Multi-Match Warning Highlights:** Searching a single unique match keeps your normal skin highlight (and locked selection behavior), while multiple matches—or a capped `2000+` scan—automatically flip `search_hit` and `search_active` into high-contrast warning colors so duplicate hits stand out immediately.
* **Search with Clickable Row Pills:** Highlights all matches across the file and displays clickable line pills (`L42`, `L188`, etc.) directly inside the search bar for one-click jumping.
* **Restore to Opened Version (`Ctrl + R`):** Put the file back exactly as it was when you opened it, with a confirmation first. `Ctrl + Z` brings your edits back if you restore by mistake.
* **Single-Instance Window, Auto-Save & File-Switch Protection:** Opening another file from Windows Explorer forwards it into your existing window instead of spawning duplicate windows. If the window is minimized or in the background, it is restored and brought to the front with focus. If your current file has unsaved edits, it automatically saves and creates a backup before switching. Saves on exit.
* **Bear:** Toggleable bear that does nothing but lets you simulate having clicked the highlights.
* **Instant Gutter Row Markers & Change Tracking:** Click any line number in the gutter (or press `F2`) to toggle a row marker on that line, and press `F3` to jump to the next marked line. After the last mark it wraps back to the first.

## Keyboard Shortcuts

| Shortcut | Action |
| :--- | :--- |
| **`Ctrl + Q`** | Select & lock 1 word (`token`) at cursor |
| **`Ctrl + E`** | Smart select & lock `FunctionName(args)` at cursor |
| **`Ctrl + A`** / **`Alt + A`** | Select & lock entire file |
| **`Ctrl + C`** / **`Ctrl + V`** | Copy or paste-replace locked selection |
| **`Ctrl + S`** | Save file (with pre-save backup) |
| **`Ctrl + O`** | Open file |
| **`Ctrl + R`** | Restore file to how it was when opened |
| **`Ctrl + F`** | Toggle Search & clickable row pills |
| **`Ctrl + G`** | Toggle Go-To Line bar |
| **`Ctrl + T`** | Toggle always-on-top pin |
| **`F2`** | Toggle row marker on current line |
| **`F3`** | Jump to next marked row (wraps to the first) |
| **`F5`** | Jump to the beginning of the row |
| **`Esc`** | Close Search / Go-To bar, or clear active highlight |
| **`Left Arrow Key`** | Moves highlight 1 space or removes 1 space to left
| **`Right Arrow Key`** | Inverted

## Building the Standalone `.exe` (Windows)

```bash
pip install pyinstaller
python -m PyInstaller --noconsole --clean --onefile --icon="AmelieNotepad.ico" --add-data "AmelieNotepad.ico;." --add-data "AmelieNotepad.png;." --add-data "Background.png;." --name "AmelieNotepad" AmelieNotepad.py
```
