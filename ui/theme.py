FLUENT_QSS = """
/*
    Fluent Dark Theme for Archivist
    Author: Gemini
*/

/* General */
QWidget {
    background-color: #202020;
    color: #f0f0f0;
    font-family: "Segoe UI", "Roboto", "Helvetica Neue", Arial, sans-serif;
    font-size: 14px;
    border: none;
}

/* Main Window & Dialogs */
QMainWindow, QDialog {
    background-color: #202020;
}

/* Labels */
QLabel {
    background-color: transparent;
    color: #f0f0f0;
}

QLabel#titleLabel {
    font-size: 26px;
    font-weight: 600;
    color: #ffffff;
    padding-bottom: 5px;
}

/* Line Edit & SpinBox */
QLineEdit, QSpinBox {
    background-color: #2d2d2d;
    border: 1px solid #4a4a4a;
    border-radius: 4px;
    padding: 8px;
    color: #f0f0f0;
}
QLineEdit:hover, QSpinBox:hover {
    border: 1px solid #6a6a6a;
}
QLineEdit:focus, QSpinBox:focus {
    border: 2px solid #0078d4; /* Fluent Blue */
    padding: 7px;
}

/* Buttons */
QPushButton {
    background-color: #333333;
    color: #f0f0f0;
    border: 1px solid #555555;
    padding: 8px 16px;
    border-radius: 4px;
}
QPushButton:hover {
    background-color: #454545;
    border-color: #777777;
}
QPushButton:pressed {
    background-color: #2a2a2a;
}

/* Primary Action Buttons */
QPushButton#simulate_button, QPushButton#apply_button {
    background-color: #0078d4;
    color: white;
    font-weight: 600;
    border: none;
}
QPushButton#simulate_button:hover, QPushButton#apply_button:hover {
    background-color: #108ee9;
}
QPushButton#simulate_button:pressed, QPushButton#apply_button:pressed {
    background-color: #005a9e;
}

/* ComboBox */
QComboBox {
    background-color: #2d2d2d;
    border: 1px solid #4a4a4a;
    border-radius: 4px;
    padding: 7px;
}
QComboBox::drop-down {
    border: none;
    padding-right: 10px;
}
QComboBox QAbstractItemView {
    background-color: #2d2d2d;
    border: 1px solid #4a4a4a;
    selection-background-color: #0078d4;
    selection-color: #ffffff;
    outline: none;
}

/* Tree View & List Widget */
QTreeView, QListWidget {
    background-color: #2d2d2d;
    border: 1px solid #4a4a4a;
    border-radius: 4px;
}
QTreeView::item, QListWidget::item {
    padding: 8px;
}
QTreeView::item:selected, QListWidget::item:selected {
    background-color: #0078d4;
    color: white;
}
QTreeView::item:hover, QListWidget::item:hover {
    background-color: #3a3a3a;
}

/* Header of Tree View */
QHeaderView::section {
    background-color: #333333;
    color: #f0f0f0;
    padding: 8px;
    border: none;
    border-bottom: 1px solid #4a4a4a;
    font-weight: 600;
}

/* Checkbox */
QCheckBox::indicator {
    width: 18px;
    height: 18px;
    border-radius: 4px;
}
QCheckBox::indicator:unchecked {
    background-color: #2d2d2d;
    border: 1px solid #6a6a6a;
}
QCheckBox::indicator:checked {
    background-color: #0078d4;
    border: 1px solid #0078d4;
}

/* Splitter */
QSplitter::handle {
    background-color: #4a4a4a;
    width: 1px;
}

/* ScrollBar */
QScrollBar:vertical, QScrollBar:horizontal {
    border: none;
    background: #202020;
    width: 10px;
    height: 10px;
    margin: 0px;
}
QScrollBar::handle:vertical, QScrollBar::handle:horizontal {
    background: #4a4a4a;
    min-height: 20px;
    min-width: 20px;
    border-radius: 5px;
}
QScrollBar::handle:vertical:hover, QScrollBar::handle:horizontal:hover {
    background: #5a5a5a;
}
"""