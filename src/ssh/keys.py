# -*- coding: utf-8 -*-
"""
SSH key management
SSH 金鑰管理
"""

import os
from pathlib import Path
from typing import Optional, Tuple
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.backends import default_backend
from utils.logger import get_logger

logger = get_logger(__name__)


class KeyManager:
    """SSH 金鑰管理器"""

    def __init__(self):
        """初始化金鑰管理器"""
        self.ssh_dir = Path.home() / ".ssh"
        self.key_name = "id_rsa_filetransfer"
        self.private_key_path = self.ssh_dir / self.key_name
        self.public_key_path = self.ssh_dir / f"{self.key_name}.pub"
        self.authorized_keys_path = self.ssh_dir / "authorized_keys"

        # 確保 .ssh 目錄存在
        self.ssh_dir.mkdir(parents=True, exist_ok=True)

    def generate_key_pair(self, key_size: int = 2048) -> Tuple[bool, str]:
        """
        產生 RSA 金鑰對

        Args:
            key_size: 金鑰大小（位元）

        Returns:
            Tuple[bool, str]: (成功與否, 訊息)
        """
        try:
            # 如果金鑰已存在，不重新產生
            if self.private_key_path.exists() and self.public_key_path.exists():
                logger.info("金鑰對已存在")
                return True, "金鑰對已存在"

            logger.info(f"產生 {key_size} 位元 RSA 金鑰對...")

            # 產生私鑰
            private_key = rsa.generate_private_key(
                public_exponent=65537,
                key_size=key_size,
                backend=default_backend()
            )

            # 儲存私鑰
            private_pem = private_key.private_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PrivateFormat.OpenSSH,
                encryption_algorithm=serialization.NoEncryption()
            )

            with open(self.private_key_path, 'wb') as f:
                f.write(private_pem)

            # 設定私鑰權限（僅所有者可讀寫）
            os.chmod(self.private_key_path, 0o600)

            # 產生並儲存公鑰
            public_key = private_key.public_key()
            public_openssh = public_key.public_bytes(
                encoding=serialization.Encoding.OpenSSH,
                format=serialization.PublicFormat.OpenSSH
            )

            with open(self.public_key_path, 'wb') as f:
                f.write(public_openssh)

            logger.info(f"金鑰對已產生: {self.private_key_path}")
            return True, "金鑰對產生成功"

        except Exception as e:
            error_msg = f"產生金鑰對時發生錯誤: {e}"
            logger.error(error_msg)
            return False, error_msg

    def get_public_key(self) -> Optional[str]:
        """
        取得公鑰內容

        Returns:
            Optional[str]: 公鑰字串，失敗返回 None
        """
        try:
            if not self.public_key_path.exists():
                logger.warning("公鑰檔案不存在")
                # 嘗試產生
                success, msg = self.generate_key_pair()
                if not success:
                    return None

            with open(self.public_key_path, 'r') as f:
                public_key = f.read().strip()

            return public_key

        except Exception as e:
            logger.error(f"讀取公鑰失敗: {e}")
            return None

    def get_private_key_path(self) -> Optional[Path]:
        """
        取得私鑰路徑

        Returns:
            Optional[Path]: 私鑰路徑，不存在返回 None
        """
        if self.private_key_path.exists():
            return self.private_key_path
        else:
            logger.warning("私鑰檔案不存在")
            return None

    def authorize_peer_key(self, peer_public_key: str, comment: str = "") -> Tuple[bool, str]:
        """
        將對方的公鑰加入 authorized_keys

        Args:
            peer_public_key: 對方的公鑰
            comment: 註解（可選）

        Returns:
            Tuple[bool, str]: (成功與否, 訊息)
        """
        try:
            # 確保 authorized_keys 檔案存在
            if not self.authorized_keys_path.exists():
                self.authorized_keys_path.touch()
                os.chmod(self.authorized_keys_path, 0o600)

            # 讀取現有的金鑰
            existing_keys = []
            with open(self.authorized_keys_path, 'r') as f:
                existing_keys = f.readlines()

            # 檢查金鑰是否已存在
            peer_key_normalized = peer_public_key.strip()
            for existing_key in existing_keys:
                if existing_key.strip() == peer_key_normalized:
                    logger.info("對方金鑰已存在於 authorized_keys")
                    return True, "金鑰已授權"

            # 加入新金鑰
            with open(self.authorized_keys_path, 'a') as f:
                key_line = peer_key_normalized
                if comment:
                    key_line += f" # {comment}"
                f.write(key_line + "\n")

            logger.info(f"已將對方金鑰加入 authorized_keys")
            return True, "對方金鑰已授權"

        except Exception as e:
            error_msg = f"授權對方金鑰時發生錯誤: {e}"
            logger.error(error_msg)
            return False, error_msg

    def revoke_peer_key(self, peer_public_key: str) -> Tuple[bool, str]:
        """
        從 authorized_keys 移除對方的公鑰

        Args:
            peer_public_key: 對方的公鑰

        Returns:
            Tuple[bool, str]: (成功與否, 訊息)
        """
        try:
            if not self.authorized_keys_path.exists():
                return True, "authorized_keys 不存在，無需移除"

            # 讀取現有的金鑰
            with open(self.authorized_keys_path, 'r') as f:
                existing_keys = f.readlines()

            # 過濾掉要移除的金鑰
            peer_key_normalized = peer_public_key.strip()
            new_keys = []
            removed = False

            for key in existing_keys:
                key_content = key.split('#')[0].strip()  # 移除註解
                if key_content != peer_key_normalized:
                    new_keys.append(key)
                else:
                    removed = True

            if not removed:
                return True, "金鑰不存在，無需移除"

            # 寫回檔案
            with open(self.authorized_keys_path, 'w') as f:
                f.writelines(new_keys)

            logger.info("已從 authorized_keys 移除對方金鑰")
            return True, "對方金鑰已撤銷"

        except Exception as e:
            error_msg = f"撤銷對方金鑰時發生錯誤: {e}"
            logger.error(error_msg)
            return False, error_msg

    def list_authorized_keys(self) -> list:
        """
        列出所有已授權的金鑰

        Returns:
            list: 授權金鑰列表
        """
        try:
            if not self.authorized_keys_path.exists():
                return []

            authorized_keys = []
            with open(self.authorized_keys_path, 'r') as f:
                for line_num, line in enumerate(f, 1):
                    line = line.strip()
                    if not line or line.startswith('#'):
                        continue

                    # 分離金鑰和註解
                    parts = line.split('#', 1)
                    key = parts[0].strip()
                    comment = parts[1].strip() if len(parts) > 1 else ""

                    authorized_keys.append({
                        'line': line_num,
                        'key': key,
                        'comment': comment
                    })

            return authorized_keys

        except Exception as e:
            logger.error(f"讀取 authorized_keys 失敗: {e}")
            return []

    def backup_keys(self, backup_dir: Path) -> Tuple[bool, str]:
        """
        備份金鑰

        Args:
            backup_dir: 備份目錄

        Returns:
            Tuple[bool, str]: (成功與否, 訊息)
        """
        try:
            backup_dir.mkdir(parents=True, exist_ok=True)

            files_to_backup = [
                self.private_key_path,
                self.public_key_path,
                self.authorized_keys_path
            ]

            backed_up = []
            for file_path in files_to_backup:
                if file_path.exists():
                    import shutil
                    dest = backup_dir / file_path.name
                    shutil.copy2(file_path, dest)
                    backed_up.append(file_path.name)

            if backed_up:
                logger.info(f"已備份金鑰檔案: {', '.join(backed_up)}")
                return True, f"已備份 {len(backed_up)} 個檔案"
            else:
                return False, "沒有檔案需要備份"

        except Exception as e:
            error_msg = f"備份金鑰時發生錯誤: {e}"
            logger.error(error_msg)
            return False, error_msg
