# -*- coding: utf-8 -*-
"""
SSH/SSHD service manager
SSH 服務管理
"""

import os
from pathlib import Path
from typing import Optional, Tuple
from utils.logger import get_logger
from utils.system import is_admin, run_powershell

logger = get_logger(__name__)


class SSHManager:
    """SSH 服務管理器"""

    def __init__(self):
        """初始化 SSH 管理器"""
        self.sshd_config_path = Path(r"C:\ProgramData\ssh\sshd_config")

    def get_sshd_status(self) -> Tuple[bool, str]:
        """
        取得 SSHD 服務狀態

        Returns:
            Tuple[bool, str]: (是否運行中, 狀態訊息)
        """
        try:
            command = "(Get-Service sshd).Status"
            output = run_powershell(command)

            if output:
                status = output.strip()
                is_running = status == "Running"
                logger.info(f"SSHD 服務狀態: {status}")
                return is_running, status
            else:
                return False, "無法取得狀態"

        except Exception as e:
            logger.error(f"取得 SSHD 狀態失敗: {e}")
            return False, "錯誤"

    def start_sshd(self) -> Tuple[bool, str]:
        """
        啟動 SSHD 服務

        Returns:
            Tuple[bool, str]: (成功與否, 訊息)
        """
        if not is_admin():
            return False, "需要管理員權限才能啟動 SSHD"

        try:
            logger.info("啟動 SSHD 服務...")
            command = "Start-Service sshd"
            output = run_powershell(command, admin=True)

            # 驗證服務是否啟動
            is_running, status = self.get_sshd_status()
            if is_running:
                logger.info("SSHD 服務啟動成功")
                return True, "SSHD 服務已啟動"
            else:
                return False, f"SSHD 服務啟動失敗: {status}"

        except Exception as e:
            error_msg = f"啟動 SSHD 服務時發生錯誤: {e}"
            logger.error(error_msg)
            return False, error_msg

    def stop_sshd(self) -> Tuple[bool, str]:
        """
        停止 SSHD 服務

        Returns:
            Tuple[bool, str]: (成功與否, 訊息)
        """
        if not is_admin():
            return False, "需要管理員權限才能停止 SSHD"

        try:
            logger.info("停止 SSHD 服務...")
            command = "Stop-Service sshd -Force"
            run_powershell(command, admin=True)

            # 驗證服務是否停止
            is_running, status = self.get_sshd_status()
            if not is_running:
                logger.info("SSHD 服務已停止")
                return True, "SSHD 服務已停止"
            else:
                return False, f"SSHD 服務停止失敗: {status}"

        except Exception as e:
            error_msg = f"停止 SSHD 服務時發生錯誤: {e}"
            logger.error(error_msg)
            return False, error_msg

    def restart_sshd(self) -> Tuple[bool, str]:
        """
        重新啟動 SSHD 服務

        Returns:
            Tuple[bool, str]: (成功與否, 訊息)
        """
        if not is_admin():
            return False, "需要管理員權限才能重啟 SSHD"

        try:
            logger.info("重新啟動 SSHD 服務...")
            command = "Restart-Service sshd -Force"
            run_powershell(command, admin=True)

            # 驗證服務是否運行
            is_running, status = self.get_sshd_status()
            if is_running:
                logger.info("SSHD 服務重啟成功")
                return True, "SSHD 服務已重啟"
            else:
                return False, f"SSHD 服務重啟失敗: {status}"

        except Exception as e:
            error_msg = f"重啟 SSHD 服務時發生錯誤: {e}"
            logger.error(error_msg)
            return False, error_msg

    def configure_sshd(self, allow_password: bool = False,
                       allow_pubkey: bool = True) -> Tuple[bool, str]:
        """
        配置 SSHD

        Args:
            allow_password: 是否允許密碼認證
            allow_pubkey: 是否允許公鑰認證

        Returns:
            Tuple[bool, str]: (成功與否, 訊息)
        """
        if not is_admin():
            return False, "需要管理員權限才能配置 SSHD"

        try:
            if not self.sshd_config_path.exists():
                return False, f"找不到 SSHD 配置檔: {self.sshd_config_path}"

            logger.info("配置 SSHD...")

            # 讀取現有配置
            with open(self.sshd_config_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()

            # 要更新的配置
            config_updates = {
                'PubkeyAuthentication': 'yes' if allow_pubkey else 'no',
                'PasswordAuthentication': 'yes' if allow_password else 'no',
                'PermitRootLogin': 'no',
                'StrictModes': 'no',
                'Subsystem sftp': 'sftp-server.exe',
            }

            # 更新配置
            new_lines = []
            updated_keys = set()

            for line in lines:
                stripped = line.strip()

                # 跳過註解和空行
                if not stripped or stripped.startswith('#'):
                    new_lines.append(line)
                    continue

                # 檢查是否需要更新此行
                updated = False
                for key, value in config_updates.items():
                    if stripped.startswith(key):
                        new_lines.append(f"{key} {value}\n")
                        updated_keys.add(key)
                        updated = True
                        break

                if not updated:
                    new_lines.append(line)

            # 添加未更新的配置
            for key, value in config_updates.items():
                if key not in updated_keys:
                    new_lines.append(f"{key} {value}\n")

            # 寫入配置
            with open(self.sshd_config_path, 'w', encoding='utf-8') as f:
                f.writelines(new_lines)

            logger.info("SSHD 配置已更新")

            # 重啟服務以應用配置
            success, msg = self.restart_sshd()
            if success:
                return True, "SSHD 配置成功並已重啟"
            else:
                return False, f"SSHD 配置已更新但重啟失敗: {msg}"

        except Exception as e:
            error_msg = f"配置 SSHD 時發生錯誤: {e}"
            logger.error(error_msg)
            return False, error_msg

    def set_auto_start(self, enabled: bool = True) -> Tuple[bool, str]:
        """
        設定 SSHD 開機自動啟動

        Args:
            enabled: 是否啟用自動啟動

        Returns:
            Tuple[bool, str]: (成功與否, 訊息)
        """
        if not is_admin():
            return False, "需要管理員權限才能設定自動啟動"

        try:
            startup_type = 'Automatic' if enabled else 'Manual'
            command = f"Set-Service -Name sshd -StartupType '{startup_type}'"
            run_powershell(command, admin=True)

            logger.info(f"SSHD 自動啟動已{'啟用' if enabled else '停用'}")
            return True, f"SSHD 自動啟動已{'啟用' if enabled else '停用'}"

        except Exception as e:
            error_msg = f"設定 SSHD 自動啟動時發生錯誤: {e}"
            logger.error(error_msg)
            return False, error_msg

    def get_ssh_host_keys(self) -> list:
        """
        取得 SSH 主機金鑰

        Returns:
            list: 主機金鑰列表
        """
        try:
            ssh_dir = Path(r"C:\ProgramData\ssh")
            host_keys = []

            for key_file in ssh_dir.glob("ssh_host_*_key.pub"):
                try:
                    with open(key_file, 'r') as f:
                        key_content = f.read().strip()
                        host_keys.append({
                            'type': key_file.stem.replace('ssh_host_', '').replace('_key', ''),
                            'file': str(key_file),
                            'content': key_content
                        })
                except Exception as e:
                    logger.error(f"讀取主機金鑰失敗 {key_file}: {e}")

            return host_keys

        except Exception as e:
            logger.error(f"取得 SSH 主機金鑰失敗: {e}")
            return []
