"""
Apex Game Engine - ModernGL 3D Renderer

Renders the scene to an off-screen FBO using ModernGL, then returns the
result as a QImage for embedding in a PyQt6 widget. Handles context
creation failure gracefully.
"""

from __future__ import annotations

import time
import traceback
from collections import deque

import numpy as np

try:
    from PyQt6.QtGui import QImage
except ImportError:
    QImage = None  # type: ignore[assignment,misc]

from engine.scene import Scene, MeshRenderer
from engine.camera import OrbitCamera
from engine.primitives import (
    get_cube_vertices,
    get_sphere_vertices,
    get_grid_vertices,
    MESH_VERTEX_SHADER,
    MESH_FRAGMENT_SHADER,
    GRID_VERTEX_SHADER,
    GRID_FRAGMENT_SHADER,
)


class Renderer3D:
    """Off-screen 3-D renderer powered by ModernGL."""

    def __init__(self, width: int = 800, height: int = 600):
        self._width = max(width, 1)
        self._height = max(height, 1)

        # FPS tracking
        self._frame_times: deque[float] = deque(maxlen=60)
        self._fps: float = 0.0

        # GL resources (set to None until successfully created)
        self._ctx = None
        self._fbo = None
        self._color_tex = None
        self._depth_tex = None
        self._mesh_prog = None
        self._grid_prog = None
        self._cube_vao = None
        self._sphere_vao = None
        self._grid_vao = None
        self._grid_vertex_count: int = 0
        self._cube_vertex_count: int = 0
        self._sphere_vertex_count: int = 0
        self._context_ok: bool = False
        self._error_message: str = ""

        self._init_context()

    # ------------------------------------------------------------------
    # Initialization
    # ------------------------------------------------------------------

    def _init_context(self) -> None:
        """Create the ModernGL standalone context and all GPU resources."""
        try:
            import moderngl

            self._ctx = moderngl.create_standalone_context(backend="egl" if _is_linux() else None)
            self._ctx.enable(moderngl.DEPTH_TEST)
            self._ctx.enable(moderngl.BLEND)
            self._ctx.blend_func = (
                moderngl.SRC_ALPHA,
                moderngl.ONE_MINUS_SRC_ALPHA,
            )

            self._create_fbo()
            self._create_shaders()
            self._create_vaos()
            self._context_ok = True
        except Exception as exc:
            self._context_ok = False
            self._error_message = f"ModernGL init failed: {exc}\n{traceback.format_exc()}"

    def _create_fbo(self) -> None:
        """Create (or recreate) the framebuffer at the current resolution."""
        ctx = self._ctx
        if self._color_tex:
            self._color_tex.release()
        if self._depth_tex:
            self._depth_tex.release()
        if self._fbo:
            self._fbo.release()

        self._color_tex = ctx.texture((self._width, self._height), 3)
        self._depth_tex = ctx.depth_texture((self._width, self._height))
        self._fbo = ctx.framebuffer(
            color_attachments=[self._color_tex],
            depth_attachment=self._depth_tex,
        )

    def _create_shaders(self) -> None:
        ctx = self._ctx
        self._mesh_prog = ctx.program(
            vertex_shader=MESH_VERTEX_SHADER,
            fragment_shader=MESH_FRAGMENT_SHADER,
        )
        self._grid_prog = ctx.program(
            vertex_shader=GRID_VERTEX_SHADER,
            fragment_shader=GRID_FRAGMENT_SHADER,
        )

    def _create_vaos(self) -> None:
        ctx = self._ctx

        # Cube
        cube_data = get_cube_vertices()
        self._cube_vertex_count = cube_data.shape[0]
        cube_buf = ctx.buffer(cube_data.tobytes())
        self._cube_vao = ctx.vertex_array(
            self._mesh_prog,
            [(cube_buf, "3f 3f", "in_position", "in_normal")],
        )

        # Sphere
        sphere_data = get_sphere_vertices()
        self._sphere_vertex_count = sphere_data.shape[0]
        sphere_buf = ctx.buffer(sphere_data.tobytes())
        self._sphere_vao = ctx.vertex_array(
            self._mesh_prog,
            [(sphere_buf, "3f 3f", "in_position", "in_normal")],
        )

        # Grid
        grid_data = get_grid_vertices()
        self._grid_vertex_count = grid_data.shape[0]
        grid_buf = ctx.buffer(grid_data.tobytes())
        self._grid_vao = ctx.vertex_array(
            self._grid_prog,
            [(grid_buf, "3f", "in_position")],
        )

    # ------------------------------------------------------------------
    # Resize
    # ------------------------------------------------------------------

    def resize(self, width: int, height: int) -> None:
        self._width = max(width, 1)
        self._height = max(height, 1)
        if self._context_ok:
            self._create_fbo()

    # ------------------------------------------------------------------
    # Render
    # ------------------------------------------------------------------

    def render(self, scene: Scene, camera: OrbitCamera):
        """Render the scene and return a QImage (Format_RGB888)."""
        t_start = time.perf_counter()

        if not self._context_ok or QImage is None:
            return self._fallback_image()

        view = camera.get_view_matrix()
        aspect = self._width / max(self._height, 1)
        proj = camera.get_projection_matrix(aspect)

        self._fbo.use()
        self._ctx.clear(
            red=0x1A / 255.0,
            green=0x1A / 255.0,
            blue=0x2E / 255.0,
            alpha=1.0,
        )

        # --- Grid ---
        self._grid_prog["view"].write(view.astype(np.float32).tobytes())
        self._grid_prog["projection"].write(proj.astype(np.float32).tobytes())
        self._grid_vao.render(mode=1, vertices=self._grid_vertex_count)  # LINES

        # --- Scene meshes ---
        light_dir = np.array([0.3, 1.0, 0.5], dtype=np.float32)
        light_dir /= np.linalg.norm(light_dir)

        self._mesh_prog["view"].write(view.astype(np.float32).tobytes())
        self._mesh_prog["projection"].write(proj.astype(np.float32).tobytes())
        self._mesh_prog["lightDir"].write(light_dir.tobytes())
        self._mesh_prog["lightColor"].write(np.array([1.0, 0.98, 0.92], dtype=np.float32).tobytes())
        self._mesh_prog["ambientColor"].write(np.array([0.18, 0.18, 0.22], dtype=np.float32).tobytes())

        all_objects = scene.all_game_objects() if hasattr(scene, "all_game_objects") else scene.game_objects
        for go in all_objects:
            mr = go.get_component(MeshRenderer)
            if mr is None or not mr.enabled:
                continue
            model = go.transform.get_model_matrix()
            color = np.array(mr.color[:3], dtype=np.float32)
            self._render_mesh(mr.mesh_type, model, color, view, proj)

        # --- Read pixels ---
        raw = self._fbo.read(components=3)
        img = QImage(raw, self._width, self._height, self._width * 3, QImage.Format.Format_RGB888)
        img = img.mirrored(False, True)  # flip vertically

        # FPS
        elapsed = time.perf_counter() - t_start
        self._frame_times.append(elapsed)
        if len(self._frame_times) > 1:
            avg = sum(self._frame_times) / len(self._frame_times)
            self._fps = 1.0 / avg if avg > 0 else 0.0

        return img.copy()

    def _render_mesh(
        self,
        mesh_type: str,
        model_matrix: np.ndarray,
        color: np.ndarray,
        view: np.ndarray,
        proj: np.ndarray,
    ) -> None:
        """Set uniforms and draw the requested mesh."""
        self._mesh_prog["model"].write(model_matrix.astype(np.float32).tobytes())
        self._mesh_prog["objectColor"].write(color.tobytes())

        if mesh_type == "sphere":
            self._sphere_vao.render(vertices=self._sphere_vertex_count)
        else:
            self._cube_vao.render(vertices=self._cube_vertex_count)

    # ------------------------------------------------------------------
    # Fallback
    # ------------------------------------------------------------------

    def _fallback_image(self):
        """Return a plain dark QImage when the GL context is unavailable."""
        if QImage is None:
            return None
        img = QImage(self._width, self._height, QImage.Format.Format_RGB888)
        img.fill(0x1A1A2E)
        return img

    # ------------------------------------------------------------------
    # FPS / Cleanup
    # ------------------------------------------------------------------

    def get_fps(self) -> float:
        return self._fps

    def cleanup(self) -> None:
        """Release all GPU resources."""
        if not self._context_ok:
            return
        for res in (
            self._cube_vao,
            self._sphere_vao,
            self._grid_vao,
            self._color_tex,
            self._depth_tex,
            self._fbo,
        ):
            if res is not None:
                res.release()
        if self._ctx is not None:
            self._ctx.release()
        self._context_ok = False


# ------------------------------------------------------------------
# Helpers
# ------------------------------------------------------------------

def _is_linux() -> bool:
    import sys
    return sys.platform.startswith("linux")
