"""The main application window."""

from __future__ import annotations

import os

from PySide6.QtCore import Qt, QStandardPaths, QSettings
from PySide6.QtGui import QDesktopServices, QIcon, QPixmap
from PySide6.QtCore import QUrl
from PySide6.QtWidgets import (
    QComboBox,
    QCheckBox,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QPlainTextEdit,
    QProgressBar,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from ytdownloader import __app_name__, __version__
from ytdownloader.downloader import (
    QUALITY_PRESETS,
    DownloadRequest,
    DownloadWorker,
    FetchInfoWorker,
    asset_path,
    find_deno,
    find_ffmpeg,
)


def _default_download_dir() -> str:
    path = QStandardPaths.writableLocation(QStandardPaths.DownloadLocation)
    return path or os.path.expanduser("~")


def _human_size(num_bytes: float | None) -> str:
    if not num_bytes:
        return "—"
    units = ["B", "KB", "MB", "GB", "TB"]
    size = float(num_bytes)
    for unit in units:
        if size < 1024 or unit == units[-1]:
            return f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} TB"


def _human_duration(seconds: float | None) -> str:
    if not seconds:
        return "—"
    seconds = int(seconds)
    m, s = divmod(seconds, 60)
    h, m = divmod(m, 60)
    if h:
        return f"{h}:{m:02d}:{s:02d}"
    return f"{m}:{s:02d}"


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(f"{__app_name__}")
        self.setMinimumSize(620, 640)
        self.resize(680, 720)

        icon_file = asset_path("icon.ico")
        if os.path.isfile(icon_file):
            self.setWindowIcon(QIcon(icon_file))

        self._settings = QSettings(__app_name__, __app_name__)
        self._fetch_worker: FetchInfoWorker | None = None
        self._download_worker: DownloadWorker | None = None
        self._last_output_path = ""

        self._build_ui()
        self._restore_settings()
        self._check_dependencies()

    # ------------------------------------------------------------------ UI

    def _build_ui(self) -> None:
        central = QWidget()
        central.setObjectName("central")
        self.setCentralWidget(central)

        # The content lives inside a scroll area so it never gets clipped when
        # the window is short or the display uses fractional DPI scaling — it
        # scrolls instead of squishing the cards.
        outer = QVBoxLayout(central)
        outer.setContentsMargins(0, 0, 0, 0)

        scroll = QScrollArea()
        scroll.setObjectName("scroll")
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        outer.addWidget(scroll)

        page = QWidget()
        page.setObjectName("central")
        scroll.setWidget(page)

        # Cap the content width and centre it, so a maximized/wide window shows
        # a tidy column instead of full-width stretched inputs.
        page_layout = QHBoxLayout(page)
        page_layout.setContentsMargins(0, 0, 0, 0)
        page_layout.addStretch(1)
        column = QWidget()
        column.setObjectName("central")
        column.setMaximumWidth(760)
        page_layout.addWidget(column, 0)
        page_layout.addStretch(1)

        root = QVBoxLayout(column)
        root.setContentsMargins(28, 24, 28, 24)
        root.setSpacing(16)

        # Header
        title = QLabel(__app_name__)
        title.setObjectName("title")
        subtitle = QLabel("Download video & audio from the web — powered by yt-dlp")
        subtitle.setObjectName("subtitle")
        root.addWidget(title)
        root.addWidget(subtitle)
        root.addLayout(self._build_logo_strip())

        # --- URL card -------------------------------------------------
        url_card = self._make_card()
        url_layout = QVBoxLayout(url_card)
        url_layout.setContentsMargins(18, 18, 18, 18)
        url_layout.setSpacing(10)

        url_layout.addWidget(self._section_label("Video URL"))
        url_row = QHBoxLayout()
        url_row.setSpacing(10)
        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("Paste a YouTube / video link here…")
        self.url_input.returnPressed.connect(self._on_fetch)
        self.fetch_btn = QPushButton("Fetch")
        self.fetch_btn.clicked.connect(self._on_fetch)
        url_row.addWidget(self.url_input, 1)
        url_row.addWidget(self.fetch_btn)
        url_layout.addLayout(url_row)

        # Fetched video info (hidden until a fetch succeeds)
        self.video_title = QLabel("")
        self.video_title.setObjectName("videoTitle")
        self.video_title.setWordWrap(True)
        self.video_meta = QLabel("")
        self.video_meta.setObjectName("videoMeta")
        self.video_title.hide()
        self.video_meta.hide()
        url_layout.addWidget(self.video_title)
        url_layout.addWidget(self.video_meta)

        root.addWidget(url_card)

        # --- Options card --------------------------------------------
        opt_card = self._make_card()
        opt_layout = QVBoxLayout(opt_card)
        opt_layout.setContentsMargins(18, 18, 18, 18)
        opt_layout.setSpacing(14)

        # Quality
        q_row = QHBoxLayout()
        q_col = QVBoxLayout()
        q_col.setSpacing(6)
        q_col.addWidget(self._section_label("Quality / Format"))
        self.quality_combo = QComboBox()
        self.quality_combo.addItems(list(QUALITY_PRESETS.keys()))
        q_col.addWidget(self.quality_combo)
        q_row.addLayout(q_col)
        opt_layout.addLayout(q_row)

        # Playlist toggle
        self.playlist_check = QCheckBox(
            "Download entire playlist (when the link is a playlist)"
        )
        opt_layout.addWidget(self.playlist_check)

        # Output folder
        opt_layout.addWidget(self._section_label("Save to"))
        folder_row = QHBoxLayout()
        folder_row.setSpacing(10)
        self.folder_input = QLineEdit(_default_download_dir())
        self.folder_input.setReadOnly(True)
        browse_btn = QPushButton("Browse…")
        browse_btn.clicked.connect(self._on_browse)
        folder_row.addWidget(self.folder_input, 1)
        folder_row.addWidget(browse_btn)
        opt_layout.addLayout(folder_row)

        root.addWidget(opt_card)

        # --- Download button + progress ------------------------------
        self.download_btn = QPushButton("⬇  Download")
        self.download_btn.setObjectName("primary")
        self.download_btn.clicked.connect(self._on_download)
        root.addWidget(self.download_btn)

        self.cancel_btn = QPushButton("Cancel")
        self.cancel_btn.setObjectName("danger")
        self.cancel_btn.clicked.connect(self._on_cancel)
        self.cancel_btn.hide()
        root.addWidget(self.cancel_btn)

        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        self.progress.setValue(0)
        self.progress.hide()
        root.addWidget(self.progress)

        self.status = QLabel("Ready.")
        self.status.setObjectName("status")
        root.addWidget(self.status)

        # Open-folder shortcut after a finished download
        self.open_btn = QPushButton("Open containing folder")
        self.open_btn.clicked.connect(self._on_open_folder)
        self.open_btn.hide()
        root.addWidget(self.open_btn)

        # Log (expands to absorb spare vertical space so the cards above stay
        # compact rather than the layout spreading gaps everywhere).
        root.addWidget(self._section_label("Log"))
        self.log_view = QPlainTextEdit()
        self.log_view.setReadOnly(True)
        self.log_view.setMinimumHeight(110)
        root.addWidget(self.log_view, 1)

        # Footer
        footer = QLabel(f"v{__version__}  ·  uses yt-dlp + ffmpeg")
        footer.setObjectName("subtitle")
        footer.setAlignment(Qt.AlignRight)
        root.addWidget(footer)

    # Logos of a few well-known supported platforms (decorative).
    PLATFORMS = [
        "youtube", "tiktok", "instagram", "x",
        "vimeo", "facebook", "twitch", "soundcloud",
    ]

    def _build_logo_strip(self) -> QHBoxLayout:
        row = QHBoxLayout()
        row.setContentsMargins(0, 6, 0, 2)
        row.setSpacing(8)
        for name in self.PLATFORMS:
            pm = QPixmap(asset_path(os.path.join("platforms", f"{name}.png")))
            if pm.isNull():
                continue
            lbl = QLabel()
            lbl.setPixmap(
                pm.scaled(
                    26, 26, Qt.KeepAspectRatio, Qt.SmoothTransformation
                )
            )
            lbl.setToolTip(name.capitalize())
            row.addWidget(lbl)
        more = QLabel("+ 1800 more sites")
        more.setObjectName("subtitle")
        row.addSpacing(4)
        row.addWidget(more)
        row.addStretch(1)
        return row

    def _make_card(self) -> QFrame:
        card = QFrame()
        card.setObjectName("card")
        return card

    def _section_label(self, text: str) -> QLabel:
        lbl = QLabel(text)
        lbl.setObjectName("sectionLabel")
        return lbl

    # -------------------------------------------------------------- helpers

    def _log(self, message: str) -> None:
        self.log_view.appendPlainText(message)

    def _set_status(self, message: str, kind: str = "status") -> None:
        self.status.setObjectName(kind)
        self.status.setText(message)
        # Re-apply stylesheet so the objectName change takes effect.
        self.status.style().unpolish(self.status)
        self.status.style().polish(self.status)

    def _check_dependencies(self) -> None:
        if find_deno() is None:
            self._log(
                "WARNING: Deno not found. YouTube needs the Deno JS runtime to "
                "unlock high-res formats and avoid 403 errors. Install it from "
                "https://deno.com or place deno(.exe) next to this app."
            )
        if find_ffmpeg() is None:
            self._log(
                "Note: ffmpeg not found next to the app or on PATH. "
                "Merging high-res video+audio and MP3 conversion need ffmpeg."
            )

    # ----------------------------------------------------------- fetch flow

    def _on_fetch(self) -> None:
        url = self.url_input.text().strip()
        if not url:
            self._set_status("Please paste a URL first.", "statusErr")
            return
        if self._fetch_worker and self._fetch_worker.isRunning():
            return

        self.fetch_btn.setEnabled(False)
        self.fetch_btn.setText("Fetching…")
        self._set_status("Fetching video info…")
        self.video_title.hide()
        self.video_meta.hide()

        self._fetch_worker = FetchInfoWorker(
            url, download_playlist=self.playlist_check.isChecked()
        )
        self._fetch_worker.info_ready.connect(self._on_info_ready)
        self._fetch_worker.error.connect(self._on_fetch_error)
        self._fetch_worker.finished.connect(self._reset_fetch_btn)
        self._fetch_worker.start()

    def _reset_fetch_btn(self) -> None:
        self.fetch_btn.setEnabled(True)
        self.fetch_btn.setText("Fetch")

    def _on_info_ready(self, info: dict) -> None:
        is_playlist = info.get("_type") == "playlist" or "entries" in info
        title = info.get("title", "Unknown title")

        if is_playlist:
            entries = info.get("entries") or []
            count = info.get("playlist_count") or len(list(entries))
            uploader = info.get("uploader") or info.get("channel") or "—"
            self.video_title.setText(f"🎞  Playlist: {title}")
            self.video_meta.setText(f"{uploader}   ·   {count} videos")
            self._log(f"Found playlist: {title} ({count} videos)")
        else:
            uploader = info.get("uploader") or info.get("channel") or "—"
            duration = _human_duration(info.get("duration"))
            self.video_title.setText(title)
            self.video_meta.setText(f"{uploader}   ·   {duration}")
            self._log(f"Found: {title}")

        self.video_title.show()
        self.video_meta.show()
        self._set_status("Ready to download.", "statusOk")

    def _on_fetch_error(self, message: str) -> None:
        self._set_status("Could not fetch info. Check the URL.", "statusErr")
        self._log(f"Fetch error: {message}")

    # -------------------------------------------------------- download flow

    def _on_download(self) -> None:
        url = self.url_input.text().strip()
        if not url:
            self._set_status("Please paste a URL first.", "statusErr")
            return
        if self._download_worker and self._download_worker.isRunning():
            return

        output_dir = self.folder_input.text().strip() or _default_download_dir()
        os.makedirs(output_dir, exist_ok=True)

        request = DownloadRequest(
            url=url,
            quality_label=self.quality_combo.currentText(),
            output_dir=output_dir,
            download_playlist=self.playlist_check.isChecked(),
        )

        self._set_downloading_ui(True)
        self.progress.setValue(0)
        self._set_status("Starting…")

        self._download_worker = DownloadWorker(request)
        self._download_worker.progress.connect(self._on_progress)
        self._download_worker.log.connect(self._log)
        self._download_worker.finished_ok.connect(self._on_download_done)
        self._download_worker.error.connect(self._on_download_error)
        self._download_worker.start()

    def _set_downloading_ui(self, active: bool) -> None:
        self.download_btn.setVisible(not active)
        self.cancel_btn.setVisible(active)
        self.progress.setVisible(active)
        self.url_input.setEnabled(not active)
        self.fetch_btn.setEnabled(not active)
        self.quality_combo.setEnabled(not active)
        self.playlist_check.setEnabled(not active)
        if active:
            self.open_btn.hide()

    def _playlist_prefix(self, d: dict) -> str:
        """'Item 3/12  ·  ' when downloading a playlist, else ''."""
        info = d.get("info_dict") or {}
        idx = info.get("playlist_index")
        total = info.get("n_entries") or info.get("playlist_count")
        if idx and total:
            return f"Item {idx}/{total}   ·   "
        return ""

    def _on_progress(self, d: dict) -> None:
        status = d.get("status")
        if status == "downloading":
            total = d.get("total_bytes") or d.get("total_bytes_estimate")
            downloaded = d.get("downloaded_bytes", 0)
            if total:
                pct = int(downloaded / total * 100)
                self.progress.setValue(min(pct, 100))
            speed = d.get("speed")
            eta = d.get("eta")
            speed_str = f"{_human_size(speed)}/s" if speed else "—"
            eta_str = _human_duration(eta) if eta else "—"
            self._set_status(
                f"{self._playlist_prefix(d)}Downloading…  "
                f"{_human_size(downloaded)} / {_human_size(total)}"
                f"   ·   {speed_str}   ·   ETA {eta_str}"
            )
        elif status == "finished":
            self.progress.setValue(100)
            self._set_status("Processing / converting…")

    def _on_download_done(self, filepath: str) -> None:
        self._set_downloading_ui(False)
        self.progress.setValue(100)
        self.progress.show()
        self._last_output_path = filepath or self.folder_input.text()
        self._set_status("Download complete!", "statusOk")
        self._log(f"Saved to: {self._last_output_path}")
        self.open_btn.show()

    def _on_download_error(self, message: str) -> None:
        self._set_downloading_ui(False)
        self.progress.hide()
        self._set_status("Download failed.", "statusErr")
        self._log(f"Error: {message}")

    def _on_cancel(self) -> None:
        if self._download_worker and self._download_worker.isRunning():
            self._download_worker.cancel()
            self._set_status("Cancelling…")

    # ------------------------------------------------------------- folders

    def _on_browse(self) -> None:
        folder = QFileDialog.getExistingDirectory(
            self, "Choose download folder", self.folder_input.text()
        )
        if folder:
            self.folder_input.setText(folder)

    def _on_open_folder(self) -> None:
        path = self._last_output_path
        folder = path if os.path.isdir(path) else os.path.dirname(path)
        if folder and os.path.isdir(folder):
            QDesktopServices.openUrl(QUrl.fromLocalFile(folder))

    # ------------------------------------------------------------ settings

    def _restore_settings(self) -> None:
        folder = self._settings.value("output_dir", "")
        if folder and os.path.isdir(folder):
            self.folder_input.setText(folder)
        quality = self._settings.value("quality", "")
        idx = self.quality_combo.findText(quality)
        if idx >= 0:
            self.quality_combo.setCurrentIndex(idx)
        self.playlist_check.setChecked(
            self._settings.value("download_playlist", False, type=bool)
        )

    def closeEvent(self, event) -> None:  # noqa: N802 - Qt override
        self._settings.setValue("output_dir", self.folder_input.text())
        self._settings.setValue("quality", self.quality_combo.currentText())
        self._settings.setValue(
            "download_playlist", self.playlist_check.isChecked()
        )
        if self._download_worker and self._download_worker.isRunning():
            self._download_worker.cancel()
            self._download_worker.wait(2000)
        super().closeEvent(event)
