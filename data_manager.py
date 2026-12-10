"""Low-level JSON file access (no business rules here)."""

import json
import os
import tempfile
from pathlib import Path


def load_json(path, default=None):
    """Read JSON from `path`.

    Returns `default` when the file does not exist or is empty.
    Raises ValueError when the file contains invalid JSON (the file is
    never modified, so the user's data is not lost).
    """
    path = Path(path)
    if not path.exists():
        return default

    text = path.read_text(encoding="utf-8")
    if not text.strip():
        return default

    try:
        return json.loads(text)
    except json.JSONDecodeError as error:
        raise ValueError(f"Data file '{path}' is not valid JSON: {error}") from error


def save_json(path, data):
    """Write `data` as JSON to `path` safely.

    The data is written to a temporary file first and then moved over the
    real file. If anything fails, the old file stays untouched.
    """
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)

    file_descriptor, temp_name = tempfile.mkstemp(
        dir=path.parent, prefix=path.name + ".", suffix=".tmp"
    )
    try:
        with os.fdopen(file_descriptor, "w", encoding="utf-8") as temp_file:
            json.dump(data, temp_file, indent=2, ensure_ascii=False)
        os.replace(temp_name, path)
    except BaseException:
        if os.path.exists(temp_name):
            os.remove(temp_name)
        raise