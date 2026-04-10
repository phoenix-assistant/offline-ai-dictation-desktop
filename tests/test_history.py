"""Tests for history module."""

import tempfile
from pathlib import Path

from dictation.history import HistoryDB


def _make_db(tmp_path):
    return HistoryDB(tmp_path / "test.db")


def test_add_and_get(tmp_path):
    db = _make_db(tmp_path)
    db.add("hello world", duration_s=1.5, model="base", language="en")
    entries = db.get_recent()
    assert len(entries) == 1
    assert entries[0].text == "hello world"
    assert entries[0].duration_s == 1.5
    db.close()


def test_search(tmp_path):
    db = _make_db(tmp_path)
    db.add("hello world")
    db.add("goodbye world")
    db.add("hello again")
    results = db.search("hello")
    assert len(results) == 2
    db.close()


def test_delete(tmp_path):
    db = _make_db(tmp_path)
    entry_id = db.add("to delete")
    assert db.count() == 1
    db.delete(entry_id)
    assert db.count() == 0
    db.close()


def test_update_text(tmp_path):
    db = _make_db(tmp_path)
    entry_id = db.add("original")
    db.update_text(entry_id, "updated")
    entries = db.get_recent()
    assert entries[0].text == "updated"
    db.close()


def test_prune(tmp_path):
    db = _make_db(tmp_path)
    for i in range(10):
        db.add(f"entry {i}")
    assert db.count() == 10
    db.prune(keep=5)
    assert db.count() == 5
    # Should keep the newest
    entries = db.get_recent()
    assert "entry 9" in entries[0].text
    db.close()


def test_count(tmp_path):
    db = _make_db(tmp_path)
    assert db.count() == 0
    db.add("one")
    db.add("two")
    assert db.count() == 2
    db.close()


def test_time_str(tmp_path):
    db = _make_db(tmp_path)
    db.add("test")
    entry = db.get_recent()[0]
    assert len(entry.time_str) == 19  # YYYY-MM-DD HH:MM:SS
    db.close()
