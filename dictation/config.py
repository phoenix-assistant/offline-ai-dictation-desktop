"""Configuration management for dictation app."""

import json
import platform
from pathlib import Path
from dataclasses import dataclass, field, asdict

DEFAULT_HOTKEY = "<cmd>+<shift>+d" if platform.system() == "Darwin" else "<ctrl>+<shift>+d"

def _config_dir() -> Path:
    system = platform.system()
    if system == "Darwin":
        p = Path.home() / "Library" / "Application Support" / "OfflineDictation"
    elif system == "Windows":
        p = Path.home() / "AppData" / "Roaming" / "OfflineDictation"
    else:
        p = Path.home() / ".config" / "offline-dictation"
    p.mkdir(parents=True, exist_ok=True)
    return p


@dataclass
class Config:
    model_size: str = "base"
    language: str = "en"
    hotkey: str = field(default_factory=lambda: DEFAULT_HOTKEY)
    output_mode: str = "clipboard"  # clipboard | auto_paste
    theme: str = "dark"
    custom_vocabulary: list = field(default_factory=list)
    history_limit: int = 500

    @classmethod
    def load(cls) -> "Config":
        path = _config_dir() / "config.json"
        if path.exists():
            data = json.loads(path.read_text())
            return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})
        return cls()

    def save(self):
        path = _config_dir() / "config.json"
        path.write_text(json.dumps(asdict(self), indent=2))

    def db_path(self) -> Path:
        return _config_dir() / "history.db"
