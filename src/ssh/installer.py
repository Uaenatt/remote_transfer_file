# -*- coding: utf-8 -*-
"""
OpenSSH installer for Windows
Windows OpenSSH 安裝管理
"""

import subprocess
from typing import Dict, Tuple
from utils.logger import get_logger
from utils.system import is_admin, run_powershell

logger = get_logger(__name__)


class OpenSSHInstaller:
    """OpenSSH 安裝管理器"""

    def __init__(self):
        """初始化安裝管理器"""
        self.client_installed = False
        self.server_installed = False

    def check_installation(self) -> Dict[str, bool]:
        """
        檢查 OpenSSH 用戶端和伺服器的安裝狀態

        Returns:
            Dict[str, bool]: {'client': bool, 'server': bool}
        """
        try:
            # 檢查用戶端
            client_check = run_powershell(
                'Get-WindowsCapability -Online | Where-Object Name -like "OpenSSH.Client*"'
            )
            self.client_installed = client_check and 'Installed' in client_check

            # 檢查伺服器
            server_check = run_powershell(
                'Get-WindowsCapability -Online | Where-Object Name -like "OpenSSH.Server*"'
            )
            self.server_installed = server_check and 'Installed' in server_check

            logger.info(f"OpenSSH 檢查結果 - 用戶端: {self.client_installed}, 伺服器: {self.server_installed}")

            return {
                'client': self.client_installed,
                'server': self.server_installed
            }

        except Exception as e:
            logger.error(f"檢查 OpenSSH 安裝狀態失敗: {e}")
            return {'client': False, 'server': False}

    def install_client(self) -> Tuple[bool, str]:
        """
        安裝 OpenSSH 用戶端

        Returns:
            Tuple[bool, str]: (成功與否, 訊息)
        """
        if self.client_installed:
            return True, "OpenSSH 用戶端已安裝"

        if not is_admin():
            return False, "需要管理員權限才能安裝 OpenSSH"

        try:
            logger.info("開始安裝 OpenSSH 用戶端...")

            command = 'Add-WindowsCapability -Online -Name OpenSSH.Client~~~~0.0.1.0'
            output = run_powershell(command, admin=True, timeout=120)

            if output is not None:
                # 驗證安裝
                status = self.check_installation()
                if status['client']:
                    logger.info("OpenSSH 用戶端安裝成功")
                    return True, "OpenSSH 用戶端安裝成功"
                else:
                    return False, "OpenSSH 用戶端安裝完成但驗證失敗"
            else:
                return False, "OpenSSH 用戶端安裝失敗"

        except Exception as e:
            error_msg = f"安裝 OpenSSH 用戶端時發生錯誤: {e}"
            logger.error(error_msg)
            return False, error_msg

    def install_server(self) -> Tuple[bool, str]:
        """
        安裝 OpenSSH 伺服器

        Returns:
            Tuple[bool, str]: (成功與否, 訊息)
        """
        if self.server_installed:
            return True, "OpenSSH 伺服器已安裝"

        if not is_admin():
            return False, "需要管理員權限才能安裝 OpenSSH"

        try:
            logger.info("開始安裝 OpenSSH 伺服器...")

            # 安裝 OpenSSH 伺服器
            command = 'Add-WindowsCapability -Online -Name OpenSSH.Server~~~~0.0.1.0'
            output = run_powershell(command, admin=True, timeout=120)

            if output is None:
                return False, "OpenSSH 伺服器安裝失敗"

            # 啟動服務
            logger.info("啟動 SSHD 服務...")
            start_cmd = 'Start-Service sshd'
            run_powershell(start_cmd, admin=True)

            # 設定自動啟動
            logger.info("設定 SSHD 服務自動啟動...")
            auto_start_cmd = "Set-Service -Name sshd -StartupType 'Automatic'"
            run_powershell(auto_start_cmd, admin=True)

            # 配置防火牆
            logger.info("配置防火牆規則...")
            firewall_cmd = '''
            if (!(Get-NetFirewallRule -Name "OpenSSH-Server-In-TCP" -ErrorAction SilentlyContinue)) {
                New-NetFirewallRule -Name 'OpenSSH-Server-In-TCP' -DisplayName 'OpenSSH Server (sshd)' -Enabled True -Direction Inbound -Protocol TCP -Action Allow -LocalPort 22
            }
            '''
            run_powershell(firewall_cmd, admin=True)

            # 驗證安裝
            status = self.check_installation()
            if status['server']:
                logger.info("OpenSSH 伺服器安裝並配置成功")
                return True, "OpenSSH 伺服器安裝成功"
            else:
                return False, "OpenSSH 伺服器安裝完成但驗證失敗"

        except Exception as e:
            error_msg = f"安裝 OpenSSH 伺服器時發生錯誤: {e}"
            logger.error(error_msg)
            return False, error_msg

    def install_both(self) -> Tuple[bool, str]:
        """
        安裝 OpenSSH 用戶端和伺服器

        Returns:
            Tuple[bool, str]: (成功與否, 訊息)
        """
        messages = []

        # 安裝用戶端
        client_success, client_msg = self.install_client()
        messages.append(f"用戶端: {client_msg}")

        # 安裝伺服器
        server_success, server_msg = self.install_server()
        messages.append(f"伺服器: {server_msg}")

        overall_success = client_success and server_success
        combined_msg = "\n".join(messages)

        return overall_success, combined_msg

    def uninstall_server(self) -> Tuple[bool, str]:
        """
        解除安裝 OpenSSH 伺服器

        Returns:
            Tuple[bool, str]: (成功與否, 訊息)
        """
        if not is_admin():
            return False, "需要管理員權限才能解除安裝 OpenSSH"

        try:
            logger.info("開始解除安裝 OpenSSH 伺服器...")

            # 停止服務
            stop_cmd = 'Stop-Service sshd -Force'
            run_powershell(stop_cmd, admin=True)

            # 解除安裝
            command = 'Remove-WindowsCapability -Online -Name OpenSSH.Server~~~~0.0.1.0'
            output = run_powershell(command, admin=True, timeout=120)

            if output is not None:
                logger.info("OpenSSH 伺服器解除安裝成功")
                self.server_installed = False
                return True, "OpenSSH 伺服器解除安裝成功"
            else:
                return False, "OpenSSH 伺服器解除安裝失敗"

        except Exception as e:
            error_msg = f"解除安裝 OpenSSH 伺服器時發生錯誤: {e}"
            logger.error(error_msg)
            return False, error_msg
