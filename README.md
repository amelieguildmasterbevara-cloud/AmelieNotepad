![The Notepad](https://github.com/amelieguildmasterbevara-cloud/AmelieNotepad/blob/main/Screenshot%202026-12-26%20113254.png)

# AmelieNotepad

A fast, Ctrl+C / Ctrl+V-friendly code and text editor built around AI round-trips—featuring a floating bear trigger, skin-driven scrollbars, custom protected highlights, and strict copy/paste rules. **v200+**

- **Fast copy-paste workflow:** Built for rapid AI prompt/code round-trips (Ctrl+C, Ctrl+V, paste-replace, and safe clipboard handling) so you can copy or swap snippets with minimal friction.
- **Auto-save & row markers:** Minimizing, opening a new file, or closing saves your work. Add row markers to jump between them with `F2` / `Shift+F2`—even on a locked file. Double-click the bear to open search in a locked file.
- **Ctrl+S minigame:** Pressing `Ctrl+S` can trigger a minigame where you guess which rows mark up or chase the jackpot.

---

> **Disclaimer:** Not trying to be a bloated IDE.

## Windows Setup

1. Download any GIF and name it `Bear.gif` (or `bear.gif`), then place it in your app folder.
2. Build or place `!AmelieNotepad.exe` in your app folder (for example, `C:\Users\e546tsaz\Desktop\!AmelieNotepad\!AmelieNotepad.exe`).
3. Put a shortcut to `!AmelieNotepad.exe` in your Startup folder (`Win+R` → `shell:startup`).
4. Create `!AmelieNotepad.ahk` in your folder with the AutoHotkey v2 script below (requires [AutoHotkey v2](https://www.autohotkey.com/)):

```autohotkey
#Requires AutoHotkey v2.0
#SingleInstance Force

global AmelieExe := "C:\Users\e546tsaz\Desktop\!AmelieNotepad\!AmelieNotepad.exe"

$F9:: {
    ; Optional: minimize other windows to show the desktop first.
    ; Uncomment the next lines if you want that behavior:
    ; Send "#d"
    ; Sleep 80

    if WinExist("ahk_exe !AmelieNotepad.exe") {
        WinShow
        WinRestore
        WinActivate
        return
    }

    Run '"' AmelieExe '"'
}
