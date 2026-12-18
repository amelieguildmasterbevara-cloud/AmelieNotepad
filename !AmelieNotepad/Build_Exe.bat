@echo off
cd /d "%~dp0"
python -m pip install pyinstaller
python -m PyInstaller --noconsole --clean --onefile --icon="AmelieNotepad.ico" --add-data "AmelieNotepad.ico;." --add-data "AmelieNotepad.png;." --name "AmelieNotepad" AmelieNotepad-v20.py
if exist "dist\AmelieNotepad.exe" (
    copy /Y "dist\AmelieNotepad.exe" "%~dp0AmelieNotepad.exe"
    echo.
    echo Built AmelieNotepad.exe successfully!
) else (
    echo.
    echo ERROR: Build failed! Check the message above.
)
pause