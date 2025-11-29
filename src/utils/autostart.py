# -*- coding: utf-8 -*-
"""
Auto-start with Windows
隨 Windows 開機自動啟動
"""

import os
import sys
import winreg
from pathlib import Path
from typing import Tuple
from utils.logger import get_logger

logger = get_logger(__name__)


class AutoStartManager:
    """開機自動啟動管理器"""

    # Windows 註冊表路徑
    REG_PATH = r"Software\Microsoft\Windows\CurrentVersion\Run"
    APP_NAME = "RemoteFileTransfer"

    def __init__(self):
        """初始化自動啟動管理器"""
        self.exe_path = self._get_executable_path()
        logger.info(f"可執行檔路徑: {self.exe_path}")

    @staticmethod
    def _get_executable_path() -> str:
        """
        取得當前可執行檔的完整路徑

        Returns:
            str: 可執行檔路徑
        """
        if getattr(sys, 'frozen', False):
            # 如果是打包成 .exe
            return sys.executable
        else:
            # 如果是直接執行 Python 腳本
            # 回傳 Python 和主腳本的路徑
            python_exe = sys.executable
            main_script = os.path.join(
                os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                'main.py'
            )
            # 使用 pythonw.exe 以避免顯示命令列視窗
            python_exe = python_exe.replace('python.exe', 'pythonw.exe')
            return f'"{python_exe}" "{main_script}"'

    def is_enabled(self) -> bool:
        """
        檢查是否已啟用開機自動啟動

        Returns:
            bool: True 如果已啟用
        """
        try:
            key = winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                self.REG_PATH,
                0,
                winreg.KEY_READ
            )

            try:
                value, _ = winreg.QueryValueEx(key, self.APP_NAME)
                winreg.CloseKey(key)

                # 檢查路徑是否正確
                is_enabled = (value == self.exe_path)
                logger.info(f"開機自動啟動狀態: {is_enabled}")
                return is_enabled

            except FileNotFoundError:
                winreg.CloseKey(key)
                return False

        except Exception as e:
            logger.error(f"檢查自動啟動狀態失敗: {e}")
            return False

    def enable(self) -> Tuple[bool, str]:
        """
        啟用開機自動啟動

        Returns:
            Tuple[bool, str]: (成功/失敗, 訊息)
        """
        try:
            key = winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                self.REG_PATH,
                0,
                winreg.KEY_WRITE
            )

            winreg.SetValueEx(
                key,
                self.APP_NAME,
                0,
                winreg.REG_SZ,
                self.exe_path
            )

            winreg.CloseKey(key)
            logger.info(f"已啟用開機自動啟動: {self.exe_path}")
            return True, "已啟用開機自動啟動"

        except PermissionError:
            error_msg = "權限不足，無法修改註冊表"
            logger.error(error_msg)
            return False, error_msg

        except Exception as e:
            error_msg = f"啟用自動啟動失敗: {e}"
            logger.error(error_msg)
            return False, error_msg

    def disable(self) -> Tuple[bool, str]:
        """
        停用開機自動啟動

        Returns:
            Tuple[bool, str]: (成功/失敗, 訊息)
        """
        try:
            key = winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                self.REG_PATH,
                0,
                winreg.KEY_WRITE
            )

            try:
                winreg.DeleteValue(key, self.APP_NAME)
                logger.info("已停用開機自動啟動")
                message = "已停用開機自動啟動"
                success = True

            except FileNotFoundError:
                # 本來就沒有設定
                logger.info("自動啟動本來就未設定")
                message = "自動啟動未設定"
                success = True

            winreg.CloseKey(key)
            return success, message

        except PermissionError:
            error_msg = "權限不足，無法修改註冊表"
            logger.error(error_msg)
            return False, error_msg

        except Exception as e:
            error_msg = f"停用自動啟動失敗: {e}"
            logger.error(error_msg)
            return False, error_msg

    def toggle(self) -> Tuple[bool, str]:
        """
        切換自動啟動狀態

        Returns:
            Tuple[bool, str]: (成功/失敗, 訊息)
        """
        if self.is_enabled():
            return self.disable()
        else:
            return self.enable()
