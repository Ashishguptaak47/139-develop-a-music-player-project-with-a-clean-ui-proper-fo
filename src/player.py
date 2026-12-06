from __future__ import annotations
import time
from typing import Optional
from src.playlist import Track


class AudioPlayer:
    """High-level wrapper around audio playback state."""

    def __init__(self) -> None:
        self.available = False
        self.current_track: Optional[Track] = None
        self.is_paused: bool = False
        self.volume: float = 0.8
        self._play_start_time: float = 0.0
        self._accumulated_pos: float = 0.0

        try:
            import pygame
            pygame.mixer.init()
            self.available = True
            pygame.mixer.music.set_volume(self.volume)
        except Exception:
            self.available = False

    def play(self, track: Track) -> bool:
        self.current_track = track
        self.is_paused = False
        self._accumulated_pos = 0.0
        self._play_start_time = time.time()

        if not self.available:
            return True

        try:
            import pygame
            pygame.mixer.music.load(track.path)
            pygame.mixer.music.play()
            pygame.mixer.music.set_volume(self.volume)
            return True
        except Exception:
            return False

    def pause(self) -> None:
        if self.is_playing() and not self.is_paused:
            self._accumulated_pos += time.time() - self._play_start_time
            self.is_paused = True
            if self.available:
                try:
                    import pygame
                    pygame.mixer.music.pause()
                except Exception:
                    pass

    def unpause(self) -> None:
        if self.is_paused:
            self.is_paused = False
            self._play_start_time = time.time()
            if self.available:
                try:
                    import pygame
                    pygame.mixer.music.unpause()
                except Exception:
                    pass

    def stop(self) -> None:
        self.is_paused = False
        self._accumulated_pos = 0.0
        self.current_track = None
        if self.available:
            try:
                import pygame
                pygame.mixer.music.stop()
            except Exception:
                pass

    def set_volume(self, vol: float) -> None:
        self.volume = max(0.0, min(1.0, vol))
        if self.available:
            try:
                import pygame
                pygame.mixer.music.set_volume(self.volume)
            except Exception:
                pass

    def get_position(self) -> float:
        if not self.is_playing():
            return 0.0
        if self.is_paused:
            return self._accumulated_pos
        return self._accumulated_pos + (time.time() - self._play_start_time)

    def is_playing(self) -> bool:
        if not self.current_track:
            return False
        if not self.available:
            # Simulated playback for tests/headless environments
            return not self.is_paused
        try:
            import pygame
            return pygame.mixer.music.get_busy() or self.is_paused
        except Exception:
            return False

    def is_track_finished(self) -> bool:
        if not self.current_track:
            return False
        if self.is_paused:
            return False
        if self.available:
            try:
                import pygame
                return not pygame.mixer.music.get_busy()
            except Exception:
                return True
        # Headless simulated duration check
        if self.current_track.duration > 0:
            return self.get_position() >= self.current_track.duration
        return False
