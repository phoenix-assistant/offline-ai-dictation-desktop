"""Tests for output module."""

from unittest.mock import patch, MagicMock
from dictation.output import copy_to_clipboard, output_text


def test_copy_to_clipboard():
    with patch('dictation.output.pyperclip') as mock_clip:
        copy_to_clipboard("hello")
        mock_clip.copy.assert_called_once_with("hello")


def test_output_text_clipboard():
    with patch('dictation.output.pyperclip') as mock_clip:
        output_text("test", "clipboard")
        mock_clip.copy.assert_called_once_with("test")


def test_output_text_auto_paste():
    with patch('dictation.output.copy_to_clipboard') as mock_copy:
        with patch('dictation.output._paste_macos'):
            with patch('dictation.output.platform') as mock_platform:
                mock_platform.system.return_value = "Darwin"
                output_text("test", "auto_paste")
                mock_copy.assert_called_once_with("test")
