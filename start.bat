@echo off
chcp 65001 >nul
echo ========================================
echo 遠端檔案傳輸應用程式
echo Remote File Transfer Application
echo ========================================
echo.

REM 檢查 Python 是否安裝
python --version >nul 2>&1
if errorlevel 1 (
    echo [錯誤] 找不到 Python！
    echo 請先安裝 Python 3.10 或更新版本
    echo 下載網址：https://www.python.org/downloads/
    echo.
    pause
    exit /b 1
)

echo [資訊] Python 已安裝
python --version
echo.

REM 檢查依賴套件是否安裝
echo [資訊] 檢查依賴套件...
python -c "import PyQt6" >nul 2>&1
if errorlevel 1 (
    echo [警告] 尚未安裝依賴套件
    echo [資訊] 正在安裝依賴套件...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo [錯誤] 安裝依賴套件失敗
        pause
        exit /b 1
    )
    echo [完成] 依賴套件安裝完成
    echo.
)

echo [資訊] 啟動應用程式...
echo.

REM 執行應用程式
python src\main.py

if errorlevel 1 (
    echo.
    echo [錯誤] 應用程式執行時發生錯誤
    echo 請查看日誌檔案：%USERPROFILE%\.file_transfer\logs\
    echo.
    pause
)
