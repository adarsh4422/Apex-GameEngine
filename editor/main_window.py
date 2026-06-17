"""
Apex Game Engine - Main Window
Primary editor window with menu bar, dock layout, and scene management.
"""
from __future__ import annotations

import os
import sys
import shutil

from PyQt6.QtWidgets import (
    QMainWindow, QMessageBox, QFileDialog, QSplitter, QDockWidget
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QAction, QIcon

from engine.scene import Scene, GameObject, MeshRenderer, SpriteRenderer
from engine.audio import AudioManager

from editor.hierarchy_panel import HierarchyPanel
from editor.viewport_panel import ViewportPanel
from editor.inspector_panel import InspectorPanel
from editor.project_panel import ProjectPanel
from editor.console_panel import ConsolePanel
from editor.build_dialog import BuildDialog


class MainWindow(QMainWindow):
    """
    Main editor window with Unity-style layout:
    Hierarchy (left), Viewport (center), Inspector (right),
    Project + Console (bottom).
    """

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setWindowTitle("Apex Game Engine — Untitled Scene")
        self.setMinimumSize(1200, 800)

        # Determine project root — handle PyInstaller bundled mode
        if getattr(sys, 'frozen', False):
            self._project_root = os.path.dirname(sys.executable)
        else:
            self._project_root = os.path.dirname(
                os.path.dirname(os.path.abspath(__file__))
            )

        # Window icon
        icon_path = os.path.join(self._project_root, "apex.ico")
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))

        # Current scene
        self._scene = Scene(name="Untitled Scene")
        self._current_scene_path: str | None = None

        # Initialize audio
        try:
            self._audio_manager = AudioManager()
            self._audio_manager.init()
        except Exception:
            pass

        # --- Create Panels ---
        self._hierarchy = HierarchyPanel(self)
        self._viewport = ViewportPanel(self)
        self._inspector = InspectorPanel(self)
        self._project = ProjectPanel(self)
        self._console = ConsolePanel(self)

        # Set scene on panels
        self._hierarchy.set_scene(self._scene)
        self._viewport.set_scene(self._scene)

        # --- Layout ---
        self._setup_dock_layout()

        # --- Menu Bar ---
        self._setup_menus()

        # --- Signal Connections ---
        self._connect_signals()

        # --- Initial State ---
        self.showMaximized()
        self.log("Apex Game Engine initialized.", "info")
        self.log(f"Project root: {self._project_root}", "info")

        # --- Default Scene with Cube ---
        self._create_default_scene()

    # --- Layout Setup ---

    def _setup_dock_layout(self):
        """Configure the Unity-style dock layout."""
        # Central widget: Viewport
        self.setCentralWidget(self._viewport)

        # Left dock: Hierarchy
        self._hierarchy.setMinimumWidth(220)
        self.addDockWidget(Qt.DockWidgetArea.LeftDockWidgetArea, self._hierarchy)

        # Right dock: Inspector
        self._inspector.setMinimumWidth(280)
        self.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, self._inspector)

        # Bottom docks: Project and Console side by side
        self._project.setMinimumHeight(150)
        self._console.setMinimumHeight(150)

        self.addDockWidget(Qt.DockWidgetArea.BottomDockWidgetArea, self._project)
        self.addDockWidget(Qt.DockWidgetArea.BottomDockWidgetArea, self._console)

        # Tabify bottom panels (they'll appear as tabs, or split them)
        self.splitDockWidget(self._project, self._console, Qt.Orientation.Horizontal)

        # Set dock sizes (approximate — Qt may adjust)
        self.resizeDocks(
            [self._hierarchy, self._inspector],
            [250, 300],
            Qt.Orientation.Horizontal
        )
        self.resizeDocks(
            [self._project, self._console],
            [200, 200],
            Qt.Orientation.Vertical
        )

    # --- Menu Bar ---

    def _setup_menus(self):
        """Create the main menu bar with all menus and actions."""
        menubar = self.menuBar()

        # === File Menu ===
        file_menu = menubar.addMenu("File")

        new_scene = QAction("New Scene", self)
        new_scene.setShortcut("Ctrl+N")
        new_scene.triggered.connect(self.new_scene)
        file_menu.addAction(new_scene)

        open_scene = QAction("Open Scene...", self)
        open_scene.setShortcut("Ctrl+O")
        open_scene.triggered.connect(self._open_scene_dialog)
        file_menu.addAction(open_scene)

        save_scene = QAction("Save Scene", self)
        save_scene.setShortcut("Ctrl+S")
        save_scene.triggered.connect(lambda: self.save_scene())
        file_menu.addAction(save_scene)

        save_as = QAction("Save Scene As...", self)
        save_as.setShortcut("Ctrl+Shift+S")
        save_as.triggered.connect(self._save_scene_as_dialog)
        file_menu.addAction(save_as)

        file_menu.addSeparator()

        exit_action = QAction("Exit", self)
        exit_action.setShortcut("Alt+F4")
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)

        # === Edit Menu ===
        edit_menu = menubar.addMenu("Edit")

        undo = QAction("Undo", self)
        undo.setShortcut("Ctrl+Z")
        undo.setEnabled(False)
        edit_menu.addAction(undo)

        redo = QAction("Redo", self)
        redo.setShortcut("Ctrl+Y")
        redo.setEnabled(False)
        edit_menu.addAction(redo)

        edit_menu.addSeparator()

        prefs = QAction("Preferences", self)
        prefs.setEnabled(False)
        edit_menu.addAction(prefs)

        # === Assets Menu ===
        assets_menu = menubar.addMenu("Assets")

        import_asset = QAction("Import Asset...", self)
        import_asset.triggered.connect(self.import_asset)
        assets_menu.addAction(import_asset)

        # === GameObject Menu ===
        go_menu = menubar.addMenu("GameObject")

        create_empty = QAction("Create Empty", self)
        create_empty.triggered.connect(lambda: self.create_game_object("Empty"))
        go_menu.addAction(create_empty)

        create_cube = QAction("Create Cube", self)
        create_cube.triggered.connect(lambda: self.create_game_object("Cube", "cube"))
        go_menu.addAction(create_cube)

        create_sphere = QAction("Create Sphere", self)
        create_sphere.triggered.connect(lambda: self.create_game_object("Sphere", "sphere"))
        go_menu.addAction(create_sphere)

        create_sprite = QAction("Create Sprite", self)
        create_sprite.triggered.connect(lambda: self._create_sprite())
        go_menu.addAction(create_sprite)

        # === Build Menu ===
        build_menu = menubar.addMenu("Build")

        build_settings = QAction("Build Settings...", self)
        build_settings.triggered.connect(self._show_build_dialog)
        build_menu.addAction(build_settings)

        # === Help Menu ===
        help_menu = menubar.addMenu("Help")

        about = QAction("About Apex", self)
        about.triggered.connect(self._show_about)
        help_menu.addAction(about)

    # --- Signal Connections ---

    def _connect_signals(self):
        """Wire up all cross-panel signals."""
        # Hierarchy → Inspector
        self._hierarchy.object_selected.connect(self._on_object_selected)

        # Hierarchy scene changes → viewport refresh
        self._hierarchy.scene_changed.connect(self._on_scene_changed)

        # Inspector property changes → viewport refresh
        self._inspector.property_changed.connect(self._on_property_changed)

        # Project file double-click
        self._project.file_double_clicked.connect(self._on_file_double_clicked)

        # Viewport play/stop
        self._viewport.play_started.connect(
            lambda: self.log("Play mode started.", "info")
        )
        self._viewport.play_stopped.connect(
            lambda: self.log("Play mode stopped.", "info")
        )

    # --- Slot Handlers ---

    def _on_object_selected(self, go):
        """Handle hierarchy selection change."""
        self._inspector.set_game_object(go)

    def _on_scene_changed(self):
        """Handle scene graph changes."""
        self._viewport.refresh()

    def _on_property_changed(self):
        """Handle inspector property edits."""
        self._viewport.refresh()
        # Also update hierarchy in case name changed
        selected = self._hierarchy.get_selected_object()
        if selected:
            self._hierarchy.refresh(self._scene)

    def _on_file_double_clicked(self, path: str):
        """Handle file double-click in project panel."""
        if path.lower().endswith(".json"):
            self.load_scene(path)

    # --- Game Object Management ---

    def _create_default_scene(self):
        """Create a default scene with a Cube so the viewport isn't empty."""
        # Default Cube
        cube = GameObject(name="Cube")
        mesh = MeshRenderer()
        mesh.mesh_type = "cube"
        mesh.color = [0.5, 0.7, 1.0, 1.0]  # Light blue
        cube.add_component(mesh)
        self._scene.add_game_object(cube)

        self._hierarchy.refresh(self._scene)
        self._viewport.refresh()
        self.log("Default scene created with Cube.", "info")


    def create_game_object(self, name: str, mesh_type: str | None = None):
        """
        Create a new game object, optionally with a MeshRenderer.
        Adds to scene and updates hierarchy.
        """
        go = GameObject(name=name)

        if mesh_type:
            mesh = MeshRenderer()
            mesh.mesh_type = mesh_type
            mesh.color = [0.6, 0.6, 0.6, 1.0]
            go.add_component(mesh)

        self._scene.add_game_object(go)
        self._hierarchy.refresh(self._scene)
        self._viewport.refresh()
        self.log(f"Created {name}", "info")

    def _create_sprite(self):
        """Create a new sprite game object."""
        go = GameObject(name="Sprite")
        sprite = SpriteRenderer()
        sprite.sprite_path = ""
        sprite.color = [1.0, 1.0, 1.0, 1.0]
        sprite.width = 1.0
        sprite.height = 1.0
        go.add_component(sprite)
        self._scene.add_game_object(go)
        self._hierarchy.refresh(self._scene)
        self._viewport.refresh()
        self.log("Created Sprite", "info")

    def delete_selected_object(self):
        """Delete the currently selected game object."""
        self._hierarchy.remove_selected()
        self._inspector.set_game_object(None)
        self._viewport.refresh()

    # --- Scene Management ---

    def new_scene(self):
        """Create a new empty scene."""
        reply = QMessageBox.question(
            self, "New Scene",
            "Create a new scene? Unsaved changes will be lost.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        if reply != QMessageBox.StandardButton.Yes:
            return

        self._scene = Scene(name="Untitled Scene")
        self._current_scene_path = None
        self.setWindowTitle("Apex Game Engine — Untitled Scene")

        self._hierarchy.set_scene(self._scene)
        self._viewport.set_scene(self._scene)
        self._inspector.set_game_object(None)

        self.log("New scene created.", "info")

    def save_scene(self, path: str | None = None):
        """
        Save the current scene to a file.
        If no path given, uses current path or prompts.
        """
        if path is None:
            path = self._current_scene_path

        if path is None:
            self._save_scene_as_dialog()
            return

        try:
            json_str = self._scene.serialize()
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                f.write(json_str)

            self._current_scene_path = path
            scene_name = os.path.splitext(os.path.basename(path))[0]
            self.setWindowTitle(f"Apex Game Engine — {scene_name}")
            self.log(f"Scene saved: {path}", "info")
        except Exception as e:
            self.log(f"Failed to save scene: {e}", "error")
            QMessageBox.critical(self, "Save Error", f"Could not save scene:\n{e}")

    def load_scene(self, path: str):
        """Load a scene from a JSON file."""
        if not os.path.isfile(path):
            self.log(f"Scene file not found: {path}", "error")
            return

        try:
            with open(path, "r", encoding="utf-8") as f:
                json_str = f.read()

            self._scene = Scene.deserialize(json_str)
            self._current_scene_path = path

            scene_name = os.path.splitext(os.path.basename(path))[0]
            self.setWindowTitle(f"Apex Game Engine — {scene_name}")

            self._hierarchy.set_scene(self._scene)
            self._viewport.set_scene(self._scene)
            self._inspector.set_game_object(None)

            self.log(f"Scene loaded: {path}", "info")
        except Exception as e:
            self.log(f"Failed to load scene: {e}", "error")
            QMessageBox.critical(self, "Load Error", f"Could not load scene:\n{e}")

    def import_asset(self):
        """Import an asset file into the assets/ directory."""
        paths, _ = QFileDialog.getOpenFileNames(
            self, "Import Assets", "",
            "All Files (*);;Images (*.png *.jpg *.bmp);;Audio (*.wav *.mp3 *.ogg)"
        )
        if not paths:
            return

        assets_dir = os.path.join(self._project_root, "assets")
        os.makedirs(assets_dir, exist_ok=True)

        for src_path in paths:
            try:
                filename = os.path.basename(src_path)
                dst_path = os.path.join(assets_dir, filename)

                # Avoid overwriting
                if os.path.exists(dst_path):
                    base, ext = os.path.splitext(filename)
                    counter = 1
                    while os.path.exists(dst_path):
                        dst_path = os.path.join(assets_dir, f"{base}_{counter}{ext}")
                        counter += 1

                shutil.copy2(src_path, dst_path)
                self.log(f"Imported: {filename}", "info")
            except Exception as e:
                self.log(f"Failed to import {os.path.basename(src_path)}: {e}", "error")

        # Refresh project panel
        self._project.refresh()

    # --- Dialog Handlers ---

    def _open_scene_dialog(self):
        """Show file dialog to open a scene."""
        scenes_dir = os.path.join(self._project_root, "scenes")
        os.makedirs(scenes_dir, exist_ok=True)

        path, _ = QFileDialog.getOpenFileName(
            self, "Open Scene", scenes_dir,
            "Scene Files (*.json);;All Files (*)"
        )
        if path:
            self.load_scene(path)

    def _save_scene_as_dialog(self):
        """Show file dialog to save scene as new file."""
        scenes_dir = os.path.join(self._project_root, "scenes")
        os.makedirs(scenes_dir, exist_ok=True)

        path, _ = QFileDialog.getSaveFileName(
            self, "Save Scene As", scenes_dir,
            "Scene Files (*.json)"
        )
        if path:
            if not path.endswith(".json"):
                path += ".json"
            self.save_scene(path)

    def _show_build_dialog(self):
        """Open the build settings dialog."""
        dialog = BuildDialog(scene=self._scene, parent=self)
        dialog.exec()

    def _show_about(self):
        """Show the About dialog."""
        QMessageBox.about(
            self,
            "About Apex Game Engine",
            "<h2 style='color:#00BFFF;'>Apex Game Engine</h2>"
            "<p><b>Version 1.0</b></p>"
            "<p>A lightweight, professional game engine built with<br>"
            "Python, PyQt6, ModernGL, and Pygame.</p>"
            "<p style='color:#7B2FBE;'>Create • Build • Deploy</p>"
            "<hr>"
            "<p style='color:#666666;'>© 2026 Apex Game Engine</p>"
        )

    # --- Logging ---

    def log(self, message: str, level: str = "info"):
        """Send a log message to the console panel."""
        self._console.log(message, level)

    # --- Cleanup ---

    def closeEvent(self, event):
        """Handle window close — cleanup resources."""
        try:
            if hasattr(self, '_audio_manager'):
                self._audio_manager.cleanup()
        except Exception:
            pass
        event.accept()
