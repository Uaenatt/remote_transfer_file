# -*- coding: utf-8 -*-
"""
Trusted peers database management
信任裝置資料庫管理
"""

import sqlite3
import os
from pathlib import Path
from typing import List, Optional, Dict
from datetime import datetime
from utils.logger import get_logger

logger = get_logger(__name__)


class TrustedPeersDB:
    """信任裝置資料庫"""

    def __init__(self, db_path: Optional[str] = None):
        """
        初始化資料庫

        Args:
            db_path: 資料庫路徑，None 則使用預設路徑
        """
        if db_path is None:
            db_dir = Path.home() / ".file_transfer"
            db_dir.mkdir(parents=True, exist_ok=True)
            db_path = str(db_dir / "peers.db")

        self.db_path = db_path
        self.init_db()

    def init_db(self):
        """初始化資料庫結構"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            # 建立裝置資料表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS peers (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    ip TEXT,
                    public_key TEXT NOT NULL,
                    paired_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_seen TIMESTAMP,
                    transfer_count INTEGER DEFAULT 0,
                    total_bytes_sent INTEGER DEFAULT 0,
                    total_bytes_received INTEGER DEFAULT 0,
                    notes TEXT
                )
            ''')

            # 建立傳輸歷史資料表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS transfer_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    peer_id TEXT NOT NULL,
                    direction TEXT NOT NULL,
                    file_count INTEGER,
                    total_bytes INTEGER,
                    status TEXT,
                    start_time TIMESTAMP,
                    end_time TIMESTAMP,
                    FOREIGN KEY (peer_id) REFERENCES peers (id)
                )
            ''')

            conn.commit()
            conn.close()

            logger.info(f"資料庫初始化完成: {self.db_path}")

        except Exception as e:
            logger.error(f"初始化資料庫失敗: {e}")

    def add_peer(self, peer_id: str, name: str, ip: str, public_key: str,
                 notes: str = "") -> bool:
        """
        新增信任裝置

        Args:
            peer_id: 裝置 ID
            name: 裝置名稱
            ip: IP 位址
            public_key: 公鑰
            notes: 備註

        Returns:
            bool: True 如果成功
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute('''
                INSERT OR REPLACE INTO peers
                (id, name, ip, public_key, paired_at, last_seen, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (peer_id, name, ip, public_key, datetime.now(), datetime.now(), notes))

            conn.commit()
            conn.close()

            logger.info(f"新增信任裝置: {name} ({peer_id})")
            return True

        except Exception as e:
            logger.error(f"新增信任裝置失敗: {e}")
            return False

    def is_trusted(self, peer_id: str) -> bool:
        """
        檢查裝置是否已信任

        Args:
            peer_id: 裝置 ID

        Returns:
            bool: True 如果已信任
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute('SELECT id FROM peers WHERE id = ?', (peer_id,))
            result = cursor.fetchone()

            conn.close()

            return result is not None

        except Exception as e:
            logger.error(f"檢查信任狀態失敗: {e}")
            return False

    def get_peer(self, peer_id: str) -> Optional[Dict]:
        """
        取得裝置資訊

        Args:
            peer_id: 裝置 ID

        Returns:
            Optional[Dict]: 裝置資訊
        """
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()

            cursor.execute('SELECT * FROM peers WHERE id = ?', (peer_id,))
            row = cursor.fetchone()

            conn.close()

            if row:
                return dict(row)
            return None

        except Exception as e:
            logger.error(f"取得裝置資訊失敗: {e}")
            return None

    def get_peer_key(self, peer_id: str) -> Optional[str]:
        """
        取得裝置公鑰

        Args:
            peer_id: 裝置 ID

        Returns:
            Optional[str]: 公鑰
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute('SELECT public_key FROM peers WHERE id = ?', (peer_id,))
            result = cursor.fetchone()

            conn.close()

            return result[0] if result else None

        except Exception as e:
            logger.error(f"取得裝置公鑰失敗: {e}")
            return None

    def get_all_peers(self) -> List[Dict]:
        """
        取得所有信任裝置

        Returns:
            List[Dict]: 裝置列表
        """
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()

            cursor.execute('SELECT * FROM peers ORDER BY last_seen DESC')
            rows = cursor.fetchall()

            conn.close()

            return [dict(row) for row in rows]

        except Exception as e:
            logger.error(f"取得裝置列表失敗: {e}")
            return []

    def update_last_seen(self, peer_id: str):
        """
        更新最後連線時間

        Args:
            peer_id: 裝置 ID
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute('''
                UPDATE peers SET last_seen = ? WHERE id = ?
            ''', (datetime.now(), peer_id))

            conn.commit()
            conn.close()

        except Exception as e:
            logger.error(f"更新最後連線時間失敗: {e}")

    def remove_peer(self, peer_id: str) -> bool:
        """
        移除信任裝置

        Args:
            peer_id: 裝置 ID

        Returns:
            bool: True 如果成功
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute('DELETE FROM peers WHERE id = ?', (peer_id,))
            cursor.execute('DELETE FROM transfer_history WHERE peer_id = ?', (peer_id,))

            conn.commit()
            conn.close()

            logger.info(f"移除信任裝置: {peer_id}")
            return True

        except Exception as e:
            logger.error(f"移除信任裝置失敗: {e}")
            return False

    def update_transfer_stats(self, peer_id: str, bytes_sent: int = 0,
                             bytes_received: int = 0):
        """
        更新傳輸統計

        Args:
            peer_id: 裝置 ID
            bytes_sent: 傳送位元組數
            bytes_received: 接收位元組數
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute('''
                UPDATE peers
                SET transfer_count = transfer_count + 1,
                    total_bytes_sent = total_bytes_sent + ?,
                    total_bytes_received = total_bytes_received + ?,
                    last_seen = ?
                WHERE id = ?
            ''', (bytes_sent, bytes_received, datetime.now(), peer_id))

            conn.commit()
            conn.close()

        except Exception as e:
            logger.error(f"更新傳輸統計失敗: {e}")

    def add_transfer_history(self, peer_id: str, direction: str, file_count: int,
                            total_bytes: int, status: str, start_time: datetime,
                            end_time: datetime) -> bool:
        """
        新增傳輸歷史記錄

        Args:
            peer_id: 裝置 ID
            direction: 方向 (send/receive)
            file_count: 檔案數量
            total_bytes: 總位元組數
            status: 狀態
            start_time: 開始時間
            end_time: 結束時間

        Returns:
            bool: True 如果成功
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute('''
                INSERT INTO transfer_history
                (peer_id, direction, file_count, total_bytes, status, start_time, end_time)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (peer_id, direction, file_count, total_bytes, status, start_time, end_time))

            conn.commit()
            conn.close()

            return True

        except Exception as e:
            logger.error(f"新增傳輸歷史失敗: {e}")
            return False

    def get_transfer_history(self, peer_id: Optional[str] = None, limit: int = 100) -> List[Dict]:
        """
        取得傳輸歷史

        Args:
            peer_id: 裝置 ID，None 表示全部
            limit: 限制筆數

        Returns:
            List[Dict]: 歷史記錄列表
        """
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()

            if peer_id:
                cursor.execute('''
                    SELECT * FROM transfer_history
                    WHERE peer_id = ?
                    ORDER BY start_time DESC
                    LIMIT ?
                ''', (peer_id, limit))
            else:
                cursor.execute('''
                    SELECT * FROM transfer_history
                    ORDER BY start_time DESC
                    LIMIT ?
                ''', (limit,))

            rows = cursor.fetchall()
            conn.close()

            return [dict(row) for row in rows]

        except Exception as e:
            logger.error(f"取得傳輸歷史失敗: {e}")
            return []


# 全域資料庫實例
trusted_peers_db = TrustedPeersDB()
