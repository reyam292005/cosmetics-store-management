"""Tests for data_manager.py (JSON file reading and writing)."""

import json

import pytest

from data_manager import load_json, save_json


def test_save_then_load_returns_same_data(tmp_path):
    file = tmp_path / "items.json"
    data = [{"id": "A1", "name": "Rose", "qty": 3}]

    save_json(file, data)

    assert load_json(file) == data


def test_load_missing_file_returns_default(tmp_path):
    assert load_json(tmp_path / "missing.json", default=[]) == []


@pytest.mark.parametrize("content", ["", "   ", "\n\n"])
def test_load_empty_file_returns_default(tmp_path, content):
    file = tmp_path / "empty.json"
    file.write_text(content, encoding="utf-8")

    assert load_json(file, default=[]) == []


def test_load_invalid_json_raises_and_keeps_file(tmp_path):
    file = tmp_path / "broken.json"
    file.write_text("{not valid json", encoding="utf-8")

    with pytest.raises(ValueError, match="not valid JSON"):
        load_json(file)

    assert file.read_text(encoding="utf-8") == "{not valid json"


def test_save_creates_missing_folder(tmp_path):
    file = tmp_path / "new_folder" / "items.json"

    save_json(file, [1, 2, 3])

    assert json.loads(file.read_text(encoding="utf-8")) == [1, 2, 3]


def test_save_leaves_no_temporary_files(tmp_path):
    file = tmp_path / "items.json"

    save_json(file, [1])
    save_json(file, [1, 2])

    assert [p.name for p in tmp_path.iterdir()] == ["items.json"]


def test_failed_save_keeps_old_data_and_cleans_up(tmp_path):
    file = tmp_path / "items.json"
    save_json(file, ["old data"])

    with pytest.raises(TypeError):
        save_json(file, [object()])  # not JSON-serializable

    assert load_json(file) == ["old data"]
    assert [p.name for p in tmp_path.iterdir()] == ["items.json"]