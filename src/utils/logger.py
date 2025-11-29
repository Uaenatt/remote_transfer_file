# -*- coding: utf-8 -*-
"""
Logging configuration for the file transfer application
日誌系統配置
"""

import logging
import os
from pathlib import Path
from datetime import datetime


def setup_logger(name: str = "FileTransfer", level: int = logging.INFO) -> logging.Logger:
    """
    設置應用程式日誌記錄器

    Args:
        name: 日誌記錄器名稱
        level: 日誌級別 (DEBUG, INFO, WARNING, ERROR, CRITICAL)

    Returns:
        logging.Logger: 配置好的日誌記錄器
    """
    # 建立 logger
    logger = logging.getLogger(name)
    logger.setLevel(level)

    # 如果已經有 handlers，不重複添加
    if logger.handlers:
        return logger

    # 建立日誌目錄
    log_dir = Path(os.path.expanduser("~/.file_transfer/logs"))
    log_dir.mkdir(parents=True, exist_ok=True)

    # 日誌檔案路徑 (每天一個檔案)
    log_file = log_dir / f"transfer_{datetime.now().strftime('%Y%m%d')}.log"

    # 建立檔案 handler
    file_handler = logging.FileHandler(log_file, encoding='utf-8')
    file_handler.setLevel(logging.DEBUG)

    # 建立 console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(level)

    # 建立 formatter
    file_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(filename)s:%(lineno)d - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    console_formatter = logging.Formatter(
        '%(levelname)s - %(message)s'
    )

    # 設定 formatter
    file_handler.setFormatter(file_formatter)
    console_handler.setFormatter(console_formatter)

    # 添加 handlers 到 logger
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    return logger


def get_logger(name: str = "FileTransfer") -> logging.Logger:
    """
    取得已存在的 logger 或建立新的

    Args:
        name: logger 名稱

    Returns:
        logging.Logger: logger 實例
    """
    logger = logging.getLogger(name)
    if not logger.handlers:
        return setup_logger(name)
    return logger


# 建立全域 logger 實例供應用程式使用
app_logger = setup_logger()
