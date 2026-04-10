"""Output handling — clipboard copy and auto-paste."""

import platform
import logging
import pyperclip

logger = logging.getLogger(__name__)


def copy_to_clipboard(text: str):
    """Copy text to system clipboard."""
    pyperclip.copy(text)
    logger.info(f"Copied to clipboard ({len(text)} chars)")


def auto_paste(text: str):
    """Copy to clipboard then simulate paste keystroke."""
    copy_to_clipboard(text)
    system = platform.system()
    try:
        if system == "Darwin":
            _paste_macos()
        elif system == "Windows":
            _paste_windows()
        else:
            _paste_linux()
        logger.info("Auto-pasted to focused window")
    except Exception as e:
        logger.warning(f"Auto-paste failed, text is in clipboard: {e}")


def _paste_macos():
    from pynput.keyboard import Controller, Key
    kb = Controller()
    kb.press(Key.cmd)
    kb.press('v')
    kb.release('v')
    kb.release(Key.cmd)


def _paste_windows():
    from pynput.keyboard import Controller, Key
    kb = Controller()
    kb.press(Key.ctrl)
    kb.press('v')
    kb.release('v')
    kb.release(Key.ctrl)


def _paste_linux():
    _paste_windows()  # Same Ctrl+V


def output_text(text: str, mode: str = "clipboard"):
    """Output transcribed text based on configured mode."""
    if mode == "auto_paste":
        auto_paste(text)
    else:
        copy_to_clipboard(text)
