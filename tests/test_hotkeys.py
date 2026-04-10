"""Tests for hotkeys module."""

from pynput import keyboard
from dictation.hotkeys import parse_hotkey, HotkeyListener


def test_parse_hotkey_cmd_shift_d():
    keys = parse_hotkey("<cmd>+<shift>+d")
    assert keyboard.Key.cmd in keys
    assert keyboard.Key.shift in keys
    assert keyboard.KeyCode.from_char("d") in keys


def test_parse_hotkey_ctrl_shift():
    keys = parse_hotkey("<ctrl>+<shift>+d")
    assert keyboard.Key.ctrl in keys
    assert keyboard.Key.shift in keys


def test_parse_hotkey_alt():
    keys = parse_hotkey("<alt>+a")
    assert keyboard.Key.alt in keys
    assert keyboard.KeyCode.from_char("a") in keys


def test_listener_update_hotkey():
    called = []
    listener = HotkeyListener("<cmd>+d", lambda: called.append(1))
    listener.update_hotkey("<ctrl>+<shift>+x")
    assert keyboard.Key.ctrl in listener.target_keys
    assert keyboard.Key.shift in listener.target_keys
