"""
Apex Game Engine - Orbit Camera

3-D orbit camera that supports orbit, pan, and zoom operations.
Computes view and perspective projection matrices using numpy — no
external linear-algebra library (GLM, pyrr, etc.) required.
"""
from __future__ import annotations

import math
import numpy as np


class OrbitCamera:
    """Camera that orbits around a target point in 3-D space."""

    def __init__(
        self,
        target: np.ndarray | None = None,
        distance: float = 10.0,
        yaw: float = -45.0,
        pitch: float = 30.0,
        fov: float = 60.0,
        near: float = 0.1,
        far: float = 1000.0,
    ):
        self.target: np.ndarray = (
            np.array(target, dtype=np.float64)
            if target is not None
            else np.array([0.0, 0.0, 0.0], dtype=np.float64)
        )
        self.distance: float = distance
        self.yaw: float = yaw
        self.pitch: float = pitch
        self.fov: float = fov
        self.near: float = near
        self.far: float = far

    # ------------------------------------------------------------------
    # Eye position from spherical coordinates
    # ------------------------------------------------------------------

    def get_eye_position(self) -> np.ndarray:
        """Compute the camera's world-space position from yaw/pitch/distance."""
        yaw_rad = math.radians(self.yaw)
        pitch_rad = math.radians(self.pitch)

        cos_pitch = math.cos(pitch_rad)
        eye = np.array([
            self.target[0] + self.distance * cos_pitch * math.cos(yaw_rad),
            self.target[1] + self.distance * math.sin(pitch_rad),
            self.target[2] + self.distance * cos_pitch * math.sin(yaw_rad),
        ], dtype=np.float64)
        return eye

    # ------------------------------------------------------------------
    # View matrix (look-at)
    # ------------------------------------------------------------------

    def get_view_matrix(self) -> np.ndarray:
        """Build a 4×4 look-at view matrix (right-handed)."""
        eye = self.get_eye_position()
        return self._look_at(eye, self.target, np.array([0.0, 1.0, 0.0]))

    @staticmethod
    def _look_at(eye: np.ndarray, target: np.ndarray, up: np.ndarray) -> np.ndarray:
        """Manual implementation of gluLookAt / glm::lookAt (RH)."""
        f = target - eye
        f = f / np.linalg.norm(f)  # forward

        s = np.cross(f, up)
        s = s / np.linalg.norm(s)  # right

        u = np.cross(s, f)  # true up

        m = np.eye(4, dtype=np.float32)
        m[0, 0] = s[0];  m[0, 1] = s[1];  m[0, 2] = s[2]
        m[1, 0] = u[0];  m[1, 1] = u[1];  m[1, 2] = u[2]
        m[2, 0] = -f[0]; m[2, 1] = -f[1]; m[2, 2] = -f[2]

        m[0, 3] = -np.dot(s, eye)
        m[1, 3] = -np.dot(u, eye)
        m[2, 3] = np.dot(f, eye)

        return m

    # ------------------------------------------------------------------
    # Projection matrix (perspective)
    # ------------------------------------------------------------------

    def get_projection_matrix(self, aspect: float) -> np.ndarray:
        """Build a 4×4 perspective projection matrix (right-handed, depth [0,1] clip)."""
        fov_rad = math.radians(self.fov)
        tan_half_fov = math.tan(fov_rad / 2.0)

        m = np.zeros((4, 4), dtype=np.float32)
        m[0, 0] = 1.0 / (aspect * tan_half_fov)
        m[1, 1] = 1.0 / tan_half_fov
        m[2, 2] = -(self.far + self.near) / (self.far - self.near)
        m[2, 3] = -(2.0 * self.far * self.near) / (self.far - self.near)
        m[3, 2] = -1.0
        return m

    # ------------------------------------------------------------------
    # Camera controls
    # ------------------------------------------------------------------

    def orbit(self, dx: float, dy: float) -> None:
        """Adjust yaw/pitch from mouse deltas. Pitch clamped to [-89, 89]."""
        self.yaw += dx * 0.3
        self.pitch -= dy * 0.3
        self.pitch = max(-89.0, min(89.0, self.pitch))

    def pan(self, dx: float, dy: float) -> None:
        """Move the target in camera-local right/up directions."""
        yaw_rad = math.radians(self.yaw)
        pitch_rad = math.radians(self.pitch)

        # Camera right vector (lies in the XZ plane)
        right = np.array([
            -math.sin(yaw_rad),
            0.0,
            math.cos(yaw_rad),
        ], dtype=np.float64)

        # Camera up vector (perpendicular to forward and right)
        forward = np.array([
            math.cos(pitch_rad) * math.cos(yaw_rad),
            math.sin(pitch_rad),
            math.cos(pitch_rad) * math.sin(yaw_rad),
        ], dtype=np.float64)
        up = np.cross(right, forward)
        up = up / np.linalg.norm(up)

        speed = self.distance * 0.002
        self.target += right * (-dx * speed) + up * (dy * speed)

    def zoom(self, delta: float) -> None:
        """Adjust distance from the target. Clamped to [0.5, 500]."""
        self.distance -= delta * self.distance * 0.1
        self.distance = max(0.5, min(500.0, self.distance))
