# 🎤 Offline AI Dictation Desktop

Beautiful, fully-offline desktop dictation powered by Whisper. Point and dictate anywhere — privacy-first, no internet required.

![Python](https://img.shields.io/badge/python-3.9+-blue) ![License](https://img.shields.io/badge/license-MIT-green) ![Platform](https://img.shields.io/badge/platform-macOS%20%7C%20Windows%20%7C%20Linux-lightgrey)

## ✨ Features

- **🔒 100% Offline** — All processing happens locally. Your voice never leaves your machine.
- **⌨️ Global Hotkey** — Push-to-talk from anywhere with a system-wide keyboard shortcut.
- **📋 Smart Output** — Auto-paste to the focused window or copy to clipboard.
- **🧠 Custom Vocabulary** — Inject domain-specific words for better accuracy.
- **📜 History Panel** — Browse, search, edit, and re-paste recent transcriptions.
- **🎨 Beautiful Dark UI** — Native-feeling Catppuccin-themed interface.
- **⚡ Hardware-Aware** — Auto-selects the best Whisper model for your machine.

## 🚀 Installation

### Prerequisites

- Python 3.9+
- A working microphone
- For audio capture: `pyaudio` or `sounddevice`

### macOS

```bash
# Install system dependencies
brew install portaudio

# Install the app
pip install -e ".[dev]"

# Install audio backend
pip install pyaudio
# OR
pip install sounddevice numpy

# Grant accessibility permissions for global hotkeys
# System Settings → Privacy & Security → Accessibility → Terminal/IDE
```

### Windows

```bash
# Install the app
pip install -e ".[dev]"

# Install audio backend
pip install pyaudio
# OR
pip install sounddevice numpy
```

### Linux

```bash
# Install system dependencies
sudo apt install portaudio19-dev python3-tk

# Install the app
pip install -e ".[dev]"

# Install audio backend
pip install pyaudio
# OR
pip install sounddevice numpy
```

## 📖 Usage

### Launch

```bash
dictation
# or
python -m dictation.app
```

### Global Hotkey

| Platform | Default Hotkey |
|----------|---------------|
| macOS | `Cmd + Shift + D` |
| Windows/Linux | `Ctrl + Shift + D` |

Press the hotkey to start recording. Press again to stop and transcribe.

### Settings

- **Model Size** — `tiny` (fastest) → `large-v3` (most accurate)
- **Language** — ISO code (e.g., `en`, `fr`, `es`, `de`)
- **Output Mode** — Clipboard (copy) or Auto-paste (type into focused app)
- **Custom Vocabulary** — Comma-separated terms for better domain accuracy

### History

- Double-click any entry to copy it to clipboard
- Search through past transcriptions
- Delete individual entries

## 🏗 Architecture

```
dictation/
├── app.py          # Main GUI application (Tkinter)
├── config.py       # Configuration management
├── history.py      # SQLite-backed history
├── hotkeys.py      # Global hotkey capture (pynput)
├── output.py       # Clipboard/auto-paste output
├── recorder.py     # Audio recording
└── transcriber.py  # Whisper transcription engine
```

## 🧪 Testing

```bash
pytest tests/ -v
```

## 📝 Custom Vocabulary

Add domain-specific terms in Settings to improve transcription accuracy:

```
Kubernetes, GPT-4, TradingView, PyTorch, FastAPI
```

These are injected as an initial prompt to Whisper, biasing recognition toward your terminology.

## ⚙️ Configuration

Config is stored at:
- **macOS:** `~/Library/Application Support/OfflineDictation/config.json`
- **Windows:** `%APPDATA%/OfflineDictation/config.json`
- **Linux:** `~/.config/offline-dictation/config.json`

## 🔐 Privacy

- **Zero network calls** — Works in airplane mode
- **No telemetry** — No analytics, no tracking
- **Local storage only** — History stays on your machine
- **Open source** — Audit the code yourself

## License

MIT
