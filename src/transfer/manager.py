# -*- coding: utf-8 -*-
"""
Transfer queue and management
傳輸佇列與管理
"""

import os
import time
import threading
import uuid
from pathlib import Path
from typing import Dict, List, Optional, Callable
from datetime import datetime
from utils.logger import get_logger
from utils.config import app_config
from transfer.sftp_client import SFTPClient
from transfer.resume import ResumableTransfer

logger = get_logger(__name__)


class TransferManager:
    """傳輸管理器"""

    def __init__(self):
        """初始化傳輸管理器"""
        self.queue: List[Dict] = []  # 等待中的傳輸
        self.active_transfers: Dict[str, Dict] = {}  # 進行中的傳輸
        self.completed_transfers: List[Dict] = []  # 已完成的傳輸
        self.max_concurrent = app_config.get_max_concurrent_transfers()
        self.transfer_threads: Dict[str, threading.Thread] = {}
        self.callbacks: Dict[str, Callable] = {}  # 進度回調

    def add_transfer(self, source_paths: List[str], destination_path: str,
                    peer_info: Dict, direction: str = 'send',
                    callback: Optional[Callable] = None) -> str:
        """
        新增傳輸任務

        Args:
            source_paths: 來源檔案/資料夾路徑列表
            destination_path: 目的地路徑
            peer_info: 對方裝置資訊
            direction: 方向 (send/receive)
            callback: 進度回調函數

        Returns:
            str: 傳輸 ID
        """
        transfer_id = str(uuid.uuid4())

        # 建立檔案列表
        file_list = []
        total_size = 0

        for path in source_paths:
            if os.path.isfile(path):
                size = os.path.getsize(path)
                file_list.append({
                    'path': path,
                    'size': size,
                    'type': 'file',
                    'name': os.path.basename(path)
                })
                total_size += size

            elif os.path.isdir(path):
                # 遍歷目錄
                for root, dirs, files in os.walk(path):
                    for file in files:
                        file_path = os.path.join(root, file)
                        try:
                            size = os.path.getsize(file_path)
                            rel_path = os.path.relpath(file_path, path)

                            file_list.append({
                                'path': file_path,
                                'size': size,
                                'type': 'file',
                                'name': os.path.basename(file),
                                'relative_path': rel_path
                            })
                            total_size += size
                        except Exception as e:
                            logger.error(f"無法存取檔案 {file_path}: {e}")

        # 建立傳輸資訊
        transfer_info = {
            'id': transfer_id,
            'files': file_list,
            'file_count': len(file_list),
            'total_size': total_size,
            'transferred': 0,
            'destination': destination_path,
            'peer': peer_info,
            'direction': direction,
            'status': 'queued',
            'start_time': None,
            'end_time': None,
            'speed': 0,
            'eta': 0,
            'current_file': None,
            'current_file_index': 0,
        }

        self.queue.append(transfer_info)

        if callback:
            self.callbacks[transfer_id] = callback

        logger.info(f"新增傳輸任務: {len(file_list)} 個檔案, {total_size} bytes")
        return transfer_id

    def start_transfer(self, transfer_id: str) -> bool:
        """
        開始傳輸

        Args:
            transfer_id: 傳輸 ID

        Returns:
            bool: True 如果成功
        """
        # 從佇列中找到傳輸
        transfer = None
        for t in self.queue:
            if t['id'] == transfer_id:
                transfer = t
                break

        if not transfer:
            logger.error(f"找不到傳輸任務: {transfer_id}")
            return False

        # 檢查並發數量
        if len(self.active_transfers) >= self.max_concurrent:
            logger.warning("已達最大並發傳輸數量")
            return False

        # 移動到活動傳輸
        self.queue.remove(transfer)
        self.active_transfers[transfer_id] = transfer

        transfer['status'] = 'active'
        transfer['start_time'] = datetime.now()

        # 在背景執行緒中執行傳輸
        thread = threading.Thread(
            target=self._execute_transfer,
            args=(transfer,),
            daemon=True
        )
        self.transfer_threads[transfer_id] = thread
        thread.start()

        logger.info(f"開始傳輸: {transfer_id}")
        return True

    def _execute_transfer(self, transfer: Dict):
        """
        執行傳輸（在背景執行緒中）

        Args:
            transfer: 傳輸資訊
        """
        transfer_id = transfer['id']
        peer_info = transfer['peer']

        try:
            # 建立 SFTP 連線
            sftp = SFTPClient()

            # 取得連線資訊
            hostname = peer_info.get('ip')
            port = peer_info.get('port', 22)
            username = os.getlogin()

            # 取得私鑰路徑
            from security.authentication import auth_manager
            key_path = auth_manager.get_our_private_key_path()

            # 連線
            if not sftp.connect(hostname, port, username, key_filename=key_path):
                raise Exception("無法連線到對方裝置")

            # 傳輸每個檔案
            for index, file_info in enumerate(transfer['files']):
                if transfer['status'] != 'active':
                    break  # 已暫停或取消

                transfer['current_file'] = file_info['name']
                transfer['current_file_index'] = index

                if transfer['direction'] == 'send':
                    # 上傳
                    local_path = file_info['path']
                    rel_path = file_info.get('relative_path', file_info['name'])
                    remote_path = os.path.join(transfer['destination'], rel_path).replace('\\', '/')

                    # 進度回調
                    def progress_callback(transferred, total):
                        self._update_progress(transfer_id, file_info['size'], transferred)

                    sftp.put(local_path, remote_path, callback=progress_callback)

                else:
                    # 下載
                    remote_path = file_info['path']
                    rel_path = file_info.get('relative_path', file_info['name'])
                    local_path = os.path.join(transfer['destination'], rel_path)

                    def progress_callback(transferred, total):
                        self._update_progress(transfer_id, file_info['size'], transferred)

                    sftp.get(remote_path, local_path, callback=progress_callback)

                transfer['transferred'] += file_info['size']

            # 完成
            transfer['status'] = 'completed'
            transfer['end_time'] = datetime.now()

            # 關閉連線
            sftp.disconnect()

            # 移動到已完成
            if transfer_id in self.active_transfers:
                del self.active_transfers[transfer_id]
                self.completed_transfers.append(transfer)

            # 通知回調
            if transfer_id in self.callbacks:
                self.callbacks[transfer_id](transfer)

            logger.info(f"傳輸完成: {transfer_id}")

        except Exception as e:
            transfer['status'] = 'failed'
            transfer['error'] = str(e)
            transfer['end_time'] = datetime.now()

            if transfer_id in self.active_transfers:
                del self.active_transfers[transfer_id]
                self.completed_transfers.append(transfer)

            logger.error(f"傳輸失敗: {e}")

    def _update_progress(self, transfer_id: str, file_size: int, transferred: int):
        """
        更新傳輸進度

        Args:
            transfer_id: 傳輸 ID
            file_size: 檔案大小
            transferred: 已傳輸位元組數
        """
        if transfer_id not in self.active_transfers:
            return

        transfer = self.active_transfers[transfer_id]

        # 計算速度和 ETA
        if transfer['start_time']:
            elapsed = (datetime.now() - transfer['start_time']).total_seconds()
            if elapsed > 0:
                speed = transfer['transferred'] / elapsed
                remaining = transfer['total_size'] - transfer['transferred']
                eta = remaining / speed if speed > 0 else 0

                transfer['speed'] = speed
                transfer['eta'] = eta

        # 通知回調
        if transfer_id in self.callbacks:
            self.callbacks[transfer_id](transfer)

    def pause_transfer(self, transfer_id: str) -> bool:
        """
        暫停傳輸

        Args:
            transfer_id: 傳輸 ID

        Returns:
            bool: True 如果成功
        """
        if transfer_id in self.active_transfers:
            transfer = self.active_transfers[transfer_id]
            transfer['status'] = 'paused'
            logger.info(f"暫停傳輸: {transfer_id}")
            return True

        return False

    def resume_transfer(self, transfer_id: str) -> bool:
        """
        繼續傳輸

        Args:
            transfer_id: 傳輸 ID

        Returns:
            bool: True 如果成功
        """
        if transfer_id in self.active_transfers:
            transfer = self.active_transfers[transfer_id]
            if transfer['status'] == 'paused':
                transfer['status'] = 'active'
                logger.info(f"繼續傳輸: {transfer_id}")
                return True

        return False

    def cancel_transfer(self, transfer_id: str) -> bool:
        """
        取消傳輸

        Args:
            transfer_id: 傳輸 ID

        Returns:
            bool: True 如果成功
        """
        if transfer_id in self.active_transfers:
            transfer = self.active_transfers[transfer_id]
            transfer['status'] = 'cancelled'
            transfer['end_time'] = datetime.now()

            # 移動到已完成
            del self.active_transfers[transfer_id]
            self.completed_transfers.append(transfer)

            logger.info(f"取消傳輸: {transfer_id}")
            return True

        # 如果在佇列中，直接移除
        for transfer in self.queue:
            if transfer['id'] == transfer_id:
                self.queue.remove(transfer)
                transfer['status'] = 'cancelled'
                self.completed_transfers.append(transfer)
                logger.info(f"取消佇列中的傳輸: {transfer_id}")
                return True

        return False

    def get_transfer_status(self, transfer_id: str) -> Optional[Dict]:
        """
        取得傳輸狀態

        Args:
            transfer_id: 傳輸 ID

        Returns:
            Optional[Dict]: 傳輸資訊
        """
        # 檢查活動傳輸
        if transfer_id in self.active_transfers:
            return self.active_transfers[transfer_id].copy()

        # 檢查佇列
        for transfer in self.queue:
            if transfer['id'] == transfer_id:
                return transfer.copy()

        # 檢查已完成
        for transfer in self.completed_transfers:
            if transfer['id'] == transfer_id:
                return transfer.copy()

        return None

    def get_all_active(self) -> List[Dict]:
        """取得所有活動傳輸"""
        return list(self.active_transfers.values())

    def get_queue(self) -> List[Dict]:
        """取得傳輸佇列"""
        return self.queue.copy()

    def get_history(self, limit: int = 100) -> List[Dict]:
        """取得傳輸歷史"""
        return self.completed_transfers[-limit:]
