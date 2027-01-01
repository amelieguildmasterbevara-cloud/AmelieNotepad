@echo off
cd /d "%~dp0"
python -m pip install pyinstaller
python -m PyInstaller --noconsole --clean --onefile --icon="AmelieNotepad.ico" ^
  --hidden-import=subprocess ^
  --hidden-import=PIL.JpegImagePlugin ^
  --collect-all=pystray ^
  --add-data "AmelieNotepad.ico;." ^
  --add-data "AmelieNotepad.png;." ^
  --add-data "Bear.gif;." ^
  --add-data "README.md;." ^
  --add-data "Build_Exe.bat;." ^
  --name "!AmelieNotepad" AmelieNotepad.py
if exist "dist\!AmelieNotepad.exe" (
    copy /Y "dist\!AmelieNotepad.exe" "%~dp0!AmelieNotepad.exe"
    echo.
    echo Built !AmelieNotepad.exe successfully!
) else (
    echo.
    echo ERROR: Build failed! Check the message above.
)
pause