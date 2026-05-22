# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller spec for KSound-Monitor.

Build with:
    pyinstaller packaging/pyinstaller/ksound-monitor.spec
"""

import os
import sys

from PyInstaller.building.datastruct import Tree
from PyInstaller.utils.hooks import (
    collect_data_files,
    collect_dynamic_libs,
    collect_submodules,
)

# --- Resolve paths relative to this spec file ---
SPEC_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.join(SPEC_DIR, "..", "..")

# --- PySide6 hidden imports ---
hiddenimports = collect_submodules("PySide6")

# --- PySide6 data + dynamic libs bundled with the pip package ---
datas = collect_data_files("PySide6")
binaries = collect_dynamic_libs("PySide6")

# --- Bundle system Qt6 plugins (icon engines, platform theme, image formats) ---
# On Arch, these live under /usr/lib/qt6/plugins, not inside the PySide6 pip package.
# PyInstaller's hook won't pick them up automatically, so we add them explicitly.
QT_PLUGINS_PATH = "/usr/lib/qt6/plugins"
if os.path.isdir(QT_PLUGINS_PATH):
    datas += Tree(QT_PLUGINS_PATH, prefix="qt-plugins")

# --- Application data files ---
datas += [
    (
        os.path.join(PROJECT_ROOT, "data", "icons", "ksound-monitor.svg"),
        "data/icons",
    ),
    (
        os.path.join(PROJECT_ROOT, "data", "icons", "ksound-monitor-symbolic.svg"),
        "data/icons",
    ),
    (
        os.path.join(PROJECT_ROOT, "data", "ksound-monitor.desktop"),
        "data",
    ),
    (
        os.path.join(PROJECT_ROOT, "data", "ksound-monitor.service"),
        "data",
    ),
]

# --- Analysis ---
a = Analysis(
    [os.path.join(PROJECT_ROOT, "src", "ksound_monitor", "__main__.py")],
    pathex=[os.path.join(PROJECT_ROOT, "src")],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[os.path.join(SPEC_DIR, "runtime-hook-qtplugins.py")],
    excludes=[],
    noarchive=False,
)

# --- Compress pure Python ---
pyz = PYZ(a.pure)

# --- Executable ---
exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="ksound-monitor",
    debug=False,
    bootloader_ignore_signals=False,
    strip=True,        # strip debug symbols for a smaller binary
    upx=False,         # UPX is not universally available; strip is sufficient
    console=False,     # system tray app — no terminal window
)

# --- Collect into a single directory ---
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=True,
    upx=False,
    upx_exclude=[],
    name="ksound-monitor",
)
