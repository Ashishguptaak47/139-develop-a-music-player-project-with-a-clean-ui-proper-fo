from __future__ import annotations
import os
import sys
import tkinter as tk
from src.ui import MusicPlayerApp


def main() -> None:
    # Allow running in headless environments safely
    if sys.platform != "win32" and not os.environ.get("DISPLAY") and not os.environ.get("WAYLAND_DISPLAY"):
        print("No display found. HarmoniQ audio player requires an active GUI display server.")
        sys.exit(0)

    root = tk.Tk()
    app = MusicPlayerApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
