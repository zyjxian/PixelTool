@echo off
setlocal

cd /d "%~dp0"

where py >nul 2>nul
if errorlevel 1 (
  echo [ERROR] Python Launcher ^(py^) not found. Install Python 3.13+ from python.org first.
  exit /b 1
)

if not exist ".venv" (
  echo [INFO] Creating virtual environment...
  py -3 -m venv .venv
  if errorlevel 1 exit /b 1
)

echo [INFO] Activating virtual environment...
call ".venv\Scripts\activate.bat"
if errorlevel 1 exit /b 1

echo [INFO] Installing dependencies...
python -m pip install --upgrade pip
python -m pip install -r requirements-windows.txt
if errorlevel 1 exit /b 1

echo [INFO] Building Windows package...
python -m PyInstaller --clean --noconfirm GrayPixelTool.spec
if errorlevel 1 exit /b 1

echo [DONE] Build finished.
echo Output: dist\GrayPixelViewerWin\
exit /b 0
