"""Qt Style Sheet (QSS) giving the app a modern, dark look."""

STYLESHEET = """
* {
    font-family: "Segoe UI", "Inter", sans-serif;
    font-size: 14px;
    color: #e8eaf0;
}

QMainWindow, QWidget#central {
    background-color: #1a1d24;
}

QScrollArea#scroll {
    background: transparent;
    border: none;
}
QScrollArea#scroll > QWidget > QWidget { background: transparent; }

QScrollBar:vertical {
    background: transparent;
    width: 10px;
    margin: 2px;
}
QScrollBar::handle:vertical {
    background: #3a4150;
    border-radius: 5px;
    min-height: 30px;
}
QScrollBar::handle:vertical:hover { background: #4a5263; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical { background: none; }

QLabel#title {
    font-size: 22px;
    font-weight: 700;
    color: #ffffff;
}

QLabel#subtitle {
    color: #8b93a7;
    font-size: 13px;
}

QLabel#sectionLabel {
    color: #aab2c5;
    font-size: 12px;
    font-weight: 700;
}

QLabel#videoTitle {
    font-size: 15px;
    font-weight: 600;
    color: #ffffff;
}

QLabel#videoMeta {
    color: #8b93a7;
    font-size: 12px;
}

QFrame#card {
    background-color: #232730;
    border: 1px solid #2e333f;
    border-radius: 12px;
}

QLineEdit, QComboBox {
    background-color: #2b303b;
    color: #f0f2f7;
    border: 1px solid #3a4150;
    border-radius: 8px;
    padding: 10px 12px;
    min-height: 22px;
    selection-background-color: #5b6cff;
    selection-color: #ffffff;
}

QLineEdit:focus, QComboBox:focus {
    border: 1px solid #5b6cff;
}

QComboBox::drop-down {
    border: none;
    width: 30px;
    subcontrol-origin: padding;
    subcontrol-position: center right;
}
QComboBox::down-arrow {
    image: none;
    border-left: 5px solid transparent;
    border-right: 5px solid transparent;
    border-top: 6px solid #aab2c5;
    margin-right: 12px;
}
QComboBox QAbstractItemView {
    background-color: #2b303b;
    color: #f0f2f7;
    border: 1px solid #3a4150;
    border-radius: 8px;
    padding: 4px;
    selection-background-color: #5b6cff;
    selection-color: #ffffff;
    outline: none;
}
QComboBox QAbstractItemView::item {
    min-height: 28px;
    padding: 4px 8px;
}

QPushButton {
    background-color: #2b303b;
    border: 1px solid #3a4150;
    border-radius: 8px;
    padding: 10px 16px;
    font-weight: 600;
}
QPushButton:hover { background-color: #333a47; }
QPushButton:pressed { background-color: #272c36; }
QPushButton:disabled { color: #5a6173; background-color: #242832; }

QPushButton#primary {
    background-color: #5b6cff;
    border: none;
    color: #ffffff;
    font-size: 15px;
    padding: 12px 20px;
}
QPushButton#primary:hover { background-color: #6c7bff; }
QPushButton#primary:pressed { background-color: #4d5ce0; }
QPushButton#primary:disabled { background-color: #3a3f55; color: #8088a0; }

QPushButton#danger {
    background-color: #3a2730;
    border: 1px solid #5a3340;
    color: #ff8095;
}
QPushButton#danger:hover { background-color: #4a2f3a; }

QProgressBar {
    background-color: #2b303b;
    border: none;
    border-radius: 8px;
    height: 16px;
    text-align: center;
    color: #c8cde0;
    font-size: 11px;
}
QProgressBar::chunk {
    background-color: #5b6cff;
    border-radius: 8px;
}

QPlainTextEdit {
    background-color: #15171d;
    border: 1px solid #2e333f;
    border-radius: 8px;
    font-family: "Cascadia Code", "Consolas", monospace;
    font-size: 12px;
    color: #9aa3b8;
    padding: 8px;
}

QCheckBox {
    color: #e8eaf0;
    spacing: 8px;
    padding: 2px 0;
}
QCheckBox::indicator {
    width: 18px;
    height: 18px;
    border: 1px solid #3a4150;
    border-radius: 5px;
    background: #2b303b;
}
QCheckBox::indicator:hover { border: 1px solid #5b6cff; }
QCheckBox::indicator:checked {
    background: #5b6cff;
    border: 1px solid #5b6cff;
    image: url(none);
}

QLabel#status { color: #8b93a7; font-size: 13px; }
QLabel#statusOk { color: #4ade80; font-size: 13px; font-weight: 600; }
QLabel#statusErr { color: #ff8095; font-size: 13px; font-weight: 600; }
"""
