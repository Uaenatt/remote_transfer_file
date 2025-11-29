# 快速開始指南

## 安裝步驟

### 1. 安裝 Python（如果尚未安裝）

下載並安裝 Python 3.10 或更新版本：
https://www.python.org/downloads/

安裝時請勾選「Add Python to PATH」

### 2. 安裝依賴套件

開啟命令提示字元（cmd）或 PowerShell，切換到專案目錄：

```bash
cd C:\Users\user\Desktop\remote_getting_file
```

安裝所需套件：

```bash
pip install -r requirements.txt
```

### 3. 執行應用程式

```bash
python src/main.py
```

## 首次使用

### 步驟 1：安裝 OpenSSH（首次執行時）

當應用程式首次啟動時，會檢查 OpenSSH 是否已安裝。

如果尚未安裝：
1. 會彈出對話框詢問是否要安裝
2. 點擊「是」
3. 允許 UAC 權限提示（需要管理員權限）
4. 等待安裝完成（約 30-60 秒）

### 步驟 2：在兩台電腦上都執行應用程式

在您想要傳輸檔案的兩台電腦上，分別執行應用程式。

### 步驟 3：配對裝置

#### 在電腦 A：
1. 等待「探索裝置」分頁中出現電腦 B
2. 選擇電腦 B
3. 點擊「傳送檔案」
4. 會顯示一個 6 位數配對碼（例如：428951）

#### 在電腦 B：
1. 也會顯示配對對話框
2. 輸入電腦 A 顯示的配對碼
3. 點擊「驗證並連線」

#### 配對完成！
兩台電腦現在已經配對，可以安全地傳輸檔案。

### 步驟 4：傳送檔案

1. 在「探索裝置」分頁中選擇已配對的裝置
2. 點擊「傳送檔案」
3. 選擇要傳送的檔案
4. 檔案會自動開始傳輸
5. 在「傳輸任務」分頁中查看進度

## 常見問題

### Q: 找不到其他裝置？

**A:** 確認以下事項：
- 兩台電腦在同一個 Wi-Fi 網路
- Windows 防火牆允許應用程式通訊
- 嘗試使用「手動輸入 IP」功能

### Q: 如何找到對方的 IP 位址？

**A:** 在對方電腦上：
1. 開啟命令提示字元（cmd）
2. 輸入 `ipconfig`
3. 找到「IPv4 位址」（通常是 192.168.x.x）

### Q: 如何在不同網路的電腦之間傳輸？

**A:** 使用 Tailscale：
1. 在兩台電腦上安裝 Tailscale：https://tailscale.com/
2. 登入相同的 Tailscale 帳號
3. 在應用程式中點擊「手動輸入 IP」
4. 輸入對方的 Tailscale IP（100.x.x.x）

### Q: 傳輸速度慢？

**A:** 檢查：
- 網路連線品質
- 關閉防毒軟體的即時掃描（暫時）
- 確認沒有其他應用程式佔用網路頻寬

### Q: 如何解除與裝置的配對？

**A:** 目前版本需要手動刪除：
1. 關閉應用程式
2. 刪除 `C:\Users\您的使用者名稱\.file_transfer\peers.db`
3. 重新啟動應用程式

## 進階使用

### 檢視日誌檔案

日誌檔案位於：
```
C:\Users\您的使用者名稱\.file_transfer\logs\transfer_YYYYMMDD.log
```

### 修改設定

設定檔位於：
```
C:\Users\您的使用者名稱\.file_transfer\config.json
```

可修改的設定：
- `download_path`: 下載檔案儲存路徑
- `ssh_port`: SSH 連接埠（預設 22）
- `max_concurrent_transfers`: 最大同時傳輸數（預設 3）

## 疑難排解

### 應用程式無法啟動

1. 確認 Python 版本：
   ```bash
   python --version
   ```
   應顯示 3.10 或更高版本

2. 重新安裝依賴套件：
   ```bash
   pip install -r requirements.txt --force-reinstall
   ```

### SSH 服務無法啟動

1. 以管理員身分開啟 PowerShell
2. 手動啟動服務：
   ```powershell
   Start-Service sshd
   ```

### 防火牆設定

如果應用程式被防火牆阻擋：

1. 開啟「Windows Defender 防火牆」
2. 點擊「允許應用程式或功能通過 Windows Defender 防火牆」
3. 找到 Python 或應用程式，勾選「私人」和「公用」
4. 點擊「確定」

## 取得協助

如有任何問題：
1. 查看日誌檔案了解詳細錯誤訊息
2. 查看 README.md 中的疑難排解章節
3. 透過 GitHub Issues 回報問題

## 小技巧

✨ **快速傳送**：雙擊裝置名稱可直接開啟檔案選擇對話框

✨ **續傳**：如果傳輸中斷，重新開始傳輸時會自動從中斷處繼續

✨ **批次傳送**：可以一次選擇多個檔案或整個資料夾進行傳輸

✨ **背景執行**：最小化視窗後傳輸會在背景繼續進行
