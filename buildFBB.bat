@echo off
cd /d "%~dp0"
py -m pip install -U wxPython pyinstaller || goto :fail
py -m PyInstaller --onedir --noconsole --noupx --clean -y --icon=flamebird.ico --collect-binaries wx --name FlameBird FlameBird.py || goto :fail
copy /y flamebird.ico dist\FlameBird\
if exist FlameBirdBrowser.png copy /y FlameBirdBrowser.png dist\FlameBird\
echo Done! Your app is dist\FlameBird\FlameBird.exe
pause
exit /b
:fail
echo Build failed. Read the error above.
pause