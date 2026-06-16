"""Application entry point."""

import os
import sys

from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QIcon
from PySide6.QtCore import Qt

from ytdownloader import __app_name__
from ytdownloader.downloader import asset_path
from ytdownloader.main_window import MainWindow
from ytdownloader.style import STYLESHEET


def main() -> int:
    # Crisp rendering on high-DPI laptop screens.
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )

    app = QApplication(sys.argv)
    app.setApplicationName(__app_name__)
    app.setOrganizationName(__app_name__)

    # Fusion honours stylesheets consistently across platforms. The native
    # Windows style ignores QSS on complex widgets (e.g. QComboBox), which
    # leaves them unreadable on a dark theme.
    app.setStyle("Fusion")
    app.setStyleSheet(STYLESHEET)

    icon_file = asset_path("icon.ico")
    if os.path.isfile(icon_file):
        app.setWindowIcon(QIcon(icon_file))

    window = MainWindow()
    window.show()

    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
