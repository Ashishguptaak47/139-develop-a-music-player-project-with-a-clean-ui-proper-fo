import os
import pytest
from src.playlist import Playlist, Track, format_seconds
from src.player import AudioPlayer


def test_format_seconds():
    assert format_seconds(0) == "00:00"
    assert format_seconds(65.4) == "01:05"
    assert format_seconds(360) == "06:00"
    assert format_seconds(-5) == "00:00"


def test_track_creation(tmp_path):
    dummy_file = tmp_path / "song.mp3"
    dummy_file.write_text("mock audio content")
    track = Track.from_path(str(dummy_file))
    assert track.title == "song"
    assert track.artist == "Unknown Artist"
    assert track.duration == 0.0
    assert os.path.exists(track.path)


def test_playlist_add_and_navigation(tmp_path):
    pl = Playlist()
    f1 = tmp_path / "track1.mp3"
    f2 = tmp_path / "track2.ogg"
    f3 = tmp_path / "ignore.txt"
    f1.write_text("a")
    f2.write_text("b")
    f3.write_text("c")

    assert pl.add_file(str(f1)) is not None
    assert pl.add_file(str(f2)) is not None
    assert pl.add_file(str(f3)) is None  # unsupported ext
    assert len(pl) == 2

    # Navigate forward
    t1 = pl.next_track()
    assert t1 is not None and t1.title == "track1"
    t2 = pl.next_track()
    assert t2 is not None and t2.title == "track2"

    # Reached end without repeat
    assert pl.next_track() is None

    # Navigate backward
    prev = pl.prev_track()
    assert prev is not None and prev.title == "track1"


def test_playlist_repeat_all(tmp_path):
    pl = Playlist()
    f1 = tmp_path / "track1.wav"
    f2 = tmp_path / "track2.wav"
    f1.write_text("1")
    f2.write_text("2")
    pl.add_file(str(f1))
    pl.add_file(str(f2))

    pl.repeat_mode = "all"
    pl.next_track()  # track 1
    pl.next_track()  # track 2
    loop_track = pl.next_track()  # should loop back to track 1
    assert loop_track is not None and loop_track.title == "track1"


def test_playlist_repeat_one(tmp_path):
    pl = Playlist()
    f1 = tmp_path / "track1.mp3"
    f1.write_text("1")
    pl.add_file(str(f1))
    pl.repeat_mode = "one"
    pl.next_track()
    assert pl.next_track().title == "track1"
    assert pl.next_track().title == "track1"


def test_playlist_shuffle(tmp_path):
    pl = Playlist()
    for i in range(10):
        f = tmp_path / f"song_{i}.mp3"
        f.write_text("data")
        pl.add_file(str(f))
    assert len(pl) == 10
    assert pl.toggle_shuffle() is True
    assert len(pl._indices) == 10
    assert pl.toggle_shuffle() is False
    assert pl._indices == list(range(10))


def test_playlist_remove_and_clear(tmp_path):
    pl = Playlist()
    f1 = tmp_path / "a.mp3"
    f2 = tmp_path / "b.mp3"
    f1.write_text("1")
    f2.write_text("2")
    pl.add_file(str(f1))
    pl.add_file(str(f2))

    assert pl.remove_at(0) is True
    assert len(pl) == 1
    assert pl.tracks[0].title == "b"

    pl.clear()
    assert len(pl) == 0
    assert pl.current_track() is None


def test_audio_player_state_transitions(tmp_path):
    player = AudioPlayer()
    player.available = False  # force simulated mode for tests
    track = Track(path=str(tmp_path / "dummy.mp3"), title="Simulated", artist="Artist", duration=180.0)

    assert not player.is_playing()
    player.play(track)
    assert player.is_playing()
    assert not player.is_paused
    assert player.current_track == track

    player.pause()
    assert player.is_paused
    player.unpause()
    assert not player.is_paused

    player.set_volume(0.5)
    assert player.volume == 0.5
    player.set_volume(2.0)
    assert player.volume == 1.0

    player.stop()
    assert not player.is_playing()
    assert player.current_track is None
