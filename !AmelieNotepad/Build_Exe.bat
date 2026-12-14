@echo off
cd /d "%~dp0"
python -m PyInstaller --clean --noconsole --onefile --icon="AmelieNotepad.ico" --add-data "AmelieNotepad.ico;." --add-data "AmelieNotepad.png;." --name "AmelieNotepad" AmelieNotepad-v15.py
if exist "dist\AmelieNotepad.exe" (
    copy /Y "dist\AmelieNotepad.exe" "%~dp0AmelieNotepad.exe"
    echo.
    echo Built AmelieNotepad.exe successfully!
)
pause
