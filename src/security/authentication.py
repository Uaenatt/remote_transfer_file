# -*- coding: utf-8 -*-
"""
Peer authentication
對等裝置認證
"""

from typing import Dict, Optional, Tuple
from utils.logger import get_logger
from security.trusted_peers import trusted_peers_db
from security.pairing import PairingSession
from ssh.keys import KeyManager

logger = get_logger(__name__)


class AuthenticationManager:
    """認證管理器"""

    def __init__(self):
        """初始化認證管理器"""
        self.key_manager = KeyManager()
        self.active_sessions: Dict[str, PairingSession] = {}

    def create_pairing_session(self, peer_info: Dict) -> Tuple[PairingSession, str]:
        """
        建立配對會話

        Args:
            peer_info: 對方裝置資訊

        Returns:
            Tuple[PairingSession, str]: (配對會話, 會話 ID)
        """
        session = PairingSession(initiator=True)
        session.set_peer_info(peer_info)

        self.active_sessions[session.session_id] = session

        logger.info(f"建立配對會話: {session.session_id}")
        return session, session.session_id

    def complete_pairing(self, session_id: str, peer_public_key: str) -> Tuple[bool, str]:
        """
        完成配對

        Args:
            session_id: 會話 ID
            peer_public_key: 對方公鑰

        Returns:
            Tuple[bool, str]: (成功與否, 訊息)
        """
        if session_id not in self.active_sessions:
            return False, "配對會話不存在"

        session = self.active_sessions[session_id]

        try:
            # 將對方公鑰加入 authorized_keys
            success, msg = self.key_manager.authorize_peer_key(
                peer_public_key,
                comment=f"{session.peer_info.get('name', 'Unknown')}"
            )

            if not success:
                return False, f"授權金鑰失敗: {msg}"

            # 儲存到信任裝置資料庫
            peer_id = session.peer_info.get('service_name', session.peer_info.get('ip'))
            trusted_peers_db.add_peer(
                peer_id=peer_id,
                name=session.peer_info.get('name', 'Unknown'),
                ip=session.peer_info.get('ip', ''),
                public_key=peer_public_key
            )

            # 完成會話
            session.mark_keys_exchanged()
            session.complete()

            # 清理會話
            del self.active_sessions[session_id]

            logger.info(f"配對完成: {session.peer_info.get('name')}")
            return True, "配對成功"

        except Exception as e:
            error_msg = f"完成配對時發生錯誤: {e}"
            logger.error(error_msg)
            return False, error_msg

    def authenticate_peer(self, peer_info: Dict) -> Tuple[bool, str]:
        """
        認證對方裝置

        Args:
            peer_info: 對方裝置資訊

        Returns:
            Tuple[bool, str]: (是否已認證, 訊息)
        """
        peer_id = peer_info.get('service_name', peer_info.get('ip'))

        if trusted_peers_db.is_trusted(peer_id):
            # 更新最後連線時間
            trusted_peers_db.update_last_seen(peer_id)
            logger.info(f"裝置已認證: {peer_info.get('name')}")
            return True, "裝置已認證"
        else:
            logger.warning(f"裝置未認證: {peer_info.get('name')}")
            return False, "裝置未配對，請先配對"

    def revoke_peer(self, peer_id: str) -> Tuple[bool, str]:
        """
        撤銷對方裝置的認證

        Args:
            peer_id: 裝置 ID

        Returns:
            Tuple[bool, str]: (成功與否, 訊息)
        """
        try:
            # 取得裝置資訊
            peer = trusted_peers_db.get_peer(peer_id)
            if not peer:
                return False, "裝置不存在"

            # 移除金鑰
            public_key = peer.get('public_key')
            if public_key:
                self.key_manager.revoke_peer_key(public_key)

            # 從資料庫移除
            trusted_peers_db.remove_peer(peer_id)

            logger.info(f"已撤銷裝置認證: {peer_id}")
            return True, "已解除配對"

        except Exception as e:
            error_msg = f"撤銷認證時發生錯誤: {e}"
            logger.error(error_msg)
            return False, error_msg

    def get_our_public_key(self) -> Optional[str]:
        """
        取得我們的公鑰

        Returns:
            Optional[str]: 公鑰
        """
        return self.key_manager.get_public_key()

    def get_our_private_key_path(self) -> Optional[str]:
        """
        取得我們的私鑰路徑

        Returns:
            Optional[str]: 私鑰路徑
        """
        path = self.key_manager.get_private_key_path()
        return str(path) if path else None


# 全域認證管理器實例
auth_manager = AuthenticationManager()
