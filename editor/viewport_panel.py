"""
Apex Game Engine - Viewport Panel
3D/2D render viewport with orbit camera controls, play/stop, and FPS overlay.
"""
from __future__ import annotations

import time

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QToolBar, QSizePolicy
)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal, QSize
from PyQt6.QtGui import QPainter, QImage, QColor, QFont, QPen

from engine.camera import OrbitCamera
from engine.renderer_3d import Renderer3D
from engine.renderer_2d import Renderer2D
from engine.scene import Scene
from engine.game_loop import GameLoop


class RenderWidget(QWidget):
    """
    The actual rendering surface that displays scene output from Renderer3D/2D.
    Handles mouse events for camera orbit, pan, and zoom.
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(320, 240)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.setMouseTracking(True)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)

        self._scene: Scene | None = None
        self._camera = OrbitCamera()
        self._renderer_3d: Renderer3D | None = None
        self._renderer_2d: Renderer2D | None = None
        self._is_3d = True

        self._last_image: QImage | None = None
        self._fps = 0.0
        self._last_mouse_pos = None
        self._alt_held = False

        # Render timer (~60 FPS)
        self._render_timer = QTimer(self)
        self._render_timer.setInterval(16)
        self._render_timer.timeout.connect(self._do_render)

        # Game loop
        self._game_loop: GameLoop | None = None
        self._last_frame_time = time.time()

        # Initialize renderers (will resize on first resizeEvent)
        self._init_renderers(320, 240)

    def _init_renderers(self, w: int, h: int):
        """Initialize or reinitialize the 3D and 2D renderers."""
        try:
            if self._renderer_3d:
                self._renderer_3d.cleanup()
        except Exception:
            pass
        try:
            self._renderer_3d = Renderer3D(max(w, 1), max(h, 1))
        except Exception:
            self._renderer_3d = None

        try:
            self._renderer_2d = Renderer2D(max(w, 1), max(h, 1))
        except Exception:
            self._renderer_2d = None

    def set_scene(self, scene: Scene):
        """Set the scene to render."""
        self._scene = scene

    def set_3d_mode(self, is_3d: bool):
        """Toggle between 3D and 2D rendering mode."""
        self._is_3d = is_3d

    def start_rendering(self):
        """Start the render timer."""
        self._last_frame_time = time.time()
        self._render_timer.start()

    def stop_rendering(self):
        """Stop the render timer."""
        self._render_timer.stop()

    def start_game_loop(self):
        """Create and start the game loop."""
        if self._scene:
            self._scene.create_snapshot()
            self._game_loop = GameLoop(self._scene)
            self._game_loop.start()
            self._last_frame_time = time.time()

    def stop_game_loop(self):
        """Stop the game loop and restore the scene."""
        if self._game_loop:
            self._game_loop.stop()
            self._game_loop = None
        if self._scene:
            self._scene.restore_snapshot()

    @property
    def is_playing(self) -> bool:
        return self._game_loop is not None and self._game_loop.is_running

    # --- Rendering ---

    def _do_render(self):
        """Perform one render frame."""
        if self._scene is None:
            return

        now = time.time()
        dt = now - self._last_frame_time
        self._last_frame_time = now

        # Update game loop if playing
        if self._game_loop and self._game_loop.is_running:
            try:
                self._game_loop.update(dt)
            except Exception:
                pass

        # Render
        try:
            if self._is_3d and self._renderer_3d:
                w = self.width()
                h = self.height()
                aspect = w / max(h, 1)
                self._last_image = self._renderer_3d.render(self._scene, self._camera)
                self._fps = self._renderer_3d.get_fps()
            elif not self._is_3d and self._renderer_2d:
                self._last_image = self._renderer_2d.render(self._scene)
                self._fps = self._renderer_2d.get_fps()
        except Exception:
            self._last_image = None
            self._fps = 0.0

        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)

        w, h = self.width(), self.height()

        # Dark background
        painter.fillRect(0, 0, w, h, QColor("#0D0D1A"))

        # Draw rendered image
        if self._last_image and not self._last_image.isNull():
            scaled = self._last_image.scaled(
                w, h,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            x = (w - scaled.width()) // 2
            y = (h - scaled.height()) // 2
            painter.drawImage(x, y, scaled)
        else:
            # No image — draw placeholder grid
            painter.setPen(QPen(QColor(40, 40, 60), 1))
            step = 40
            for gx in range(0, w, step):
                painter.drawLine(gx, 0, gx, h)
            for gy in range(0, h, step):
                painter.drawLine(0, gy, w, gy)

            # Center text
            painter.setPen(QColor("#666666"))
            painter.setFont(QFont("Segoe UI", 12))
            painter.drawText(
                0, 0, w, h,
                Qt.AlignmentFlag.AlignCenter,
                "3D Viewport" if self._is_3d else "2D Viewport"
            )

        # FPS overlay
        self._draw_fps_overlay(painter, w)

        painter.end()

    def _draw_fps_overlay(self, painter: QPainter, w: int):
        """Draw FPS counter in top-right corner."""
        fps_text = f"FPS: {self._fps:.0f}"
        font = QFont("Consolas", 9)
        painter.setFont(font)

        fm = painter.fontMetrics()
        text_width = fm.horizontalAdvance(fps_text) + 12
        text_height = fm.height() + 6

        # Semi-transparent background
        bg_rect = (w - text_width - 8, 8, text_width, text_height)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(0, 0, 0, 160))
        painter.drawRoundedRect(*bg_rect, 4, 4)

        # Text
        painter.setPen(QColor("#00BFFF"))
        painter.drawText(
            bg_rect[0] + 6, 8 + fm.ascent() + 3,
            fps_text
        )

    # --- Mouse Events for Camera Control ---

    def mousePressEvent(self, event):
        self._last_mouse_pos = event.position()
        self._alt_held = event.modifiers() & Qt.KeyboardModifier.AltModifier
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self._last_mouse_pos is None:
            super().mouseMoveEvent(event)
            return

        pos = event.position()
        dx = pos.x() - self._last_mouse_pos.x()
        dy = pos.y() - self._last_mouse_pos.y()
        self._last_mouse_pos = pos

        alt = event.modifiers() & Qt.KeyboardModifier.AltModifier

        if alt and event.buttons() & Qt.MouseButton.LeftButton:
            self._camera.orbit(dx * 0.5, dy * 0.5)
        elif alt and event.buttons() & Qt.MouseButton.MiddleButton:
            self._camera.pan(dx * 0.01, -dy * 0.01)
        elif event.buttons() & Qt.MouseButton.MiddleButton:
            # Middle-drag without alt also pans
            self._camera.pan(dx * 0.01, -dy * 0.01)

        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        self._last_mouse_pos = None
        super().mouseReleaseEvent(event)

    def wheelEvent(self, event):
        delta = event.angleDelta().y()
        self._camera.zoom(delta * 0.01)
        super().wheelEvent(event)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        w = max(self.width(), 1)
        h = max(self.height(), 1)
        if self._renderer_3d:
            try:
                self._renderer_3d.resize(w, h)
            except Exception:
                pass
        if self._renderer_2d:
            try:
                self._renderer_2d.resize(w, h)
            except Exception:
                pass


class ViewportPanel(QWidget):
    """
    Central viewport widget with toolbar (Play/Stop, 2D/3D toggle)
    and embedded RenderWidget.
    """

    play_started = pyqtSignal()
    play_stopped = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # --- Toolbar ---
        toolbar = QToolBar("Viewport Toolbar")
        toolbar.setMovable(False)
        toolbar.setIconSize(QSize(16, 16))

        # Play button
        self._play_btn = QPushButton("▶ Play")
        self._play_btn.setFixedSize(80, 28)
        self._play_btn.setStyleSheet("""
            QPushButton {
                background-color: #1B4332;
                color: #52B788;
                border: 1px solid #2D6A4F;
                border-radius: 4px;
                font-weight: bold;
                font-size: 9pt;
            }
            QPushButton:hover {
                background-color: #2D6A4F;
                color: #95D5B2;
            }
            QPushButton:pressed {
                background-color: #1B4332;
            }
        """)
        self._play_btn.clicked.connect(self._on_play)
        toolbar.addWidget(self._play_btn)

        # Stop button
        self._stop_btn = QPushButton("■ Stop")
        self._stop_btn.setFixedSize(80, 28)
        self._stop_btn.setEnabled(False)
        self._stop_btn.setStyleSheet("""
            QPushButton {
                background-color: #4A1520;
                color: #FF6B6B;
                border: 1px solid #6B2030;
                border-radius: 4px;
                font-weight: bold;
                font-size: 9pt;
            }
            QPushButton:hover {
                background-color: #6B2030;
                color: #FF8B8B;
            }
            QPushButton:pressed {
                background-color: #4A1520;
            }
            QPushButton:disabled {
                background-color: #2A1015;
                color: #555555;
                border: 1px solid #3A1520;
            }
        """)
        self._stop_btn.clicked.connect(self._on_stop)
        toolbar.addWidget(self._stop_btn)

        toolbar.addSeparator()

        # 2D/3D Toggle
        self._mode_btn = QPushButton("3D")
        self._mode_btn.setCheckable(True)
        self._mode_btn.setChecked(False)
        self._mode_btn.setFixedSize(50, 28)
        self._mode_btn.setToolTip("Toggle 2D/3D view mode")
        self._mode_btn.clicked.connect(self._on_mode_toggle)
        toolbar.addWidget(self._mode_btn)

        layout.addWidget(toolbar)

        # --- Render Widget ---
        self._render_widget = RenderWidget(self)
        layout.addWidget(self._render_widget)

        # Start rendering
        self._render_widget.start_rendering()

    # --- Public API ---

    def set_scene(self, scene: Scene):
        """Set the scene to render in the viewport."""
        self._render_widget.set_scene(scene)

    def refresh(self):
        """Force a viewport refresh."""
        self._render_widget.update()

    # --- Slots ---

    def _on_play(self):
        """Start play mode."""
        self._render_widget.start_game_loop()
        self._play_btn.setEnabled(False)
        self._stop_btn.setEnabled(True)
        self.play_started.emit()

    def _on_stop(self):
        """Stop play mode."""
        self._render_widget.stop_game_loop()
        self._play_btn.setEnabled(True)
        self._stop_btn.setEnabled(False)
        self.play_stopped.emit()

    def _on_mode_toggle(self):
        """Toggle between 2D and 3D mode."""
        is_2d = self._mode_btn.isChecked()
        self._mode_btn.setText("2D" if is_2d else "3D")
        self._render_widget.set_3d_mode(not is_2d)

    def closeEvent(self, event):
        """Cleanup renderers on close."""
        self._render_widget.stop_rendering()
        if self._render_widget._renderer_3d:
            try:
                self._render_widget._renderer_3d.cleanup()
            except Exception:
                pass
        super().closeEvent(event)
