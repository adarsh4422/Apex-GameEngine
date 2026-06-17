"""
Apex Game Engine - Script Editor Dialog

A simple Python code editor with syntax highlighting for editing game scripts.
"""
from __future__ import annotations

import re

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QPushButton, QTextEdit,
    QWidget, QPlainTextEdit, QLabel
)
from PyQt6.QtCore import Qt, QRect, QSize
from PyQt6.QtGui import (
    QFont, QColor, QSyntaxHighlighter, QTextCharFormat,
    QPainter, QTextFormat, QPen
)


# ===================================================================
# Python Syntax Highlighter
# ===================================================================

class PythonHighlighter(QSyntaxHighlighter):
    """Simple Python syntax highlighter."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._rules = []

        # Keywords
        kw_fmt = QTextCharFormat()
        kw_fmt.setForeground(QColor("#00BFFF"))
        kw_fmt.setFontWeight(QFont.Weight.Bold)
        keywords = [
            'and', 'as', 'assert', 'async', 'await', 'break', 'class',
            'continue', 'def', 'del', 'elif', 'else', 'except', 'finally',
            'for', 'from', 'global', 'if', 'import', 'in', 'is', 'lambda',
            'nonlocal', 'not', 'or', 'pass', 'raise', 'return', 'try',
            'while', 'with', 'yield', 'True', 'False', 'None',
        ]
        for kw in keywords:
            self._rules.append((re.compile(rf'\b{kw}\b'), kw_fmt))

        # Built-in functions
        builtin_fmt = QTextCharFormat()
        builtin_fmt.setForeground(QColor("#DCDCAA"))
        builtins_list = [
            'print', 'range', 'len', 'int', 'float', 'str', 'list',
            'dict', 'tuple', 'set', 'bool', 'abs', 'max', 'min',
            'sum', 'enumerate', 'zip', 'map', 'filter', 'sorted',
            'type', 'isinstance', 'hasattr', 'getattr', 'setattr',
            'super', 'property', 'staticmethod', 'classmethod',
        ]
        for b in builtins_list:
            self._rules.append((re.compile(rf'\b{b}\b'), builtin_fmt))

        # self keyword
        self_fmt = QTextCharFormat()
        self_fmt.setForeground(QColor("#7B2FBE"))
        self_fmt.setFontItalic(True)
        self._rules.append((re.compile(r'\bself\b'), self_fmt))

        # Apex helpers (game API)
        api_fmt = QTextCharFormat()
        api_fmt.setForeground(QColor("#4EC9B0"))
        api_fmt.setFontWeight(QFont.Weight.Bold)
        for name in ['game_object', 'transform', 'scene', 'Time', 'Input', 'Debug', 'Vector3']:
            self._rules.append((re.compile(rf'\b{name}\b'), api_fmt))

        # Numbers
        num_fmt = QTextCharFormat()
        num_fmt.setForeground(QColor("#B5CEA8"))
        self._rules.append((re.compile(r'\b[0-9]+\.?[0-9]*\b'), num_fmt))

        # Strings (single and double quoted)
        str_fmt = QTextCharFormat()
        str_fmt.setForeground(QColor("#CE9178"))
        self._rules.append((re.compile(r'"[^"\\]*(\\.[^"\\]*)*"'), str_fmt))
        self._rules.append((re.compile(r"'[^'\\]*(\\.[^'\\]*)*'"), str_fmt))

        # Comments
        comment_fmt = QTextCharFormat()
        comment_fmt.setForeground(QColor("#6A9955"))
        comment_fmt.setFontItalic(True)
        self._rules.append((re.compile(r'#[^\n]*'), comment_fmt))

        # Decorators
        dec_fmt = QTextCharFormat()
        dec_fmt.setForeground(QColor("#DCDCAA"))
        self._rules.append((re.compile(r'@\w+'), dec_fmt))

    def highlightBlock(self, text: str):
        for pattern, fmt in self._rules:
            for match in pattern.finditer(text):
                start = match.start()
                length = match.end() - start
                self.setFormat(start, length, fmt)


# ===================================================================
# Line Number Area
# ===================================================================

class LineNumberArea(QWidget):
    """Line numbers gutter for the code editor."""

    def __init__(self, editor):
        super().__init__(editor)
        self._editor = editor

    def sizeHint(self) -> QSize:
        return QSize(self._editor.line_number_area_width(), 0)

    def paintEvent(self, event):
        self._editor.paint_line_numbers(event)


# ===================================================================
# Code Editor Widget
# ===================================================================

class CodeEditorWidget(QPlainTextEdit):
    """Plain text editor with line numbers and Python highlighting."""

    def __init__(self, parent=None):
        super().__init__(parent)

        # Font
        font = QFont("Consolas", 10)
        font.setFixedPitch(True)
        self.setFont(font)

        # Colors
        self.setStyleSheet("""
            QPlainTextEdit {
                background-color: #0D1117;
                color: #E0E0E0;
                border: 1px solid #2A2A4A;
                selection-background-color: #264F78;
            }
        """)

        # Tab width
        self.setTabStopDistance(self.fontMetrics().horizontalAdvance(' ') * 4)

        # Line numbers
        self._line_area = LineNumberArea(self)
        self.blockCountChanged.connect(self._update_line_area_width)
        self.updateRequest.connect(self._update_line_area)
        self._update_line_area_width()

        # Syntax highlighter
        self._highlighter = PythonHighlighter(self.document())

    def line_number_area_width(self) -> int:
        digits = max(1, len(str(self.blockCount())))
        return 10 + self.fontMetrics().horizontalAdvance('9') * digits

    def _update_line_area_width(self):
        self.setViewportMargins(self.line_number_area_width(), 0, 0, 0)

    def _update_line_area(self, rect, dy):
        if dy:
            self._line_area.scroll(0, dy)
        else:
            self._line_area.update(0, rect.y(), self._line_area.width(), rect.height())
        if rect.contains(self.viewport().rect()):
            self._update_line_area_width()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        cr = self.contentsRect()
        self._line_area.setGeometry(
            QRect(cr.left(), cr.top(), self.line_number_area_width(), cr.height())
        )

    def paint_line_numbers(self, event):
        painter = QPainter(self._line_area)
        painter.fillRect(event.rect(), QColor("#16213E"))

        block = self.firstVisibleBlock()
        block_number = block.blockNumber()
        top = int(self.blockBoundingGeometry(block).translated(self.contentOffset()).top())
        bottom = top + int(self.blockBoundingRect(block).height())

        while block.isValid() and top <= event.rect().bottom():
            if block.isVisible() and bottom >= event.rect().top():
                number = str(block_number + 1)
                painter.setPen(QColor("#606080"))
                painter.setFont(self.font())
                painter.drawText(
                    0, top,
                    self._line_area.width() - 5,
                    int(self.blockBoundingRect(block).height()),
                    Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
                    number
                )

            block = block.next()
            top = bottom
            bottom = top + int(self.blockBoundingRect(block).height())
            block_number += 1

        painter.end()


# ===================================================================
# Script Editor Dialog
# ===================================================================

class ScriptEditorDialog(QDialog):
    """Dialog for editing Python scripts with syntax highlighting."""

    def __init__(self, source: str = "", title: str = "Script Editor", parent=None):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setMinimumSize(700, 500)
        self.resize(800, 600)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)

        # Header
        header = QLabel("Python Script Editor")
        header.setStyleSheet("color: #00BFFF; font-size: 12pt; font-weight: bold; padding: 4px;")
        layout.addWidget(header)

        # Hint label
        hint = QLabel("Available API: game_object, transform, Time, Input, Debug, Vector3")
        hint.setStyleSheet("color: #7B2FBE; font-size: 9pt; padding: 2px 4px;")
        layout.addWidget(hint)

        # Code editor
        self._editor = CodeEditorWidget()
        self._editor.setPlainText(source)
        layout.addWidget(self._editor)

        # Buttons
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()

        cancel_btn = QPushButton("Cancel")
        cancel_btn.setFixedWidth(100)
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(cancel_btn)

        ok_btn = QPushButton("Save Script")
        ok_btn.setFixedWidth(120)
        ok_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #00BFFF, stop:1 #7B2FBE);
                color: white;
                font-weight: bold;
                border: none;
                border-radius: 4px;
                padding: 6px 16px;
            }
            QPushButton:hover { opacity: 0.9; }
        """)
        ok_btn.clicked.connect(self.accept)
        btn_layout.addWidget(ok_btn)

        layout.addLayout(btn_layout)

        self._result_source = source

    def get_source(self) -> str:
        """Return the edited script source."""
        return self._editor.toPlainText()

    def accept(self):
        self._result_source = self._editor.toPlainText()
        super().accept()

    @staticmethod
    def edit_script(source: str = "", title: str = "Script Editor", parent=None) -> str | None:
        """Show dialog and return edited source, or None if cancelled."""
        dialog = ScriptEditorDialog(source, title, parent)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            return dialog.get_source()
        return None
