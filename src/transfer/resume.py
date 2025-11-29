# -*- coding: utf-8 -*-
"""
Resumable transfer capability
可續傳功能
"""

import json
import os
from pathlib import Path
from typing import Optional, Dict
from utils.logger import get_logger
from utils.config import app_config

logger = get_logger(__name__)


class ResumableTransfer:
    """可續傳管理器"""

    def __init__(self, transfer_id: str, checkpoint_dir: Optional[str] = None):
        """
        初始化可續傳管理器

        Args:
            transfer_id: 傳輸 ID
            checkpoint_dir: 檢查點目錄
        """
        self.transfer_id = transfer_id

        if checkpoint_dir is None:
            checkpoint_dir = Path.home() / ".file_transfer" / "checkpoints"

        self.checkpoint_dir = Path(checkpoint_dir)
        self.checkpoint_dir.mkdir(parents=True, exist_ok=True)

        self.checkpoint_file = self.checkpoint_dir / f"{transfer_id}.json"
        self.checkpoint_interval = app_config.get_checkpoint_interval()

    def save_checkpoint(self, transfer_info: Dict) -> bool:
        """
        儲存檢查點

        Args:
            transfer_info: 傳輸資訊

        Returns:
            bool: True 如果成功
        """
        try:
            # 準備可序列化的資料
            checkpoint_data = {
                'transfer_id': transfer_info['id'],
                'transferred': transfer_info.get('transferred', 0),
                'total_size': transfer_info.get('total_size', 0),
                'current_file_index': transfer_info.get('current_file_index', 0),
                'files': transfer_info.get('files', []),
                'destination': transfer_info.get('destination'),
                'peer': transfer_info.get('peer'),
                'direction': transfer_info.get('direction'),
                'status': transfer_info.get('status'),
            }

            # 寫入檔案
            with open(self.checkpoint_file, 'w', encoding='utf-8') as f:
                json.dump(checkpoint_data, f, indent=2, ensure_ascii=False)

            logger.info(f"檢查點已儲存: {self.checkpoint_file}")
            return True

        except Exception as e:
            logger.error(f"儲存檢查點失敗: {e}")
            return False

    def load_checkpoint(self) -> Optional[Dict]:
        """
        載入檢查點

        Returns:
            Optional[Dict]: 檢查點資料
        """
        try:
            if not self.checkpoint_file.exists():
                logger.info("檢查點檔案不存在")
                return None

            with open(self.checkpoint_file, 'r', encoding='utf-8') as f:
                checkpoint_data = json.load(f)

            logger.info(f"檢查點已載入: {self.checkpoint_file}")
            return checkpoint_data

        except Exception as e:
            logger.error(f"載入檢查點失敗: {e}")
            return None

    def get_file_offset(self, file_path: str) -> int:
        """
        取得檔案已傳輸的位移

        Args:
            file_path: 檔案路徑

        Returns:
            int: 已傳輸的位元組數
        """
        try:
            if os.path.exists(file_path):
                offset = os.path.getsize(file_path)
                logger.info(f"檔案已傳輸: {offset} bytes")
                return offset
            else:
                return 0

        except Exception as e:
            logger.error(f"取得檔案位移失敗: {e}")
            return 0

    def should_save_checkpoint(self, transferred: int, last_checkpoint: int) -> bool:
        """
        判斷是否應該儲存檢查點

        Args:
            transferred: 已傳輸位元組數
            last_checkpoint: 上次檢查點的位元組數

        Returns:
            bool: True 如果應該儲存
        """
        return (transferred - last_checkpoint) >= self.checkpoint_interval

    def delete_checkpoint(self) -> bool:
        """
        刪除檢查點檔案

        Returns:
            bool: True 如果成功
        """
        try:
            if self.checkpoint_file.exists():
                self.checkpoint_file.unlink()
                logger.info(f"檢查點已刪除: {self.checkpoint_file}")
                return True
            return True

        except Exception as e:
            logger.error(f"刪除檢查點失敗: {e}")
            return False

    def resume_transfer(self, sftp_client, local_path: str, remote_path: str,
                       start_offset: int = 0, callback=None) -> bool:
        """
        續傳檔案

        Args:
            sftp_client: SFTP 客戶端
            local_path: 本地檔案路徑
            remote_path: 遠端檔案路徑
            start_offset: 起始位移
            callback: 進度回調

        Returns:
            bool: True 如果成功
        """
        try:
            # 取得遠端檔案大小
            remote_stat = sftp_client.stat(remote_path)
            if not remote_stat:
                logger.error("無法取得遠端檔案資訊")
                return False

            remote_size = remote_stat.st_size

            # 檢查本地檔案
            if start_offset == 0:
                start_offset = self.get_file_offset(local_path)

            if start_offset >= remote_size:
                logger.info("檔案已完整下載")
                return True

            logger.info(f"從 {start_offset} 位元組處續傳")

            # 開啟檔案（附加模式）
            with open(local_path, 'ab') as local_file:
                # 開啟遠端檔案
                with sftp_client.sftp_client.file(remote_path, 'rb') as remote_file:
                    # 跳到起始位置
                    remote_file.seek(start_offset)

                    # 讀取並寫入
                    chunk_size = 32768  # 32KB
                    transferred = start_offset

                    while transferred < remote_size:
                        chunk = remote_file.read(chunk_size)
                        if not chunk:
                            break

                        local_file.write(chunk)
                        transferred += len(chunk)

                        # 呼叫進度回調
                        if callback:
                            callback(transferred, remote_size)

            logger.info("續傳完成")
            return True

        except Exception as e:
            logger.error(f"續傳失敗: {e}")
            return False

    @staticmethod
    def clean_old_checkpoints(checkpoint_dir: Optional[Path] = None, days: int = 7) -> int:
        """
        清理舊的檢查點檔案

        Args:
            checkpoint_dir: 檢查點目錄
            days: 保留天數

        Returns:
            int: 已清理的檔案數量
        """
        if checkpoint_dir is None:
            checkpoint_dir = Path.home() / ".file_transfer" / "checkpoints"

        if not checkpoint_dir.exists():
            return 0

        try:
            import time
            current_time = time.time()
            max_age = days * 24 * 3600  # 轉換為秒
            cleaned = 0

            for checkpoint_file in checkpoint_dir.glob("*.json"):
                file_age = current_time - checkpoint_file.stat().st_mtime

                if file_age > max_age:
                    checkpoint_file.unlink()
                    cleaned += 1

            if cleaned > 0:
                logger.info(f"已清理 {cleaned} 個舊檢查點")

            return cleaned

        except Exception as e:
            logger.error(f"清理檢查點失敗: {e}")
            return 0
