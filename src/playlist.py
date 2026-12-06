from __future__ import annotations
import os
import random
from dataclasses import dataclass
from typing import List, Optional

try:
    from mutagen import File as MutagenFile
except ImportError:
    MutagenFile = None


SUPPORTED_EXTENSIONS = (".mp3", ".wav", ".ogg", ".flac")


def format_seconds(seconds: float) -> str:
    if seconds < 0:
        seconds = 0
    mins = int(seconds // 60)
    secs = int(seconds % 60)
    return f"{mins:02d}:{secs:02d}"


@dataclass
class Track:
    path: str
    title: str
    artist: str
    duration: float  # seconds

    @classmethod
    def from_path(cls, path: str) -> Track:
        filename = os.path.basename(path)
        default_title, _ = os.path.splitext(filename)
        artist = "Unknown Artist"
        duration = 0.0

        if MutagenFile is not None:
            try:
                audio = MutagenFile(path)
                if audio is not None:
                    if audio.info and hasattr(audio.info, "length"):
                        duration = float(audio.info.length)
                    tags = audio.tags
                    if tags:
                        # ID3 / Vorbis tags
                        for title_key in ("TIT2", "title", "TITLE"):
                            if title_key in tags:
                                val = tags[title_key]
                                default_title = str(val[0] if isinstance(val, (list, tuple)) else val)
                                break
                        for artist_key in ("TPE1", "artist", "ARTIST"):
                            if artist_key in tags:
                                val = tags[artist_key]
                                artist = str(val[0] if isinstance(val, (list, tuple)) else val)
                                break
            except Exception:
                pass

        return cls(
            path=os.path.abspath(path),
            title=default_title,
            artist=artist,
            duration=duration,
        )


class Playlist:
    def __init__(self) -> None:
        self._tracks: List[Track] = []
        self._indices: List[int] = []
        self.current_pos: int = -1
        self.shuffle_enabled: bool = False
        self.repeat_mode: str = "off"  # 'off', 'all', 'one'

    @property
    def tracks(self) -> List[Track]:
        return list(self._tracks)

    def __len__(self) -> int:
        return len(self._tracks)

    def add_file(self, path: str) -> Optional[Track]:
        if not path.lower().endswith(SUPPORTED_EXTENSIONS):
            return None
        track = Track.from_path(path)
        self._tracks.append(track)
        self._rebuild_indices()
        return track

    def add_directory(self, folder_path: str) -> int:
        added = 0
        for root, _, files in os.walk(folder_path):
            for file in sorted(files):
                if file.lower().endswith(SUPPORTED_EXTENSIONS):
                    full_path = os.path.join(root, file)
                    if self.add_file(full_path):
                        added += 1
        return added

    def remove_at(self, track_index: int) -> bool:
        if 0 <= track_index < len(self._tracks):
            del self._tracks[track_index]
            self._rebuild_indices()
            if self.current_pos >= len(self._tracks):
                self.current_pos = len(self._tracks) - 1
            return True
        return False

    def clear(self) -> None:
        self._tracks.clear()
        self._indices.clear()
        self.current_pos = -1

    def _rebuild_indices(self) -> None:
        count = len(self._tracks)
        if self.shuffle_enabled:
            current_raw = self._indices[self.current_pos] if (0 <= self.current_pos < len(self._indices)) else None
            self._indices = list(range(count))
            random.shuffle(self._indices)
            if current_raw is not None and current_raw in self._indices:
                self.current_pos = self._indices.index(current_raw)
            else:
                self.current_pos = min(self.current_pos, max(0, count - 1))
        else:
            self._indices = list(range(count))
            self.current_pos = min(self.current_pos, max(0, count - 1))

    def toggle_shuffle(self) -> bool:
        self.shuffle_enabled = not self.shuffle_enabled
        self._rebuild_indices()
        return self.shuffle_enabled

    def cycle_repeat_mode(self) -> str:
        modes = ["off", "all", "one"]
        idx = (modes.index(self.repeat_mode) + 1) % len(modes)
        self.repeat_mode = modes[idx]
        return self.repeat_mode

    def set_current_by_track_index(self, track_index: int) -> Optional[Track]:
        if 0 <= track_index < len(self._tracks):
            if track_index in self._indices:
                self.current_pos = self._indices.index(track_index)
            else:
                self.current_pos = track_index
            return self._tracks[track_index]
        return None

    def current_track(self) -> Optional[Track]:
        if 0 <= self.current_pos < len(self._indices):
            real_idx = self._indices[self.current_pos]
            return self._tracks[real_idx]
        return None

    def next_track(self) -> Optional[Track]:
        if not self._tracks:
            return None

        if self.repeat_mode == "one":
            return self.current_track()

        next_pos = self.current_pos + 1
        if next_pos >= len(self._indices):
            if self.repeat_mode == "all":
                self.current_pos = 0
                return self.current_track()
            return None

        self.current_pos = next_pos
        return self.current_track()

    def prev_track(self) -> Optional[Track]:
        if not self._tracks:
            return None
        if self.current_pos <= 0:
            if self.repeat_mode == "all":
                self.current_pos = len(self._indices) - 1
                return self.current_track()
            self.current_pos = 0
            return self.current_track()

        self.current_pos -= 1
        return self.current_track()
