# -*- coding: utf-8 -*-
"""
Pairing dialog with code verification
配對對話框
"""

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QLineEdit, QMessageBox
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from typing import Dict
from utils.strings import Strings
from utils.logger import get_logger
from security.pairing import PairingManager
from security.authentication import auth_manager
from ssh.keys import KeyManager

logger = get_logger(__name__)


class PairingDialog(QDialog):
    """配對對話框"""

    def __init__(self, peer_info: Dict, parent=None):
        super().__init__(parent)

        self.peer_info = peer_info
        self.pairing_manager = PairingManager()
        self.key_manager = KeyManager()
        self.pairing_code = None

        self.setWindowTitle(Strings.PAIRING_TITLE)
        self.setModal(True)
        self.setMinimumWidth(400)

        self.init_ui()

    def init_ui(self):
        """初始化介面"""
        layout = QVBoxLayout(self)

        # 標題
        title = QLabel(Strings.PAIRING_WITH.format(device=self.peer_info['name']))
        title.setStyleSheet("font-size: 16px; font-weight: bold;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        # 說明
        instructions = QLabel(Strings.PAIRING_VERIFY)
        instructions.setWordWrap(True)
        instructions.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(instructions)

        # 產生配對碼
        self.pairing_code = self.pairing_manager.generate_pairing_code(self.peer_info)

        # 顯示配對碼
        code_label = QLabel(Strings.PAIRING_CODE_LABEL)
        code_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(code_label)

        # 配對碼顯示（大字體）
        code_display = QLabel(self.pairing_code)
        code_display.setStyleSheet(
            "font-size: 48px; font-weight: bold; color: #2196F3; "
            "padding: 20px; background: #E3F2FD; border-radius: 10px;"
        )
        code_display.setAlignment(Qt.AlignmentFlag.AlignCenter)
        font = QFont("Arial", 48, QFont.Weight.Bold)
        code_display.setFont(font)
        layout.addWidget(code_display)

        # QR Code 按鈕（選用）
        qr_layout = QHBoxLayout()
        qr_layout.addStretch()

        qr_button = QPushButton(Strings.BTN_SHOW_QR)
        qr_button.clicked.connect(self.show_qr_code)
        qr_layout.addWidget(qr_button)

        qr_layout.addStretch()
        layout.addLayout(qr_layout)

        layout.addSpacing(20)

        # 輸入對方的配對碼
        input_label = QLabel(Strings.INPUT_CODE)
        layout.addWidget(input_label)

        self.code_input = QLineEdit()
        self.code_input.setPlaceholderText("000000")
        self.code_input.setMaxLength(6)
        self.code_input.setStyleSheet("font-size: 24px; padding: 10px;")
        self.code_input.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.code_input)

        # 按鈕
        button_layout = QHBoxLayout()

        verify_btn = QPushButton(Strings.BTN_VERIFY)
        verify_btn.clicked.connect(self.verify_and_connect)
        verify_btn.setDefault(True)
        button_layout.addWidget(verify_btn)

        cancel_btn = QPushButton(Strings.DIALOG_CANCEL)
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(cancel_btn)

        layout.addLayout(button_layout)

    def show_qr_code(self):
        """顯示 QR Code"""
        try:
            import socket

            # 準備連線資訊
            connection_info = {
                'device_name': socket.gethostname(),
                'pairing_code': self.pairing_code,
                'public_key': self.key_manager.get_public_key()
            }

            # 產生 QR Code
            qr_bytes = self.pairing_manager.generate_qr_code(connection_info)

            if qr_bytes:
                # 顯示 QR Code 對話框
                from PyQt6.QtWidgets import QDialog, QVBoxLayout, QLabel
                from PyQt6.QtGui import QPixmap

                qr_dialog = QDialog(self)
                qr_dialog.setWindowTitle(Strings.BTN_SHOW_QR)
                qr_layout = QVBoxLayout(qr_dialog)

                # 載入 QR Code 圖片
                pixmap = QPixmap()
                pixmap.loadFromData(qr_bytes)

                qr_label = QLabel()
                qr_label.setPixmap(pixmap)
                qr_layout.addWidget(qr_label)

                qr_dialog.exec()
            else:
                QMessageBox.warning(self, Strings.ERROR_TITLE, "無法產生 QR Code")

        except Exception as e:
            logger.error(f"顯示 QR Code 失敗: {e}")
            QMessageBox.warning(self, Strings.ERROR_TITLE, f"顯示 QR Code 失敗: {e}")

    def verify_and_connect(self):
        """驗證並連線"""
        entered_code = self.code_input.text().strip()

        if len(entered_code) != 6:
            QMessageBox.warning(self, Strings.WARNING_TITLE, "請輸入 6 位數配對碼")
            return

        # 驗證配對碼
        verified_peer = self.pairing_manager.verify_pairing_code(entered_code)

        if not verified_peer:
            QMessageBox.warning(
                self,
                Strings.ERROR_TITLE,
                Strings.CODE_MISMATCH
            )
            return

        # 在真實應用中，這裡需要實際與對方裝置通訊以交換金鑰
        # 目前簡化為直接完成配對

        try:
            # 取得我們的公鑰
            our_public_key = self.key_manager.get_public_key()

            if not our_public_key:
                raise Exception("無法取得公鑰")

            # 假設已經從對方取得公鑰（實際應透過安全通道）
            # 在完整實作中，這裡需要實際的網路通訊
            peer_public_key = our_public_key  # 簡化版本

            # 完成配對
            session_id = f"session_{self.peer_info.get('service_name', '')}"
            success, msg = auth_manager.complete_pairing(session_id, peer_public_key)

            if success:
                QMessageBox.information(
                    self,
                    Strings.SUCCESS_TITLE,
                    Strings.PAIRING_SUCCESS
                )
                self.accept()
            else:
                QMessageBox.warning(
                    self,
                    Strings.ERROR_TITLE,
                    Strings.PAIRING_FAILED + f": {msg}"
                )

        except Exception as e:
            logger.error(f"配對失敗: {e}")
            QMessageBox.warning(
                self,
                Strings.ERROR_TITLE,
                Strings.PAIRING_FAILED + f": {e}"
            )
