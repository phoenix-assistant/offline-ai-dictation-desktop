"""Main application — Tkinter GUI with system tray."""

import os
import sys
import time
import logging
import threading
import tkinter as tk
from tkinter import ttk, messagebox
from pathlib import Path

from dictation import __version__
from dictation.config import Config, DEFAULT_HOTKEY
from dictation.history import HistoryDB
from dictation.transcriber import Transcriber, MODEL_SIZES, recommended_model
from dictation.recorder import Recorder
from dictation.hotkeys import HotkeyListener
from dictation.output import output_text

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s")
logger = logging.getLogger(__name__)


class DictationApp:
    def __init__(self):
        self.config = Config.load()
        self.db = HistoryDB(self.config.db_path())
        self.recorder = Recorder()
        self.transcriber = Transcriber(
            model_size=self.config.model_size,
            language=self.config.language,
            custom_vocabulary=self.config.custom_vocabulary,
        )
        self.hotkey_listener: HotkeyListener | None = None
        self._recording = False
        self._transcribing = False

        self._build_ui()
        self._setup_hotkey()
        self._setup_tray()
        self._refresh_history()

    def _build_ui(self):
        self.root = tk.Tk()
        self.root.title(f"Offline Dictation v{__version__}")
        self.root.geometry("600x500")
        self.root.minsize(450, 350)

        # Dark theme colors
        bg = "#1e1e2e"
        fg = "#cdd6f4"
        accent = "#89b4fa"
        surface = "#313244"
        red = "#f38ba8"
        green = "#a6e3a1"

        self.root.configure(bg=bg)
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(".", background=bg, foreground=fg, fieldbackground=surface)
        style.configure("TFrame", background=bg)
        style.configure("TLabel", background=bg, foreground=fg)
        style.configure("TButton", background=surface, foreground=fg)
        style.configure("Accent.TButton", background=accent, foreground="#1e1e2e")
        style.configure("Record.TButton", background=red, foreground="#1e1e2e")
        style.configure("TNotebook", background=bg)
        style.configure("TNotebook.Tab", background=surface, foreground=fg, padding=[12, 4])

        # Header
        header = ttk.Frame(self.root)
        header.pack(fill=tk.X, padx=16, pady=(16, 8))

        ttk.Label(header, text="🎤 Offline Dictation", font=("Helvetica", 18, "bold"),
                  foreground=accent).pack(side=tk.LEFT)

        self.status_label = ttk.Label(header, text="Ready", foreground=green, font=("Helvetica", 11))
        self.status_label.pack(side=tk.RIGHT)

        # Record button
        btn_frame = ttk.Frame(self.root)
        btn_frame.pack(fill=tk.X, padx=16, pady=8)

        self.record_btn = tk.Button(
            btn_frame, text="⏺ Push to Talk", font=("Helvetica", 14, "bold"),
            bg=red, fg="#1e1e2e", activebackground="#f5c2e7",
            relief=tk.FLAT, padx=20, pady=10,
            command=self.toggle_recording,
        )
        self.record_btn.pack(fill=tk.X)

        hotkey_label = ttk.Label(btn_frame, text=f"Hotkey: {self.config.hotkey}",
                                 foreground="#6c7086", font=("Helvetica", 9))
        hotkey_label.pack(pady=(4, 0))

        # Notebook
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill=tk.BOTH, expand=True, padx=16, pady=8)

        # History tab
        history_frame = ttk.Frame(notebook)
        notebook.add(history_frame, text="  History  ")

        search_frame = ttk.Frame(history_frame)
        search_frame.pack(fill=tk.X, padx=8, pady=8)
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *_: self._refresh_history())
        search_entry = tk.Entry(search_frame, textvariable=self.search_var,
                                bg=surface, fg=fg, insertbackground=fg,
                                relief=tk.FLAT, font=("Helvetica", 11))
        search_entry.pack(fill=tk.X, ipady=4)
        search_entry.insert(0, "")

        self.history_list = tk.Listbox(
            history_frame, bg=surface, fg=fg, selectbackground=accent,
            selectforeground="#1e1e2e", relief=tk.FLAT, font=("Helvetica", 11),
            activestyle="none",
        )
        self.history_list.pack(fill=tk.BOTH, expand=True, padx=8, pady=(0, 8))
        self.history_list.bind("<Double-1>", self._on_history_double_click)

        hist_btn_frame = ttk.Frame(history_frame)
        hist_btn_frame.pack(fill=tk.X, padx=8, pady=(0, 8))
        tk.Button(hist_btn_frame, text="📋 Copy", bg=surface, fg=fg, relief=tk.FLAT,
                  command=self._copy_selected).pack(side=tk.LEFT, padx=2)
        tk.Button(hist_btn_frame, text="🗑 Delete", bg=surface, fg=fg, relief=tk.FLAT,
                  command=self._delete_selected).pack(side=tk.LEFT, padx=2)

        # Settings tab
        settings_frame = ttk.Frame(notebook)
        notebook.add(settings_frame, text="  Settings  ")
        self._build_settings(settings_frame, bg, fg, surface, accent)

        # Status bar
        status_bar = ttk.Frame(self.root)
        status_bar.pack(fill=tk.X, padx=16, pady=(0, 8))
        ttk.Label(status_bar, text=f"Model: {self.config.model_size} | Lang: {self.config.language}",
                  foreground="#6c7086", font=("Helvetica", 9)).pack(side=tk.LEFT)

        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

    def _build_settings(self, parent, bg, fg, surface, accent):
        pad = {"padx": 12, "pady": 6}

        # Model selection
        ttk.Label(parent, text="Model Size:", font=("Helvetica", 11)).pack(anchor=tk.W, **pad)
        self.model_var = tk.StringVar(value=self.config.model_size)
        model_frame = ttk.Frame(parent)
        model_frame.pack(fill=tk.X, **pad)
        for m in MODEL_SIZES:
            tk.Radiobutton(model_frame, text=m, variable=self.model_var, value=m,
                           bg=bg, fg=fg, selectcolor=surface, activebackground=bg,
                           activeforeground=accent).pack(side=tk.LEFT, padx=4)

        # Language
        ttk.Label(parent, text="Language:", font=("Helvetica", 11)).pack(anchor=tk.W, **pad)
        self.lang_var = tk.StringVar(value=self.config.language)
        lang_entry = tk.Entry(parent, textvariable=self.lang_var, bg=surface, fg=fg,
                              insertbackground=fg, relief=tk.FLAT, font=("Helvetica", 11))
        lang_entry.pack(fill=tk.X, **pad)

        # Hotkey
        ttk.Label(parent, text="Hotkey:", font=("Helvetica", 11)).pack(anchor=tk.W, **pad)
        self.hotkey_var = tk.StringVar(value=self.config.hotkey)
        hk_entry = tk.Entry(parent, textvariable=self.hotkey_var, bg=surface, fg=fg,
                            insertbackground=fg, relief=tk.FLAT, font=("Helvetica", 11))
        hk_entry.pack(fill=tk.X, **pad)

        # Output mode
        ttk.Label(parent, text="Output Mode:", font=("Helvetica", 11)).pack(anchor=tk.W, **pad)
        self.output_var = tk.StringVar(value=self.config.output_mode)
        out_frame = ttk.Frame(parent)
        out_frame.pack(fill=tk.X, **pad)
        for val, label in [("clipboard", "📋 Clipboard"), ("auto_paste", "⌨️ Auto-paste")]:
            tk.Radiobutton(out_frame, text=label, variable=self.output_var, value=val,
                           bg=bg, fg=fg, selectcolor=surface, activebackground=bg,
                           activeforeground=accent).pack(side=tk.LEFT, padx=4)

        # Custom vocabulary
        ttk.Label(parent, text="Custom Vocabulary (comma-separated):", font=("Helvetica", 11)).pack(anchor=tk.W, **pad)
        self.vocab_var = tk.StringVar(value=", ".join(self.config.custom_vocabulary))
        vocab_entry = tk.Entry(parent, textvariable=self.vocab_var, bg=surface, fg=fg,
                               insertbackground=fg, relief=tk.FLAT, font=("Helvetica", 11))
        vocab_entry.pack(fill=tk.X, **pad)

        # Save button
        tk.Button(parent, text="💾 Save Settings", bg=accent, fg="#1e1e2e",
                  font=("Helvetica", 12, "bold"), relief=tk.FLAT, padx=16, pady=8,
                  command=self._save_settings).pack(pady=16)

    def _setup_hotkey(self):
        self.hotkey_listener = HotkeyListener(self.config.hotkey, self.toggle_recording)
        self.hotkey_listener.start()

    def _setup_tray(self):
        """Setup system tray icon if pystray is available."""
        try:
            import pystray
            from PIL import Image

            icon_path = Path(__file__).parent.parent / "assets" / "icon.png"
            if icon_path.exists():
                image = Image.open(icon_path)
            else:
                image = Image.new("RGB", (64, 64), "#89b4fa")

            def on_show(icon, item):
                self.root.after(0, self.root.deiconify)

            def on_quit(icon, item):
                icon.stop()
                self.root.after(0, self._on_close)

            menu = pystray.Menu(
                pystray.MenuItem("Show", on_show, default=True),
                pystray.MenuItem("Quit", on_quit),
            )
            self.tray_icon = pystray.Icon("dictation", image, "Offline Dictation", menu)
            threading.Thread(target=self.tray_icon.run, daemon=True).start()
        except ImportError:
            logger.info("pystray not installed, skipping tray icon")

    def toggle_recording(self):
        if self._transcribing:
            return
        if self._recording:
            self._stop_recording()
        else:
            self._start_recording()

    def _start_recording(self):
        self._recording = True
        self.recorder.start()
        self.root.after(0, lambda: self.record_btn.configure(text="⏹ Recording...", bg="#f5c2e7"))
        self.root.after(0, lambda: self.status_label.configure(text="🔴 Recording", foreground="#f38ba8"))

    def _stop_recording(self):
        self._recording = False
        self._transcribing = True
        self.root.after(0, lambda: self.record_btn.configure(text="⏳ Transcribing...", bg="#fab387"))
        self.root.after(0, lambda: self.status_label.configure(text="Processing...", foreground="#fab387"))

        def _process():
            audio_path = self.recorder.stop()
            if not audio_path:
                self.root.after(0, self._reset_ui)
                self._transcribing = False
                return
            try:
                text, info = self.transcriber.transcribe(audio_path)
                if text:
                    output_text(text, self.config.output_mode)
                    self.db.add(text, duration_s=info.get("duration", 0),
                                model=self.config.model_size, language=self.config.language)
                    self.db.prune(self.config.history_limit)
                    self.root.after(0, self._refresh_history)
                    self.root.after(0, lambda: self.status_label.configure(
                        text=f"✅ {len(text)} chars", foreground="#a6e3a1"))
                else:
                    self.root.after(0, lambda: self.status_label.configure(
                        text="No speech detected", foreground="#fab387"))
            except Exception as e:
                logger.error(f"Transcription failed: {e}")
                self.root.after(0, lambda: self.status_label.configure(
                    text=f"Error: {e}", foreground="#f38ba8"))
            finally:
                self._transcribing = False
                self.root.after(0, self._reset_ui)
                try:
                    os.unlink(audio_path)
                except Exception:
                    pass

        threading.Thread(target=_process, daemon=True).start()

    def _reset_ui(self):
        self.record_btn.configure(text="⏺ Push to Talk", bg="#f38ba8")

    def _refresh_history(self):
        self.history_list.delete(0, tk.END)
        query = self.search_var.get().strip() if hasattr(self, 'search_var') else ""
        entries = self.db.search(query) if query else self.db.get_recent()
        self._history_entries = entries
        for entry in entries:
            preview = entry.text[:80].replace("\n", " ")
            self.history_list.insert(tk.END, f"[{entry.time_str}]  {preview}")

    def _on_history_double_click(self, event):
        self._copy_selected()

    def _copy_selected(self):
        sel = self.history_list.curselection()
        if sel and hasattr(self, '_history_entries'):
            entry = self._history_entries[sel[0]]
            output_text(entry.text, "clipboard")
            self.status_label.configure(text="📋 Copied!", foreground="#a6e3a1")

    def _delete_selected(self):
        sel = self.history_list.curselection()
        if sel and hasattr(self, '_history_entries'):
            entry = self._history_entries[sel[0]]
            self.db.delete(entry.id)
            self._refresh_history()

    def _save_settings(self):
        self.config.model_size = self.model_var.get()
        self.config.language = self.lang_var.get()
        self.config.hotkey = self.hotkey_var.get()
        self.config.output_mode = self.output_var.get()
        vocab = self.vocab_var.get().strip()
        self.config.custom_vocabulary = [v.strip() for v in vocab.split(",") if v.strip()] if vocab else []
        self.config.save()

        # Update transcriber
        self.transcriber = Transcriber(
            model_size=self.config.model_size,
            language=self.config.language,
            custom_vocabulary=self.config.custom_vocabulary,
        )

        # Update hotkey
        if self.hotkey_listener:
            self.hotkey_listener.update_hotkey(self.config.hotkey)

        self.status_label.configure(text="✅ Settings saved", foreground="#a6e3a1")

    def _on_close(self):
        if self.hotkey_listener:
            self.hotkey_listener.stop()
        self.db.close()
        self.root.destroy()

    def run(self):
        self.root.mainloop()


def main():
    app = DictationApp()
    app.run()


if __name__ == "__main__":
    main()
