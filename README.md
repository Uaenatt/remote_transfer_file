# 遠端檔案傳輸 Remote File Transfer

一個 Windows 專用的點對點檔案傳輸應用程式，支援繁體中文介面。

## 功能特色

- ✅ **自動裝置探索**：使用 mDNS 在區域網路自動發現其他裝置
- ✅ **安全配對**：使用 6 位數配對碼和公鑰認證確保安全
- ✅ **檔案傳輸**：支援傳送單一檔案或整個資料夾
- ✅ **續傳功能**：傳輸中斷後可自動續傳
- ✅ **Tailscale 支援**：支援透過 Tailscale VPN 在外部網路傳輸
- ✅ **繁體中文介面**：完整的繁體中文使用者介面
- ✅ **自動安裝 SSH**：自動檢測並安裝 OpenSSH（需要管理員權限）

## 系統需求

- Windows 10 或更新版本
- Python 3.10 或更新版本
- 管理員權限（用於安裝 OpenSSH）

## 安裝步驟

### 1. 安裝 Python 依賴套件

```bash
pip install -r requirements.txt
```

### 2. 執行應用程式

```bash
python src/main.py
```

## 使用說明

### 首次使用

1. **啟動應用程式**：執行 `python src/main.py`
2. **安裝 OpenSSH**：首次啟動時，如果尚未安裝 OpenSSH，會提示您安裝（需要管理員權限）
3. **自動探索裝置**：應用程式會自動在區域網路上探索其他執行相同應用程式的裝置

### 配對裝置

1. 在「探索裝置」分頁中選擇要配對的裝置
2. 點擊「傳送檔案」
3. 輸入對方顯示的 6 位數配對碼
4. 配對成功後即可開始傳輸檔案

### 傳送檔案

1. 選擇已配對的裝置
2. 點擊「傳送檔案」
3. 選擇要傳送的檔案或資料夾
4. 檔案會自動開始傳輸
5. 在「傳輸任務」分頁中查看傳輸進度

### 使用 Tailscale 進行外部網路傳輸

如果兩台電腦不在同一區域網路：

1. 在兩台電腦上安裝並啟動 [Tailscale](https://tailscale.com/)
2. 在應用程式中使用「手動輸入 IP」功能
3. 輸入對方的 Tailscale IP 位址（通常為 100.x.x.x）
4. 進行配對和檔案傳輸

## 專案結構

```
remote_getting_file/
├── src/
│   ├── main.py                  # 應用程式進入點
│   ├── gui/                     # GUI 介面
│   │   ├── main_window.py       # 主視窗
│   │   └── pairing_dialog.py    # 配對對話框
│   ├── network/                 # 網路功能
│   │   ├── detector.py          # 網路偵測
│   │   └── discovery.py         # mDNS 裝置探索
│   ├── ssh/                     # SSH 管理
│   │   ├── installer.py         # OpenSSH 安裝
│   │   ├── manager.py           # SSH 服務管理
│   │   └── keys.py              # 金鑰管理
│   ├── security/                # 安全性
│   │   ├── pairing.py           # 配對管理
│   │   ├── authentication.py    # 認證管理
│   │   └── trusted_peers.py     # 信任裝置資料庫
│   ├── transfer/                # 檔案傳輸
│   │   ├── sftp_client.py       # SFTP 客戶端
│   │   ├── manager.py           # 傳輸管理
│   │   └── resume.py            # 續傳功能
│   └── utils/                   # 工具函數
│       ├── strings.py           # 繁體中文字串
│       ├── logger.py            # 日誌系統
│       ├── config.py            # 配置管理
│       └── system.py            # Windows 系統工具
├── requirements.txt             # Python 依賴套件
└── README.md                    # 說明文件
```

## 技術架構

### 核心技術

- **GUI 框架**：PyQt6
- **檔案傳輸**：SFTP over SSH (paramiko)
- **裝置探索**：mDNS (zeroconf)
- **網路偵測**：netifaces, STUN
- **加密**：RSA 2048-bit 金鑰對

### 安全機制

1. **配對驗證**：使用 6 位數配對碼防止中間人攻擊
2. **公鑰認證**：所有傳輸使用 SSH 公鑰認證
3. **加密傳輸**：所有檔案透過 SSH/SFTP 加密傳輸
4. **信任裝置資料庫**：只允許已配對的裝置連線

### 網路偵測

- **同一區域網路**：自動偵測並直接連線
- **外部網路**：透過 Tailscale VPN 或手動輸入 IP

## 設定檔案

配置檔案位於：`~/.file_transfer/config.json`

主要設定項目：

```json
{
  "download_path": "C:\\Users\\用戶名\\Downloads\\FileTransfer",
  "auto_start_sshd": true,
  "ssh_port": 22,
  "max_concurrent_transfers": 3,
  "pairing_code_expiry": 300
}
```

## 日誌檔案

日誌檔案位於：`~/.file_transfer/logs/transfer_YYYYMMDD.log`

## 疑難排解

### 無法發現裝置

1. 檢查防火牆設定是否允許應用程式通訊
2. 確認兩台電腦在同一區域網路
3. 嘗試使用「手動輸入 IP」功能

### SSH 安裝失敗

1. 確認以管理員權限執行
2. 檢查 Windows 更新是否正常
3. 手動安裝 OpenSSH：
   - 開啟「設定」→「應用程式」→「選用功能」
   - 新增功能：OpenSSH 伺服器

### 傳輸速度慢

1. 檢查網路連線品質
2. 確認防毒軟體沒有掃描傳輸中的檔案
3. 關閉其他佔用網路頻寬的應用程式

### 配對失敗

1. 確認配對碼輸入正確
2. 檢查配對碼是否過期（5 分鐘）
3. 重新啟動應用程式並重試

## 開發者資訊

### 執行測試

目前專案尚未包含自動化測試。建議的測試流程：

1. 在兩台 Windows 電腦上執行應用程式
2. 測試裝置探索功能
3. 測試配對流程
4. 測試檔案傳輸（小檔案、大檔案、資料夾）
5. 測試傳輸中斷和續傳

### 建立可執行檔（選用）

使用 PyInstaller 打包為單一 .exe 檔案：

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name="遠端檔案傳輸" src/main.py
```

## 授權

本專案為個人學習專案。

## 貢獻

歡迎提交 Issue 和 Pull Request！

## 聯絡資訊

如有問題或建議，請透過 GitHub Issues 聯繫。
