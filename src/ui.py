from __future__ import annotations
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from typing import Optional
from src.playlist import Playlist, format_seconds
from src.player import AudioPlayer


class MusicPlayerApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("HarmoniQ Music Player")
        self.root.geometry("740x520")
        self.root.minsize(620, 460)
        self.root.configure(bg="#1e1e24")

        self.playlist = Playlist()
        self.player = AudioPlayer()
        self._user_dragging = False

        self._init_styles()
        self._build_ui()
        self._poll_player()

    def _init_styles(self) -> None:
        self.style = ttk.Style()
        self.style.theme_use("clam")

        self.style.configure("TFrame", background="#1e1e24")
        self.style.configure("Header.TLabel", background="#1e1e24", foreground="#e0e6ed", font=("Helvetica", 14, "bold"))
        self.style.configure("Sub.TLabel", background="#1e1e24", foreground="#929ba8", font=("Helvetica", 9))
        self.style.configure("Track.TLabel", background="#1e1e24", foreground="#ffffff", font=("Helvetica", 11, "bold"))
        self.style.configure(
            "Play.TButton",
            font=("Helvetica", 10, "bold"),
            background="#3a86ff",
            foreground="#ffffff",
            borderwidth=0,
            padding=6
        )
        self.style.map("Play.TButton", background=[("active", "#2667cc")])

        self.style.configure(
            "Ctrl.TButton",
            font=("Helvetica", 9),
            background="#2b2b36",
            foreground="#d0d7de",
            borderwidth=0,
            padding=5
        )
        self.style.map("Ctrl.TButton", background=[("active", "#3a3a49")])

    def _build_ui(self) -> None:
        top_bar = ttk.Frame(self.root, padding="12 10 12 5")
        top_bar.pack(fill=tk.X)

        ttk.Label(top_bar, text="HarmoniQ Player", style="Header.TLabel").pack(side=tk.LEFT)
        btn_frame = ttk.Frame(top_bar)
        btn_frame.pack(side=tk.RIGHT)

        ttk.Button(btn_frame, text="+ Add File", style="Ctrl.TButton", command=self._add_files).pack(side=tk.LEFT, padx=3)
        ttk.Button(btn_frame, text="+ Add Folder", style="Ctrl.TButton", command=self._add_folder).pack(side=tk.LEFT, padx=3)
        ttk.Button(btn_frame, text="Clear", style="Ctrl.TButton", command=self._clear_playlist).pack(side=tk.LEFT, padx=3)

        content = ttk.Frame(self.root, padding="12 5 12 5")
        content.pack(fill=tk.BOTH, expand=True)

        self.listbox = tk.Listbox(
            content,
            bg="#252530",
            fg="#f0f2f5",
            selectbackground="#3a86ff",
            selectforeground="#ffffff",
            activestyle="none",
            font=("Helvetica", 10),
            bd=0,
            highlightthickness=1,
            highlightcolor="#3e3e50",
            highlightbackground="#252530"
        )
        scrollbar = ttk.Scrollbar(content, orient=tk.VERTICAL, command=self.listbox.yview)
        self.listbox.config(yscrollcommand=scrollbar.set)
        self.listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.listbox.bind("<Double-Button-1>", self._on_double_click_track)

        info_panel = ttk.Frame(self.root, padding="12 6 12 2")
        info_panel.pack(fill=tk.X)
        self.track_lbl = ttk.Label(info_panel, text="No track loaded", style="Track.TLabel")
        self.track_lbl.pack(anchor="w")
        self.artist_lbl = ttk.Label(info_panel, text="Select or import songs to begin", style="Sub.TLabel")
        self.artist_lbl.pack(anchor="w")

        slider_frame = ttk.Frame(self.root, padding="12 4 12 4")
        slider_frame.pack(fill=tk.X)

        self.time_lbl = ttk.Label(slider_frame, text="00:00 / 00:00", style="Sub.TLabel")
        self.time_lbl.pack(side=tk.RIGHT, padx=5)

        self.seek_var = tk.DoubleVar(value=0.0)
        self.seek_bar = ttk.Scale(
            slider_frame,
            from_=0.0,
            to=100.0,
            orient=tk.HORIZONTAL,
            variable=self.seek_var
        )
        self.seek_bar.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)

        bottom_panel = ttk.Frame(self.root, padding="12 8 12 12")
        bottom_panel.pack(fill=tk.X)

        self.btn_prev = ttk.Button(bottom_panel, text="⏮ Prev", style="Ctrl.TButton", command=self.play_previous)
        self.btn_prev.pack(side=tk.LEFT, padx=3)

        self.btn_play = ttk.Button(bottom_panel, text="▶ Play", style="Play.TButton", command=self.toggle_playback)
        self.btn_play.pack(side=tk.LEFT, padx=3)

        self.btn_stop = ttk.Button(bottom_panel, text="⏹ Stop", style="Ctrl.TButton", command=self.stop_playback)
        self.btn_stop.pack(side=tk.LEFT, padx=3)

        self.btn_next = ttk.Button(bottom_panel, text="⏭ Next", style="Ctrl.TButton", command=self.play_next)
        self.btn_next.pack(side=tk.LEFT, padx=3)

        self.btn_shuffle = ttk.Button(bottom_panel, text="🔀 Shuffle: Off", style="Ctrl.TButton", command=self.toggle_shuffle)
        self.btn_shuffle.pack(side=tk.LEFT, padx=6)

        self.btn_repeat = ttk.Button(bottom_panel, text="🔁 Repeat: Off", style="Ctrl.TButton", command=self.cycle_repeat)
        self.btn_repeat.pack(side=tk.LEFT, padx=3)

        vol_frame = ttk.Frame(bottom_panel)
        vol_frame.pack(side=tk.RIGHT)
        ttk.Label(vol_frame, text="🔊", style="Sub.TLabel").pack(side=tk.LEFT, padx=2)
        self.vol_var = tk.DoubleVar(value=0.8)
        vol_scale = ttk.Scale(vol_frame, from_=0.0, to=1.0, orient=tk.HORIZONTAL, variable=self.vol_var, command=self._on_volume_change)
        vol_scale.pack(side=tk.RIGHT, padx=4)

    def _add_files(self) -> None:
        files = filedialog.askopenfilenames(
            title="Select Audio Files",
            filetypes=[("Audio Files", "*.mp3 *.wav *.ogg *.flac"), ("All Files", "*.*")]
        )
        for f in files:
            track = self.playlist.add_file(f)
            if track:
                self.listbox.insert(tk.END, f"{track.title} - {track.artist} [{format_seconds(track.duration)}]")

    def _add_folder(self) -> None:
        folder = filedialog.askdirectory(title="Select Music Folder")
        if folder:
            added = self.playlist.add_directory(folder)
            self._refresh_listbox()
            if added == 0:
                messagebox.showinfo("No Audio Found", "No supported audio tracks found in selected folder.")

    def _clear_playlist(self) -> None:
        self.stop_playback()
        self.playlist.clear()
        self.listbox.delete(0, tk.END)
        self._update_display(None)

    def _refresh_listbox(self) -> None:
        self.listbox.delete(0, tk.END)
        for t in self.playlist.tracks:
            self.listbox.insert(tk.END, f"{t.title} - {t.artist} [{format_seconds(t.duration)}]")

    def _on_double_click_track(self, event) -> None:
        sel = self.listbox.curselection()
        if sel:
            idx = sel[0]
            track = self.playlist.set_current_by_track_index(idx)
            if track:
                self._start_track(track)

    def _start_track(self, track) -> None:
        if self.player.play(track):
            self.btn_play.configure(text="⏸ Pause")
            self._update_display(track)
        else:
            messagebox.showwarning("Playback Warning", f"Could not play track: {track.title}")

    def toggle_playback(self) -> None:
        if not self.player.current_track:
            sel = self.listbox.curselection()
            target_idx = sel[0] if sel else 0
            track = self.playlist.set_current_by_track_index(target_idx)
            if track:
                self._start_track(track)
            return

        if self.player.is_paused:
            self.player.unpause()
            self.btn_play.configure(text="⏸ Pause")
        else:
            self.player.pause()
            self.btn_play.configure(text="▶ Resume")

    def stop_playback(self) -> None:
        self.player.stop()
        self.btn_play.configure(text="▶ Play")
        self.seek_var.set(0)
        self._update_display(None)

    def play_next(self) -> None:
        track = self.playlist.next_track()
        if track:
            self._start_track(track)
        else:
            self.stop_playback()

    def play_previous(self) -> None:
        track = self.playlist.prev_track()
        if track:
            self._start_track(track)

    def toggle_shuffle(self) -> None:
        enabled = self.playlist.toggle_shuffle()
        self.btn_shuffle.configure(text=f"🔀 Shuffle: {'On' if enabled else 'Off'}")

    def cycle_repeat(self) -> None:
        mode = self.playlist.cycle_repeat_mode()
        self.btn_repeat.configure(text=f"🔁 Repeat: {mode.capitalize()}")

    def _on_volume_change(self, val: str) -> None:
        self.player.set_volume(float(val))

    def _update_display(self, track: Optional[object]) -> None:
        if track:
            self.track_lbl.configure(text=getattr(track, "title", "Unknown"))
            self.artist_lbl.configure(text=getattr(track, "artist", "Unknown"))
            # sync listbox selection
            curr_idx = self.playlist._indices[self.playlist.current_pos] if (0 <= self.playlist.current_pos < len(self.playlist._indices)) else None
            if curr_idx is not None and curr_idx < self.listbox.size():
                self.listbox.selection_clear(0, tk.END)
                self.listbox.selection_set(curr_idx)
                self.listbox.see(curr_idx)
        else:
            self.track_lbl.configure(text="No track playing")
            self.artist_lbl.configure(text="HarmoniQ Player")
            self.time_lbl.configure(text="00:00 / 00:00")

    def _poll_player(self) -> None:
        if self.player.current_track and self.player.is_playing() and not self.player.is_paused:
            cur = self.player.get_position()
            dur = self.player.current_track.duration
            self.time_lbl.configure(text=f"{format_seconds(cur)} / {format_seconds(dur)}")
            if dur > 0:
                self.seek_var.set((cur / dur) * 100)

            if self.player.is_track_finished():
                self.play_next()

        self.root.after(250, self._poll_player)
