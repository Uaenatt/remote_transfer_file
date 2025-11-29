# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller spec file for 遠端檔案傳輸應用程式
Remote File Transfer Application
"""

block_cipher = None

# 分析主程式及其依賴
a = Analysis(
    ['src\\main.py'],
    pathex=['src'],  # 加入 src 目錄到路徑
    binaries=[],
    datas=[
        # 包含資源目錄（如果有圖示或樣式檔案）
        ('resources', 'resources'),
        # 包含 src 目錄下的所有 Python 模組
        ('src/gui', 'gui'),
        ('src/network', 'network'),
        ('src/security', 'security'),
        ('src/ssh', 'ssh'),
        ('src/transfer', 'transfer'),
        ('src/utils', 'utils'),
    ],
    hiddenimports=[
        # 專案模組
        'gui',
        'gui.main_window',
        'gui.pairing_dialog',
        'network',
        'network.detector',
        'network.discovery',
        'security',
        'security.authentication',
        'security.pairing',
        'security.trusted_peers',
        'ssh',
        'ssh.installer',
        'ssh.keys',
        'ssh.manager',
        'transfer',
        'transfer.manager',
        'transfer.resume',
        'transfer.sftp_client',
        'utils',
        'utils.config',
        'utils.logger',
        'utils.strings',
        'utils.system',
        # PyQt6 相關
        'PyQt6.QtCore',
        'PyQt6.QtGui',
        'PyQt6.QtWidgets',
        # Paramiko SSH
        'paramiko',
        'cryptography',
        'bcrypt',
        'nacl',
        # 網路相關
        'zeroconf',
        'psutil',
        # QR Code
        'qrcode',
        'PIL',
        'PIL.Image',
        # Windows 相關
        'win32api',
        'win32con',
        'win32security',
        'win32service',
        'win32serviceutil',
        'pywintypes',
        # STUN
        'stun',
        # 標準庫
        'sqlite3',
        'socket',
        'threading',
        'json',
        'pathlib',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        # 排除不需要的模組以減小檔案大小
        'matplotlib',
        'numpy',
        'pandas',
        'scipy',
        'tkinter',
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='RemoteFileTransfer',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,  # 使用 UPX 壓縮（如果有安裝）
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # 不顯示命令列視窗
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    # Windows 專屬設定
    icon=None,  # 可以指定 .ico 圖示檔案路徑
    version_file=None,  # 可以指定版本資訊檔案
    uac_admin=True,  # 要求管理員權限（用於安裝 OpenSSH）
    uac_uiaccess=False,
)
