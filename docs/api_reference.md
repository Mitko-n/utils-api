# Sophos Utilities - API Reference

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](../LICENSE)
[![Development Status: Beta 0.9.5](https://img.shields.io/badge/Status-Beta%200.9.5-orange.svg)](https://pypi.org/project/utils-api/)
[![Code Style: Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

Complete technical reference for all public functions, configuration helpers, and exception classes exported by `utils_api`.

---

## 📄 CSV Functions (`csv_utils`)

### `read_csv_to_list_of_dict(csv_file_path: str | Path | TextIO) -> list[dict[str, str]]`
Read a UTF-8 (`utf-8-sig`) CSV file or text stream into dictionaries keyed by column header.
- Spaces immediately after delimiters are skipped; trailing spaces are preserved.
- Duplicate or blank headers and rows with more values than headers raise `CSVValidationError`. Missing cells are returned as empty strings.
- **Raises**: `CSVValidationError` (invalid path, empty file, invalid headers, or row shape), `CSVReadError` (read failure).

### `write_list_of_dict_to_csv(...)`
```python
def write_list_of_dict_to_csv(
    list_of_dict: list[dict[str, Any]],
    csv_file_path: str | Path,
    include: str | Sequence[str] | None = None,
    exclude: str | Sequence[str] | None = None,
    missing: str = "...",
) -> None
```
Write a list of dictionaries to CSV. Supports nested dot-notation keys in `include` and `exclude` (mutually exclusive) and creates parent directories if needed. `None` values are written as empty cells; absent keys use the `missing` placeholder. Other non-string values are stringified by the CSV writer.
- **Raises**: `CSVValidationError`, `CSVWriteError`.

---

## 🔖 XML Functions (`xml_utils`)

### `read_xml(file_path: str | Path) -> dict`
Parse a UTF-8 (`utf-8-sig`) XML file into a Python `dict`.
- **Raises**: `XMLReadError`.

Entity expansion is explicitly disabled during parsing. XML documents containing entity declarations fail with `XMLReadError` rather than expanding those entities. This does not impose input-size or processing-time limits, so callers should validate or bound untrusted XML before parsing.

### `write_xml(data: dict | ET.Element, file_path: str | Path) -> None`
Serialize a `dict` or `xml.etree.ElementTree.Element` to a UTF-8 XML file (without a BOM).
- **Raises**: `XMLDataError`, `XMLWriteError`.

---

## 🎨 Pretty Printing (`printer`)

### `print_data(...)`
```python
type OutputFormat = Literal["plain", "json", "xml", "xml_as_json", "json_as_xml"]

def print_data(
    data: Any,
    output_format: OutputFormat = "plain",
    numbering: bool = False,
    total: bool = False,
    include: str | Sequence[str] | None = None,
    exclude: str | Sequence[str] | None = None,
    missing: str = "...",
    title: str | None = None,
) -> None
```
- **Supported `output_format` values**: `"plain"`, `"json"`, `"xml"`, `"xml_as_json"`, `"json_as_xml"`.
- **Behavior**: Returns early for `None`, `[]`, and `{}`. `include` and `exclude` are mutually exclusive and require `dict` or `list[dict]`.
- **Raises**: `PrintDataError`.

---

## 🔐 Configuration & Path Helpers (`config`)

| Function | Signature | Description |
|---|---|---|
| `find_credentials_file` | `(filename: str = "config.ini", start_dir: str \| Path \| None = None) -> Path` | Walk up ancestor directories from `start_dir` / CWD to locate `.credentials/<filename>` |
| `load_ini_profile` | `(profile: str, config_path: str \| Path \| None = None, *, start_dir: str \| Path \| None = None) -> dict[str, str]` | Load stripped key/value pairs for `profile` from an INI credentials file |
| `get_output_dir` | `(relative_dir: str \| Path \| None = None, *, subdir: str = "output", start_dir: str \| Path \| None = None, create: bool = False) -> Path` | Resolve (and optionally create) an output directory anchored to a script or workspace directory |

---

## 🚨 Exception Hierarchy (`exceptions`)

```text
DataUtilsError
├── CSVError
│   ├── CSVReadError
│   ├── CSVWriteError
│   └── CSVValidationError
├── XMLDataError
│   ├── XMLReadError
│   └── XMLWriteError
└── PrintDataError
```
