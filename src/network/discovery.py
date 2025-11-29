# -*- coding: utf-8 -*-
"""
mDNS peer discovery
mDNS 對等裝置探索
"""

import socket
from typing import Callable, Dict, Optional
from zeroconf import ServiceBrowser, ServiceInfo, Zeroconf, ServiceStateChange
from utils.logger import get_logger
from utils.config import app_config

logger = get_logger(__name__)


class PeerDiscovery:
    """對等裝置探索服務"""

    SERVICE_TYPE = "_remote-file-transfer._tcp.local."

    def __init__(self, callback: Callable):
        """
        初始化探索服務

        Args:
            callback: 發現裝置時的回調函數 callback(peer_info, action)
        """
        self.callback = callback
        self.zeroconf: Optional[Zeroconf] = None
        self.browser: Optional[ServiceBrowser] = None
        self.advertiser: Optional[ServiceInfo] = None
        self.discovered_peers: Dict[str, Dict] = {}
        self.device_name = socket.gethostname()

    def start_advertising(self, device_name: Optional[str] = None,
                         port: int = None) -> bool:
        """
        開始廣播此裝置

        Args:
            device_name: 裝置名稱
            port: 服務連接埠

        Returns:
            bool: True 如果成功
        """
        try:
            if device_name:
                self.device_name = device_name

            if port is None:
                port = app_config.get_discovery_port()

            # 初始化 Zeroconf
            if not self.zeroconf:
                self.zeroconf = Zeroconf()

            # 取得本地 IP
            try:
                s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                s.connect(("8.8.8.8", 80))
                local_ip = s.getsockname()[0]
                s.close()
            except Exception:
                local_ip = "127.0.0.1"

            # 建立服務資訊
            service_name = f"{self.device_name}.{self.SERVICE_TYPE}"

            self.advertiser = ServiceInfo(
                self.SERVICE_TYPE,
                service_name,
                addresses=[socket.inet_aton(local_ip)],
                port=port,
                properties={
                    b'device_name': self.device_name.encode('utf-8'),
                    b'version': b'1.0',
                    b'capabilities': b'sftp,resume',
                },
                server=f"{self.device_name}.local."
            )

            # 註冊服務
            self.zeroconf.register_service(self.advertiser)
            logger.info(f"開始廣播裝置: {self.device_name} ({local_ip}:{port})")
            return True

        except Exception as e:
            logger.error(f"開始廣播失敗: {e}")
            return False

    def stop_advertising(self):
        """停止廣播"""
        try:
            if self.zeroconf and self.advertiser:
                self.zeroconf.unregister_service(self.advertiser)
                logger.info("已停止廣播")

        except Exception as e:
            logger.error(f"停止廣播失敗: {e}")

    def start_browsing(self) -> bool:
        """
        開始監聽其他裝置

        Returns:
            bool: True 如果成功
        """
        try:
            if not self.zeroconf:
                self.zeroconf = Zeroconf()

            # 建立服務瀏覽器
            self.browser = ServiceBrowser(
                self.zeroconf,
                self.SERVICE_TYPE,
                handlers=[self._on_service_state_change]
            )

            logger.info(f"開始監聽裝置...")
            return True

        except Exception as e:
            logger.error(f"開始監聽失敗: {e}")
            return False

    def stop_browsing(self):
        """停止監聽"""
        try:
            if self.browser:
                self.browser.cancel()
                self.browser = None
                logger.info("已停止監聽")

        except Exception as e:
            logger.error(f"停止監聽失敗: {e}")

    def _on_service_state_change(self, zeroconf: Zeroconf, service_type: str,
                                 name: str, state_change: ServiceStateChange):
        """
        處理服務狀態變化

        Args:
            zeroconf: Zeroconf 實例
            service_type: 服務類型
            name: 服務名稱
            state_change: 狀態變化
        """
        try:
            if state_change is ServiceStateChange.Added:
                # 新增服務
                info = zeroconf.get_service_info(service_type, name)
                if info:
                    self._handle_service_added(name, info)

            elif state_change is ServiceStateChange.Removed:
                # 移除服務
                if name in self.discovered_peers:
                    peer_info = self.discovered_peers.pop(name)
                    logger.info(f"裝置離線: {peer_info['name']}")
                    self.callback(peer_info, 'removed')

            elif state_change is ServiceStateChange.Updated:
                # 更新服務
                info = zeroconf.get_service_info(service_type, name)
                if info:
                    self._handle_service_updated(name, info)

        except Exception as e:
            logger.error(f"處理服務狀態變化失敗: {e}")

    def _handle_service_added(self, name: str, info: ServiceInfo):
        """
        處理新增的服務

        Args:
            name: 服務名稱
            info: 服務資訊
        """
        try:
            # 解析裝置資訊
            device_name = info.properties.get(b'device_name', b'Unknown').decode('utf-8')

            # 跳過自己
            if device_name == self.device_name:
                return

            # 取得 IP 位址
            ip_address = socket.inet_ntoa(info.addresses[0]) if info.addresses else None

            if not ip_address:
                logger.warning(f"無法取得裝置 IP: {device_name}")
                return

            peer_info = {
                'service_name': name,
                'name': device_name,
                'ip': ip_address,
                'port': info.port,
                'version': info.properties.get(b'version', b'').decode('utf-8'),
                'capabilities': info.properties.get(b'capabilities', b'').decode('utf-8'),
            }

            self.discovered_peers[name] = peer_info
            logger.info(f"發現裝置: {device_name} ({ip_address}:{info.port})")

            # 通知回調
            self.callback(peer_info, 'added')

        except Exception as e:
            logger.error(f"處理新增服務失敗: {e}")

    def _handle_service_updated(self, name: str, info: ServiceInfo):
        """
        處理更新的服務

        Args:
            name: 服務名稱
            info: 服務資訊
        """
        try:
            if name in self.discovered_peers:
                # 更新裝置資訊
                ip_address = socket.inet_ntoa(info.addresses[0]) if info.addresses else None

                if ip_address:
                    peer_info = self.discovered_peers[name]
                    peer_info['ip'] = ip_address
                    peer_info['port'] = info.port

                    logger.info(f"更新裝置資訊: {peer_info['name']}")
                    self.callback(peer_info, 'updated')

        except Exception as e:
            logger.error(f"處理更新服務失敗: {e}")

    def get_discovered_peers(self) -> Dict[str, Dict]:
        """
        取得已發現的裝置

        Returns:
            Dict[str, Dict]: 裝置字典 {service_name: peer_info}
        """
        return self.discovered_peers.copy()

    def close(self):
        """關閉探索服務"""
        try:
            self.stop_browsing()
            self.stop_advertising()

            if self.zeroconf:
                self.zeroconf.close()
                self.zeroconf = None

            logger.info("探索服務已關閉")

        except Exception as e:
            logger.error(f"關閉探索服務失敗: {e}")


class ManualPeerEntry:
    """手動輸入對等裝置"""

    @staticmethod
    def create_peer_info(ip: str, port: int = 22, name: Optional[str] = None) -> Dict:
        """
        建立手動輸入的裝置資訊

        Args:
            ip: IP 位址
            port: 連接埠
            name: 裝置名稱（可選）

        Returns:
            Dict: 裝置資訊
        """
        if not name:
            name = f"Manual-{ip}"

        return {
            'service_name': f"manual-{ip.replace('.', '-')}",
            'name': name,
            'ip': ip,
            'port': port,
            'version': 'manual',
            'capabilities': 'sftp',
            'manual': True
        }

    @staticmethod
    def validate_ip(ip: str) -> bool:
        """
        驗證 IP 位址格式

        Args:
            ip: IP 位址

        Returns:
            bool: True 如果格式正確
        """
        try:
            parts = ip.split('.')
            if len(parts) != 4:
                return False

            for part in parts:
                num = int(part)
                if num < 0 or num > 255:
                    return False

            return True

        except Exception:
            return False
