# -*- coding: utf-8 -*-
"""
Configuration management for the file transfer application
應用程式配置管理
"""

import json
import os
from pathlib import Path
from typing import Any, Dict
from utils.logger import get_logger

logger = get_logger(__name__)


class Config:
    """應用程式配置管理類"""

    DEFAULT_CONFIG = {
        "download_path": str(Path.home() / "Downloads" / "FileTransfer"),
        "auto_accept_files": False,
        "start_with_windows": False,
        "ssh_port": 22,
        "discovery_port": 22222,
        "auto_start_sshd": True,
        "log_level": "INFO",
        "theme": "default",
        "language": "zh_TW",
        "window_width": 900,
        "window_height": 600,
        "window_x": -1,  # -1 means center
        "window_y": -1,
        "max_concurrent_transfers": 3,
        "chunk_size": 32768,  # 32KB
        "checkpoint_interval": 10485760,  # 10MB
        "pairing_code_expiry": 300,  # 5 minutes
        "discovery_interval": 5,  # seconds
    }

    def __init__(self):
        """初始化配置管理器"""
        self.config_dir = Path(os.path.expanduser("~/.file_transfer"))
        self.config_file = self.config_dir / "config.json"
        self.config: Dict[str, Any] = {}
        self._ensure_config_dir()
        self.load()

    def _ensure_config_dir(self):
        """確保配置目錄存在"""
        try:
            self.config_dir.mkdir(parents=True, exist_ok=True)
            logger.info(f"配置目錄: {self.config_dir}")
        except Exception as e:
            logger.error(f"建立配置目錄失敗: {e}")

    def load(self):
        """從檔案載入配置"""
        try:
            if self.config_file.exists():
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    self.config = json.load(f)
                logger.info("配置載入成功")
            else:
                # 使用預設配置
                self.config = self.DEFAULT_CONFIG.copy()
                self.save()
                logger.info("使用預設配置")

            # 合併預設配置（處理新增的配置項）
            for key, value in self.DEFAULT_CONFIG.items():
                if key not in self.config:
                    self.config[key] = value

        except Exception as e:
            logger.error(f"載入配置失敗: {e}")
            self.config = self.DEFAULT_CONFIG.copy()

    def save(self):
        """儲存配置到檔案"""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=4, ensure_ascii=False)
            logger.info("配置儲存成功")
            return True
        except Exception as e:
            logger.error(f"儲存配置失敗: {e}")
            return False

    def get(self, key: str, default: Any = None) -> Any:
        """
        取得配置值

        Args:
            key: 配置鍵
            default: 預設值

        Returns:
            配置值或預設值
        """
        return self.config.get(key, default)

    def set(self, key: str, value: Any, save: bool = True):
        """
        設定配置值

        Args:
            key: 配置鍵
            value: 配置值
            save: 是否立即儲存
        """
        self.config[key] = value
        if save:
            self.save()

    def get_download_path(self) -> Path:
        """取得下載路徑"""
        path = Path(self.get("download_path"))
        path.mkdir(parents=True, exist_ok=True)
        return path

    def set_download_path(self, path: str):
        """設定下載路徑"""
        self.set("download_path", str(path))

    def get_ssh_port(self) -> int:
        """取得 SSH 連接埠"""
        return self.get("ssh_port", 22)

    def get_discovery_port(self) -> int:
        """取得探索服務連接埠"""
        return self.get("discovery_port", 22222)

    def is_auto_accept_enabled(self) -> bool:
        """是否啟用自動接受檔案"""
        return self.get("auto_accept_files", False)

    def is_auto_start_sshd_enabled(self) -> bool:
        """是否啟用自動啟動 SSHD"""
        return self.get("auto_start_sshd", True)

    def get_window_geometry(self) -> tuple:
        """取得視窗幾何資訊 (width, height, x, y)"""
        return (
            self.get("window_width", 900),
            self.get("window_height", 600),
            self.get("window_x", -1),
            self.get("window_y", -1),
        )

    def set_window_geometry(self, width: int, height: int, x: int, y: int):
        """設定視窗幾何資訊"""
        self.config["window_width"] = width
        self.config["window_height"] = height
        self.config["window_x"] = x
        self.config["window_y"] = y
        self.save()

    def get_max_concurrent_transfers(self) -> int:
        """取得最大同時傳輸數"""
        return self.get("max_concurrent_transfers", 3)

    def get_chunk_size(self) -> int:
        """取得檔案傳輸區塊大小"""
        return self.get("chunk_size", 32768)

    def get_checkpoint_interval(self) -> int:
        """取得檢查點儲存間隔 (bytes)"""
        return self.get("checkpoint_interval", 10485760)

    def get_pairing_code_expiry(self) -> int:
        """取得配對碼有效期限 (秒)"""
        return self.get("pairing_code_expiry", 300)

    def reset_to_defaults(self):
        """重置為預設配置"""
        self.config = self.DEFAULT_CONFIG.copy()
        self.save()
        logger.info("配置已重置為預設值")


# 全域配置實例
app_config = Config()
