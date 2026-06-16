"""yt-dlp integration: background workers for fetching info and downloading.

All yt-dlp work happens on QThreads so the GUI stays responsive. Progress is
reported back to the UI via Qt signals.
"""

from __future__ import annotations

import os
import shutil
import sys
from dataclasses import dataclass

from PySide6.QtCore import QThread, Signal

import yt_dlp


class CancelledError(Exception):
    """Raised inside a progress hook to abort a download cleanly."""


def resource_dir() -> str:
    """Folder where bundled resources (deno.exe, ffmpeg.exe, icon.ico) live.

    When frozen by PyInstaller, datas/binaries are unpacked into sys._MEIPASS
    (the _internal folder for a onedir build), so that is what we must search.
    In development this is the project root.
    """
    if getattr(sys, "frozen", False):
        return getattr(sys, "_MEIPASS", os.path.dirname(sys.executable))
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def asset_path(name: str) -> str:
    """Absolute path to a bundled asset file (e.g. 'icon.ico')."""
    if getattr(sys, "frozen", False):
        return os.path.join(resource_dir(), name)
    return os.path.join(resource_dir(), "assets", name)


def _exe(name: str) -> str:
    """Append .exe on Windows."""
    return f"{name}.exe" if os.name == "nt" else name


def _find_bundled(name: str) -> str | None:
    """Find a binary bundled with the app, else fall back to PATH.

    Searches the resource dir and an 'assets' subfolder (used during dev),
    plus common ./<name>/ and ./bin/ layouts.
    """
    exe = _exe(name)
    candidates = [
        os.path.join(resource_dir(), exe),
        os.path.join(resource_dir(), "assets", exe),
        os.path.join(resource_dir(), name, exe),
        os.path.join(resource_dir(), "bin", exe),
    ]
    for path in candidates:
        if os.path.isfile(path):
            return path
    found = shutil.which(name)
    return found  # may be None


def find_ffmpeg() -> str | None:
    """Locate ffmpeg dir: bundled next to the app first, then on PATH."""
    path = _find_bundled("ffmpeg")
    return os.path.dirname(path) if path else None


def find_deno() -> str | None:
    """Locate the Deno JS runtime binary (needed by yt-dlp to solve YouTube
    JavaScript challenges). Bundled next to the app first, then PATH."""
    return _find_bundled("deno")


def runtime_opts() -> dict:
    """yt-dlp options required for modern YouTube extraction:
    a JavaScript runtime (Deno) plus the EJS challenge-solver script.
    Shared by both info-fetch and download so they behave identically.
    """
    opts: dict = {
        # Enable the EJS solver script (auto-downloaded from GitHub & cached
        # on first use). Without this, YouTube returns limited formats / 403s.
        "remote_components": ["ejs:github"],
    }
    deno = find_deno()
    # path=None lets yt-dlp discover deno on PATH; an explicit path pins the
    # bundled copy shipped with the installer.
    opts["js_runtimes"] = {"deno": {"path": deno}}

    ffmpeg_dir = find_ffmpeg()
    if ffmpeg_dir:
        opts["ffmpeg_location"] = ffmpeg_dir
    return opts


# Maps the human-friendly dropdown choices to yt-dlp format strings.
# Each selector prefers AAC audio (ext=m4a) over Opus, so the merged MP4 plays
# in every player (Windows' built-in player can't decode Opus). It only falls
# back to "any best audio" when an AAC track isn't offered by the site.
QUALITY_PRESETS: dict[str, str] = {
    "Best quality (video + audio)":
        "bestvideo*+bestaudio[ext=m4a]/bestvideo*+bestaudio/best",
    "1080p":
        "bestvideo[height<=1080]+bestaudio[ext=m4a]/"
        "bestvideo[height<=1080]+bestaudio/best[height<=1080]",
    "720p":
        "bestvideo[height<=720]+bestaudio[ext=m4a]/"
        "bestvideo[height<=720]+bestaudio/best[height<=720]",
    "480p":
        "bestvideo[height<=480]+bestaudio[ext=m4a]/"
        "bestvideo[height<=480]+bestaudio/best[height<=480]",
    "Audio only (MP3)": "bestaudio/best",
}

AUDIO_ONLY_LABEL = "Audio only (MP3)"


@dataclass
class DownloadRequest:
    url: str
    quality_label: str
    output_dir: str
    download_playlist: bool = False


def build_ydl_opts(request: DownloadRequest, progress_hook=None) -> dict:
    """Construct yt-dlp options for a download request."""
    is_audio = request.quality_label == AUDIO_ONLY_LABEL

    if request.download_playlist:
        # Put a playlist's items in their own subfolder, numbered in order.
        # The |default fallbacks keep paths sane if the link isn't a playlist.
        outtmpl = os.path.join(
            request.output_dir,
            "%(playlist_title,playlist_id|Playlist)s",
            "%(playlist_index|0)03d - %(title)s.%(ext)s",
        )
    else:
        outtmpl = os.path.join(request.output_dir, "%(title)s.%(ext)s")

    opts: dict = {
        "format": QUALITY_PRESETS.get(request.quality_label, "best"),
        "outtmpl": outtmpl,
        # noplaylist=True downloads only the single video even from a playlist
        # link; flipping it lets the whole playlist through.
        "noplaylist": not request.download_playlist,
        # Don't let one bad item abort the whole playlist.
        "ignoreerrors": request.download_playlist,
        "quiet": True,
        "no_warnings": True,
        "noprogress": True,
        "restrictfilenames": False,
        "windowsfilenames": True,
        "postprocessors": [],
        **runtime_opts(),
    }

    if is_audio:
        opts["postprocessors"].append(
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "192",
            }
        )
    else:
        opts["merge_output_format"] = "mp4"

    if progress_hook is not None:
        opts["progress_hooks"] = [progress_hook]

    return opts


class FetchInfoWorker(QThread):
    """Fetches metadata for a URL without downloading."""

    info_ready = Signal(dict)
    error = Signal(str)

    def __init__(self, url: str, download_playlist: bool = False, parent=None):
        super().__init__(parent)
        self._url = url
        self._download_playlist = download_playlist

    def run(self) -> None:
        try:
            opts = {
                "quiet": True,
                "no_warnings": True,
                "noplaylist": not self._download_playlist,
                **runtime_opts(),
            }
            if self._download_playlist:
                # Flat extraction just lists entries — fast, no per-video probe.
                opts["extract_flat"] = "in_playlist"
            with yt_dlp.YoutubeDL(opts) as ydl:
                info = ydl.extract_info(self._url, download=False)
            self.info_ready.emit(info or {})
        except Exception as exc:  # noqa: BLE001 - surface any yt-dlp failure
            self.error.emit(str(exc))


class DownloadWorker(QThread):
    """Downloads a single URL, reporting progress."""

    progress = Signal(dict)   # raw yt-dlp progress dict
    log = Signal(str)
    finished_ok = Signal(str)  # final file path (best effort)
    error = Signal(str)

    def __init__(self, request: DownloadRequest, parent=None):
        super().__init__(parent)
        self._request = request
        self._cancel = False
        self._last_filename = ""
        self._completed = 0

    def cancel(self) -> None:
        self._cancel = True

    def _hook(self, d: dict) -> None:
        if self._cancel:
            raise CancelledError()
        if d.get("status") == "finished":
            self._last_filename = d.get("filename", self._last_filename)
            self._completed += 1
            if self._request.download_playlist:
                self.log.emit(f"Done: {os.path.basename(self._last_filename)}")
        self.progress.emit(d)

    def run(self) -> None:
        try:
            opts = build_ydl_opts(self._request, progress_hook=self._hook)
            with yt_dlp.YoutubeDL(opts) as ydl:
                self.log.emit(f"Starting download: {self._request.url}")
                ydl.download([self._request.url])
            if self._request.download_playlist:
                self.log.emit(f"Playlist finished: {self._completed} file(s).")
            self.finished_ok.emit(self._last_filename)
        except CancelledError:
            self.error.emit("Download cancelled.")
        except Exception as exc:  # noqa: BLE001
            self.error.emit(str(exc))
