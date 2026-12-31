from __future__ import annotations

from pathlib import Path
from uuid import uuid4

import pytest

from utils_api.config import find_credentials_file, get_output_dir, load_ini_profile


def test_find_credentials_file_walks_up_from_directory_or_file(tmp_path: Path) -> None:
    root = tmp_path / "project"
    credentials = root / ".credentials" / "config.ini"
    credentials.parent.mkdir(parents=True)
    credentials.write_text("[service]\nname=utils\n", encoding="utf-8")
    nested = root / "src" / "package"
    nested.mkdir(parents=True)
    source_file = nested / "module.py"
    source_file.write_text("", encoding="utf-8")

    assert find_credentials_file(start_dir=nested) == credentials
    assert find_credentials_file(start_dir=source_file) == credentials


def test_find_credentials_file_raises_when_not_found(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError, match="Could not find"):
        find_credentials_file(filename=f"{uuid4().hex}.ini", start_dir=tmp_path)


def test_load_ini_profile_strips_quotes_and_preserves_unicode(tmp_path: Path) -> None:
    config = tmp_path / "config.ini"
    config.write_text(
        "[service]\nusername = \"Alice\"\npassword = 'secret'\nlabel = café\n",
        encoding="utf-8",
    )

    assert load_ini_profile("service", config) == {
        "username": "Alice",
        "password": "secret",
        "label": "café",
    }


def test_load_ini_profile_reports_missing_file_and_profile(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError, match="Config file not found"):
        load_ini_profile("service", tmp_path / "missing.ini")

    config = tmp_path / "config.ini"
    config.write_text("[service]\nkey=value\n", encoding="utf-8")
    with pytest.raises(ValueError, match="Profile 'other' not found"):
        load_ini_profile("other", config)


def test_get_output_dir_anchors_relative_directory_and_creates_subdir(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = tmp_path / "workspace"
    (root / ".credentials").mkdir(parents=True)
    target = root / "reports"
    target.mkdir()
    nested = target / "scripts"
    nested.mkdir()

    monkeypatch.chdir(nested)
    output = get_output_dir("reports", subdir="output", create=True)

    assert output == target / "output"
    assert output.is_dir()


def test_get_output_dir_can_return_base_or_use_fallback(tmp_path: Path) -> None:
    start_dir = tmp_path / "script.py"
    start_dir.write_text("", encoding="utf-8")
    assert get_output_dir(start_dir=start_dir, subdir="") == tmp_path

    fallback = get_output_dir("missing-relative-dir", start_dir=tmp_path)
    assert fallback == tmp_path / "output"
    assert not (tmp_path / "output").exists()
