"""Global hotkey listener using pynput."""

import logging
import threading
from typing import Callable, Optional

from pynput import keyboard

logger = logging.getLogger(__name__)


def parse_hotkey(hotkey_str: str):
    """Parse hotkey string like '<cmd>+<shift>+d' into a set of keys."""
    parts = hotkey_str.lower().split("+")
    keys = set()
    for part in parts:
        part = part.strip()
        if part in ("<cmd>", "<command>"):
            keys.add(keyboard.Key.cmd)
        elif part in ("<ctrl>", "<control>"):
            keys.add(keyboard.Key.ctrl)
        elif part in ("<shift>",):
            keys.add(keyboard.Key.shift)
        elif part in ("<alt>", "<option>"):
            keys.add(keyboard.Key.alt)
        elif len(part) == 1:
            keys.add(keyboard.KeyCode.from_char(part))
        else:
            keys.add(keyboard.KeyCode.from_char(part.strip("<>")))
    return keys


class HotkeyListener:
    def __init__(self, hotkey_str: str, on_activate: Callable):
        self.hotkey_str = hotkey_str
        self.target_keys = parse_hotkey(hotkey_str)
        self.on_activate = on_activate
        self._pressed = set()
        self._listener: Optional[keyboard.Listener] = None
        self._lock = threading.Lock()

    def start(self):
        self._listener = keyboard.Listener(
            on_press=self._on_press,
            on_release=self._on_release,
        )
        self._listener.daemon = True
        self._listener.start()
        logger.info(f"Hotkey listener started: {self.hotkey_str}")

    def stop(self):
        if self._listener:
            self._listener.stop()
            logger.info("Hotkey listener stopped")

    def _normalize(self, key):
        """Normalize key for comparison."""
        if hasattr(key, 'char') and key.char:
            return keyboard.KeyCode.from_char(key.char.lower())
        return key

    def _on_press(self, key):
        with self._lock:
            self._pressed.add(self._normalize(key))
            if self.target_keys.issubset(self._pressed):
                self._pressed.clear()
                try:
                    self.on_activate()
                except Exception as e:
                    logger.error(f"Hotkey callback error: {e}")

    def _on_release(self, key):
        with self._lock:
            self._pressed.discard(self._normalize(key))

    def update_hotkey(self, new_hotkey: str):
        self.hotkey_str = new_hotkey
        self.target_keys = parse_hotkey(new_hotkey)
        logger.info(f"Hotkey updated: {new_hotkey}")
