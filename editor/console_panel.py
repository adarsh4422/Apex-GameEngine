"""
Apex Game Engine - Console Panel
Timestamped, color-coded log output with filtering controls.
"""
from __future__ import annotations

from datetime import datetime

from PyQt6.QtWidgets import (
    QDockWidget, QVBoxLayout, QHBoxLayout, QWidget,
    QPushButton, QTextEdit, QSizePolicy
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QTextCursor


class ConsolePanel(QDockWidget):
    """
    Console output panel with timestamped, color-coded messages
    and filter toggles for Info, Warning, and Error levels.
    """

    def __init__(self, parent=None):
        super().__init__("Console", parent)
        self.setObjectName("ConsoleDock")
        self.setAllowedAreas(
            Qt.DockWidgetArea.BottomDockWidgetArea |
            Qt.DockWidgetArea.TopDockWidgetArea |
            Qt.DockWidgetArea.LeftDockWidgetArea |
            Qt.DockWidgetArea.RightDockWidgetArea
        )

        # Message storage
        self._messages: list[dict] = []  # {"timestamp": str, "text": str, "level": str}

        # Filter state
        self._show_info = True
        self._show_warning = True
        self._show_error = True

        # Container
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # --- Toolbar ---
        toolbar = QWidget()
        toolbar.setFixedHeight(32)
        toolbar.setStyleSheet("background-color: #16213E; border-bottom: 1px solid #2A2A4A;")
        toolbar_layout = QHBoxLayout(toolbar)
        toolbar_layout.setContentsMargins(6, 2, 6, 2)
        toolbar_layout.setSpacing(4)

        # Clear button
        clear_btn = QPushButton("Clear")
        clear_btn.setFixedWidth(60)
        clear_btn.setStyleSheet("""
            QPushButton {
                background-color: #1A1A2E; color: #E0E0E0;
                border: 1px solid #2A2A4A; border-radius: 3px;
                padding: 2px 8px; font-size: 8pt;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #00BFFF, stop:1 #7B2FBE);
                color: #FFFFFF; border: 1px solid #00BFFF;
            }
        """)
        clear_btn.clicked.connect(self.clear)
        toolbar_layout.addWidget(clear_btn)

        toolbar_layout.addStretch()

        # Filter toggles
        self._info_btn = self._create_filter_button("ℹ️ Info", "#E0E0E0", True)
        self._info_btn.clicked.connect(self._toggle_info)
        toolbar_layout.addWidget(self._info_btn)

        self._warn_btn = self._create_filter_button("⚠️ Warn", "#FFD700", True)
        self._warn_btn.clicked.connect(self._toggle_warning)
        toolbar_layout.addWidget(self._warn_btn)

        self._error_btn = self._create_filter_button("❌ Error", "#FF4444", True)
        self._error_btn.clicked.connect(self._toggle_error)
        toolbar_layout.addWidget(self._error_btn)

        layout.addWidget(toolbar)

        # --- Text Output ---
        self._output = QTextEdit()
        self._output.setReadOnly(True)
        self._output.setFont(QFont("Consolas", 9))
        self._output.setStyleSheet("""
            QTextEdit {
                background-color: #0D1117;
                color: #E0E0E0;
                border: none;
                padding: 4px;
                font-family: "Consolas";
                font-size: 9pt;
            }
        """)
        layout.addWidget(self._output)

        self.setWidget(container)

    # --- Public API ---

    def log(self, message: str, level: str = "info"):
        """
        Log a message to the console.
        
        Args:
            message: The message text.
            level: One of 'info', 'warning', or 'error'.
        """
        timestamp = datetime.now().strftime("[%H:%M:%S]")

        self._messages.append({
            "timestamp": timestamp,
            "text": message,
            "level": level.lower(),
        })

        # Only render if the level is currently visible
        if self._is_level_visible(level.lower()):
            self._append_html(timestamp, message, level.lower())

    def clear(self):
        """Clear all console output."""
        self._messages.clear()
        self._output.clear()

    # --- Internals ---

    def _create_filter_button(self, text: str, color: str, checked: bool) -> QPushButton:
        """Create a toggle filter button."""
        btn = QPushButton(text)
        btn.setCheckable(True)
        btn.setChecked(checked)
        btn.setFixedHeight(24)
        btn.setStyleSheet(f"""
            QPushButton {{
                background-color: #1A1A2E; color: {color};
                border: 1px solid #2A2A4A; border-radius: 3px;
                padding: 2px 8px; font-size: 8pt;
            }}
            QPushButton:checked {{
                background-color: #16213E; color: {color};
                border: 1px solid {color};
            }}
            QPushButton:hover {{
                border: 1px solid {color};
            }}
        """)
        return btn

    def _toggle_info(self):
        self._show_info = self._info_btn.isChecked()
        self._rerender()

    def _toggle_warning(self):
        self._show_warning = self._warn_btn.isChecked()
        self._rerender()

    def _toggle_error(self):
        self._show_error = self._error_btn.isChecked()
        self._rerender()

    def _is_level_visible(self, level: str) -> bool:
        """Check if a given level should be displayed."""
        if level == "info":
            return self._show_info
        elif level == "warning":
            return self._show_warning
        elif level == "error":
            return self._show_error
        return True

    def _get_color(self, level: str) -> str:
        """Get the display color for a log level."""
        colors = {
            "info": "#E0E0E0",
            "warning": "#FFD700",
            "error": "#FF4444",
        }
        return colors.get(level, "#E0E0E0")

    def _get_level_prefix(self, level: str) -> str:
        """Get the prefix icon for a log level."""
        prefixes = {
            "info": "ℹ",
            "warning": "⚠",
            "error": "✖",
        }
        return prefixes.get(level, "•")

    def _append_html(self, timestamp: str, message: str, level: str):
        """Append a formatted HTML message to the output."""
        color = self._get_color(level)
        prefix = self._get_level_prefix(level)

        # Escape HTML in message
        escaped_msg = (
            message
            .replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
        )

        html = (
            f'<span style="color:#666666;">{timestamp}</span> '
            f'<span style="color:{color};">{prefix} {escaped_msg}</span>'
        )
        self._output.append(html)

        # Auto-scroll to bottom
        cursor = self._output.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.End)
        self._output.setTextCursor(cursor)

    def _rerender(self):
        """Re-render all visible messages based on current filter state."""
        self._output.clear()
        for msg in self._messages:
            if self._is_level_visible(msg["level"]):
                self._append_html(msg["timestamp"], msg["text"], msg["level"])
