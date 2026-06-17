"""
Apex Game Engine - Play-Mode Game Loop Controller

Manages the start/stop lifecycle of play mode. Takes a scene snapshot
on start, ticks all components each frame, and restores the snapshot
when play mode ends — ensuring the editor state is never lost.
"""

from __future__ import annotations

from engine.scene import Scene, GameObject
from engine.scripting import ScriptComponent


class GameLoop:
    """Controls the play-mode update cycle for a Scene."""

    def __init__(self, scene: Scene):
        self._scene: Scene = scene
        self._running: bool = False
        self._scene_snapshot: str = ""

    # ------------------------------------------------------------------
    # Lifecycle
    # ------------------------------------------------------------------

    def start(self) -> None:
        """Enter play mode: snapshot the scene and begin updating."""
        if self._running:
            return
        self._scene_snapshot = self._scene.create_snapshot()
        self._running = True

    def stop(self) -> None:
        """Exit play mode: restore the scene from the pre-play snapshot."""
        if not self._running:
            return
        self._running = False
        if self._scene_snapshot:
            self._scene.restore_snapshot(self._scene_snapshot)
            self._scene_snapshot = ""

    # ------------------------------------------------------------------
    # Per-frame update
    # ------------------------------------------------------------------

    def update(self, dt: float) -> None:
        """Tick every enabled component on every GameObject in the scene."""
        if not self._running:
            return
        self._update_objects(self._scene.game_objects, dt)

    def _update_objects(self, objects: list[GameObject], dt: float) -> None:
        """Recursively update components on *objects* and their children."""
        for go in objects:
            for comp in go.components:
                if not comp.enabled:
                    continue
                if isinstance(comp, ScriptComponent):
                    if not comp._started:
                        comp.compile_script()
                        comp.start()
                    comp.update(dt)
                else:
                    comp.update(dt)
            self._update_objects(go.children, dt)

    # ------------------------------------------------------------------
    # Properties
    # ------------------------------------------------------------------

    @property
    def is_running(self) -> bool:
        return self._running
