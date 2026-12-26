@echo off
cd /d "%~dp0"
python -m pip install pyinstaller
python -m PyInstaller --noconsole --clean --onefile --icon="AmelieNotepad.ico" ^
  --add-data "AmelieNotepad.ico;." ^
  --add-data "AmelieNotepad.png;." ^
  --add-data "Bear.gif;." ^
  --add-data "README.md;." ^
  --add-data "Build_Exe.bat;." ^
  --name "Amelie Notepad 1.0" AmelieNotepad.py
if exist "dist\Amelie Notepad 1.0.exe" (
    copy /Y "dist\Amelie Notepad 1.0.exe" "%~dp0Amelie Notepad 1.0.exe"
    echo.
    echo Built Amelie Notepad 1.0.exe successfully!
) else (
    echo.
    echo ERROR: Build failed! Check the message above.
)
pause