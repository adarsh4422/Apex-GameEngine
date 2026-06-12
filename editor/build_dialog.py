"""
Apex Game Engine - Build Dialog
Build settings dialog with PyInstaller export, threaded build, and progress tracking.
"""
from __future__ import annotations

import os
import sys
import json
import shutil
import tempfile
import traceback

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QCheckBox, QProgressBar, QFileDialog,
    QGroupBox, QSizePolicy
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtGui import QFont


# --- Build Worker Thread ---

class BuildWorker(QThread):
    """
    Worker thread that runs the PyInstaller build process.
    Emits progress and result signals.
    """

    progress_update = pyqtSignal(int, str)  # (percentage, status_message)
    build_finished = pyqtSignal(bool, str)  # (success, message)

    def __init__(
        self,
        project_name: str,
        version: str,
        icon_path: str,
        output_folder: str,
        include_audio: bool,
        scene_json: str,
        project_root: str,
        parent=None
    ):
        super().__init__(parent)
        self._project_name = project_name
        self._version = version
        self._icon_path = icon_path
        self._output_folder = output_folder
        self._include_audio = include_audio
        self._scene_json = scene_json
        self._project_root = project_root

    def run(self):
        try:
            self.progress_update.emit(5, "Preparing build environment...")

            # Create a temp directory for build artifacts
            build_dir = tempfile.mkdtemp(prefix="apex_build_")

            # --- Step 1: Save the scene JSON ---
            self.progress_update.emit(10, "Saving scene data...")
            scenes_dir = os.path.join(self._project_root, "scenes")
            os.makedirs(scenes_dir, exist_ok=True)
            scene_file = os.path.join(scenes_dir, f"{self._project_name}.json")
            with open(scene_file, "w", encoding="utf-8") as f:
                f.write(self._scene_json)

            # --- Step 2: Generate game_entry.py ---
            self.progress_update.emit(20, "Generating entry point script...")
            entry_script = self._generate_entry_script(scene_file)
            entry_path = os.path.join(build_dir, "game_entry.py")
            with open(entry_path, "w", encoding="utf-8") as f:
                f.write(entry_script)

            # --- Step 3: Build PyInstaller args ---
            self.progress_update.emit(35, "Configuring PyInstaller...")
            args = [
                entry_path,
                "--onefile",
                "--windowed",
                f"--name={self._project_name}",
                f"--distpath={self._output_folder}",
                f"--workpath={os.path.join(build_dir, 'build')}",
                f"--specpath={build_dir}",
            ]

            if self._icon_path and os.path.isfile(self._icon_path):
                args.append(f"--icon={self._icon_path}")

            # Add data directories
            sep = ";" if sys.platform == "win32" else ":"

            assets_dir = os.path.join(self._project_root, "assets")
            if os.path.isdir(assets_dir):
                args.append(f"--add-data={assets_dir}{sep}assets")

            scenes_dir_abs = os.path.join(self._project_root, "scenes")
            if os.path.isdir(scenes_dir_abs):
                args.append(f"--add-data={scenes_dir_abs}{sep}scenes")

            # Add engine package
            engine_dir = os.path.join(self._project_root, "engine")
            if os.path.isdir(engine_dir):
                args.append(f"--add-data={engine_dir}{sep}engine")

            # --- Step 4: Run PyInstaller ---
            self.progress_update.emit(45, "Running PyInstaller build...")

            try:
                import PyInstaller.__main__
                PyInstaller.__main__.run(args)
            except ImportError:
                self.build_finished.emit(
                    False,
                    "PyInstaller is not installed. Install it with:\npip install pyinstaller"
                )
                return
            except SystemExit as e:
                # PyInstaller calls sys.exit on completion
                if e.code != 0:
                    self.build_finished.emit(False, f"PyInstaller exited with code {e.code}")
                    return

            self.progress_update.emit(90, "Finalizing build...")

            # --- Step 5: Verify output ---
            exe_name = f"{self._project_name}.exe" if sys.platform == "win32" else self._project_name
            exe_path = os.path.join(self._output_folder, exe_name)

            if os.path.isfile(exe_path):
                self.progress_update.emit(100, "Build successful!")
                self.build_finished.emit(True, self._output_folder)
            else:
                self.build_finished.emit(
                    False,
                    f"Build completed but executable not found at:\n{exe_path}"
                )

            # Cleanup temp dir
            try:
                shutil.rmtree(build_dir, ignore_errors=True)
            except Exception:
                pass

        except Exception as e:
            self.build_finished.emit(False, f"Build failed:\n{traceback.format_exc()}")

    def _generate_entry_script(self, scene_file: str) -> str:
        """Generate a standalone game entry point script."""
        return f'''"""
Auto-generated game entry point for: {self._project_name}
Version: {self._version}
Generated by Apex Game Engine Build System.
"""
import os
import sys
import json
import time

# Determine base path (works with PyInstaller --onefile)
if getattr(sys, 'frozen', False):
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Add engine to path
sys.path.insert(0, BASE_DIR)

def main():
    try:
        import pygame
    except ImportError:
        print("Error: pygame is required to run this game.")
        sys.exit(1)

    pygame.init()
    pygame.mixer.init()

    # Load scene
    scene_path = os.path.join(BASE_DIR, "scenes", "{os.path.basename(scene_file)}")
    if not os.path.exists(scene_path):
        # Try relative path
        scene_path = "{scene_file.replace(chr(92), '/')}"

    scene_data = None
    if os.path.exists(scene_path):
        with open(scene_path, "r", encoding="utf-8") as f:
            scene_data = f.read()

    # Set up display
    screen_width, screen_height = 1280, 720
    screen = pygame.display.set_mode((screen_width, screen_height))
    pygame.display.set_caption("{self._project_name}")

    # Try to load engine and scene
    try:
        from engine.scene import Scene
        from engine.renderer_3d import Renderer3D
        from engine.camera import OrbitCamera
        from engine.game_loop import GameLoop
        from engine.audio import AudioManager

        AudioManager.init()

        if scene_data:
            scene = Scene.deserialize(scene_data)
        else:
            scene = Scene(name="{self._project_name}")

        renderer = Renderer3D(screen_width, screen_height)
        camera = OrbitCamera()
        game_loop = GameLoop(scene)
        game_loop.start()

        clock = pygame.time.Clock()
        running = True

        while running:
            dt = clock.tick(60) / 1000.0

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False

            game_loop.update(dt)

            # Render
            image = renderer.render(scene, camera)
            if image:
                # Convert QImage to pygame surface
                width = image.width()
                height = image.height()
                ptr = image.bits()
                if ptr is not None:
                    ptr.setsize(height * width * 4)
                    surf = pygame.image.fromstring(bytes(ptr), (width, height), "RGBA")
                    screen.blit(pygame.transform.scale(surf, (screen_width, screen_height)), (0, 0))

            pygame.display.flip()

        game_loop.stop()
        renderer.cleanup()
        AudioManager.cleanup()

    except ImportError as e:
        # Fallback: simple pygame window with error message
        font = pygame.font.SysFont("Arial", 24)
        clock = pygame.time.Clock()
        running = True

        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    running = False

            screen.fill((26, 26, 46))
            text = font.render(f"Engine module error: {{e}}", True, (224, 224, 224))
            rect = text.get_rect(center=(screen_width // 2, screen_height // 2))
            screen.blit(text, rect)
            pygame.display.flip()
            clock.tick(30)

    pygame.quit()
    sys.exit(0)


if __name__ == "__main__":
    main()
'''


class BuildDialog(QDialog):
    """
    Build settings dialog for exporting the game as a standalone executable
    using PyInstaller. Runs the build in a background thread with progress tracking.
    """

    def __init__(self, scene=None, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Build Settings")
        self.setFixedSize(500, 400)
        self.setModal(True)

        self._scene = scene
        self._worker: BuildWorker | None = None

        # Project root
        self._project_root = os.path.dirname(
            os.path.dirname(os.path.abspath(__file__))
        )

        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(12)
        layout.setContentsMargins(20, 20, 20, 20)

        # Title
        title = QLabel("Build Settings")
        title.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        title.setStyleSheet("color: #00BFFF;")
        layout.addWidget(title)

        # --- Settings Group ---
        settings_group = QGroupBox("Configuration")
        settings_layout = QVBoxLayout(settings_group)
        settings_layout.setSpacing(8)

        # Project Name
        name_row = QHBoxLayout()
        name_label = QLabel("Project Name")
        name_label.setFixedWidth(110)
        self._name_edit = QLineEdit()
        self._name_edit.setPlaceholderText("My Game")
        if self._scene:
            self._name_edit.setText(self._scene.name or "MyGame")
        else:
            self._name_edit.setText("MyGame")
        name_row.addWidget(name_label)
        name_row.addWidget(self._name_edit)
        settings_layout.addLayout(name_row)

        # Version
        version_row = QHBoxLayout()
        version_label = QLabel("Version")
        version_label.setFixedWidth(110)
        self._version_edit = QLineEdit("1.0.0")
        version_row.addWidget(version_label)
        version_row.addWidget(self._version_edit)
        settings_layout.addLayout(version_row)

        # Icon Path
        icon_row = QHBoxLayout()
        icon_label = QLabel("Icon Path")
        icon_label.setFixedWidth(110)
        self._icon_edit = QLineEdit()
        self._icon_edit.setPlaceholderText("Optional .ico file")
        icon_browse = QPushButton("Browse")
        icon_browse.setFixedWidth(70)
        icon_browse.clicked.connect(self._browse_icon)
        icon_row.addWidget(icon_label)
        icon_row.addWidget(self._icon_edit)
        icon_row.addWidget(icon_browse)
        settings_layout.addLayout(icon_row)

        # Output Folder
        output_row = QHBoxLayout()
        output_label = QLabel("Output Folder")
        output_label.setFixedWidth(110)
        self._output_edit = QLineEdit()
        default_output = os.path.join(self._project_root, "build")
        self._output_edit.setText(default_output)
        output_browse = QPushButton("Browse")
        output_browse.setFixedWidth(70)
        output_browse.clicked.connect(self._browse_output)
        output_row.addWidget(output_label)
        output_row.addWidget(self._output_edit)
        output_row.addWidget(output_browse)
        settings_layout.addLayout(output_row)

        # Include Audio
        self._audio_check = QCheckBox("Include Audio Assets")
        self._audio_check.setChecked(True)
        settings_layout.addWidget(self._audio_check)

        layout.addWidget(settings_group)

        # --- Build Button ---
        self._build_btn = QPushButton("Build && Export")
        self._build_btn.setFixedHeight(36)
        self._build_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #00BFFF, stop:1 #7B2FBE);
                color: #FFFFFF;
                border: none;
                border-radius: 6px;
                font-weight: bold;
                font-size: 11pt;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #33CCFF, stop:1 #9B4FDE);
            }
            QPushButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #0099CC, stop:1 #5E1F99);
            }
            QPushButton:disabled {
                background-color: #2A2A4A;
                color: #666666;
            }
        """)
        self._build_btn.clicked.connect(self._do_build)
        layout.addWidget(self._build_btn)

        # --- Progress Bar (hidden initially) ---
        self._progress = QProgressBar()
        self._progress.setRange(0, 100)
        self._progress.setValue(0)
        self._progress.setVisible(False)
        layout.addWidget(self._progress)

        # --- Status Label ---
        self._status_label = QLabel("")
        self._status_label.setWordWrap(True)
        self._status_label.setStyleSheet("color: #999999; font-size: 8pt;")
        layout.addWidget(self._status_label)

        layout.addStretch()

    # --- Slots ---

    def _browse_icon(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Select Icon", "", "Icon Files (*.ico)"
        )
        if path:
            self._icon_edit.setText(path)

    def _browse_output(self):
        path = QFileDialog.getExistingDirectory(
            self, "Select Output Folder"
        )
        if path:
            self._output_edit.setText(path)

    def _do_build(self):
        """Start the build process in a background thread."""
        project_name = self._name_edit.text().strip() or "MyGame"
        version = self._version_edit.text().strip() or "1.0.0"
        icon_path = self._icon_edit.text().strip()
        output_folder = self._output_edit.text().strip()

        if not output_folder:
            self._status_label.setText("Please specify an output folder.")
            self._status_label.setStyleSheet("color: #FF4444; font-size: 8pt;")
            return

        # Ensure output folder exists
        os.makedirs(output_folder, exist_ok=True)

        # Get scene JSON
        scene_json = "{}"
        if self._scene:
            try:
                scene_json = self._scene.serialize()
            except Exception:
                scene_json = "{}"

        # Disable controls
        self._build_btn.setEnabled(False)
        self._progress.setVisible(True)
        self._progress.setValue(0)
        self._status_label.setText("Starting build...")
        self._status_label.setStyleSheet("color: #00BFFF; font-size: 8pt;")

        # Launch worker thread
        self._worker = BuildWorker(
            project_name=project_name,
            version=version,
            icon_path=icon_path,
            output_folder=output_folder,
            include_audio=self._audio_check.isChecked(),
            scene_json=scene_json,
            project_root=self._project_root,
            parent=self
        )
        self._worker.progress_update.connect(self._on_progress)
        self._worker.build_finished.connect(self._on_build_finished)
        self._worker.start()

    def _on_progress(self, percentage: int, status: str):
        """Handle progress updates from the build worker."""
        self._progress.setValue(percentage)
        self._status_label.setText(status)

    def _on_build_finished(self, success: bool, message: str):
        """Handle build completion."""
        self._build_btn.setEnabled(True)

        if success:
            self._progress.setValue(100)
            self._status_label.setText(f"✅ Build successful! Output: {message}")
            self._status_label.setStyleSheet("color: #52B788; font-size: 8pt;")

            # Open output folder
            try:
                os.startfile(message)
            except Exception:
                pass
        else:
            self._progress.setValue(0)
            self._status_label.setText(f"❌ {message}")
            self._status_label.setStyleSheet("color: #FF4444; font-size: 8pt;")

        self._worker = None

    def closeEvent(self, event):
        """Handle dialog close — warn if build is running."""
        if self._worker and self._worker.isRunning():
            self._status_label.setText("Build is still running... please wait.")
            self._status_label.setStyleSheet("color: #FFD700; font-size: 8pt;")
            event.ignore()
        else:
            event.accept()
