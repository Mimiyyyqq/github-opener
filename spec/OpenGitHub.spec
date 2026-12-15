# -*- mode: python ; coding: utf-8 -*-
# 使用 PyInstaller 提供的 SPECPATH 定位脚本，避免绑定某台机器的绝对路径。
import os

spec_root = os.path.dirname(os.path.abspath(SPECPATH))
script = os.path.join(spec_root, "github_opener.py")


a = Analysis(
    [script],
    pathex=[],
    binaries=[],
    datas=[],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='OpenGitHub',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
