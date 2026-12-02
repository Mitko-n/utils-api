from __future__ import annotations

import builtins
import csv
import io
from pathlib import Path
from typing import Any, cast

import pytest

from utils_api import CSVReadError, CSVValidationError, CSVWriteError
from utils_api.csv_utils import read_csv_to_list_of_dict, write_list_of_dict_to_csv


def test_read_csv_supports_bom_whitespace_and_text_stream(tmp_path: Path) -> None:
    content = "name,age,note\nAlice, 30,  active \n"
    file_path = tmp_path / "input.csv"
    file_path.write_bytes(("\ufeff" + content).encode("utf-8"))

    expected = [{"name": "Alice", "age": "30", "note": "active "}]
    assert read_csv_to_list_of_dict(file_path) == expected
    assert read_csv_to_list_of_dict(io.StringIO("\ufeff" + content)) == expected


def test_read_csv_returns_empty_list_for_header_only_file(tmp_path: Path) -> None:
    file_path = tmp_path / "headers.csv"
    file_path.write_text("name,age\n", encoding="utf-8")

    assert read_csv_to_list_of_dict(file_path) == []


@pytest.mark.parametrize("content", ["", "\n"])
def test_read_csv_rejects_empty_file_or_missing_headers(tmp_path: Path, content: str) -> None:
    file_path = tmp_path / "empty.csv"
    file_path.write_text(content, encoding="utf-8")

    with pytest.raises(CSVValidationError, match="empty or has no headers"):
        read_csv_to_list_of_dict(file_path)


def test_read_csv_rejects_duplicate_headers(tmp_path: Path) -> None:
    file_path = tmp_path / "duplicate.csv"
    file_path.write_text("name,name\nAlice,Bob\n", encoding="utf-8")

    with pytest.raises(CSVValidationError, match="duplicate headers"):
        read_csv_to_list_of_dict(file_path)


def test_read_csv_normalizes_missing_cells_and_rejects_extra_cells(tmp_path: Path) -> None:
    short_row = tmp_path / "short.csv"
    short_row.write_text("name,age\nAlice\n", encoding="utf-8")
    assert read_csv_to_list_of_dict(short_row) == [{"name": "Alice", "age": ""}]

    long_row = tmp_path / "long.csv"
    long_row.write_text("name\nAlice,extra\n", encoding="utf-8")
    with pytest.raises(CSVValidationError, match="row 2 has more values than headers"):
        read_csv_to_list_of_dict(long_row)


def test_read_csv_reports_missing_and_non_file_paths(tmp_path: Path) -> None:
    with pytest.raises(CSVReadError, match="does not exist"):
        read_csv_to_list_of_dict(tmp_path / "missing.csv")

    with pytest.raises(CSVReadError, match="not a file"):
        read_csv_to_list_of_dict(tmp_path)

    with pytest.raises(CSVValidationError, match="cannot be None"):
        read_csv_to_list_of_dict(cast(Any, None))
    with pytest.raises(CSVValidationError, match="must be string or Path"):
        read_csv_to_list_of_dict(cast(Any, b"not-a-path"))


def test_read_csv_wraps_permission_errors(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    file_path = tmp_path / "restricted.csv"
    file_path.write_text("name\nAlice\n", encoding="utf-8")
    real_open = builtins.open

    def denied_open(path: Any, *args: Any, **kwargs: Any) -> Any:
        if Path(path) == file_path:
            raise PermissionError("access denied")
        return real_open(path, *args, **kwargs)

    monkeypatch.setattr(builtins, "open", denied_open)
    with pytest.raises(CSVReadError, match="access denied"):
        read_csv_to_list_of_dict(file_path)


def test_write_csv_includes_nested_values_and_missing_placeholder(tmp_path: Path) -> None:
    file_path = tmp_path / "nested" / "output.csv"
    rows = [{"id": 1, "user": {"name": "Alice"}}, {"id": 2}]

    write_list_of_dict_to_csv(rows, file_path, include=["id", "user.name"], missing="N/A")

    with file_path.open(encoding="utf-8-sig", newline="") as stream:
        assert list(csv.DictReader(stream)) == [
            {"id": "1", "user.name": "Alice"},
            {"id": "2", "user.name": "N/A"},
        ]


def test_write_csv_excludes_nested_key_without_mutating_input(tmp_path: Path) -> None:
    rows = [{"id": 1, "user": {"name": "Alice", "email": "alice@example.test"}}]
    original = [{"id": 1, "user": {"name": "Alice", "email": "alice@example.test"}}]
    file_path = tmp_path / "excluded.csv"

    write_list_of_dict_to_csv(rows, file_path, exclude=["user.name"])

    with file_path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        assert reader.fieldnames == ["id", "user"]
        row = next(reader)
        assert "name" not in row["user"]
        assert "email" in row["user"]
    assert rows == original


def test_write_csv_empty_data_and_none_values(tmp_path: Path) -> None:
    header_only = tmp_path / "header-only.csv"
    write_list_of_dict_to_csv([], header_only, include=["name", "email"])
    with header_only.open(encoding="utf-8-sig", newline="") as stream:
        assert stream.read() == "name,email\r\n"

    file_path = tmp_path / "none.csv"
    write_list_of_dict_to_csv([{"value": None}, {}], file_path, missing="missing")
    with file_path.open(encoding="utf-8-sig", newline="") as stream:
        assert list(csv.DictReader(stream)) == [{"value": ""}, {"value": "missing"}]


def test_write_csv_rejects_invalid_or_mutually_exclusive_options(tmp_path: Path) -> None:
    file_path = tmp_path / "invalid.csv"
    with pytest.raises(CSVValidationError, match="Cannot use both"):
        write_list_of_dict_to_csv([{"id": 1}], file_path, include=["id"], exclude=["id"])
    with pytest.raises(CSVValidationError, match="must be a list"):
        write_list_of_dict_to_csv(cast(Any, ({"id": 1},)), file_path)
    with pytest.raises(CSVValidationError, match="must be dictionaries"):
        write_list_of_dict_to_csv(cast(Any, [1]), file_path)
    with pytest.raises(CSVValidationError, match="path must be string or Path"):
        write_list_of_dict_to_csv([{"id": 1}], cast(Any, b"invalid-path"))


def test_write_csv_wraps_permission_errors(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    file_path = tmp_path / "restricted.csv"
    real_open = builtins.open

    def denied_open(path: Any, *args: Any, **kwargs: Any) -> Any:
        if Path(path) == file_path:
            raise PermissionError("access denied")
        return real_open(path, *args, **kwargs)

    monkeypatch.setattr(builtins, "open", denied_open)
    with pytest.raises(CSVWriteError, match="access denied"):
        write_list_of_dict_to_csv([{"name": "Alice"}], file_path)
