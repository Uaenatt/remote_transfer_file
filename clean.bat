@echo off
REM ========================================
REM Clean Build Files
REM ========================================

echo ========================================
echo Clean Build Files
echo ========================================
echo.

echo [INFO] Cleaning temporary build files...
echo.

REM Delete PyInstaller build directory
if exist "build" (
    echo [CLEAN] build\
    rd /s /q "build"
)

REM Delete Python cache
if exist "__pycache__" (
    echo [CLEAN] __pycache__\
    rd /s /q "__pycache__"
)

for /d /r . %%d in (__pycache__) do @if exist "%%d" (
    echo [CLEAN] %%d
    rd /s /q "%%d"
)

REM Delete .pyc files
for /r . %%f in (*.pyc) do @if exist "%%f" (
    echo [CLEAN] %%f
    del /q "%%f"
)

echo.
echo [INFO] Delete built executable?
echo        dist\RemoteFileTransfer.exe
echo.
choice /C YN /M "Delete dist directory"

if errorlevel 2 (
    echo [KEEP] dist\
) else (
    if exist "dist" (
        echo [CLEAN] dist\
        rd /s /q "dist"
    )
)

echo.
echo ========================================
echo [DONE] Cleanup complete!
echo ========================================
echo.
pause
