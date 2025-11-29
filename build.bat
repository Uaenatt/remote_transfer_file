@echo off
REM ========================================
REM Build Remote File Transfer Application
REM ========================================

echo ========================================
echo Building Remote File Transfer .exe
echo ========================================
echo.

REM Check Python installation
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found!
    echo Please install Python 3.10 or newer
    pause
    exit /b 1
)

echo [INFO] Python version:
python --version
echo.

REM Create virtual environment if not exists
if not exist "venv" (
    echo [INFO] Creating virtual environment...
    python -m venv venv
    if errorlevel 1 (
        echo [ERROR] Failed to create virtual environment
        pause
        exit /b 1
    )
    echo [SUCCESS] Virtual environment created
    echo.
)

REM Activate virtual environment
echo [INFO] Activating virtual environment...
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo [ERROR] Failed to activate virtual environment
    pause
    exit /b 1
)
echo.

REM Install dependencies
echo [INFO] Installing dependencies...
pip install -r requirements.txt
if errorlevel 1 (
    echo [ERROR] Failed to install dependencies
    pause
    exit /b 1
)
echo [SUCCESS] Dependencies installed
echo.

REM Clean old build files
echo [INFO] Cleaning old build files...
if exist "build" rd /s /q "build"
if exist "dist" rd /s /q "dist"
echo.

REM Build with PyInstaller
echo [INFO] Starting build process...
echo [INFO] This may take several minutes...
echo.

pyinstaller file_transfer.spec

if errorlevel 1 (
    echo.
    echo [ERROR] Build failed!
    echo Please check the error messages above
    pause
    exit /b 1
)

echo.
echo ========================================
echo [SUCCESS] Build completed!
echo ========================================
echo.
echo Executable file location:
echo   dist\RemoteFileTransfer.exe
echo.
echo File size:
for %%A in ("dist\*.exe") do echo   %%~zA bytes
echo.
echo You can now:
echo   1. Copy dist\RemoteFileTransfer.exe anywhere
echo   2. Share with other Windows 10/11 users
echo   3. Run without Python installation
echo.
echo Note: First run requires admin rights for OpenSSH
echo.

REM Deactivate virtual environment
call deactivate
pause
