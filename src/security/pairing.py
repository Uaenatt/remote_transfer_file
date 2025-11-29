# -*- coding: utf-8 -*-
"""
Pairing management with verification codes
配對管理與驗證碼
"""

import random
import time
import json
import qrcode
from io import BytesIO
from typing import Dict, Optional, Tuple
from utils.logger import get_logger
from utils.config import app_config

logger = get_logger(__name__)


class PairingManager:
    """配對管理器"""

    def __init__(self):
        """初始化配對管理器"""
        self.pending_pairs: Dict[str, Dict] = {}  # code -> pairing_info
        self.code_expiry = app_config.get_pairing_code_expiry()

    def generate_pairing_code(self, peer_info: Dict) -> str:
        """
        產生 6 位數配對碼

        Args:
            peer_info: 對方裝置資訊

        Returns:
            str: 配對碼
        """
        # 產生 6 位數隨機碼
        code = ''.join([str(random.randint(0, 9)) for _ in range(6)])

        # 儲存配對資訊
        current_time = time.time()
        self.pending_pairs[code] = {
            'peer_info': peer_info,
            'timestamp': current_time,
            'expires': current_time + self.code_expiry,
        }

        logger.info(f"產生配對碼: {code} (有效期: {self.code_expiry}秒)")
        return code

    def verify_pairing_code(self, code: str) -> Optional[Dict]:
        """
        驗證配對碼

        Args:
            code: 配對碼

        Returns:
            Optional[Dict]: 配對資訊，無效返回 None
        """
        if code not in self.pending_pairs:
            logger.warning(f"配對碼不存在: {code}")
            return None

        pairing = self.pending_pairs[code]

        # 檢查是否過期
        if time.time() > pairing['expires']:
            logger.warning(f"配對碼已過期: {code}")
            del self.pending_pairs[code]
            return None

        # 有效的配對碼
        peer_info = pairing['peer_info']
        del self.pending_pairs[code]

        logger.info(f"配對碼驗證成功: {code}")
        return peer_info

    def generate_qr_code(self, connection_info: Dict) -> bytes:
        """
        產生 QR Code 以便快速配對

        Args:
            connection_info: 連線資訊 (包含裝置名稱、IP、公鑰等)

        Returns:
            bytes: QR Code 圖片資料 (PNG 格式)
        """
        try:
            # 將連線資訊編碼為 JSON
            data = json.dumps(connection_info, ensure_ascii=False)

            # 產生 QR Code
            qr = qrcode.QRCode(
                version=1,
                error_correction=qrcode.constants.ERROR_CORRECT_L,
                box_size=10,
                border=4,
            )
            qr.add_data(data)
            qr.make(fit=True)

            # 建立圖片
            img = qr.make_image(fill_color="black", back_color="white")

            # 轉換為 bytes
            buffer = BytesIO()
            img.save(buffer, format='PNG')
            img_bytes = buffer.getvalue()

            logger.info("QR Code 產生成功")
            return img_bytes

        except Exception as e:
            logger.error(f"產生 QR Code 失敗: {e}")
            return b''

    def parse_qr_code_data(self, qr_data: str) -> Optional[Dict]:
        """
        解析 QR Code 資料

        Args:
            qr_data: QR Code 掃描結果

        Returns:
            Optional[Dict]: 連線資訊
        """
        try:
            connection_info = json.loads(qr_data)
            logger.info("QR Code 資料解析成功")
            return connection_info

        except Exception as e:
            logger.error(f"解析 QR Code 資料失敗: {e}")
            return None

    def exchange_keys(self, peer_info: Dict, our_public_key: str) -> Dict:
        """
        交換金鑰資訊

        Args:
            peer_info: 對方裝置資訊
            our_public_key: 我們的公鑰

        Returns:
            Dict: 金鑰交換資訊
        """
        exchange_info = {
            'our_public_key': our_public_key,
            'peer_info': peer_info,
            'timestamp': time.time()
        }

        logger.info(f"準備與 {peer_info.get('name', 'Unknown')} 交換金鑰")
        return exchange_info

    def clean_expired_codes(self):
        """清理過期的配對碼"""
        current_time = time.time()
        expired_codes = []

        for code, pairing in self.pending_pairs.items():
            if current_time > pairing['expires']:
                expired_codes.append(code)

        for code in expired_codes:
            del self.pending_pairs[code]
            logger.info(f"清理過期配對碼: {code}")

        if expired_codes:
            logger.info(f"已清理 {len(expired_codes)} 個過期配對碼")

    def get_pending_pairs_count(self) -> int:
        """
        取得等待中的配對數量

        Returns:
            int: 配對數量
        """
        self.clean_expired_codes()
        return len(self.pending_pairs)


class PairingSession:
    """配對會話"""

    def __init__(self, initiator: bool = True):
        """
        初始化配對會話

        Args:
            initiator: 是否為發起方
        """
        self.initiator = initiator
        self.session_id = f"{time.time()}-{random.randint(1000, 9999)}"
        self.start_time = time.time()
        self.peer_info: Optional[Dict] = None
        self.our_code: Optional[str] = None
        self.peer_code: Optional[str] = None
        self.status = "initialized"  # initialized, code_generated, code_verified, keys_exchanged, completed

    def set_peer_info(self, peer_info: Dict):
        """設定對方資訊"""
        self.peer_info = peer_info
        logger.info(f"配對會話 {self.session_id}: 設定對方資訊 - {peer_info.get('name')}")

    def set_our_code(self, code: str):
        """設定我們的配對碼"""
        self.our_code = code
        self.status = "code_generated"
        logger.info(f"配對會話 {self.session_id}: 配對碼已產生")

    def set_peer_code(self, code: str):
        """設定對方的配對碼"""
        self.peer_code = code

    def verify_codes_match(self) -> bool:
        """
        驗證雙方配對碼是否匹配
        （實際應用中，這會透過安全通道驗證）

        Returns:
            bool: True 如果匹配
        """
        if not self.our_code or not self.peer_code:
            return False

        # 在實際應用中，這裡應該實作更複雜的驗證邏輯
        # 例如透過加密通道傳送 hash 值進行比對
        match = self.our_code == self.peer_code

        if match:
            self.status = "code_verified"
            logger.info(f"配對會話 {self.session_id}: 配對碼驗證成功")
        else:
            logger.warning(f"配對會話 {self.session_id}: 配對碼不匹配")

        return match

    def mark_keys_exchanged(self):
        """標記金鑰已交換"""
        self.status = "keys_exchanged"
        logger.info(f"配對會話 {self.session_id}: 金鑰交換完成")

    def complete(self):
        """完成配對"""
        self.status = "completed"
        duration = time.time() - self.start_time
        logger.info(f"配對會話 {self.session_id}: 配對完成 (耗時: {duration:.1f}秒)")

    def get_duration(self) -> float:
        """
        取得會話持續時間

        Returns:
            float: 持續時間（秒）
        """
        return time.time() - self.start_time
