# -*- mode: python ; coding: utf-8 -*-
from pathlib import Path
from PyInstaller.utils.hooks import collect_submodules, collect_data_files
from PyInstaller.building.datastruct import Tree

root = Path(SPECPATH).parent
# PyInstaller's Qt hooks collect requisite Qt libraries/QML modules.
# Explicitly include native Windows vault, timezone data, report fonts and files.
hidden = ["PySide6.QtQml", "PySide6.QtQuick", "PySide6.QtQuickControls2",
          "PySide6.QtWidgets", "PySide6.QtSvg", "PySide6.QtNetwork",
          "keyring.backends.Windows", "win32ctypes.pywin32.win32cred"]
datas = [(str(root / "chatlens" / "qml"), "chatlens/qml")]
for name in ("reportlab", "docx", "tzdata"):
    datas += collect_data_files(name)
a = Analysis(
    [str(root / "packaging" / "launch.py")], pathex=[str(root)],
    binaries=[], datas=datas, hiddenimports=hidden, hookspath=[],
    hooksconfig={}, runtime_hooks=[], excludes=["tkinter"], noarchive=False,
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz,a.scripts,[],exclude_binaries=True,name="ChatLens",
    debug=False,strip=False,upx=False,console=False,
    icon=str(root / "packaging" / "ChatLens.ico"),
)
coll = COLLECT(exe,a.binaries,a.datas,strip=False,upx=False,name="ChatLens")
