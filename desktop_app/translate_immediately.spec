# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller Spec File
=====================
Configuration for building Translate Immediately as standalone executable.

Build commands:
    Linux:   pyinstaller --clean translate_immediately.spec
    Windows: pyinstaller --clean translate_immediately.spec
"""

import sys
import os
from pathlib import Path

# Platform detection
is_windows = sys.platform == 'win32'
is_linux = sys.platform.startswith('linux')

# Paths
block_cipher = None
base_path = os.path.dirname(os.path.abspath(SPEC))

# Application info
APP_NAME = 'TranslateImmediately'
APP_VERSION = '1.0.0'

# Main script
main_script = os.path.join(base_path, 'main.py')

# Data files to include
datas = [
    # Config templates, language files, etc.
]

# Hidden imports that PyInstaller might miss
hiddenimports = [
    'PyQt6',
    'PyQt6.QtCore',
    'PyQt6.QtWidgets',
    'PyQt6.QtGui',
    'PyQt6.sip',
    'googletrans',
    'httpx',
    'httpcore',
    'h2',
    'hpack',
    'hyperframe',
    'pynput',
    'pynput.keyboard',
    'pynput.keyboard._xorg',
    'pynput.mouse',
    'gtts',
    'pygame',
    'pygame.mixer',
    'pyperclip',
    'sqlite3',
]

# Platform-specific hidden imports
if is_linux:
    hiddenimports.extend([
        'pynput.keyboard._xorg',
        'pynput.mouse._xorg',
        'Xlib',
        'Xlib.display',
        'Xlib.X',
        'Xlib.XK',
    ])
elif is_windows:
    hiddenimports.extend([
        'pynput.keyboard._win32',
        'pynput.mouse._win32',
        'win32api',
        'win32con',
        'win32gui',
    ])

# Excluded modules (not needed, reduces size)
excludes = [
    'tkinter',
    'matplotlib',
    'numpy',
    'pandas',
    'scipy',
    'PIL',
    'cv2',
    'notebook',
    'IPython',
]

# Analysis
a = Analysis(
    [main_script],
    pathex=[base_path],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=excludes,
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

# Remove unnecessary files
pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

# Executable settings
exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name=APP_NAME,
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,  # No console window
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='assets/icon.ico' if is_windows else 'assets/icon.png',
)

# Collect all files
coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name=APP_NAME,
)

# Linux: Create .desktop file for application menu
if is_linux:
    import shutil
    desktop_entry = f"""[Desktop Entry]
Name=Translate Immediately
Comment=Instant translation with hotkeys
Exec={APP_NAME}
Icon=translate-immediately
Terminal=false
Type=Application
Categories=Utility;Education;
Keywords=translate;dictionary;language;
"""
    # This will be handled by install script
