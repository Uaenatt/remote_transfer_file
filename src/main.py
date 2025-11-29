# -*- coding: utf-8 -*-
"""
Remote File Transfer Application
遠端檔案傳輸應用程式
"""

import sys
import os

# 將 src 目錄加入路徑
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PyQt6.QtWidgets import QApplication, QMessageBox
from PyQt6.QtCore import Qt
from gui.main_window import MainWindow
from utils.logger import get_logger, setup_logger
from utils.config import app_config
from utils.system import is_windows_10_or_later

# 設定日誌
logger = setup_logger()


def check_system_requirements() -> bool:
    """
    檢查系統需求

    Returns:
        bool: True 如果符合需求
    """
    # 檢查是否為 Windows 10 或更新版本
    if not is_windows_10_or_later():
        logger.error("此應用程式需要 Windows 10 或更新版本")
        return False

    return True


def main():
    """主程式進入點"""
    # 檢查系統需求
    if not check_system_requirements():
        print("錯誤：此應用程式需要 Windows 10 或更新版本")
        sys.exit(1)

    logger.info("=== 遠端檔案傳輸應用程式啟動 ===")

    # 建立 Qt 應用程式
    app = QApplication(sys.argv)

    # 設定應用程式資訊
    app.setApplicationName("遠端檔案傳輸")
    app.setOrganizationName("FileTransfer")
    app.setApplicationVersion("1.0.0")

    # 注意：PyQt6 預設已啟用高 DPI 縮放，不需要手動設定

    try:
        # 建立主視窗
        window = MainWindow()

        # 載入視窗幾何設定
        width, height, x, y = app_config.get_window_geometry()
        window.resize(width, height)

        if x >= 0 and y >= 0:
            window.move(x, y)

        # 顯示視窗
        window.show()

        logger.info("主視窗已顯示")

        # 執行應用程式
        exit_code = app.exec()

        # 儲存視窗幾何設定
        geometry = window.geometry()
        app_config.set_window_geometry(
            geometry.width(),
            geometry.height(),
            geometry.x(),
            geometry.y()
        )

        logger.info(f"應用程式結束 (exit code: {exit_code})")
        sys.exit(exit_code)

    except Exception as e:
        logger.error(f"應用程式發生錯誤: {e}", exc_info=True)

        # 顯示錯誤訊息
        QMessageBox.critical(
            None,
            "錯誤",
            f"應用程式發生錯誤：\n\n{str(e)}\n\n請查看日誌檔案以獲取詳細資訊。"
        )

        sys.exit(1)


if __name__ == "__main__":
    main()
