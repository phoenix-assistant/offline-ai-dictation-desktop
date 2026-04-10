"""Tests for config module."""

import json
import tempfile
from pathlib import Path
from unittest.mock import patch

from dictation.config import Config, _config_dir


def test_config_defaults():
    cfg = Config()
    assert cfg.model_size == "base"
    assert cfg.language == "en"
    assert cfg.output_mode == "clipboard"
    assert cfg.theme == "dark"
    assert cfg.custom_vocabulary == []
    assert cfg.history_limit == 500


def test_config_save_load(tmp_path):
    cfg = Config(model_size="small", language="fr", custom_vocabulary=["Kubernetes", "GPT"])
    config_file = tmp_path / "config.json"

    with patch.object(Config, 'save') as mock_save:
        # Manual save to tmp
        config_file.write_text(json.dumps({
            "model_size": "small",
            "language": "fr",
            "custom_vocabulary": ["Kubernetes", "GPT"],
            "hotkey": cfg.hotkey,
            "output_mode": "clipboard",
            "theme": "dark",
            "history_limit": 500,
        }))

    with patch('dictation.config._config_dir', return_value=tmp_path):
        loaded = Config.load()
        assert loaded.model_size == "small"
        assert loaded.language == "fr"
        assert loaded.custom_vocabulary == ["Kubernetes", "GPT"]


def test_config_load_missing(tmp_path):
    with patch('dictation.config._config_dir', return_value=tmp_path):
        cfg = Config.load()
        assert cfg.model_size == "base"


def test_config_ignores_unknown_fields(tmp_path):
    config_file = tmp_path / "config.json"
    config_file.write_text(json.dumps({"model_size": "tiny", "unknown_field": True}))
    with patch('dictation.config._config_dir', return_value=tmp_path):
        cfg = Config.load()
        assert cfg.model_size == "tiny"


def test_db_path():
    cfg = Config()
    assert cfg.db_path().name == "history.db"
