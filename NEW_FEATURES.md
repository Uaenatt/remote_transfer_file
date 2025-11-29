# 新增功能說明

本文件說明最新加入的三大功能，讓您的家用電腦可以作為常駐伺服器運作。

## ✨ 新增功能清單

### 1️⃣ 系統匣功能（Minimize to Tray）

**功能說明**：
- 關閉視窗時不會真的關閉程式，而是最小化到系統匣
- 程式在背景持續運作，隨時準備接收連線
- 從系統匣可以快速還原視窗或退出程式

**使用方式**：
1. 點擊視窗的「X」關閉按鈕 → 自動隱藏到系統匣
2. 雙擊系統匣圖示 → 還原主視窗
3. 右鍵系統匣圖示：
   - 顯示主視窗
   - 關於
   - 退出

**適用情境**：
- 家裡電腦：可以最小化到系統匣，不佔用桌面空間
- 不影響其他工作，隨時接收遠端連線

---

### 2️⃣ 開機自動啟動（Auto-Start with Windows）

**功能說明**：
- 電腦開機後自動執行程式
- 無需手動啟動，家裡電腦永遠待命
- 可以隨時啟用/停用

**使用方式**：

#### 方法 1：透過設定檔

編輯 `C:\Users\<您的使用者名稱>\.file_transfer\config.json`：

```json
{
  "start_with_windows": true
}
```

#### 方法 2：透過程式碼

在主視窗中呼叫：

```python
# 啟用開機自動啟動
window.toggle_autostart(True)

# 停用開機自動啟動
window.toggle_autostart(False)
```

#### 方法 3：手動設定（進階）

開啟 Windows「工作管理員」→「啟動」分頁，即可看到 `RemoteFileTransfer` 項目。

**技術細節**：
- 將程式路徑寫入 Windows 註冊表：
  ```
  HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\Run
  ```
- 鍵名：`RemoteFileTransfer`
- 鍵值：程式完整路徑

**適用情境**：
- 家裡電腦設定為自動啟動
- 電腦重開機後無需手動啟動程式
- 隨時可以從外地連回家

---

### 3️⃣ 系統通知（Windows Notifications）

**功能說明**：
- 裝置連線/離線時顯示通知
- 檔案傳輸完成時顯示通知
- 傳輸失敗時顯示警告通知

**通知類型**：

| 事件 | 通知標題 | 通知內容 |
|------|---------|---------|
| 裝置上線 | 裝置已連線 | {裝置名稱} 已連線 |
| 裝置離線 | 裝置已離線 | {裝置名稱} 已離線 |
| 檔案傳輸完成 | 傳輸完成 | 已完成傳輸：{檔案名稱} |
| 檔案傳輸失敗 | 傳輸失敗 | 傳輸失敗：{檔案名稱} |
| 收到檔案 | 收到檔案 | 來自 {裝置}：{檔案} |

**適用情境**：
- 程式最小化到系統匣時，仍能收到通知
- 知道何時有人連線到您的電腦
- 傳輸完成立即知道

---

## 🏠 家用電腦設定建議

如果您想要讓家裡的電腦當作「檔案伺服器」，建議這樣設定：

### 步驟 1：安裝並設定

1. 在家裡電腦安裝 `RemoteFileTransfer.exe`
2. 首次執行，完成 OpenSSH 安裝
3. 確認 Tailscale 已連線

### 步驟 2：啟用自動啟動

編輯配置檔：`C:\Users\<使用者>\.file_transfer\config.json`

```json
{
  "start_with_windows": true,
  "auto_start_sshd": true
}
```

或透過程式介面啟用（未來版本會加入 GUI 設定）。

### 步驟 3：最小化到系統匣

1. 啟動程式
2. 確認 SSH 服務正在運作
3. 點擊「X」關閉視窗（會自動最小化到系統匣）
4. 檢查系統匣是否有圖示

### 步驟 4：測試連線

從外地電腦：
1. 連接 Tailscale
2. 啟動 `RemoteFileTransfer.exe`
3. 應該會自動發現家裡的電腦
4. 第一次連線需要配對
5. 配對後即可傳輸檔案

---

## 📁 新增的檔案

### 1. `src/gui/system_tray.py`

系統匣圖示類別，提供：
- 系統匣圖示顯示
- 右鍵選單
- 通知功能
- 還原視窗功能

### 2. `src/utils/autostart.py`

開機自動啟動管理器，提供：
- 檢查自動啟動狀態
- 啟用自動啟動
- 停用自動啟動
- Windows 註冊表操作

### 3. `src/utils/strings.py` （更新）

新增字串：
- 系統匣相關字串（10+ 個）
- 通知訊息字串（10+ 個）
- 自動啟動相關字串
- 退出確認對話框字串

### 4. `src/gui/main_window.py` （更新）

新增方法：
- `init_system_tray()` - 初始化系統匣
- `show_from_tray()` - 從系統匣還原
- `hide_to_tray()` - 隱藏到系統匣
- `toggle_autostart()` - 切換自動啟動
- `quit_application()` - 安全退出程式
- `closeEvent()` - 更新為最小化到系統匣

更新方法：
- `on_peer_discovered()` - 加入裝置連線通知

---

## 🎯 使用情境範例

### 情境 1：上班時從公司抓家裡的檔案

**家裡電腦設定**：
1. 設定開機自動啟動 ✅
2. 電腦開機後程式自動運作 ✅
3. 最小化到系統匣，不影響家人使用 ✅

**在公司**：
1. 連接 Tailscale VPN
2. 啟動 `RemoteFileTransfer.exe`
3. 自動發現家裡電腦
4. 選擇要下載的檔案
5. 開始傳輸

**優點**：
- 不需要請家人幫忙開啟程式
- 隨時可以存取家裡的檔案
- 收到通知知道傳輸完成

### 情境 2：出差時上傳工作檔案回家

**家裡電腦設定**：
- 同上（已設定為自動啟動）

**出差地點**：
1. 連接 Tailscale
2. 啟動程式
3. 連線到家裡電腦
4. 上傳工作檔案回家
5. 傳輸完成收到通知

### 情境 3：週末重開機後自動恢復服務

**情境**：
- 週末幫家裡電腦安裝 Windows 更新
- 電腦自動重開機

**自動流程**：
1. Windows 啟動 ✅
2. `RemoteFileTransfer` 自動執行 ✅
3. OpenSSH 服務自動啟動 ✅
4. 程式最小化到系統匣 ✅
5. 隨時準備接收連線 ✅

**無需人工干預**！

---

## ⚙️ 進階設定

### 完整配置檔範例

`C:\Users\<使用者>\.file_transfer\config.json`：

```json
{
  "download_path": "C:\\Users\\user\\Downloads\\FileTransfer",
  "auto_accept_files": false,
  "start_with_windows": true,
  "ssh_port": 22,
  "discovery_port": 22222,
  "auto_start_sshd": true,
  "log_level": "INFO",
  "theme": "default",
  "language": "zh_TW",
  "window_width": 900,
  "window_height": 600,
  "window_x": -1,
  "window_y": -1,
  "max_concurrent_transfers": 3,
  "chunk_size": 32768,
  "checkpoint_interval": 10485760,
  "pairing_code_expiry": 300,
  "discovery_interval": 5
}
```

### 重要參數說明

- `start_with_windows`: `true` 啟用開機自動啟動
- `auto_start_sshd`: `true` 自動啟動 SSH 服務
- `auto_accept_files`: `false` 不自動接受檔案（建議保持關閉）
- `log_level`: `"INFO"` 或 `"DEBUG"` （除錯時用）

---

## 🐛 疑難排解

### 問題 1：系統匣沒有圖示

**可能原因**：Windows 隱藏了系統匣圖示

**解決方法**：
1. 右鍵點擊工作列
2. 選擇「工作列設定」
3. 「選取要顯示在工作列上的圖示」
4. 開啟 `RemoteFileTransfer` 的顯示

### 問題 2：自動啟動沒有生效

**檢查方法**：
1. 開啟「工作管理員」
2. 切換到「啟動」分頁
3. 查看 `RemoteFileTransfer` 是否存在且為「已啟用」

**解決方法**：
- 如果不存在：重新執行 `window.toggle_autostart(True)`
- 如果已停用：右鍵點擊，選擇「啟用」

### 問題 3：通知沒有顯示

**可能原因**：Windows 通知權限未開啟

**解決方法**：
1. 開啟「設定」→「系統」→「通知」
2. 確認通知已開啟
3. 找到 `RemoteFileTransfer.exe`
4. 開啟通知權限

### 問題 4：最小化後找不到視窗

**解決方法**：
1. 檢查系統匣（工作列右下角）
2. 雙擊系統匣圖示還原視窗
3. 如果找不到：使用「Alt + Tab」切換視窗

---

## 📊 功能統計

| 功能 | 新增檔案 | 新增程式碼行數 | 新增字串數 |
|------|---------|--------------|-----------|
| 系統匣 | 1 | ~130 | 5 |
| 自動啟動 | 1 | ~160 | 3 |
| 通知系統 | 0 | ~30 | 10 |
| 主視窗整合 | 0 (更新) | ~70 | 2 |
| **總計** | **2** | **~390** | **20** |

---

## 🚀 下一步

1. 建置 `.exe` 檔案：
   ```bash
   雙擊 build.bat
   ```

2. 安裝到家裡電腦

3. 設定自動啟動

4. 測試從外地連線

5. 享受便利的遠端檔案存取！

---

**版本**：1.1.0
**更新日期**：2025
**新增功能**：系統匣、自動啟動、通知系統
