"""
Apex Game Engine - Pygame-Based 2D Renderer

Renders the scene to an off-screen pygame.Surface, then converts the
result to a QImage for embedding in a PyQt6 widget.

IMPORTANT: This renderer never calls ``pygame.display.set_mode()`` —
it works entirely with off-screen surfaces.
"""

from __future__ import annotations

import time
from collections import deque

import pygame
import numpy as np

try:
    from PyQt6.QtGui import QImage
except ImportError:
    QImage = None  # type: ignore[assignment,misc]

from engine.scene import Scene, MeshRenderer, SpriteRenderer


class Renderer2D:
    """Off-screen 2-D renderer powered by Pygame surfaces."""

    # Colour palette
    BG_COLOR = (26, 26, 46)        # #1A1A2E
    GRID_COLOR = (40, 40, 65)      # subtle grid lines
    AXIS_X_COLOR = (180, 60, 60)   # red-ish X axis
    AXIS_Y_COLOR = (60, 180, 60)   # green-ish Y axis

    def __init__(self, width: int = 800, height: int = 600):
        # Ensure pygame core is initialized (display not needed)
        if not pygame.get_init():
            pygame.init()

        self._width: int = max(width, 1)
        self._height: int = max(height, 1)
        self._surface: pygame.Surface = pygame.Surface(
            (self._width, self._height), pygame.SRCALPHA
        )

        # FPS tracking
        self._frame_times: deque[float] = deque(maxlen=60)
        self._fps: float = 0.0

    # ------------------------------------------------------------------
    # Resize
    # ------------------------------------------------------------------

    def resize(self, width: int, height: int) -> None:
        self._width = max(width, 1)
        self._height = max(height, 1)
        self._surface = pygame.Surface(
            (self._width, self._height), pygame.SRCALPHA
        )

    # ------------------------------------------------------------------
    # Coordinate mapping helpers
    # ------------------------------------------------------------------

    def _world_to_screen(self, wx: float, wy: float) -> tuple[int, int]:
        """Map world XY to screen pixels (origin at centre, Y-up)."""
        scale = 40  # pixels per world unit
        sx = int(self._width / 2 + wx * scale)
        sy = int(self._height / 2 - wy * scale)
        return sx, sy

    # ------------------------------------------------------------------
    # Render
    # ------------------------------------------------------------------

    def render(self, scene: Scene):
        """Render the scene and return a QImage."""
        t_start = time.perf_counter()

        self._surface.fill(self.BG_COLOR)
        self._draw_grid()

        all_objects = scene.all_game_objects() if hasattr(scene, "all_game_objects") else scene.game_objects
        for go in all_objects:
            sprite = go.get_component(SpriteRenderer)
            mesh = go.get_component(MeshRenderer)

            pos_x = go.transform.position[0]
            pos_y = go.transform.position[1]
            sx, sy = self._world_to_screen(pos_x, pos_y)

            if sprite is not None and sprite.enabled:
                self._draw_sprite(sprite, sx, sy)
            elif mesh is not None and mesh.enabled:
                self._draw_mesh_2d(mesh, sx, sy, go.transform.scale)

        # Convert surface → QImage
        img = self._surface_to_qimage()

        # FPS
        elapsed = time.perf_counter() - t_start
        self._frame_times.append(elapsed)
        if len(self._frame_times) > 1:
            avg = sum(self._frame_times) / len(self._frame_times)
            self._fps = 1.0 / avg if avg > 0 else 0.0

        return img

    # ------------------------------------------------------------------
    # Drawing helpers
    # ------------------------------------------------------------------

    def _draw_grid(self) -> None:
        """Draw a 2-D reference grid with axis lines."""
        cx, cy = self._width // 2, self._height // 2
        spacing = 40  # same as world→screen scale

        # Vertical lines
        x = cx % spacing
        while x < self._width:
            pygame.draw.line(self._surface, self.GRID_COLOR, (x, 0), (x, self._height))
            x += spacing

        # Horizontal lines
        y = cy % spacing
        while y < self._height:
            pygame.draw.line(self._surface, self.GRID_COLOR, (0, y), (self._width, y))
            y += spacing

        # Axis lines
        pygame.draw.line(self._surface, self.AXIS_X_COLOR, (0, cy), (self._width, cy), 2)
        pygame.draw.line(self._surface, self.AXIS_Y_COLOR, (cx, 0), (cx, self._height), 2)

    def _draw_sprite(self, sprite: SpriteRenderer, sx: int, sy: int) -> None:
        """Draw a SpriteRenderer as a coloured rectangle."""
        w = int(sprite.width * 40)
        h = int(sprite.height * 40)
        color = self._to_rgb(sprite.color)
        rect = pygame.Rect(sx - w // 2, sy - h // 2, w, h)
        pygame.draw.rect(self._surface, color, rect)
        pygame.draw.rect(self._surface, self._lighten(color), rect, 2)

    def _draw_mesh_2d(self, mesh: MeshRenderer, sx: int, sy: int, scale: list[float]) -> None:
        """Draw a MeshRenderer as a 2-D shape (rect for cube, circle for sphere)."""
        color = self._to_rgb(mesh.color)
        half_w = int(scale[0] * 20)
        half_h = int(scale[1] * 20)

        if mesh.mesh_type == "sphere":
            radius = max(half_w, half_h)
            pygame.draw.circle(self._surface, color, (sx, sy), radius)
            pygame.draw.circle(self._surface, self._lighten(color), (sx, sy), radius, 2)
        else:
            rect = pygame.Rect(sx - half_w, sy - half_h, half_w * 2, half_h * 2)
            pygame.draw.rect(self._surface, color, rect)
            pygame.draw.rect(self._surface, self._lighten(color), rect, 2)

    # ------------------------------------------------------------------
    # Colour helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _to_rgb(color: list[float]) -> tuple[int, int, int]:
        r = int(max(0, min(255, color[0] * 255)))
        g = int(max(0, min(255, color[1] * 255)))
        b = int(max(0, min(255, color[2] * 255)))
        return r, g, b

    @staticmethod
    def _lighten(color: tuple[int, int, int], amount: int = 40) -> tuple[int, int, int]:
        return (
            min(255, color[0] + amount),
            min(255, color[1] + amount),
            min(255, color[2] + amount),
        )

    # ------------------------------------------------------------------
    # Surface → QImage
    # ------------------------------------------------------------------

    def _surface_to_qimage(self):
        """Convert the current Pygame surface to a PyQt6 QImage."""
        if QImage is None:
            return None

        # Get raw pixel data as bytes (RGB format)
        raw = pygame.image.tostring(self._surface, "RGB")
        img = QImage(raw, self._width, self._height, self._width * 3, QImage.Format.Format_RGB888)
        return img.copy()  # copy so the data outlives the raw buffer

    # ------------------------------------------------------------------
    # FPS
    # ------------------------------------------------------------------

    def get_fps(self) -> float:
        return self._fps
