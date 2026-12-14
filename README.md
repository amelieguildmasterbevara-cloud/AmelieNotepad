# AmelieNotepad

An ultra-lightweight (~14 MB RAM) custom code and text editor built with Python and Tkinter, tailored for fast World of Warcraft addon editing (`.lua`, `.toc`, `.txt`) where **nothing highlights unless you explicitly tell it to** (`Ctrl + Q` for 1 word, `Ctrl + E` for smart function/call highlight, `Ctrl + A` / `Alt + A` for the whole file, or an intentional drag)—protected against misclicks, with Alt-Tab auto-dismissing search/go-to bars, instant gutter markers, and rolling backups.

## Key Features

* **Strict, Misclick-Proof Highlighting:** Mouse double-clicks and triple-clicks never accidentally select words or rows. Selections only happen when you explicitly trigger them (`Ctrl + Q`, `Ctrl + E`, `Ctrl + A` / `Alt + A`, or an intentional click-and-drag) and are immediately locked so clicking inside a highlight never clears it or moves your cursor until you click outside or press `Esc`.
* **60 FPS accelerated edge-scroll**
* **Smart Function & Call Selector (`Ctrl + E`):** Place your cursor anywhere on a function signature or call (such as `local function FindModernUnitHealthBar(unitFrame)`) and press `Ctrl + E` to automatically select and lock `FindModernUnitHealthBar(unitFrame)`—handling nested parentheses cleanly while ignoring `local function` prefixes.
* **Alt-Tab Focus Protection:** Opening the Search (`Ctrl + F`) or Go-To Line (`Ctrl + G`) bar lets you jump through code quickly, and losing window focus (such as Alt-Tabbing back into a game) automatically dismisses the bars so your editor view is never obstructed when you return.
* **Search with Clickable Row Pills:** Highlights all matches across the file and displays clickable line pills (`L42`, `L188`, etc.) directly inside the search bar for one-click jumping.
* **Instant Gutter Row Markers & Change Tracking:**
  * Click any line number in the gutter (or press `F2` / `F3`) to toggle glowing cyan row markers and cycle through them.
  * A live cyan indicator strip marks modified lines relative to your last save and clears automatically on `Ctrl + S`.
* **Single-Instance Window & File-Switch Protection:** Opening another file from Windows Explorer forwards it into your existing window instead of spawning duplicate windows. If your current file has unsaved edits, it automatically saves and creates a backup before switching.
* **Auto-Save & Rolling Backup History:** Automatically saves edits on file switch and exit, storing timestamped snapshots (`_onopen`, `_presave`, `_preswitch`) in a local `Backups/` folder.
* **Pin so its always on top toggle, Two skins**
* **Standalone & Portable:** Compiles cleanly into a single-file Windows `.exe` (~14 MB RAM) with zero runtime dependencies.

## Keyboard Shortcuts

| Shortcut | Action |
| :--- | :--- |
| **`Ctrl + Q`** | Select & lock 1 word (`token`) at cursor |
| **`Ctrl + E`** | Smart select & lock `FunctionName(args)` at cursor |
| **`Ctrl + A`** / **`Alt + A`** | Select & lock entire file |
| **`Ctrl + C`** / **`Ctrl + V`** | Copy or paste-replace locked selection |
| **`Ctrl + S`** | Save file (with pre-save backup) |
| **`Ctrl + O`** | Open file |
| **`Ctrl + F`** | Toggle Search & clickable row pills |
| **`Ctrl + G`** | Toggle Go-To Line bar |
| **`F2`** | Toggle temporary row marker on current line |
| **`F3`** | Jump to next marked row |
| **`Esc`** | Close Search / Go-To bar, or clear active highlight |

## Building the Standalone `.exe` (Windows)

```bash
pip install pyinstaller
python -m PyInstaller --noconsole --clean --onefile --icon="AmelieNotepad.ico" --add-data "AmelieNotepad.ico;." --add-data "AmelieNotepad.png;." --name "AmelieNotepad" AmelieNotepad-v15.py
```
