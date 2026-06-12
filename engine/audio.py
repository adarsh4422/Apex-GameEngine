"""
Apex Game Engine - Audio System

Provides ``AudioManager`` (singleton, backed by ``pygame.mixer``) and
``AudioSource`` (a scene Component) for per-GameObject audio playback.

The mixer is initialised *without* requiring ``pygame.display``.
"""

from __future__ import annotations

import os

import pygame
import pygame.mixer

from engine.scene import Component, COMPONENT_REGISTRY


# ===================================================================
# AudioManager  (singleton)
# ===================================================================

class AudioManager:
    """Singleton manager that wraps ``pygame.mixer`` for sound / music playback."""

    _instance: AudioManager | None = None
    _initialized: bool = False

    def __new__(cls) -> AudioManager:
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self) -> None:
        # Avoid re-running __init__ on subsequent calls
        if AudioManager._initialized:
            return
        self._cache: dict[str, pygame.mixer.Sound] = {}
        AudioManager._initialized = True

    # ------------------------------------------------------------------
    # Lifecycle
    # ------------------------------------------------------------------

    def init(self) -> None:
        """Initialise the mixer subsystem (safe to call multiple times)."""
        if not pygame.mixer.get_init():
            pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)

    def cleanup(self) -> None:
        """Shut down the mixer and clear the sound cache."""
        self._cache.clear()
        if pygame.mixer.get_init():
            pygame.mixer.quit()

    # ------------------------------------------------------------------
    # Sound effects
    # ------------------------------------------------------------------

    def load_sound(self, path: str) -> pygame.mixer.Sound | None:
        """Load (and cache) a sound file. Returns ``None`` on failure."""
        if path in self._cache:
            return self._cache[path]
        if not os.path.isfile(path):
            return None
        try:
            self.init()  # ensure mixer is up
            snd = pygame.mixer.Sound(path)
            self._cache[path] = snd
            return snd
        except Exception:
            return None

    def play_sound(self, path: str, loops: int = 0, volume: float = 1.0) -> None:
        """Load a sound and play it immediately."""
        snd = self.load_sound(path)
        if snd is not None:
            snd.set_volume(max(0.0, min(1.0, volume)))
            snd.play(loops=loops)

    def stop_all(self) -> None:
        """Stop all currently playing sound channels."""
        if pygame.mixer.get_init():
            pygame.mixer.stop()

    # ------------------------------------------------------------------
    # Background music
    # ------------------------------------------------------------------

    def play_music(self, path: str, loops: int = -1, volume: float = 1.0) -> None:
        """Stream background music from *path*."""
        if not os.path.isfile(path):
            return
        try:
            self.init()
            pygame.mixer.music.load(path)
            pygame.mixer.music.set_volume(max(0.0, min(1.0, volume)))
            pygame.mixer.music.play(loops=loops)
        except Exception:
            pass

    def stop_music(self) -> None:
        if pygame.mixer.get_init():
            pygame.mixer.music.stop()

    def set_music_volume(self, vol: float) -> None:
        if pygame.mixer.get_init():
            pygame.mixer.music.set_volume(max(0.0, min(1.0, vol)))


# ===================================================================
# AudioSource  (Component)
# ===================================================================

class AudioSource(Component):
    """Component that attaches a sound or music track to a GameObject."""

    def __init__(
        self,
        audio_path: str = "",
        volume: float = 1.0,
        loop: bool = False,
        play_on_start: bool = False,
        is_music: bool = False,
    ):
        super().__init__()
        self.audio_path: str = audio_path
        self.volume: float = volume
        self.loop: bool = loop
        self.play_on_start: bool = play_on_start
        self.is_music: bool = is_music
        self._playing: bool = False

    @property
    def component_type(self) -> str:  # type: ignore[override]
        return "AudioSource"

    # ------------------------------------------------------------------
    # Playback
    # ------------------------------------------------------------------

    def play(self) -> None:
        """Start playback through the AudioManager."""
        mgr = AudioManager()
        loops = -1 if self.loop else 0
        if self.is_music:
            mgr.play_music(self.audio_path, loops=loops, volume=self.volume)
        else:
            mgr.play_sound(self.audio_path, loops=loops, volume=self.volume)
        self._playing = True

    def stop(self) -> None:
        """Stop playback."""
        mgr = AudioManager()
        if self.is_music:
            mgr.stop_music()
        else:
            mgr.stop_all()
        self._playing = False

    # ------------------------------------------------------------------
    # Component lifecycle
    # ------------------------------------------------------------------

    def update(self, dt: float) -> None:
        """Called every frame. Handles ``play_on_start`` on first tick."""
        if self.play_on_start and not self._playing and self.audio_path:
            self.play()

    # ------------------------------------------------------------------
    # Serialization
    # ------------------------------------------------------------------

    def serialize(self) -> dict:
        base = super().serialize()
        base.update({
            "audio_path": self.audio_path,
            "volume": self.volume,
            "loop": self.loop,
            "play_on_start": self.play_on_start,
            "is_music": self.is_music,
        })
        return base

    @staticmethod
    def deserialize(data: dict) -> "AudioSource":
        src = AudioSource(
            audio_path=data.get("audio_path", ""),
            volume=data.get("volume", 1.0),
            loop=data.get("loop", False),
            play_on_start=data.get("play_on_start", False),
            is_music=data.get("is_music", False),
        )
        src.enabled = data.get("enabled", True)
        return src


# ===================================================================
# Register AudioSource in the global component registry
# ===================================================================
COMPONENT_REGISTRY["AudioSource"] = AudioSource
