# -*- coding: utf-8 -*-
"""
Network topology detection
網路拓樸偵測
"""

import socket
import psutil
from ipaddress import IPv4Network, IPv4Address
from enum import Enum
from typing import Optional, Dict, List
from utils.logger import get_logger

logger = get_logger(__name__)


class NetworkType(Enum):
    """網路類型"""
    SAME_LAN = "same_lan"  # 同一區域網路
    SAME_NETWORK = "same_network"  # 同一網路（不同子網）
    EXTERNAL = "external"  # 外部網路（需要 Tailscale）
    UNKNOWN = "unknown"


class NetworkDetector:
    """網路偵測器"""

    def __init__(self):
        """初始化網路偵測器"""
        self.local_ip: Optional[str] = None
        self.local_subnet: Optional[str] = None
        self.public_ip: Optional[str] = None
        self.gateway_ip: Optional[str] = None

    def get_local_interfaces(self) -> List[Dict]:
        """
        取得所有活動的網路介面

        Returns:
            List[Dict]: 網路介面列表
        """
        interfaces = []

        try:
            addrs = psutil.net_if_addrs()

            for iface_name, iface_addrs in addrs.items():
                for addr in iface_addrs:
                    # 只處理 IPv4 位址
                    if addr.family == socket.AF_INET:
                        ip = addr.address
                        if ip and ip != '127.0.0.1':
                            interfaces.append({
                                'name': iface_name,
                                'ip': ip,
                                'netmask': addr.netmask or '255.255.255.0',
                                'broadcast': addr.broadcast or ''
                            })

            logger.info(f"發現 {len(interfaces)} 個網路介面")
            return interfaces

        except Exception as e:
            logger.error(f"取得網路介面失敗: {e}")
            return []

    def get_primary_ip(self) -> Optional[str]:
        """
        取得主要 IP 位址（用於對外連線的介面）

        Returns:
            Optional[str]: IP 位址
        """
        try:
            # 使用連線到外部 IP 的方式來確定主要介面
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.settimeout(2)
            try:
                # 連線到 Google DNS（不實際發送資料）
                s.connect(("8.8.8.8", 80))
                self.local_ip = s.getsockname()[0]
                logger.info(f"主要 IP 位址: {self.local_ip}")
                return self.local_ip
            finally:
                s.close()

        except Exception as e:
            logger.error(f"取得主要 IP 失敗: {e}")

            # 備用方法：使用第一個非 loopback 介面
            interfaces = self.get_local_interfaces()
            if interfaces:
                self.local_ip = interfaces[0]['ip']
                logger.info(f"使用備用方法取得 IP: {self.local_ip}")
                return self.local_ip

            return None

    def calculate_subnet(self, ip: str, netmask: str = "255.255.255.0") -> Optional[str]:
        """
        計算網路子網

        Args:
            ip: IP 位址
            netmask: 子網路遮罩

        Returns:
            Optional[str]: 子網路 CIDR 表示法
        """
        try:
            network = IPv4Network(f"{ip}/{netmask}", strict=False)
            self.local_subnet = str(network)
            return str(network)

        except Exception as e:
            logger.error(f"計算子網失敗: {e}")
            return None

    def get_public_ip(self) -> Optional[str]:
        """
        使用 STUN 取得公網 IP

        Returns:
            Optional[str]: 公網 IP 位址
        """
        try:
            import stun

            nat_type, external_ip, external_port = stun.get_ip_info(
                stun_host='stun.l.google.com',
                stun_port=19302
            )

            self.public_ip = external_ip
            logger.info(f"公網 IP: {external_ip}, NAT 類型: {nat_type}")
            return external_ip

        except Exception as e:
            logger.error(f"取得公網 IP 失敗: {e}")
            return None

    def same_subnet(self, ip1: str, ip2: str, netmask: str = "255.255.255.0") -> bool:
        """
        檢查兩個 IP 是否在同一子網

        Args:
            ip1: 第一個 IP
            ip2: 第二個 IP
            netmask: 子網路遮罩

        Returns:
            bool: True 如果在同一子網
        """
        try:
            network = IPv4Network(f"{ip1}/{netmask}", strict=False)
            return IPv4Address(ip2) in network

        except Exception as e:
            logger.error(f"檢查子網失敗: {e}")
            return False

    def detect_network_type(self, peer_info: Dict) -> NetworkType:
        """
        偵測與對方裝置的網路關係

        Args:
            peer_info: 對方裝置資訊 {'local_ip': str, 'public_ip': str}

        Returns:
            NetworkType: 網路類型
        """
        try:
            # 取得本地資訊
            if not self.local_ip:
                self.get_primary_ip()

            if not self.local_ip:
                logger.error("無法取得本地 IP")
                return NetworkType.UNKNOWN

            peer_local_ip = peer_info.get('local_ip')
            if not peer_local_ip:
                logger.error("對方裝置未提供 IP 資訊")
                return NetworkType.UNKNOWN

            # 檢查是否在同一子網
            if self.same_subnet(self.local_ip, peer_local_ip):
                logger.info(f"與對方在同一區域網路: {self.local_ip} <-> {peer_local_ip}")
                return NetworkType.SAME_LAN

            # 檢查是否為 Tailscale IP 範圍 (100.64.0.0/10)
            try:
                peer_ip_obj = IPv4Address(peer_local_ip)
                tailscale_network = IPv4Network("100.64.0.0/10")

                if peer_ip_obj in tailscale_network:
                    logger.info(f"對方在 Tailscale 網路: {peer_local_ip}")
                    return NetworkType.SAME_NETWORK

            except Exception as e:
                logger.error(f"檢查 Tailscale 網路失敗: {e}")

            # 取得公網 IP 比較
            if not self.public_ip:
                self.get_public_ip()

            peer_public_ip = peer_info.get('public_ip')

            if self.public_ip and peer_public_ip:
                if self.public_ip == peer_public_ip:
                    logger.info("與對方在同一 NAT 後方")
                    return NetworkType.SAME_NETWORK

            # 不同網路
            logger.info("對方在外部網路")
            return NetworkType.EXTERNAL

        except Exception as e:
            logger.error(f"偵測網路類型失敗: {e}")
            return NetworkType.UNKNOWN

    def is_reachable(self, ip: str, port: int = 22, timeout: int = 2) -> bool:
        """
        檢查 IP 是否可連線

        Args:
            ip: IP 位址
            port: 連接埠
            timeout: 超時時間（秒）

        Returns:
            bool: True 如果可連線
        """
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(timeout)

            result = sock.connect_ex((ip, port))
            sock.close()

            is_reachable = (result == 0)
            logger.info(f"連線測試 {ip}:{port} - {'成功' if is_reachable else '失敗'}")
            return is_reachable

        except Exception as e:
            logger.error(f"連線測試失敗: {e}")
            return False

    def get_gateway(self) -> Optional[str]:
        """
        取得預設閘道

        Returns:
            Optional[str]: 閘道 IP
        """
        try:
            # 使用 Windows route 命令或 psutil 網路統計
            import subprocess

            # 在 Windows 上使用 route print 命令
            result = subprocess.run(
                ['route', 'print', '0.0.0.0'],
                capture_output=True,
                text=True,
                timeout=5
            )

            # 解析輸出找到預設閘道
            for line in result.stdout.split('\n'):
                if '0.0.0.0' in line:
                    parts = line.split()
                    if len(parts) >= 3:
                        # 第三個欄位通常是閘道
                        gateway = parts[2]
                        if gateway and gateway != '0.0.0.0' and gateway != 'On-link':
                            self.gateway_ip = gateway
                            logger.info(f"預設閘道: {self.gateway_ip}")
                            return self.gateway_ip

            return None

        except Exception as e:
            logger.error(f"取得閘道失敗: {e}")
            return None

    def is_tailscale_active(self) -> bool:
        """
        檢查 Tailscale VPN 是否啟用

        Returns:
            bool: True 如果 Tailscale 啟用
        """
        try:
            # 檢查是否有 Tailscale 網路介面
            interfaces = self.get_local_interfaces()

            for iface in interfaces:
                try:
                    ip = IPv4Address(iface['ip'])
                    tailscale_network = IPv4Network("100.64.0.0/10")

                    if ip in tailscale_network:
                        logger.info(f"偵測到 Tailscale 介面: {iface['name']} ({iface['ip']})")
                        return True

                except Exception:
                    continue

            return False

        except Exception as e:
            logger.error(f"檢查 Tailscale 狀態失敗: {e}")
            return False
