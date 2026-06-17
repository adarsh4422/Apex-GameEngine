"""
Apex Game Engine - Python Scripting System

Provides ScriptComponent for attaching Python scripts to GameObjects,
plus helper classes (Vector3, Time, Input, Debug) exposed to scripts.
"""
from __future__ import annotations

import os
import time as _time

import pygame
import pygame.key

from engine.scene import Component, COMPONENT_REGISTRY


# ===================================================================
# Vector3 helper for scripts
# ===================================================================

class Vector3:
    """Simple 3D vector for use in game scripts."""

    __slots__ = ('x', 'y', 'z')

    def __init__(self, x: float = 0.0, y: float = 0.0, z: float = 0.0):
        self.x = float(x)
        self.y = float(y)
        self.z = float(z)

    def __add__(self, other):
        if isinstance(other, Vector3):
            return Vector3(self.x + other.x, self.y + other.y, self.z + other.z)
        return NotImplemented

    def __sub__(self, other):
        if isinstance(other, Vector3):
            return Vector3(self.x - other.x, self.y - other.y, self.z - other.z)
        return NotImplemented

    def __mul__(self, scalar):
        if isinstance(scalar, (int, float)):
            return Vector3(self.x * scalar, self.y * scalar, self.z * scalar)
        return NotImplemented

    def __rmul__(self, scalar):
        return self.__mul__(scalar)

    def __neg__(self):
        return Vector3(-self.x, -self.y, -self.z)

    def __repr__(self):
        return f"Vector3({self.x:.3f}, {self.y:.3f}, {self.z:.3f})"

    @property
    def magnitude(self) -> float:
        return (self.x ** 2 + self.y ** 2 + self.z ** 2) ** 0.5

    @property
    def normalized(self) -> Vector3:
        m = self.magnitude
        if m < 1e-8:
            return Vector3(0, 0, 0)
        return Vector3(self.x / m, self.y / m, self.z / m)

    def to_list(self) -> list[float]:
        return [self.x, self.y, self.z]

    @staticmethod
    def from_list(lst: list[float]) -> Vector3:
        return Vector3(lst[0] if len(lst) > 0 else 0,
                       lst[1] if len(lst) > 1 else 0,
                       lst[2] if len(lst) > 2 else 0)


# ===================================================================
# TimeHelper - exposed as 'Time' in scripts
# ===================================================================

class TimeHelper:
    """Provides timing information to scripts."""

    def __init__(self):
        self.delta_time: float = 0.0
        self.time: float = 0.0
        self.frame_count: int = 0
        self._start_time: float = _time.time()

    def _update(self, dt: float):
        self.delta_time = dt
        self.time = _time.time() - self._start_time
        self.frame_count += 1


# ===================================================================
# InputHelper - exposed as 'Input' in scripts
# ===================================================================

# Key name -> pygame constant mapping
_KEY_MAP = {
    'a': pygame.K_a, 'b': pygame.K_b, 'c': pygame.K_c, 'd': pygame.K_d,
    'e': pygame.K_e, 'f': pygame.K_f, 'g': pygame.K_g, 'h': pygame.K_h,
    'i': pygame.K_i, 'j': pygame.K_j, 'k': pygame.K_k, 'l': pygame.K_l,
    'm': pygame.K_m, 'n': pygame.K_n, 'o': pygame.K_o, 'p': pygame.K_p,
    'q': pygame.K_q, 'r': pygame.K_r, 's': pygame.K_s, 't': pygame.K_t,
    'u': pygame.K_u, 'v': pygame.K_v, 'w': pygame.K_w, 'x': pygame.K_x,
    'y': pygame.K_y, 'z': pygame.K_z,
    '0': pygame.K_0, '1': pygame.K_1, '2': pygame.K_2, '3': pygame.K_3,
    '4': pygame.K_4, '5': pygame.K_5, '6': pygame.K_6, '7': pygame.K_7,
    '8': pygame.K_8, '9': pygame.K_9,
    'space': pygame.K_SPACE, 'enter': pygame.K_RETURN, 'escape': pygame.K_ESCAPE,
    'tab': pygame.K_TAB, 'backspace': pygame.K_BACKSPACE,
    'left': pygame.K_LEFT, 'right': pygame.K_RIGHT,
    'up': pygame.K_UP, 'down': pygame.K_DOWN,
    'lshift': pygame.K_LSHIFT, 'rshift': pygame.K_RSHIFT,
    'lctrl': pygame.K_LCTRL, 'rctrl': pygame.K_RCTRL,
    'lalt': pygame.K_LALT, 'ralt': pygame.K_RALT,
    'f1': pygame.K_F1, 'f2': pygame.K_F2, 'f3': pygame.K_F3,
    'f4': pygame.K_F4, 'f5': pygame.K_F5, 'f6': pygame.K_F6,
    'f7': pygame.K_F7, 'f8': pygame.K_F8, 'f9': pygame.K_F9,
    'f10': pygame.K_F10, 'f11': pygame.K_F11, 'f12': pygame.K_F12,
}


class InputHelper:
    """Provides input state to scripts."""

    def get_key(self, key_name: str) -> bool:
        """Check if a key is currently pressed. Use names like 'w', 'space', 'left'."""
        try:
            keys = pygame.key.get_pressed()
            pg_key = _KEY_MAP.get(key_name.lower())
            if pg_key is not None:
                return bool(keys[pg_key])
        except Exception:
            pass
        return False

    def get_mouse_position(self) -> tuple:
        """Get current mouse position (x, y)."""
        try:
            return pygame.mouse.get_pos()
        except Exception:
            return (0, 0)

    def get_mouse_button(self, button: int) -> bool:
        """Check if a mouse button is pressed (1=left, 2=middle, 3=right)."""
        try:
            return bool(pygame.mouse.get_pressed()[button - 1])
        except Exception:
            return False


# ===================================================================
# DebugHelper - exposed as 'Debug' in scripts
# ===================================================================

class DebugHelper:
    """Provides logging to scripts, routable to the editor console."""

    _log_callback = None  # Set by editor to route to console panel

    def log(self, message: str):
        text = f"[Script] {message}"
        if DebugHelper._log_callback:
            DebugHelper._log_callback(text, "info")
        else:
            print(text)

    def warn(self, message: str):
        text = f"[Script WARNING] {message}"
        if DebugHelper._log_callback:
            DebugHelper._log_callback(text, "warning")
        else:
            print(text)

    def error(self, message: str):
        text = f"[Script ERROR] {message}"
        if DebugHelper._log_callback:
            DebugHelper._log_callback(text, "error")
        else:
            print(text)


# ===================================================================
# ScriptComponent
# ===================================================================

class ScriptComponent(Component):
    """
    Component that holds and executes a Python script.
    Scripts can define start() and update() functions.
    """

    def __init__(self):
        super().__init__()
        self.script_path: str = ""
        self.script_source: str = ""
        self._compiled = None
        self._script_globals: dict = {}
        self._started: bool = False
        self._time_helper = TimeHelper()
        self._input_helper = InputHelper()
        self._debug_helper = DebugHelper()
        self._has_error: bool = False

    @property
    def component_type(self) -> str:
        return "ScriptComponent"

    def compile_script(self) -> bool:
        """Compile the script and execute it to define start/update functions."""
        source = ""
        script_name = "<inline_script>"

        try:
            if self.script_path and os.path.isfile(self.script_path):
                with open(self.script_path, "r", encoding="utf-8") as f:
                    source = f.read()
                script_name = os.path.basename(self.script_path)
            elif self.script_source:
                source = self.script_source
            else:
                return False

            self._compiled = compile(source, script_name, "exec")

            # Set up the globals namespace with helpers
            self._script_globals = {
                '__builtins__': __builtins__,
                'game_object': self.game_object,
                'transform': self.game_object.transform if self.game_object else None,
                'scene': None,
                'Time': self._time_helper,
                'Input': self._input_helper,
                'Debug': self._debug_helper,
                'Vector3': Vector3,
                'print': lambda *args: self._debug_helper.log(" ".join(str(a) for a in args)),
            }

            # Execute the script to define functions in the globals
            exec(self._compiled, self._script_globals)
            self._has_error = False
            return True

        except Exception as e:
            self._debug_helper.error(f"Compile error: {e}")
            self._has_error = True
            return False

    def start(self):
        """Call the script's start() function if defined."""
        if self._has_error:
            return
        start_fn = self._script_globals.get("start")
        if callable(start_fn):
            try:
                start_fn()
            except Exception as e:
                self._debug_helper.error(f"start() error: {e}")
                self._has_error = True

    def update(self, dt: float):
        """Call the script's update() function if defined."""
        if not self.enabled or self._has_error:
            return

        # Update helpers
        self._time_helper._update(dt)

        # Refresh references in case they changed
        if self.game_object:
            self._script_globals['game_object'] = self.game_object
            self._script_globals['transform'] = self.game_object.transform

        update_fn = self._script_globals.get("update")
        if callable(update_fn):
            try:
                update_fn()
            except Exception as e:
                self._debug_helper.error(f"update() error: {e}")
                self._has_error = True

    def serialize(self) -> dict:
        return {
            "component_type": self.component_type,
            "enabled": self.enabled,
            "script_path": self.script_path,
            "script_source": self.script_source,
        }

    @staticmethod
    def deserialize(data: dict) -> ScriptComponent:
        comp = ScriptComponent()
        comp.enabled = data.get("enabled", True)
        comp.script_path = data.get("script_path", "")
        comp.script_source = data.get("script_source", "")
        return comp


# Register in the component registry
COMPONENT_REGISTRY['ScriptComponent'] = ScriptComponent
