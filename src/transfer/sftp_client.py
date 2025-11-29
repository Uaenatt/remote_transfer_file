# -*- coding: utf-8 -*-
"""
SFTP client wrapper
SFTP 客戶端封裝
"""

import os
from pathlib import Path
from typing import Callable, Optional
import paramiko
from utils.logger import get_logger

logger = get_logger(__name__)


class SFTPClient:
    """SFTP 客戶端"""

    def __init__(self):
        """初始化 SFTP 客戶端"""
        self.ssh_client: Optional[paramiko.SSHClient] = None
        self.sftp_client: Optional[paramiko.SFTPClient] = None
        self.hostname: Optional[str] = None
        self.port: int = 22
        self.username: Optional[str] = None

    def connect(self, hostname: str, port: int = 22, username: Optional[str] = None,
                key_filename: Optional[str] = None, password: Optional[str] = None) -> bool:
        """
        連線到 SFTP 伺服器

        Args:
            hostname: 主機名稱或 IP
            port: 連接埠
            username: 使用者名稱
            key_filename: 私鑰檔案路徑
            password: 密碼（可選）

        Returns:
            bool: True 如果成功
        """
        try:
            self.hostname = hostname
            self.port = port
            self.username = username or os.getlogin()

            # 建立 SSH 客戶端
            self.ssh_client = paramiko.SSHClient()
            self.ssh_client.set_missing_host_key_policy(paramiko.AutoAddPolicy())

            # 連線
            logger.info(f"連線到 {hostname}:{port} (使用者: {self.username})")

            if key_filename:
                self.ssh_client.connect(
                    hostname=hostname,
                    port=port,
                    username=self.username,
                    key_filename=key_filename,
                    timeout=10
                )
            elif password:
                self.ssh_client.connect(
                    hostname=hostname,
                    port=port,
                    username=self.username,
                    password=password,
                    timeout=10
                )
            else:
                return False

            # 建立 SFTP 客戶端
            self.sftp_client = self.ssh_client.open_sftp()

            logger.info("SFTP 連線成功")
            return True

        except Exception as e:
            logger.error(f"SFTP 連線失敗: {e}")
            self.disconnect()
            return False

    def disconnect(self):
        """中斷連線"""
        try:
            if self.sftp_client:
                self.sftp_client.close()
                self.sftp_client = None

            if self.ssh_client:
                self.ssh_client.close()
                self.ssh_client = None

            logger.info("SFTP 連線已關閉")

        except Exception as e:
            logger.error(f"關閉 SFTP 連線時發生錯誤: {e}")

    def put(self, local_path: str, remote_path: str,
            callback: Optional[Callable] = None) -> bool:
        """
        上傳檔案

        Args:
            local_path: 本地檔案路徑
            remote_path: 遠端檔案路徑
            callback: 進度回調函數 callback(transferred, total)

        Returns:
            bool: True 如果成功
        """
        if not self.sftp_client:
            logger.error("SFTP 未連線")
            return False

        try:
            logger.info(f"上傳: {local_path} -> {remote_path}")

            # 確保遠端目錄存在
            remote_dir = os.path.dirname(remote_path)
            if remote_dir:
                self.makedirs(remote_dir)

            # 上傳檔案
            self.sftp_client.put(local_path, remote_path, callback=callback)

            logger.info(f"上傳完成: {remote_path}")
            return True

        except Exception as e:
            logger.error(f"上傳失敗: {e}")
            return False

    def get(self, remote_path: str, local_path: str,
            callback: Optional[Callable] = None) -> bool:
        """
        下載檔案

        Args:
            remote_path: 遠端檔案路徑
            local_path: 本地檔案路徑
            callback: 進度回調函數 callback(transferred, total)

        Returns:
            bool: True 如果成功
        """
        if not self.sftp_client:
            logger.error("SFTP 未連線")
            return False

        try:
            logger.info(f"下載: {remote_path} -> {local_path}")

            # 確保本地目錄存在
            local_dir = os.path.dirname(local_path)
            if local_dir:
                os.makedirs(local_dir, exist_ok=True)

            # 下載檔案
            self.sftp_client.get(remote_path, local_path, callback=callback)

            logger.info(f"下載完成: {local_path}")
            return True

        except Exception as e:
            logger.error(f"下載失敗: {e}")
            return False

    def makedirs(self, remote_path: str) -> bool:
        """
        建立遠端目錄（遞迴）

        Args:
            remote_path: 遠端目錄路徑

        Returns:
            bool: True 如果成功
        """
        if not self.sftp_client:
            return False

        try:
            # 分割路徑
            dirs = []
            path = remote_path

            while path and path != '/':
                dirs.append(path)
                path = os.path.dirname(path)

            # 從最上層開始建立
            for dir_path in reversed(dirs):
                try:
                    self.sftp_client.stat(dir_path)
                except FileNotFoundError:
                    self.sftp_client.mkdir(dir_path)

            return True

        except Exception as e:
            logger.error(f"建立遠端目錄失敗: {e}")
            return False

    def stat(self, remote_path: str) -> Optional[paramiko.SFTPAttributes]:
        """
        取得遠端檔案資訊

        Args:
            remote_path: 遠端檔案路徑

        Returns:
            Optional[paramiko.SFTPAttributes]: 檔案屬性
        """
        if not self.sftp_client:
            return None

        try:
            return self.sftp_client.stat(remote_path)
        except Exception as e:
            logger.error(f"取得檔案資訊失敗: {e}")
            return None

    def listdir(self, remote_path: str = '.') -> list:
        """
        列出遠端目錄內容

        Args:
            remote_path: 遠端目錄路徑

        Returns:
            list: 檔案列表
        """
        if not self.sftp_client:
            return []

        try:
            return self.sftp_client.listdir(remote_path)
        except Exception as e:
            logger.error(f"列出目錄失敗: {e}")
            return []

    def remove(self, remote_path: str) -> bool:
        """
        刪除遠端檔案

        Args:
            remote_path: 遠端檔案路徑

        Returns:
            bool: True 如果成功
        """
        if not self.sftp_client:
            return False

        try:
            self.sftp_client.remove(remote_path)
            logger.info(f"已刪除遠端檔案: {remote_path}")
            return True

        except Exception as e:
            logger.error(f"刪除檔案失敗: {e}")
            return False

    def rmdir(self, remote_path: str) -> bool:
        """
        刪除遠端目錄

        Args:
            remote_path: 遠端目錄路徑

        Returns:
            bool: True 如果成功
        """
        if not self.sftp_client:
            return False

        try:
            self.sftp_client.rmdir(remote_path)
            logger.info(f"已刪除遠端目錄: {remote_path}")
            return True

        except Exception as e:
            logger.error(f"刪除目錄失敗: {e}")
            return False

    def exists(self, remote_path: str) -> bool:
        """
        檢查遠端檔案是否存在

        Args:
            remote_path: 遠端檔案路徑

        Returns:
            bool: True 如果存在
        """
        if not self.sftp_client:
            return False

        try:
            self.sftp_client.stat(remote_path)
            return True
        except:
            return False

    def is_connected(self) -> bool:
        """
        檢查是否已連線

        Returns:
            bool: True 如果已連線
        """
        return self.sftp_client is not None and self.ssh_client is not None
