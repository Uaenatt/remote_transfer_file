# -*- coding: utf-8 -*-
"""
Windows system utilities
Windows 系統工具函數
"""

import ctypes
import os
import subprocess
import sys
from typing import List, Optional
from utils.logger import get_logger

logger = get_logger(__name__)


def is_admin() -> bool:
    """
    檢查當前程式是否以管理員權限執行

    Returns:
        bool: True 如果是管理員權限
    """
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except Exception as e:
        logger.error(f"檢查管理員權限失敗: {e}")
        return False


def run_as_admin(command: List[str], wait: bool = True) -> bool:
    """
    以管理員權限執行命令

    Args:
        command: 要執行的命令列表
        wait: 是否等待命令執行完成

    Returns:
        bool: True 如果成功
    """
    if is_admin():
        # 已經是管理員，直接執行
        try:
            result = subprocess.run(command, check=True, capture_output=True, text=True)
            logger.info(f"命令執行成功: {' '.join(command)}")
            return True
        except subprocess.CalledProcessError as e:
            logger.error(f"命令執行失敗: {e}")
            return False

    # 需要提升權限
    try:
        # 建構 PowerShell 命令
        if command[0].lower() == "powershell":
            # 已經是 PowerShell 命令
            ps_command = " ".join(command[1:])
        else:
            ps_command = " ".join(command)

        # 使用 runas verb 提升權限
        ret = ctypes.windll.shell32.ShellExecuteW(
            None,
            "runas",  # 提升權限
            "powershell.exe",
            f"-NoProfile -ExecutionPolicy Bypass -Command \"{ps_command}\"",
            None,
            1  # SW_SHOWNORMAL
        )

        # ret > 32 表示成功
        if ret > 32:
            logger.info("已請求管理員權限")
            return True
        else:
            logger.error(f"請求管理員權限失敗: 錯誤碼 {ret}")
            return False

    except Exception as e:
        logger.error(f"提升權限失敗: {e}")
        return False


def restart_as_admin():
    """以管理員權限重新啟動應用程式"""
    try:
        if is_admin():
            logger.warning("已經是管理員權限")
            return

        # 取得當前腳本路徑
        script = os.path.abspath(sys.argv[0])

        # 使用 ShellExecuteW 以管理員權限重啟
        ret = ctypes.windll.shell32.ShellExecuteW(
            None,
            "runas",
            sys.executable,
            f'"{script}"',
            None,
            1
        )

        if ret > 32:
            # 成功啟動新程序，退出當前程序
            logger.info("以管理員權限重啟應用程式")
            sys.exit(0)
        else:
            logger.error(f"重啟失敗: 錯誤碼 {ret}")

    except Exception as e:
        logger.error(f"以管理員權限重啟失敗: {e}")


def run_powershell(command: str, admin: bool = False, timeout: int = 30) -> Optional[str]:
    """
    執行 PowerShell 命令

    Args:
        command: PowerShell 命令
        admin: 是否需要管理員權限
        timeout: 超時時間（秒）

    Returns:
        Optional[str]: 命令輸出，失敗返回 None
    """
    try:
        if admin and not is_admin():
            logger.error("需要管理員權限執行此命令")
            return None

        ps_command = [
            "powershell.exe",
            "-NoProfile",
            "-ExecutionPolicy", "Bypass",
            "-Command", command
        ]

        result = subprocess.run(
            ps_command,
            capture_output=True,
            text=True,
            timeout=timeout,
            encoding='utf-8'
        )

        if result.returncode == 0:
            return result.stdout.strip()
        else:
            logger.error(f"PowerShell 命令失敗: {result.stderr}")
            return None

    except subprocess.TimeoutExpired:
        logger.error(f"PowerShell 命令超時: {command}")
        return None
    except Exception as e:
        logger.error(f"執行 PowerShell 命令失敗: {e}")
        return None


def get_windows_version() -> str:
    """
    取得 Windows 版本

    Returns:
        str: Windows 版本字串
    """
    try:
        output = run_powershell(
            "(Get-CimInstance Win32_OperatingSystem).Caption"
        )
        return output if output else "Unknown Windows Version"
    except Exception as e:
        logger.error(f"取得 Windows 版本失敗: {e}")
        return "Unknown"


def is_windows_10_or_later() -> bool:
    """
    檢查是否為 Windows 10 或更新版本

    Returns:
        bool: True 如果是 Windows 10+
    """
    try:
        import platform
        version = platform.version()
        # Windows 10 的版本號從 10.0 開始
        major_version = int(version.split('.')[0])
        return major_version >= 10
    except Exception as e:
        logger.error(f"檢查 Windows 版本失敗: {e}")
        return False


def add_to_startup(app_name: str, app_path: str) -> bool:
    """
    將應用程式加入 Windows 啟動項

    Args:
        app_name: 應用程式名稱
        app_path: 應用程式完整路徑

    Returns:
        bool: True 如果成功
    """
    try:
        command = f'''
        $WshShell = New-Object -ComObject WScript.Shell
        $Shortcut = $WshShell.CreateShortcut("$env:APPDATA\\Microsoft\\Windows\\Start Menu\\Programs\\Startup\\{app_name}.lnk")
        $Shortcut.TargetPath = "{app_path}"
        $Shortcut.Save()
        '''

        output = run_powershell(command)
        if output is not None:
            logger.info(f"{app_name} 已加入啟動項")
            return True
        return False

    except Exception as e:
        logger.error(f"加入啟動項失敗: {e}")
        return False


def remove_from_startup(app_name: str) -> bool:
    """
    從 Windows 啟動項移除應用程式

    Args:
        app_name: 應用程式名稱

    Returns:
        bool: True 如果成功
    """
    try:
        command = f'Remove-Item "$env:APPDATA\\Microsoft\\Windows\\Start Menu\\Programs\\Startup\\{app_name}.lnk" -ErrorAction SilentlyContinue'
        run_powershell(command)
        logger.info(f"{app_name} 已從啟動項移除")
        return True

    except Exception as e:
        logger.error(f"移除啟動項失敗: {e}")
        return False


def get_computer_name() -> str:
    """
    取得電腦名稱

    Returns:
        str: 電腦名稱
    """
    try:
        import socket
        return socket.gethostname()
    except Exception as e:
        logger.error(f"取得電腦名稱失敗: {e}")
        return "Unknown"


def get_username() -> str:
    """
    取得當前使用者名稱

    Returns:
        str: 使用者名稱
    """
    try:
        return os.getlogin()
    except Exception:
        # 備用方法
        try:
            return os.environ.get('USERNAME', 'User')
        except Exception as e:
            logger.error(f"取得使用者名稱失敗: {e}")
            return "User"


def check_firewall_rule(rule_name: str) -> bool:
    """
    檢查防火牆規則是否存在

    Args:
        rule_name: 規則名稱

    Returns:
        bool: True 如果規則存在
    """
    try:
        command = f'Get-NetFirewallRule -DisplayName "{rule_name}" -ErrorAction SilentlyContinue'
        output = run_powershell(command, admin=True)
        return output is not None and len(output) > 0

    except Exception as e:
        logger.error(f"檢查防火牆規則失敗: {e}")
        return False


def add_firewall_rule(rule_name: str, port: int, protocol: str = "TCP",
                       direction: str = "Inbound") -> bool:
    """
    新增防火牆規則

    Args:
        rule_name: 規則名稱
        port: 連接埠號
        protocol: 通訊協定 (TCP/UDP)
        direction: 方向 (Inbound/Outbound)

    Returns:
        bool: True 如果成功
    """
    try:
        if not is_admin():
            logger.error("需要管理員權限才能新增防火牆規則")
            return False

        command = f'''
        New-NetFirewallRule -DisplayName "{rule_name}" \
            -Direction {direction} \
            -Protocol {protocol} \
            -LocalPort {port} \
            -Action Allow \
            -ErrorAction Stop
        '''

        output = run_powershell(command, admin=True)
        if output is not None:
            logger.info(f"防火牆規則已新增: {rule_name}")
            return True
        return False

    except Exception as e:
        logger.error(f"新增防火牆規則失敗: {e}")
        return False


def remove_firewall_rule(rule_name: str) -> bool:
    """
    移除防火牆規則

    Args:
        rule_name: 規則名稱

    Returns:
        bool: True 如果成功
    """
    try:
        if not is_admin():
            logger.error("需要管理員權限才能移除防火牆規則")
            return False

        command = f'Remove-NetFirewallRule -DisplayName "{rule_name}" -ErrorAction SilentlyContinue'
        run_powershell(command, admin=True)
        logger.info(f"防火牆規則已移除: {rule_name}")
        return True

    except Exception as e:
        logger.error(f"移除防火牆規則失敗: {e}")
        return False
