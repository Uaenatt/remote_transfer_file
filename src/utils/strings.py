# -*- coding: utf-8 -*-
"""
Traditional Chinese UI Strings
繁體中文介面文字
"""


class Strings:
    """所有使用者介面的繁體中文字串"""

    # Main Window
    APP_TITLE = "遠端檔案傳輸"
    TAB_DISCOVERY = "探索裝置"
    TAB_TRANSFERS = "傳輸任務"
    TAB_HISTORY = "傳輸紀錄"

    # Discovery Tab
    BTN_REFRESH = "重新整理"
    BTN_MANUAL_IP = "手動輸入 IP"
    BTN_SEND_FILES = "傳送檔案"
    STATUS_ONLINE = "線上"
    STATUS_OFFLINE = "離線"
    LABEL_DEVICE_NAME = "裝置名稱"
    LABEL_IP_ADDRESS = "IP 位址"
    LABEL_STATUS = "狀態"
    DISCOVERING = "正在探索裝置..."
    NO_DEVICES_FOUND = "未發現任何裝置"
    DEVICES_FOUND = "發現 {count} 個裝置"

    # Pairing
    PAIRING_TITLE = "配對裝置"
    PAIRING_WITH = "正在與 {device} 配對"
    PAIRING_VERIFY = "請在兩台裝置上驗證配對碼："
    PAIRING_CODE_LABEL = "您的配對碼"
    BTN_SHOW_QR = "顯示 QR Code"
    BTN_VERIFY = "驗證並連線"
    BTN_PAIR = "配對"
    INPUT_CODE = "輸入對方的配對碼："
    PAIRING_SUCCESS = "配對成功！"
    PAIRING_FAILED = "配對失敗"
    CODE_MISMATCH = "配對碼不符"
    CODE_EXPIRED = "配對碼已過期"
    ALREADY_PAIRED = "已與此裝置配對"

    # Transfer
    BTN_PAUSE = "暫停"
    BTN_RESUME = "繼續"
    BTN_CANCEL = "取消"
    BTN_START = "開始"
    TRANSFER_SPEED = "速度"
    TRANSFER_ETA = "預估剩餘時間"
    TRANSFER_SENT = "已傳送"
    TRANSFER_TOTAL = "總大小"
    TRANSFER_FILES = "檔案"
    TRANSFER_DIRECTION_SEND = "傳送"
    TRANSFER_DIRECTION_RECEIVE = "接收"
    TRANSFER_TO = "傳送至"
    TRANSFER_FROM = "接收自"

    # File Selector
    BTN_SELECT_FILES = "選擇檔案"
    BTN_SELECT_FOLDER = "選擇資料夾"
    BTN_ADD_FILES = "新增檔案"
    BTN_ADD_FOLDER = "新增資料夾"
    BTN_REMOVE = "移除"
    BTN_CLEAR_ALL = "清除全部"
    SELECTED_ITEMS = "已選擇 {count} 個項目"
    TOTAL_SIZE = "總大小：{size}"
    SELECT_DESTINATION = "選擇目的地資料夾"

    # Status Messages
    STATUS_READY = "就緒"
    STATUS_CONNECTING = "連線中..."
    STATUS_CONNECTED = "已連線"
    STATUS_DISCONNECTED = "已中斷連線"
    STATUS_TRANSFERRING = "傳輸中..."
    STATUS_PAUSED = "已暫停"
    STATUS_COMPLETED = "完成"
    STATUS_FAILED = "失敗"
    STATUS_CANCELLED = "已取消"
    STATUS_WAITING = "等待中..."
    STATUS_QUEUED = "排隊中"

    # SSH Status
    SSH_CHECKING = "正在檢查 OpenSSH..."
    SSH_INSTALLED = "OpenSSH 已安裝"
    SSH_NOT_INSTALLED = "OpenSSH 未安裝"
    SSH_INSTALLING = "正在安裝 OpenSSH..."
    SSH_INSTALL_SUCCESS = "OpenSSH 安裝成功"
    SSH_INSTALL_FAILED = "OpenSSH 安裝失敗"
    SSHD_STARTING = "正在啟動 SSH 服務..."
    SSHD_RUNNING = "SSH 服務運行中"
    SSHD_STOPPED = "SSH 服務已停止"

    # Network Status
    NETWORK_SAME_LAN = "同一區域網路"
    NETWORK_EXTERNAL = "外部網路 (需要 Tailscale)"
    NETWORK_CHECKING = "正在檢查網路連線..."
    NETWORK_REACHABLE = "可連線"
    NETWORK_UNREACHABLE = "無法連線"

    # Errors
    ERROR_TITLE = "錯誤"
    WARNING_TITLE = "警告"
    INFO_TITLE = "資訊"
    SUCCESS_TITLE = "成功"

    ERROR_NO_SSH = "未安裝 OpenSSH，是否要安裝？（需要管理員權限）"
    ERROR_SSH_INSTALL_ADMIN = "需要管理員權限才能安裝 OpenSSH"
    ERROR_UNREACHABLE = "無法連線到對方裝置。如果在不同網路，請先連線 Tailscale VPN。"
    ERROR_AUTH_FAILED = "認證失敗，請重新配對。"
    ERROR_DISK_SPACE = "磁碟空間不足"
    ERROR_FILE_NOT_FOUND = "找不到檔案"
    ERROR_PERMISSION_DENIED = "權限不足"
    ERROR_CONNECTION_LOST = "連線中斷"
    ERROR_TRANSFER_FAILED = "傳輸失敗"
    ERROR_INVALID_IP = "無效的 IP 位址"
    ERROR_NO_PEER_SELECTED = "請選擇一個裝置"
    ERROR_NO_FILES_SELECTED = "請選擇要傳送的檔案或資料夾"
    ERROR_FIREWALL_BLOCKED = "防火牆可能阻擋了連線"
    ERROR_NETWORK_DISCOVERY = "網路探索失敗"

    # Dialogs
    DIALOG_YES = "是"
    DIALOG_NO = "否"
    DIALOG_OK = "確定"
    DIALOG_CANCEL = "取消"
    DIALOG_CLOSE = "關閉"
    DIALOG_APPLY = "套用"
    DIALOG_RETRY = "重試"

    # Questions/Confirmations
    CONFIRM_CANCEL_TRANSFER = "確定要取消此傳輸？"
    CONFIRM_REMOVE_FILES = "確定要移除選擇的檔案？"
    CONFIRM_UNPAIR = "確定要解除與此裝置的配對？"
    CONFIRM_EXIT = "確定要結束程式？"
    CONFIRM_INSTALL_SSH = "是否要安裝 OpenSSH？（需要管理員權限）"

    # Manual IP Entry
    MANUAL_IP_TITLE = "手動輸入 IP 位址"
    MANUAL_IP_LABEL = "請輸入對方裝置的 IP 位址："
    MANUAL_IP_PLACEHOLDER = "例如：192.168.1.100"
    MANUAL_IP_PORT_LABEL = "連接埠 (可選):"
    MANUAL_IP_PORT_PLACEHOLDER = "預設：22"

    # Settings
    SETTINGS_TITLE = "設定"
    SETTINGS_GENERAL = "一般"
    SETTINGS_NETWORK = "網路"
    SETTINGS_TRANSFER = "傳輸"
    SETTINGS_DOWNLOAD_PATH = "下載路徑"
    SETTINGS_AUTO_ACCEPT = "自動接受檔案"
    SETTINGS_START_WITH_WINDOWS = "隨 Windows 啟動"

    # Time units
    TIME_SECONDS = "秒"
    TIME_MINUTES = "分鐘"
    TIME_HOURS = "小時"
    TIME_DAYS = "天"
    TIME_REMAINING = "剩餘 {time}"

    # Size units (handled by format_size function)
    SIZE_BYTES = "位元組"
    SIZE_KB = "KB"
    SIZE_MB = "MB"
    SIZE_GB = "GB"
    SIZE_TB = "TB"

    # Transfer speed
    SPEED_BPS = "B/s"
    SPEED_KBPS = "KB/s"
    SPEED_MBPS = "MB/s"
    SPEED_GBPS = "GB/s"

    # Tooltips
    TOOLTIP_REFRESH = "重新掃描區域網路上的裝置"
    TOOLTIP_MANUAL_IP = "手動輸入遠端裝置的 IP 位址"
    TOOLTIP_SEND_FILES = "選擇檔案或資料夾傳送給對方"
    TOOLTIP_PAUSE = "暫停目前的傳輸"
    TOOLTIP_RESUME = "繼續已暫停的傳輸"
    TOOLTIP_CANCEL = "取消此傳輸"

    # History
    HISTORY_DATE = "日期"
    HISTORY_PEER = "對方裝置"
    HISTORY_FILES = "檔案"
    HISTORY_SIZE = "大小"
    HISTORY_STATUS = "狀態"
    HISTORY_DURATION = "耗時"
    HISTORY_CLEAR = "清除歷史記錄"
    HISTORY_EMPTY = "沒有傳輸記錄"

    # System Tray
    TRAY_SHOW_WINDOW = "顯示主視窗"
    TRAY_HIDE_WINDOW = "隱藏至系統匣"
    TRAY_ABOUT = "關於"
    TRAY_QUIT = "退出"
    TRAY_RUNNING = "正在背景執行"

    # Notifications
    NOTIF_PEER_CONNECTED = "裝置已連線"
    NOTIF_PEER_CONNECTED_MSG = "{device} 已連線"
    NOTIF_PEER_DISCONNECTED = "裝置已離線"
    NOTIF_PEER_DISCONNECTED_MSG = "{device} 已離線"
    NOTIF_TRANSFER_COMPLETE = "傳輸完成"
    NOTIF_TRANSFER_COMPLETE_MSG = "已完成傳輸：{filename}"
    NOTIF_TRANSFER_FAILED = "傳輸失敗"
    NOTIF_TRANSFER_FAILED_MSG = "傳輸失敗：{filename}"
    NOTIF_FILE_RECEIVED = "收到檔案"
    NOTIF_FILE_RECEIVED_MSG = "來自 {device}：{filename}"

    # Auto-start
    AUTOSTART_ENABLED = "已啟用開機自動啟動"
    AUTOSTART_DISABLED = "已停用開機自動啟動"
    AUTOSTART_ERROR = "設定開機自動啟動失敗"

    # Exit confirmation
    CONFIRM_EXIT = "確認退出"
    CONFIRM_EXIT_MSG = "確定要退出應用程式嗎？\n\n正在進行的傳輸將會中斷。"

    @staticmethod
    def format_size(bytes_count: int) -> str:
        """格式化檔案大小為人類可讀格式"""
        for unit in [Strings.SIZE_BYTES, Strings.SIZE_KB, Strings.SIZE_MB,
                     Strings.SIZE_GB, Strings.SIZE_TB]:
            if bytes_count < 1024.0:
                return f"{bytes_count:.1f} {unit}"
            bytes_count /= 1024.0
        return f"{bytes_count:.1f} {Strings.SIZE_TB}"

    @staticmethod
    def format_speed(bytes_per_sec: float) -> str:
        """格式化傳輸速度"""
        for unit in [Strings.SPEED_BPS, Strings.SPEED_KBPS,
                     Strings.SPEED_MBPS, Strings.SPEED_GBPS]:
            if bytes_per_sec < 1024.0:
                return f"{bytes_per_sec:.1f} {unit}"
            bytes_per_sec /= 1024.0
        return f"{bytes_per_sec:.1f} {Strings.SPEED_GBPS}"

    @staticmethod
    def format_time(seconds: int) -> str:
        """格式化時間（秒轉為適當單位）"""
        if seconds < 60:
            return f"{seconds} {Strings.TIME_SECONDS}"
        elif seconds < 3600:
            minutes = seconds // 60
            return f"{minutes} {Strings.TIME_MINUTES}"
        elif seconds < 86400:
            hours = seconds // 3600
            return f"{hours} {Strings.TIME_HOURS}"
        else:
            days = seconds // 86400
            return f"{days} {Strings.TIME_DAYS}"
