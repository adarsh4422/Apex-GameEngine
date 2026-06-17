"""
Apex Game Engine - Application Factory & Global QSS Theme
Creates the QApplication instance with comprehensive dark theme styling.
"""
from __future__ import annotations

import os
import sys

from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QIcon, QFont
from PyQt6.QtCore import Qt


APEX_QSS = """
/* ================================================================
   APEX GAME ENGINE — GLOBAL QSS THEME
   BG: #1A1A2E | Panel: #16213E | Accent: #00BFFF | Accent2: #7B2FBE
   Text: #E0E0E0 | Disabled: #666666 | Input BG: #0D1117
   ================================================================ */

/* --- Base Widgets --- */
QMainWindow {
    background-color: #1A1A2E;
    color: #E0E0E0;
    font-family: "Segoe UI";
    font-size: 9pt;
}

QWidget {
    background-color: #1A1A2E;
    color: #E0E0E0;
    font-family: "Segoe UI";
    font-size: 9pt;
}

QWidget:disabled {
    color: #666666;
}

/* --- QMenuBar --- */
QMenuBar {
    background-color: #16213E;
    color: #E0E0E0;
    border-bottom: 1px solid #0D1117;
    padding: 2px 0px;
    spacing: 2px;
    font-family: "Segoe UI";
    font-size: 9pt;
}

QMenuBar::item {
    background: transparent;
    padding: 4px 10px;
    border-radius: 3px;
    margin: 1px 1px;
}

QMenuBar::item:selected {
    background-color: #00BFFF;
    color: #FFFFFF;
}

QMenuBar::item:pressed {
    background-color: #0099CC;
    color: #FFFFFF;
}

/* --- QMenu --- */
QMenu {
    background-color: #16213E;
    color: #E0E0E0;
    border: 1px solid #2A2A4A;
    border-radius: 6px;
    padding: 4px 0px;
    font-family: "Segoe UI";
    font-size: 9pt;
}

QMenu::item {
    padding: 6px 28px 6px 20px;
    border-radius: 3px;
    margin: 1px 4px;
}

QMenu::item:selected {
    background-color: #00BFFF;
    color: #FFFFFF;
}

QMenu::item:disabled {
    color: #666666;
}

QMenu::separator {
    height: 1px;
    background-color: #2A2A4A;
    margin: 4px 8px;
}

QMenu::indicator {
    width: 14px;
    height: 14px;
    margin-left: 6px;
}

/* --- QDockWidget --- */
QDockWidget {
    background-color: #16213E;
    color: #E0E0E0;
    border: 1px solid #2A2A4A;
    font-family: "Segoe UI";
    font-size: 9pt;
    titlebar-close-icon: none;
    titlebar-normal-icon: none;
}

QDockWidget::title {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #00BFFF, stop:1 #7B2FBE);
    color: #FFFFFF;
    padding: 6px 10px;
    font-weight: bold;
    text-align: left;
    border-top-left-radius: 3px;
    border-top-right-radius: 3px;
}

QDockWidget::close-button,
QDockWidget::float-button {
    background: transparent;
    border: none;
    padding: 2px;
    icon-size: 12px;
}

QDockWidget::close-button:hover,
QDockWidget::float-button:hover {
    background-color: rgba(255, 255, 255, 30);
    border-radius: 3px;
}

/* --- QTreeWidget / QTreeView --- */
QTreeWidget,
QTreeView {
    background-color: #16213E;
    color: #E0E0E0;
    border: 1px solid #2A2A4A;
    border-radius: 4px;
    alternate-background-color: #1A1A3E;
    outline: none;
    font-family: "Segoe UI";
    font-size: 9pt;
    selection-background-color: rgba(0, 191, 255, 100);
    selection-color: #FFFFFF;
}

QTreeWidget::item,
QTreeView::item {
    padding: 3px 4px;
    border-radius: 2px;
    min-height: 22px;
}

QTreeWidget::item:selected,
QTreeView::item:selected {
    background-color: rgba(0, 191, 255, 100);
    color: #FFFFFF;
}

QTreeWidget::item:hover,
QTreeView::item:hover {
    background-color: rgba(0, 191, 255, 40);
}

QTreeWidget::branch:has-children:!has-siblings:closed,
QTreeWidget::branch:closed:has-children:has-siblings,
QTreeView::branch:has-children:!has-siblings:closed,
QTreeView::branch:closed:has-children:has-siblings {
    image: none;
    border-image: none;
}

QTreeWidget::branch:open:has-children:!has-siblings,
QTreeWidget::branch:open:has-children:has-siblings,
QTreeView::branch:open:has-children:!has-siblings,
QTreeView::branch:open:has-children:has-siblings {
    image: none;
    border-image: none;
}

QTreeWidget::branch {
    background-color: transparent;
}

QTreeView::branch {
    background-color: transparent;
}

/* --- QHeaderView --- */
QHeaderView {
    background-color: #16213E;
    border: none;
    font-family: "Segoe UI";
    font-size: 9pt;
}

QHeaderView::section {
    background-color: #16213E;
    color: #E0E0E0;
    border: none;
    border-bottom: 1px solid #2A2A4A;
    border-right: 1px solid #2A2A4A;
    padding: 5px 8px;
    font-weight: bold;
}

QHeaderView::section:hover {
    background-color: #1E2A4A;
}

/* --- QScrollBar (Vertical) — thin 6px --- */
QScrollBar:vertical {
    background-color: #0D1117;
    width: 6px;
    margin: 0px;
    border: none;
    border-radius: 3px;
}

QScrollBar::handle:vertical {
    background-color: #00BFFF;
    border-radius: 3px;
    min-height: 30px;
}

QScrollBar::handle:vertical:hover {
    background-color: #33CCFF;
}

QScrollBar::add-line:vertical,
QScrollBar::sub-line:vertical {
    height: 0px;
    border: none;
    background: none;
}

QScrollBar::add-page:vertical,
QScrollBar::sub-page:vertical {
    background: none;
}

/* --- QScrollBar (Horizontal) — thin 6px --- */
QScrollBar:horizontal {
    background-color: #0D1117;
    height: 6px;
    margin: 0px;
    border: none;
    border-radius: 3px;
}

QScrollBar::handle:horizontal {
    background-color: #00BFFF;
    border-radius: 3px;
    min-width: 30px;
}

QScrollBar::handle:horizontal:hover {
    background-color: #33CCFF;
}

QScrollBar::add-line:horizontal,
QScrollBar::sub-line:horizontal {
    width: 0px;
    border: none;
    background: none;
}

QScrollBar::add-page:horizontal,
QScrollBar::sub-page:horizontal {
    background: none;
}

/* --- QPushButton --- */
QPushButton {
    background-color: #16213E;
    color: #E0E0E0;
    border: 1px solid #2A2A4A;
    border-radius: 4px;
    padding: 5px 14px;
    font-family: "Segoe UI";
    font-size: 9pt;
    min-height: 18px;
}

QPushButton:hover {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #00BFFF, stop:1 #7B2FBE);
    color: #FFFFFF;
    border: 1px solid #00BFFF;
}

QPushButton:pressed {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #0099CC, stop:1 #5E1F99);
    color: #FFFFFF;
    border: 1px solid #0099CC;
}

QPushButton:disabled {
    background-color: #16213E;
    color: #666666;
    border: 1px solid #1A1A2E;
}

QPushButton:checked {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #00BFFF, stop:1 #7B2FBE);
    color: #FFFFFF;
    border: 1px solid #00BFFF;
}

/* --- QDoubleSpinBox --- */
QDoubleSpinBox {
    background-color: #0D1117;
    color: #E0E0E0;
    border: 1px solid #2A2A4A;
    border-radius: 3px;
    padding: 3px 6px;
    font-family: "Segoe UI";
    font-size: 9pt;
    selection-background-color: rgba(0, 191, 255, 100);
    selection-color: #FFFFFF;
}

QDoubleSpinBox:focus {
    border: 1px solid #00BFFF;
}

QDoubleSpinBox::up-button,
QDoubleSpinBox::down-button {
    background-color: #16213E;
    border: none;
    border-left: 1px solid #2A2A4A;
    width: 16px;
}

QDoubleSpinBox::up-button:hover,
QDoubleSpinBox::down-button:hover {
    background-color: #00BFFF;
}

QDoubleSpinBox::up-arrow {
    image: none;
    border-left: 4px solid transparent;
    border-right: 4px solid transparent;
    border-bottom: 5px solid #E0E0E0;
    width: 0px;
    height: 0px;
    margin: 2px;
}

QDoubleSpinBox::down-arrow {
    image: none;
    border-left: 4px solid transparent;
    border-right: 4px solid transparent;
    border-top: 5px solid #E0E0E0;
    width: 0px;
    height: 0px;
    margin: 2px;
}

/* --- QSpinBox --- */
QSpinBox {
    background-color: #0D1117;
    color: #E0E0E0;
    border: 1px solid #2A2A4A;
    border-radius: 3px;
    padding: 3px 6px;
    font-family: "Segoe UI";
    font-size: 9pt;
    selection-background-color: rgba(0, 191, 255, 100);
    selection-color: #FFFFFF;
}

QSpinBox:focus {
    border: 1px solid #00BFFF;
}

QSpinBox::up-button,
QSpinBox::down-button {
    background-color: #16213E;
    border: none;
    border-left: 1px solid #2A2A4A;
    width: 16px;
}

QSpinBox::up-button:hover,
QSpinBox::down-button:hover {
    background-color: #00BFFF;
}

QSpinBox::up-arrow {
    image: none;
    border-left: 4px solid transparent;
    border-right: 4px solid transparent;
    border-bottom: 5px solid #E0E0E0;
    width: 0px;
    height: 0px;
    margin: 2px;
}

QSpinBox::down-arrow {
    image: none;
    border-left: 4px solid transparent;
    border-right: 4px solid transparent;
    border-top: 5px solid #E0E0E0;
    width: 0px;
    height: 0px;
    margin: 2px;
}

/* --- QLineEdit --- */
QLineEdit {
    background-color: #0D1117;
    color: #E0E0E0;
    border: 1px solid #2A2A4A;
    border-radius: 3px;
    padding: 4px 8px;
    font-family: "Segoe UI";
    font-size: 9pt;
    selection-background-color: rgba(0, 191, 255, 100);
    selection-color: #FFFFFF;
}

QLineEdit:focus {
    border: 1px solid #00BFFF;
}

QLineEdit:disabled {
    background-color: #16213E;
    color: #666666;
}

/* --- QTextEdit --- */
QTextEdit {
    background-color: #0D1117;
    color: #E0E0E0;
    border: 1px solid #2A2A4A;
    border-radius: 3px;
    padding: 4px;
    font-family: "Consolas";
    font-size: 9pt;
    selection-background-color: rgba(0, 191, 255, 100);
    selection-color: #FFFFFF;
}

QTextEdit:focus {
    border: 1px solid #00BFFF;
}

/* --- QToolBar --- */
QToolBar {
    background-color: #16213E;
    border: none;
    border-bottom: 1px solid #0D1117;
    padding: 2px 4px;
    spacing: 4px;
    font-family: "Segoe UI";
    font-size: 9pt;
}

QToolBar::separator {
    width: 1px;
    background-color: #2A2A4A;
    margin: 4px 6px;
}

QToolBar QToolButton {
    background-color: transparent;
    color: #E0E0E0;
    border: 1px solid transparent;
    border-radius: 3px;
    padding: 4px 8px;
}

QToolBar QToolButton:hover {
    background-color: rgba(0, 191, 255, 60);
    border: 1px solid rgba(0, 191, 255, 80);
}

QToolBar QToolButton:pressed {
    background-color: rgba(0, 191, 255, 100);
}

/* --- QSplitter --- */
QSplitter::handle {
    background-color: #2A2A4A;
}

QSplitter::handle:horizontal {
    width: 2px;
}

QSplitter::handle:vertical {
    height: 2px;
}

QSplitter::handle:hover {
    background-color: #00BFFF;
}

/* --- QTabWidget / QTabBar --- */
QTabWidget {
    background-color: #1A1A2E;
    border: none;
}

QTabWidget::pane {
    background-color: #16213E;
    border: 1px solid #2A2A4A;
    border-top: 2px solid #00BFFF;
    border-radius: 0px;
}

QTabBar {
    background-color: #1A1A2E;
    border: none;
    font-family: "Segoe UI";
    font-size: 9pt;
}

QTabBar::tab {
    background-color: #16213E;
    color: #E0E0E0;
    border: 1px solid #2A2A4A;
    border-bottom: none;
    border-top-left-radius: 4px;
    border-top-right-radius: 4px;
    padding: 6px 16px;
    margin-right: 2px;
    min-width: 60px;
}

QTabBar::tab:selected {
    background-color: #00BFFF;
    color: #FFFFFF;
    font-weight: bold;
}

QTabBar::tab:hover:!selected {
    background-color: rgba(0, 191, 255, 60);
}

/* --- QProgressBar --- */
QProgressBar {
    background-color: #0D1117;
    border: 1px solid #2A2A4A;
    border-radius: 4px;
    text-align: center;
    color: #E0E0E0;
    font-family: "Segoe UI";
    font-size: 9pt;
    min-height: 18px;
}

QProgressBar::chunk {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #00BFFF, stop:1 #7B2FBE);
    border-radius: 3px;
}

/* --- QDialog --- */
QDialog {
    background-color: #1A1A2E;
    color: #E0E0E0;
    font-family: "Segoe UI";
    font-size: 9pt;
}

/* --- QGroupBox --- */
QGroupBox {
    background-color: #16213E;
    color: #E0E0E0;
    border: 1px solid #2A2A4A;
    border-radius: 6px;
    margin-top: 14px;
    padding-top: 16px;
    font-family: "Segoe UI";
    font-size: 9pt;
    font-weight: bold;
}

QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top left;
    padding: 2px 10px;
    color: #00BFFF;
    background-color: #16213E;
    border: 1px solid #2A2A4A;
    border-radius: 3px;
    left: 8px;
}

/* --- QCheckBox --- */
QCheckBox {
    color: #E0E0E0;
    spacing: 6px;
    font-family: "Segoe UI";
    font-size: 9pt;
}

QCheckBox::indicator {
    width: 16px;
    height: 16px;
    border: 1px solid #2A2A4A;
    border-radius: 3px;
    background-color: #0D1117;
}

QCheckBox::indicator:hover {
    border: 1px solid #00BFFF;
}

QCheckBox::indicator:checked {
    background-color: #00BFFF;
    border: 1px solid #00BFFF;
    image: none;
}

QCheckBox::indicator:checked:hover {
    background-color: #33CCFF;
}

/* --- QComboBox --- */
QComboBox {
    background-color: #0D1117;
    color: #E0E0E0;
    border: 1px solid #2A2A4A;
    border-radius: 3px;
    padding: 4px 8px;
    font-family: "Segoe UI";
    font-size: 9pt;
    min-width: 60px;
}

QComboBox:focus {
    border: 1px solid #00BFFF;
}

QComboBox::drop-down {
    border: none;
    border-left: 1px solid #2A2A4A;
    width: 20px;
    background-color: #16213E;
    border-top-right-radius: 3px;
    border-bottom-right-radius: 3px;
}

QComboBox::down-arrow {
    image: none;
    border-left: 4px solid transparent;
    border-right: 4px solid transparent;
    border-top: 5px solid #E0E0E0;
    width: 0px;
    height: 0px;
}

QComboBox QAbstractItemView {
    background-color: #16213E;
    color: #E0E0E0;
    border: 1px solid #2A2A4A;
    border-radius: 4px;
    selection-background-color: #00BFFF;
    selection-color: #FFFFFF;
    outline: none;
}

/* --- QSlider --- */
QSlider::groove:horizontal {
    height: 4px;
    background-color: #0D1117;
    border-radius: 2px;
}

QSlider::handle:horizontal {
    width: 14px;
    height: 14px;
    background-color: #00BFFF;
    border-radius: 7px;
    margin: -5px 0;
}

QSlider::handle:horizontal:hover {
    background-color: #33CCFF;
}

QSlider::sub-page:horizontal {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #00BFFF, stop:1 #7B2FBE);
    border-radius: 2px;
}

QSlider::groove:vertical {
    width: 4px;
    background-color: #0D1117;
    border-radius: 2px;
}

QSlider::handle:vertical {
    width: 14px;
    height: 14px;
    background-color: #00BFFF;
    border-radius: 7px;
    margin: 0 -5px;
}

/* --- QLabel --- */
QLabel {
    color: #E0E0E0;
    background: transparent;
    font-family: "Segoe UI";
    font-size: 9pt;
}

/* --- QToolTip --- */
QToolTip {
    background-color: #0D1117;
    color: #E0E0E0;
    border: 1px solid #00BFFF;
    border-radius: 4px;
    padding: 4px 8px;
    font-family: "Segoe UI";
    font-size: 9pt;
}

/* --- QStatusBar --- */
QStatusBar {
    background-color: #16213E;
    color: #E0E0E0;
    border-top: 1px solid #2A2A4A;
    font-family: "Segoe UI";
    font-size: 9pt;
}

QStatusBar::item {
    border: none;
}

/* --- QScrollArea --- */
QScrollArea {
    background-color: #16213E;
    border: none;
}

QScrollArea > QWidget > QWidget {
    background-color: #16213E;
}

/* --- QListWidget / QListView --- */
QListWidget,
QListView {
    background-color: #16213E;
    color: #E0E0E0;
    border: 1px solid #2A2A4A;
    border-radius: 4px;
    alternate-background-color: #1A1A3E;
    outline: none;
}

QListWidget::item,
QListView::item {
    padding: 4px;
    border-radius: 2px;
}

QListWidget::item:selected,
QListView::item:selected {
    background-color: rgba(0, 191, 255, 100);
    color: #FFFFFF;
}

QListWidget::item:hover,
QListView::item:hover {
    background-color: rgba(0, 191, 255, 40);
}

/* --- QRadioButton --- */
QRadioButton {
    color: #E0E0E0;
    spacing: 6px;
    font-family: "Segoe UI";
    font-size: 9pt;
}

QRadioButton::indicator {
    width: 16px;
    height: 16px;
    border: 1px solid #2A2A4A;
    border-radius: 8px;
    background-color: #0D1117;
}

QRadioButton::indicator:hover {
    border: 1px solid #00BFFF;
}

QRadioButton::indicator:checked {
    background-color: #00BFFF;
    border: 1px solid #00BFFF;
}

/* --- QMessageBox --- */
QMessageBox {
    background-color: #1A1A2E;
    color: #E0E0E0;
}

QMessageBox QLabel {
    color: #E0E0E0;
}

QMessageBox QPushButton {
    min-width: 80px;
}

/* --- Focus Ring --- */
*:focus {
    outline: none;
}
"""


def create_application(argv: list[str] | None = None) -> QApplication:
    """
    Create and configure the Apex Game Engine QApplication.
    Applies the global dark theme stylesheet and sets branding.
    """
    if argv is None:
        argv = sys.argv

    app = QApplication(argv)
    app.setApplicationName("Apex Game Engine")
    app.setOrganizationName("Apex")
    app.setApplicationVersion("1.0.0")

    # Set application font
    font = QFont("Segoe UI", 9)
    app.setFont(font)

    # Load application icon — handle PyInstaller bundled mode
    if getattr(sys, 'frozen', False):
        base_path = os.path.dirname(sys.executable)
    else:
        base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    icon_path = os.path.join(base_path, "apex.ico")
    if os.path.exists(icon_path):
        app.setWindowIcon(QIcon(icon_path))

    # Apply the global stylesheet
    app.setStyleSheet(APEX_QSS)

    return app
