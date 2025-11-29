# 建立可執行檔指南 (.exe)

本指南說明如何將遠端檔案傳輸應用程式打包成獨立的 Windows 可執行檔。

## 🎯 建置目標

建立一個獨立的 `.exe` 檔案，可以：
- ✅ 在任何 Windows 10/11 電腦上執行
- ✅ 無需安裝 Python
- ✅ 無需安裝依賴套件
- ✅ 單一檔案即可分享與使用
- ✅ 保留管理員權限請求（用於 OpenSSH 安裝）

## 📋 系統需求

### 建置環境需求：
- Windows 10 或更新版本
- Python 3.10 或更新版本
- 至少 2GB 可用硬碟空間
- 網路連線（用於下載 PyInstaller）

### 執行環境需求（最終使用者）：
- Windows 10 或更新版本
- 無需 Python（已包含在 .exe 中）

## 🚀 快速建置

### 方法 1：使用批次檔（推薦）

最簡單的方法，只需雙擊：

```bash
雙擊 build.bat
```

建置腳本會自動：
1. 檢查 Python 安裝
2. 安裝 PyInstaller（如果需要）
3. 清理舊的建置檔案
4. 建立新的可執行檔
5. 顯示建置結果

### 方法 2：手動建置

```bash
# 1. 安裝 PyInstaller
pip install pyinstaller

# 2. 執行建置
pyinstaller file_transfer.spec
```

## 📁 建置輸出

建置完成後，您會看到以下目錄結構：

```
remote_getting_file/
├── build/                    # 暫存建置檔案（可刪除）
├── dist/                     # 輸出目錄
│   └── 遠端檔案傳輸.exe     # ⭐ 最終可執行檔
└── file_transfer.spec        # PyInstaller 設定檔
```

## 📦 可執行檔資訊

### 檔案大小
- 預計大小：約 80-150 MB
- 包含完整的 Python 執行環境和所有依賴套件

### 包含的元件
- Python 3.10+ 執行環境
- PyQt6 GUI 框架
- Paramiko SSH/SFTP 客戶端
- 所有網路、安全性、傳輸模組
- 繁體中文 UI 資源

## 🎮 使用可執行檔

### 分享給其他使用者

1. 找到建置好的檔案：
   ```
   dist\遠端檔案傳輸.exe
   ```

2. 複製到任何位置或分享給其他人

3. 直接雙擊執行即可使用

### 首次執行

⚠️ **重要提醒**：

- 首次執行時會要求**管理員權限**
- 這是用於自動安裝 OpenSSH 伺服器
- 允許 UAC 提示後會自動完成設定

### 防火牆設定

如果 Windows 防火牆提示：
- 點選「允許存取」
- 確保勾選「私人網路」

## 🔧 進階設定

### 自訂圖示

1. 準備一個 `.ico` 圖示檔案（建議 256x256 像素）

2. 編輯 `file_transfer.spec`：
   ```python
   exe = EXE(
       ...
       icon='path/to/your/icon.ico',  # 加入圖示路徑
       ...
   )
   ```

3. 重新建置

### 自訂應用程式資訊

可以建立版本資訊檔案來顯示更多程式資訊：

1. 建立 `version_info.txt`（使用工具如 `pyi-grab_version`）

2. 編輯 `file_transfer.spec`：
   ```python
   exe = EXE(
       ...
       version_file='version_info.txt',
       ...
   )
   ```

### 減小檔案大小

如果需要更小的檔案：

1. 安裝 UPX 壓縮工具：https://upx.github.io/

2. PyInstaller 會自動使用 UPX 壓縮（已在 spec 中啟用）

3. 可以減少約 30-40% 的檔案大小

## 🧹 清理建置檔案

建置完成後可以刪除暫存檔案：

```bash
# 刪除建置目錄（保留 dist）
rd /s /q build
rd /s /q __pycache__
```

或保留原始碼，只保留可執行檔：
```bash
# 只需要這個檔案
dist\遠端檔案傳輸.exe
```

## 🐛 疑難排解

### 建置失敗：找不到模組

**問題**：PyInstaller 無法找到某些 Python 模組

**解決方法**：
1. 確認已安裝所有依賴套件：
   ```bash
   pip install -r requirements.txt
   ```

2. 檢查 `file_transfer.spec` 中的 `hiddenimports` 列表

3. 如果缺少特定模組，加入到 `hiddenimports`：
   ```python
   hiddenimports=[
       'missing_module_name',
       ...
   ]
   ```

### 可執行檔無法執行

**問題**：雙擊 .exe 後沒有反應或立即關閉

**解決方法**：
1. 使用命令列執行查看錯誤訊息：
   ```bash
   cd dist
   "遠端檔案傳輸.exe"
   ```

2. 檢查 Windows 事件檢視器中的應用程式錯誤

3. 確認執行環境是 Windows 10/11

### 防毒軟體誤報

**問題**：防毒軟體將 .exe 標記為可疑檔案

**原因**：PyInstaller 打包的程式有時會被誤判

**解決方法**：
1. 將檔案加入防毒軟體的白名單
2. 使用程式碼簽章（需要簽章憑證）
3. 向防毒軟體廠商回報誤判

### 檔案太大

**問題**：可執行檔超過 200 MB

**解決方法**：
1. 安裝並使用 UPX 壓縮
2. 檢查是否包含不必要的依賴套件
3. 考慮使用 `--onedir` 模式（會建立資料夾而非單一檔案）

## 📝 spec 檔案說明

`file_transfer.spec` 是 PyInstaller 的設定檔，主要設定：

### 重要參數：

```python
# 要求管理員權限
uac_admin=True          # 用於 OpenSSH 安裝

# 不顯示命令列視窗
console=False           # GUI 應用程式

# 啟用 UPX 壓縮
upx=True                # 減小檔案大小

# 隱藏匯入的模組
hiddenimports=[...]     # PyInstaller 無法自動偵測的模組
```

## 🎓 技術細節

### PyInstaller 工作原理

1. **分析階段**：分析 Python 程式碼和依賴關係
2. **收集階段**：收集所有需要的檔案和模組
3. **打包階段**：將 Python 直譯器、程式碼、依賴套件打包成單一執行檔
4. **引導階段**：建立引導程式，在執行時解壓並執行

### 單一檔案 vs 目錄模式

**單一檔案模式**（目前使用）：
- ✅ 方便分享和部署
- ✅ 只有一個 .exe 檔案
- ❌ 啟動稍慢（需要解壓到暫存）
- ❌ 檔案較大

**目錄模式**（可選）：
- ✅ 啟動較快
- ✅ 更新方便
- ❌ 需要整個資料夾
- ❌ 檔案散落

要切換到目錄模式，修改 spec：
```python
exe = EXE(
    pyz,
    a.scripts,
    # 移除 a.binaries, a.zipfiles, a.datas
    ...
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    name='遠端檔案傳輸'
)
```

## 📊 建置檢查清單

建置前確認：
- [ ] 所有 Python 程式碼都能正常執行
- [ ] 已安裝所有依賴套件
- [ ] `file_transfer.spec` 設定正確
- [ ] 有足夠的硬碟空間（至少 2GB）

建置後測試：
- [ ] 可執行檔能正常啟動
- [ ] GUI 介面顯示正確
- [ ] 繁體中文顯示正常
- [ ] OpenSSH 自動安裝功能正常
- [ ] 裝置探索功能正常
- [ ] 檔案傳輸功能正常
- [ ] 在另一台電腦上測試（無 Python 環境）

## 🚀 自動化建置

如果需要經常建置，可以建立自動化腳本：

```batch
@echo off
REM 自動建置並複製到發布目錄
call build.bat
if not errorlevel 1 (
    echo 複製到發布目錄...
    xcopy /Y "dist\遠端檔案傳輸.exe" "C:\Release\"
    echo 建置完成並已複製！
)
```

## 📞 取得協助

如果遇到問題：
1. 查看 PyInstaller 官方文件：https://pyinstaller.org/
2. 檢查 `build` 目錄中的日誌檔案
3. 在命令列執行以獲得詳細錯誤訊息
4. 查看專案的 GitHub Issues

---

**建置時間**：首次建置約 3-5 分鐘
**版本**：1.0.0
**更新日期**：2025
