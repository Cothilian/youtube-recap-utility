@echo off
cd /d "%~dp0"
py -3 -m pip install -r requirements.txt
if errorlevel 1 goto fail
py -3 -m PyInstaller --noconfirm --clean --onefile --windowed --collect-all tzdata --add-data "README.md;." --add-data "app.ico;." --icon app.ico --version-file version_info.txt --name YouTubeRecap recap.py
if errorlevel 1 goto fail
echo Finished: dist\YouTubeRecap.exe
pause
exit /b 0
:fail
echo Build failed. Install Python 3.11 or newer from python.org and retry.
pause
exit /b 1
