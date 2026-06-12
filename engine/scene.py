"""
Apex Game Engine - Core Scene Graph System

Provides the fundamental scene graph architecture including Transform, Component,
GameObject, and Scene classes. Supports full serialization/deserialization for
save/load and play-mode snapshot/restore.
"""
from __future__ import annotations

import json
import uuid
import math
import numpy as np


# ---------------------------------------------------------------------------
# Component Registry — maps component_type strings to their classes so that
# deserialization can reconstruct the correct Component subclass.
# ---------------------------------------------------------------------------
COMPONENT_REGISTRY: dict[str, type] = {}


# ---------------------------------------------------------------------------
# Transform
# ---------------------------------------------------------------------------
class Transform:
    """Represents position, rotation (Euler degrees), and scale in 3-D space."""

    def __init__(
        self,
        position: list[float] | None = None,
        rotation: list[float] | None = None,
        scale: list[float] | None = None,
    ):
        self.position: list[float] = list(position) if position else [0.0, 0.0, 0.0]
        self.rotation: list[float] = list(rotation) if rotation else [0.0, 0.0, 0.0]
        self.scale: list[float] = list(scale) if scale else [1.0, 1.0, 1.0]

    # -- Matrix helpers -------------------------------------------------------

    @staticmethod
    def _translation_matrix(tx: float, ty: float, tz: float) -> np.ndarray:
        m = np.eye(4, dtype=np.float32)
        m[0, 3] = tx
        m[1, 3] = ty
        m[2, 3] = tz
        return m

    @staticmethod
    def _scale_matrix(sx: float, sy: float, sz: float) -> np.ndarray:
        m = np.eye(4, dtype=np.float32)
        m[0, 0] = sx
        m[1, 1] = sy
        m[2, 2] = sz
        return m

    @staticmethod
    def _rotation_x(angle_deg: float) -> np.ndarray:
        r = math.radians(angle_deg)
        c, s = math.cos(r), math.sin(r)
        m = np.eye(4, dtype=np.float32)
        m[1, 1] = c;  m[1, 2] = -s
        m[2, 1] = s;  m[2, 2] = c
        return m

    @staticmethod
    def _rotation_y(angle_deg: float) -> np.ndarray:
        r = math.radians(angle_deg)
        c, s = math.cos(r), math.sin(r)
        m = np.eye(4, dtype=np.float32)
        m[0, 0] = c;  m[0, 2] = s
        m[2, 0] = -s; m[2, 2] = c
        return m

    @staticmethod
    def _rotation_z(angle_deg: float) -> np.ndarray:
        r = math.radians(angle_deg)
        c, s = math.cos(r), math.sin(r)
        m = np.eye(4, dtype=np.float32)
        m[0, 0] = c;  m[0, 1] = -s
        m[1, 0] = s;  m[1, 1] = c
        return m

    def get_model_matrix(self) -> np.ndarray:
        """Return a 4×4 model matrix: Translation * Rz * Ry * Rx * Scale."""
        t = self._translation_matrix(*self.position)
        rx = self._rotation_x(self.rotation[0])
        ry = self._rotation_y(self.rotation[1])
        rz = self._rotation_z(self.rotation[2])
        s = self._scale_matrix(*self.scale)
        return t @ rz @ ry @ rx @ s

    # -- Serialization --------------------------------------------------------

    def serialize(self) -> dict:
        return {
            "position": list(self.position),
            "rotation": list(self.rotation),
            "scale": list(self.scale),
        }

    @staticmethod
    def deserialize(data: dict) -> "Transform":
        return Transform(
            position=data.get("position", [0, 0, 0]),
            rotation=data.get("rotation", [0, 0, 0]),
            scale=data.get("scale", [1, 1, 1]),
        )


# ---------------------------------------------------------------------------
# Component (base)
# ---------------------------------------------------------------------------
class Component:
    """Base class for all components that can be attached to a GameObject."""

    def __init__(self):
        self.enabled: bool = True
        self.game_object: "GameObject | None" = None

    @property
    def component_type(self) -> str:
        return self.__class__.__name__

    def update(self, dt: float) -> None:
        """Called every frame while the game loop is running."""
        pass

    def serialize(self) -> dict:
        return {
            "component_type": self.component_type,
            "enabled": self.enabled,
        }

    @staticmethod
    def deserialize(data: dict) -> "Component":
        """Reconstruct a Component from *data* using the global registry."""
        comp_type = data.get("component_type", "Component")
        cls = COMPONENT_REGISTRY.get(comp_type)
        if cls is not None:
            return cls.deserialize(data)
        # Fallback: return a bare Component
        comp = Component()
        comp.enabled = data.get("enabled", True)
        return comp


# ---------------------------------------------------------------------------
# MeshRenderer
# ---------------------------------------------------------------------------
class MeshRenderer(Component):
    """Renders a primitive mesh (cube, sphere, grid) with a solid colour."""

    VALID_MESH_TYPES = ("cube", "sphere", "grid")

    def __init__(
        self,
        mesh_type: str = "cube",
        color: list[float] | None = None,
    ):
        super().__init__()
        self.mesh_type: str = mesh_type if mesh_type in self.VALID_MESH_TYPES else "cube"
        self.color: list[float] = list(color) if color else [0.7, 0.7, 0.7, 1.0]

    def serialize(self) -> dict:
        base = super().serialize()
        base.update({
            "mesh_type": self.mesh_type,
            "color": list(self.color),
        })
        return base

    @staticmethod
    def deserialize(data: dict) -> "MeshRenderer":
        mr = MeshRenderer(
            mesh_type=data.get("mesh_type", "cube"),
            color=data.get("color", [0.7, 0.7, 0.7, 1.0]),
        )
        mr.enabled = data.get("enabled", True)
        return mr


# ---------------------------------------------------------------------------
# SpriteRenderer
# ---------------------------------------------------------------------------
class SpriteRenderer(Component):
    """Renders a 2-D sprite from a texture file."""

    def __init__(
        self,
        sprite_path: str = "",
        color: list[float] | None = None,
        width: float = 1.0,
        height: float = 1.0,
    ):
        super().__init__()
        self.sprite_path: str = sprite_path
        self.color: list[float] = list(color) if color else [1.0, 1.0, 1.0, 1.0]
        self.width: float = width
        self.height: float = height

    def serialize(self) -> dict:
        base = super().serialize()
        base.update({
            "sprite_path": self.sprite_path,
            "color": list(self.color),
            "width": self.width,
            "height": self.height,
        })
        return base

    @staticmethod
    def deserialize(data: dict) -> "SpriteRenderer":
        sr = SpriteRenderer(
            sprite_path=data.get("sprite_path", ""),
            color=data.get("color", [1.0, 1.0, 1.0, 1.0]),
            width=data.get("width", 1.0),
            height=data.get("height", 1.0),
        )
        sr.enabled = data.get("enabled", True)
        return sr


# ---------------------------------------------------------------------------
# Register built-in component types
# ---------------------------------------------------------------------------
COMPONENT_REGISTRY["MeshRenderer"] = MeshRenderer
COMPONENT_REGISTRY["SpriteRenderer"] = SpriteRenderer


# ---------------------------------------------------------------------------
# GameObject
# ---------------------------------------------------------------------------
class GameObject:
    """A node in the scene hierarchy that holds a Transform and Components."""

    def __init__(self, name: str = "GameObject", uid: str | None = None):
        self.name: str = name
        self.uid: str = uid or str(uuid.uuid4())
        self.transform: Transform = Transform()
        self.components: list[Component] = []
        self.children: list["GameObject"] = []
        self.parent: "GameObject | None" = None

    # -- Component management -------------------------------------------------

    def add_component(self, comp: Component) -> None:
        comp.game_object = self
        self.components.append(comp)

    def get_component(self, comp_type: type) -> Component | None:
        """Return the first component matching *comp_type* (by isinstance)."""
        for c in self.components:
            if isinstance(c, comp_type):
                return c
        return None

    def remove_component(self, comp: Component) -> None:
        if comp in self.components:
            comp.game_object = None
            self.components.remove(comp)

    # -- Hierarchy management -------------------------------------------------

    def add_child(self, go: "GameObject") -> None:
        if go.parent is not None:
            go.parent.remove_child(go)
        go.parent = self
        self.children.append(go)

    def remove_child(self, go: "GameObject") -> None:
        if go in self.children:
            go.parent = None
            self.children.remove(go)

    # -- Serialization --------------------------------------------------------

    def serialize(self) -> dict:
        return {
            "name": self.name,
            "uid": self.uid,
            "transform": self.transform.serialize(),
            "components": [c.serialize() for c in self.components],
            "children": [ch.serialize() for ch in self.children],
        }

    @staticmethod
    def deserialize(data: dict) -> "GameObject":
        go = GameObject(
            name=data.get("name", "GameObject"),
            uid=data.get("uid", str(uuid.uuid4())),
        )
        go.transform = Transform.deserialize(data.get("transform", {}))
        for comp_data in data.get("components", []):
            comp = Component.deserialize(comp_data)
            go.add_component(comp)
        for child_data in data.get("children", []):
            child = GameObject.deserialize(child_data)
            go.add_child(child)
        return go

    def __repr__(self) -> str:
        return f"<GameObject '{self.name}' uid={self.uid[:8]}…>"


# ---------------------------------------------------------------------------
# Scene
# ---------------------------------------------------------------------------
class Scene:
    """
    Top-level container that owns root-level GameObjects and provides
    serialization / snapshot helpers.
    """

    def __init__(self, name: str = "Untitled Scene"):
        self.name: str = name
        self.game_objects: list[GameObject] = []

    # -- Object management ----------------------------------------------------

    def add_game_object(self, go: GameObject) -> None:
        self.game_objects.append(go)

    def remove_game_object(self, go: GameObject) -> None:
        if go in self.game_objects:
            self.game_objects.remove(go)

    def find_by_name(self, name: str) -> GameObject | None:
        """Depth-first search for a GameObject with the given *name*."""
        def _search(objects: list[GameObject]) -> GameObject | None:
            for obj in objects:
                if obj.name == name:
                    return obj
                found = _search(obj.children)
                if found is not None:
                    return found
            return None

        return _search(self.game_objects)

    # -- Iteration helpers ----------------------------------------------------

    def all_game_objects(self) -> list[GameObject]:
        """Return a flat list of every GameObject in the scene (depth-first)."""
        result: list[GameObject] = []

        def _collect(objects: list[GameObject]) -> None:
            for obj in objects:
                result.append(obj)
                _collect(obj.children)

        _collect(self.game_objects)
        return result

    # -- Serialization --------------------------------------------------------

    def serialize(self) -> str:
        payload = {
            "name": self.name,
            "game_objects": [go.serialize() for go in self.game_objects],
        }
        return json.dumps(payload, indent=2)

    @staticmethod
    def deserialize(json_str: str) -> "Scene":
        data = json.loads(json_str)
        scene = Scene(name=data.get("name", "Untitled Scene"))
        for go_data in data.get("game_objects", []):
            scene.add_game_object(GameObject.deserialize(go_data))
        return scene

    # -- Snapshot (play-mode save / restore) ----------------------------------

    def create_snapshot(self) -> str:
        """Serialize the entire scene to a JSON string for later restoration."""
        return self.serialize()

    def restore_snapshot(self, snapshot_str: str) -> None:
        """Replace the current scene contents with those from *snapshot_str*."""
        restored = Scene.deserialize(snapshot_str)
        self.name = restored.name
        self.game_objects = restored.game_objects

    def __repr__(self) -> str:
        return f"<Scene '{self.name}' objects={len(self.game_objects)}>"
