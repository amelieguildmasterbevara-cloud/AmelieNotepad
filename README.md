![The Notepad](https://github.com/amelieguildmasterbevara-cloud/AmelieNotepad/blob/main/Screenshot%202026-12-26%20113254.png)

# AmelieNotepad

A custom code and text editor CTRL-C and CTRL-V friendly all in purpose braindead slave to AI text editor. Floating bear trigger, skin-driven scrollbars, custom protected highlights, and exact fast copy paste rule setlist. v200+ — Allrounder, polished
- Fast copy-paste workflow: Built for rapid AI-prompt/code round-trips (Ctrl+C, Ctrl+V, paste-replace, and safe clipboard handling) — pretty much from my testing I can copy or delete whatever AI tells me and don't have to think about it.
- Minimizing the program or opening a new file saves the files as well as closing. Putting row markers btw you can jump to them by F2 or Shift F2 then locking the file lets you jump through your row markers on a locked file. You can double press the bear to open search in locked file.
- You can get a minigame if you Ctrl-S the file; you can guess which rows mark up or try go for the jackpot.
- You can use Readme's as scrap books save as and they immediately gets respawned. Opening the cube (right clicking the C2 button and left clicking the blue box spawns a new Readme.md.)
---
Disclaimer: Not trying to be a bloated IDE

> - Windows Setup step: Download any gif online and name it `Bear.gif or bear.gif`. Create an Exe file. Type `shell:startup` in Explorer and add a shortcut of the exe in there. Create your favorite I need to read this book and name it README.md and place it in the folder. You're done.
```autohotkey
global AmelieExe := "C:\Users\YourUsername\Desktop\!AmelieNotepad\!AmelieNotepad.exe"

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
```
4. put a shortcut of the !AmelieNotepad.ahk also in `shell:startup`. Your done sry for convoluted way.
