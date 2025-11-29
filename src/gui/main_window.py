# -*- coding: utf-8 -*-
"""
Main application window
主視窗
"""

import os
import socket
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QTabWidget,
    QPushButton, QLabel, QListWidget, QListWidgetItem, QMessageBox,
    QStatusBar, QInputDialog, QProgressBar
)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QIcon
from typing import Dict
from utils.strings import Strings
from utils.logger import get_logger
from utils.config import app_config
from network.discovery import PeerDiscovery, ManualPeerEntry
from network.detector import NetworkDetector
from transfer.manager import TransferManager
from ssh.installer import OpenSSHInstaller
from ssh.manager import SSHManager
from ssh.keys import KeyManager
from security.authentication import auth_manager
from gui.system_tray import SystemTrayIcon
from utils.autostart import AutoStartManager

logger = get_logger(__name__)


class MainWindow(QMainWindow):
    """主應用程式視窗"""

    def __init__(self):
        super().__init__()

        self.setWindowTitle(Strings.APP_TITLE)
        self.resize(900, 600)

        # 初始化管理器
        self.discovery = PeerDiscovery(self.on_peer_discovered)
        self.network_detector = NetworkDetector()
        self.transfer_manager = TransferManager()
        self.ssh_installer = OpenSSHInstaller()
        self.ssh_manager = SSHManager()
        self.key_manager = KeyManager()
        self.autostart_manager = AutoStartManager()

        # 裝置列表
        self.discovered_devices: Dict[str, Dict] = {}
        self.selected_peer = None

        # 初始化 UI
        self.init_ui()

        # 初始化系統匣
        self.init_system_tray()

        # 初始化服務
        self.init_services()

    def init_ui(self):
        """初始化使用者介面"""
        # 中央元件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        layout = QVBoxLayout(central_widget)

        # 分頁控制項
        tabs = QTabWidget()
        layout.addWidget(tabs)

        # 分頁 1: 探索裝置
        discovery_tab = self.create_discovery_tab()
        tabs.addTab(discovery_tab, Strings.TAB_DISCOVERY)

        # 分頁 2: 傳輸任務
        transfer_tab = self.create_transfer_tab()
        tabs.addTab(transfer_tab, Strings.TAB_TRANSFERS)

        # 分頁 3: 傳輸紀錄
        history_tab = self.create_history_tab()
        tabs.addTab(history_tab, Strings.TAB_HISTORY)

        # 狀態列
        self.statusBar = QStatusBar()
        self.setStatusBar(self.statusBar)
        self.statusBar.showMessage(Strings.STATUS_READY)

    def create_discovery_tab(self) -> QWidget:
        """建立探索裝置分頁"""
        widget = QWidget()
        layout = QVBoxLayout(widget)

        # 標題
        title = QLabel(Strings.TAB_DISCOVERY)
        title.setStyleSheet("font-size: 16px; font-weight: bold;")
        layout.addWidget(title)

        # 裝置列表
        self.peer_list = QListWidget()
        self.peer_list.itemClicked.connect(self.on_peer_selected)
        self.peer_list.itemDoubleClicked.connect(self.on_peer_double_clicked)
        layout.addWidget(self.peer_list)

        # 按鈕列
        button_layout = QHBoxLayout()

        self.refresh_btn = QPushButton(Strings.BTN_REFRESH)
        self.refresh_btn.clicked.connect(self.refresh_peers)
        self.refresh_btn.setToolTip(Strings.TOOLTIP_REFRESH)
        button_layout.addWidget(self.refresh_btn)

        self.manual_ip_btn = QPushButton(Strings.BTN_MANUAL_IP)
        self.manual_ip_btn.clicked.connect(self.add_manual_ip)
        self.manual_ip_btn.setToolTip(Strings.TOOLTIP_MANUAL_IP)
        button_layout.addWidget(self.manual_ip_btn)

        self.send_files_btn = QPushButton(Strings.BTN_SEND_FILES)
        self.send_files_btn.clicked.connect(self.send_files_to_peer)
        self.send_files_btn.setToolTip(Strings.TOOLTIP_SEND_FILES)
        self.send_files_btn.setEnabled(False)
        button_layout.addWidget(self.send_files_btn)

        layout.addLayout(button_layout)

        return widget

    def create_transfer_tab(self) -> QWidget:
        """建立傳輸任務分頁"""
        widget = QWidget()
        layout = QVBoxLayout(widget)

        # 標題
        title = QLabel(Strings.TAB_TRANSFERS)
        title.setStyleSheet("font-size: 16px; font-weight: bold;")
        layout.addWidget(title)

        # 傳輸列表
        self.transfer_list = QListWidget()
        layout.addWidget(self.transfer_list)

        # 總體進度
        progress_layout = QHBoxLayout()
        progress_layout.addWidget(QLabel(Strings.TRANSFER_TOTAL + ":"))
        self.overall_progress = QProgressBar()
        progress_layout.addWidget(self.overall_progress)
        layout.addLayout(progress_layout)

        # 控制按鈕
        button_layout = QHBoxLayout()

        self.pause_btn = QPushButton(Strings.BTN_PAUSE)
        self.pause_btn.clicked.connect(self.pause_transfer)
        button_layout.addWidget(self.pause_btn)

        self.cancel_btn = QPushButton(Strings.BTN_CANCEL)
        self.cancel_btn.clicked.connect(self.cancel_transfer)
        button_layout.addWidget(self.cancel_btn)

        layout.addLayout(button_layout)

        return widget

    def create_history_tab(self) -> QWidget:
        """建立傳輸紀錄分頁"""
        widget = QWidget()
        layout = QVBoxLayout(widget)

        # 標題
        title = QLabel(Strings.TAB_HISTORY)
        title.setStyleSheet("font-size: 16px; font-weight: bold;")
        layout.addWidget(title)

        # 歷史列表
        self.history_list = QListWidget()
        layout.addWidget(self.history_list)

        # 清除按鈕
        clear_btn = QPushButton(Strings.HISTORY_CLEAR)
        clear_btn.clicked.connect(self.clear_history)
        layout.addWidget(clear_btn)

        return widget

    def init_services(self):
        """初始化服務"""
        # 檢查 SSH 安裝
        self.check_ssh_installation()

        # 產生金鑰
        self.key_manager.generate_key_pair()

        # 啟動 SSHD
        if app_config.is_auto_start_sshd_enabled():
            self.start_sshd()

        # 開始探索
        device_name = socket.gethostname()
        self.discovery.start_advertising(device_name)
        self.discovery.start_browsing()

        # 更新定時器
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self.update_transfers)
        self.update_timer.start(1000)  # 每秒更新

    def check_ssh_installation(self):
        """檢查 SSH 安裝狀態"""
        self.statusBar.showMessage(Strings.SSH_CHECKING)

        status = self.ssh_installer.check_installation()

        if not status['server']:
            reply = QMessageBox.question(
                self,
                Strings.WARNING_TITLE,
                Strings.ERROR_NO_SSH,
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )

            if reply == QMessageBox.StandardButton.Yes:
                self.statusBar.showMessage(Strings.SSH_INSTALLING)
                success, msg = self.ssh_installer.install_server()

                if success:
                    QMessageBox.information(self, Strings.SUCCESS_TITLE, Strings.SSH_INSTALL_SUCCESS)
                else:
                    QMessageBox.warning(self, Strings.ERROR_TITLE, msg)

    def start_sshd(self):
        """啟動 SSHD 服務"""
        is_running, status = self.ssh_manager.get_sshd_status()

        if not is_running:
            success, msg = self.ssh_manager.start_sshd()
            if success:
                self.statusBar.showMessage(Strings.SSHD_RUNNING)
            else:
                logger.warning(f"啟動 SSHD 失敗: {msg}")

    def on_peer_discovered(self, peer_info: Dict, action: str):
        """處理發現的裝置"""
        service_name = peer_info['service_name']

        if action == 'added':
            self.discovered_devices[service_name] = peer_info
            self.update_peer_list()
            logger.info(f"發現裝置: {peer_info['name']}")

            # 顯示通知
            if hasattr(self, 'tray_icon'):
                self.tray_icon.show_notification(
                    Strings.NOTIF_PEER_CONNECTED,
                    Strings.NOTIF_PEER_CONNECTED_MSG.format(device=peer_info['name'])
                )

        elif action == 'removed':
            if service_name in self.discovered_devices:
                device_name = self.discovered_devices[service_name]['name']
                del self.discovered_devices[service_name]
                self.update_peer_list()
                logger.info(f"裝置離線: {device_name}")

                # 顯示通知
                if hasattr(self, 'tray_icon'):
                    self.tray_icon.show_notification(
                        Strings.NOTIF_PEER_DISCONNECTED,
                        Strings.NOTIF_PEER_DISCONNECTED_MSG.format(device=device_name)
                    )

    def update_peer_list(self):
        """更新裝置列表顯示"""
        self.peer_list.clear()

        for peer_info in self.discovered_devices.values():
            name = peer_info['name']
            ip = peer_info['ip']
            item_text = f"📱 {name} ({ip})"

            item = QListWidgetItem(item_text)
            item.setData(Qt.ItemDataRole.UserRole, peer_info)
            self.peer_list.addItem(item)

    def on_peer_selected(self, item: QListWidgetItem):
        """選擇裝置"""
        peer_info = item.data(Qt.ItemDataRole.UserRole)
        self.selected_peer = peer_info
        self.send_files_btn.setEnabled(True)

    def on_peer_double_clicked(self, item: QListWidgetItem):
        """雙擊裝置 - 直接傳送檔案"""
        self.on_peer_selected(item)
        self.send_files_to_peer()

    def refresh_peers(self):
        """重新整理裝置列表"""
        self.statusBar.showMessage(Strings.DISCOVERING)
        self.discovery.stop_browsing()
        self.discovery.start_browsing()

    def add_manual_ip(self):
        """手動輸入 IP"""
        ip, ok = QInputDialog.getText(
            self,
            Strings.MANUAL_IP_TITLE,
            Strings.MANUAL_IP_LABEL
        )

        if ok and ip:
            if ManualPeerEntry.validate_ip(ip):
                peer_info = ManualPeerEntry.create_peer_info(ip)
                self.discovered_devices[peer_info['service_name']] = peer_info
                self.update_peer_list()
            else:
                QMessageBox.warning(self, Strings.ERROR_TITLE, Strings.ERROR_INVALID_IP)

    def send_files_to_peer(self):
        """傳送檔案給選定的裝置"""
        if not self.selected_peer:
            QMessageBox.warning(self, Strings.WARNING_TITLE, Strings.ERROR_NO_PEER_SELECTED)
            return

        # 檢查是否已配對
        is_authenticated, msg = auth_manager.authenticate_peer(self.selected_peer)

        if not is_authenticated:
            # 需要配對
            from gui.pairing_dialog import PairingDialog
            dialog = PairingDialog(self.selected_peer, self)

            if dialog.exec() == PairingDialog.DialogCode.Accepted:
                # 配對成功，選擇檔案
                self.select_files_and_send()
        else:
            # 已配對，直接選擇檔案
            self.select_files_and_send()

    def select_files_and_send(self):
        """選擇檔案並傳送"""
        from PyQt6.QtWidgets import QFileDialog

        files, _ = QFileDialog.getOpenFileNames(
            self,
            Strings.BTN_SELECT_FILES,
            "",
            "所有檔案 (*.*)"
        )

        if files:
            # 新增到傳輸佇列
            destination = "/home/" + os.getlogin()  # 簡化版本
            transfer_id = self.transfer_manager.add_transfer(
                files,
                destination,
                self.selected_peer,
                'send'
            )

            # 開始傳輸
            self.transfer_manager.start_transfer(transfer_id)
            self.statusBar.showMessage(f"{Strings.STATUS_TRANSFERRING} ({len(files)} {Strings.TRANSFER_FILES})")

    def update_transfers(self):
        """更新傳輸顯示"""
        self.transfer_list.clear()

        active_transfers = self.transfer_manager.get_all_active()

        for transfer in active_transfers:
            name = transfer['peer']['name']
            progress = int((transfer['transferred'] / transfer['total_size']) * 100) if transfer['total_size'] > 0 else 0
            speed = Strings.format_speed(transfer.get('speed', 0))

            item_text = f"{name} - {progress}% ({speed})"
            self.transfer_list.addItem(item_text)

    def pause_transfer(self):
        """暫停傳輸"""
        # 簡化版本 - 暫停第一個活動傳輸
        active = self.transfer_manager.get_all_active()
        if active:
            self.transfer_manager.pause_transfer(active[0]['id'])

    def cancel_transfer(self):
        """取消傳輸"""
        active = self.transfer_manager.get_all_active()
        if active:
            self.transfer_manager.cancel_transfer(active[0]['id'])

    def clear_history(self):
        """清除歷史記錄"""
        self.history_list.clear()

    def init_system_tray(self):
        """初始化系統匣"""
        # 建立系統匣圖示
        self.tray_icon = SystemTrayIcon(self)

        # 連接信號
        self.tray_icon.show_window_signal.connect(self.show_from_tray)
        self.tray_icon.quit_application_signal.connect(self.quit_application)

        # 顯示系統匣圖示
        self.tray_icon.show()

        logger.info("系統匣已初始化")

    def show_from_tray(self):
        """從系統匣還原視窗"""
        self.show()
        self.activateWindow()
        self.raise_()
        logger.info("視窗已從系統匣還原")

    def hide_to_tray(self):
        """隱藏到系統匣"""
        self.hide()
        self.tray_icon.show_notification(
            Strings.APP_TITLE,
            Strings.TRAY_RUNNING
        )
        logger.info("視窗已隱藏到系統匣")

    def toggle_autostart(self, enabled: bool):
        """切換開機自動啟動"""
        if enabled:
            success, message = self.autostart_manager.enable()
        else:
            success, message = self.autostart_manager.disable()

        if success:
            self.statusBar.showMessage(message)
            self.tray_icon.show_notification(Strings.APP_TITLE, message)
        else:
            QMessageBox.warning(self, Strings.AUTOSTART_ERROR, message)

        return success

    def quit_application(self):
        """退出應用程式"""
        # 詢問確認
        reply = QMessageBox.question(
            self,
            Strings.CONFIRM_EXIT,
            Strings.CONFIRM_EXIT_MSG,
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            logger.info("使用者確認退出應用程式")
            # 清理資源
            self.discovery.close()
            self.tray_icon.hide()
            # 退出應用程式
            from PyQt6.QtWidgets import QApplication
            QApplication.quit()

    def closeEvent(self, event):
        """關閉事件 - 最小化到系統匣而非關閉"""
        # 隱藏到系統匣
        event.ignore()
        self.hide_to_tray()
