# HarmoniQ Music Player

A modern, lightweight desktop audio player built with Python, Tkinter, and Pygame.

## Features

- **Audio Engine**: Powered by `pygame.mixer` supporting MP3, WAV, OGG, and FLAC.
- **Metadata Extraction**: Reads title, artist, and track length using `mutagen`.
- **Playback Modes**: Loop All, Loop Single Track, and Shuffle.
- **Interactive Controls**: Play/Pause, Stop, Next, Previous, Volume Slider, and Track Progress Bar.
- **Folder / Library Import**: Add single files or recursively load an entire directory.
- **Playlist Management**: Remove selected songs, clear playlist, or jump directly by double-clicking.
- **Robust & Headless Safe**: Audio engine degrades gracefully in environments without audio devices (e.g. CI).

## Project Structure

```text
.
├── src/
│   ├── __init__.py
│   ├── playlist.py     # Playlist management, tracks, shuffle & repeat modes
│   ├── player.py       # Audio playback engine wrapping pygame.mixer
│   └── ui.py           # Tkinter modern dark UI interface
├── tests/
│   └── test_main.py    # Unit tests for queue logic, track handling, and state
├── main.py             # Application entrypoint
├── requirements.txt    # Project dependencies
└── README.md
```

## Installation & Usage

1. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Run the application:
   ```bash
   python main.py
   ```

4. Run unit tests:
   ```bash
   pytest
   ```
