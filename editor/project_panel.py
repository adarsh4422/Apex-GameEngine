"""
Apex Game Engine - Project Panel
File system browser for project assets, scenes, and resources.
"""
from __future__ import annotations

import os
import shutil

from PyQt6.QtWidgets import (
    QDockWidget, QVBoxLayout, QWidget, QTreeView, QMenu,
    QInputDialog, QMessageBox
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFileSystemModel, QAction


class ProjectPanel(QDockWidget):
    """
    Project file browser showing the project directory structure.
    Supports navigation, right-click context menu, and file double-click signals.
    """

    file_double_clicked = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__("Project", parent)
        self.setObjectName("ProjectDock")
        self.setAllowedAreas(
            Qt.DockWidgetArea.BottomDockWidgetArea |
            Qt.DockWidgetArea.TopDockWidgetArea |
            Qt.DockWidgetArea.LeftDockWidgetArea |
            Qt.DockWidgetArea.RightDockWidgetArea
        )

        # Determine project root
        self._project_root = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        )

        # Ensure required directories exist
        self._ensure_directories()

        # Container
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # File system model
        self._model = QFileSystemModel()
        self._model.setRootPath(self._project_root)
        self._model.setNameFilters([
            "*.py", "*.json", "*.png", "*.jpg", "*.bmp",
            "*.wav", "*.mp3", "*.ogg", "*.ico", "*.txt",
            "*.md", "*.cfg", "*.ini", "*.glsl", "*.vert", "*.frag"
        ])
        self._model.setNameFilterDisables(False)
        self._model.setReadOnly(False)

        # Tree view
        self._tree = QTreeView()
        self._tree.setModel(self._model)
        self._tree.setRootIndex(self._model.index(self._project_root))
        self._tree.setAnimated(True)
        self._tree.setIndentation(18)
        self._tree.setSortingEnabled(True)
        self._tree.sortByColumn(0, Qt.SortOrder.AscendingOrder)
        self._tree.setAlternatingRowColors(True)

        # Hide unnecessary columns (keep Name only, hide Size/Type/Date)
        self._tree.setColumnWidth(0, 250)
        self._tree.hideColumn(1)  # Size
        self._tree.hideColumn(2)  # Type
        self._tree.hideColumn(3)  # Date Modified

        # Signals
        self._tree.doubleClicked.connect(self._on_double_click)
        self._tree.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self._tree.customContextMenuRequested.connect(self._show_context_menu)

        layout.addWidget(self._tree)
        self.setWidget(container)

    def _ensure_directories(self):
        """Create required project directories if they don't exist."""
        dirs = [
            os.path.join(self._project_root, "projects"),
            os.path.join(self._project_root, "assets"),
            os.path.join(self._project_root, "scenes"),
        ]
        for d in dirs:
            os.makedirs(d, exist_ok=True)

    def refresh(self):
        """Refresh the file system view."""
        self._model.setRootPath("")
        self._model.setRootPath(self._project_root)
        self._tree.setRootIndex(self._model.index(self._project_root))

    def _on_double_click(self, index):
        """Handle double-click on a file."""
        path = self._model.filePath(index)
        if os.path.isfile(path):
            self.file_double_clicked.emit(path)

    def _show_context_menu(self, position):
        """Display right-click context menu."""
        menu = QMenu(self)

        # New Folder
        new_folder_action = QAction("New Folder", self)
        new_folder_action.triggered.connect(self._create_new_folder)
        menu.addAction(new_folder_action)

        menu.addSeparator()

        # Delete
        delete_action = QAction("Delete", self)
        delete_action.triggered.connect(self._delete_selected)
        index = self._tree.currentIndex()
        delete_action.setEnabled(index.isValid())
        menu.addAction(delete_action)

        menu.addSeparator()

        # Refresh
        refresh_action = QAction("Refresh", self)
        refresh_action.triggered.connect(self.refresh)
        menu.addAction(refresh_action)

        menu.exec(self._tree.viewport().mapToGlobal(position))

    def _create_new_folder(self):
        """Create a new folder in the selected directory."""
        index = self._tree.currentIndex()

        if index.isValid():
            path = self._model.filePath(index)
            if os.path.isfile(path):
                path = os.path.dirname(path)
        else:
            path = self._project_root

        name, ok = QInputDialog.getText(self, "New Folder", "Folder name:")
        if ok and name.strip():
            new_path = os.path.join(path, name.strip())
            try:
                os.makedirs(new_path, exist_ok=True)
                self.refresh()
            except OSError as e:
                QMessageBox.warning(self, "Error", f"Could not create folder:\n{e}")

    def _delete_selected(self):
        """Delete the selected file or folder."""
        index = self._tree.currentIndex()
        if not index.isValid():
            return

        path = self._model.filePath(index)
        name = os.path.basename(path)

        reply = QMessageBox.question(
            self, "Confirm Delete",
            f"Are you sure you want to delete '{name}'?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if reply != QMessageBox.StandardButton.Yes:
            return

        try:
            if os.path.isdir(path):
                shutil.rmtree(path)
            else:
                os.remove(path)
            self.refresh()
        except OSError as e:
            QMessageBox.warning(self, "Error", f"Could not delete:\n{e}")
