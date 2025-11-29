# -*- coding: utf-8 -*-
"""
System Tray Icon
系統匣圖示
"""

from PyQt6.QtWidgets import QSystemTrayIcon, QMenu
from PyQt6.QtGui import QIcon, QAction
from PyQt6.QtCore import QObject, pyqtSignal
from utils.strings import Strings
from utils.logger import get_logger

logger = get_logger(__name__)


class SystemTrayIcon(QSystemTrayIcon):
    """系統匣圖示"""

    # 自訂信號
    show_window_signal = pyqtSignal()
    quit_application_signal = pyqtSignal()

    def __init__(self, parent=None):
        """
        初始化系統匣圖示

        Args:
            parent: 父視窗
        """
        super().__init__(parent)

        self.parent_window = parent

        # 建立選單
        self.create_menu()

        # 連接信號
        self.activated.connect(self.on_tray_activated)

        # 設定工具提示
        self.setToolTip(Strings.APP_TITLE)

        logger.info("系統匣圖示已初始化")

    def create_menu(self):
        """建立右鍵選單"""
        menu = QMenu()

        # 顯示主視窗
        show_action = QAction(Strings.TRAY_SHOW_WINDOW, self)
        show_action.triggered.connect(self.show_window)
        menu.addAction(show_action)

        menu.addSeparator()

        # 關於
        about_action = QAction(Strings.TRAY_ABOUT, self)
        about_action.triggered.connect(self.show_about)
        menu.addAction(about_action)

        menu.addSeparator()

        # 退出
        quit_action = QAction(Strings.TRAY_QUIT, self)
        quit_action.triggered.connect(self.quit_application)
        menu.addAction(quit_action)

        self.setContextMenu(menu)
        logger.debug("系統匣選單已建立")

    def on_tray_activated(self, reason):
        """
        系統匣圖示被點擊

        Args:
            reason: 點擊原因
        """
        if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            # 雙擊顯示視窗
            self.show_window()

    def show_window(self):
        """顯示主視窗"""
        logger.info("從系統匣還原主視窗")
        self.show_window_signal.emit()

    def show_about(self):
        """顯示關於對話框"""
        from PyQt6.QtWidgets import QMessageBox

        QMessageBox.about(
            self.parent_window,
            Strings.TRAY_ABOUT,
            f"{Strings.APP_TITLE}\n\n"
            f"版本：1.0.0\n\n"
            f"功能：\n"
            f"• 遠端檔案傳輸\n"
            f"• 加密連線 (SSH/SFTP)\n"
            f"• 自動裝置探索\n"
            f"• Tailscale VPN 支援\n\n"
            f"© 2025 遠端檔案傳輸"
        )

    def quit_application(self):
        """退出應用程式"""
        logger.info("從系統匣退出應用程式")
        self.quit_application_signal.emit()

    def show_notification(self, title: str, message: str, duration: int = 3000):
        """
        顯示系統通知

        Args:
            title: 通知標題
            message: 通知訊息
            duration: 顯示時長（毫秒）
        """
        self.showMessage(title, message, QSystemTrayIcon.MessageIcon.Information, duration)
        logger.info(f"顯示通知: {title} - {message}")

    def show_warning_notification(self, title: str, message: str, duration: int = 5000):
        """
        顯示警告通知

        Args:
            title: 通知標題
            message: 通知訊息
            duration: 顯示時長（毫秒）
        """
        self.showMessage(title, message, QSystemTrayIcon.MessageIcon.Warning, duration)
        logger.warning(f"顯示警告通知: {title} - {message}")

    def show_error_notification(self, title: str, message: str, duration: int = 5000):
        """
        顯示錯誤通知

        Args:
            title: 通知標題
            message: 通知訊息
            duration: 顯示時長（毫秒）
        """
        self.showMessage(title, message, QSystemTrayIcon.MessageIcon.Critical, duration)
        logger.error(f"顯示錯誤通知: {title} - {message}")
