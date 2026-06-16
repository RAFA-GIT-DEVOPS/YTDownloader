# -*- mode: python ; coding: utf-8 -*-
# PyInstaller spec for YTDownloader.
# Build on Windows with:  pyinstaller YTDownloader.spec
import os
from PyInstaller.utils.hooks import collect_all, collect_submodules

# yt-dlp ships hundreds of site extractors that are imported dynamically;
# collect everything so they all make it into the bundle.
ytdlp_datas, ytdlp_binaries, ytdlp_hidden = collect_all("yt_dlp")
ytdlp_hidden += collect_submodules("yt_dlp.extractor")

# Bundle helper binaries if the user dropped them into assets/ before building:
#   ffmpeg.exe -> merging video+audio and MP3 conversion
#   deno.exe   -> JS runtime yt-dlp needs to solve YouTube challenges (required!)
extra_binaries = []
for tool in ("ffmpeg.exe", "deno.exe"):
    tool_path = os.path.join("assets", tool)
    if os.path.isfile(tool_path):
        extra_binaries.append((tool_path, "."))

icon_path = os.path.join("assets", "icon.ico")
icon = icon_path if os.path.isfile(icon_path) else None

# Ship the icon as a runtime resource too, so the window/taskbar icon can be
# set at runtime via setWindowIcon (the exe-embedded icon alone isn't enough).
extra_datas = []
if os.path.isfile(icon_path):
    extra_datas.append((icon_path, "."))

# Platform badge logos shown in the header.
import glob
for png in glob.glob(os.path.join("assets", "platforms", "*.png")):
    if not os.path.basename(png).startswith("_"):  # skip _preview.png
        extra_datas.append((png, "platforms"))

block_cipher = None

a = Analysis(
    ["run.py"],
    pathex=[],
    binaries=ytdlp_binaries + extra_binaries,
    datas=ytdlp_datas + extra_datas,
    hiddenimports=ytdlp_hidden + ["certifi"],
    hookspath=[],
    runtime_hooks=[],
    excludes=["tkinter", "PySide6.QtQml", "PySide6.Qt3DCore"],
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="YTDownloader",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,            # no console window for a GUI app
    icon=icon,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name="YTDownloader",
)
