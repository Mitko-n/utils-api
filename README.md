# Sophos Utilities - Shared Data, I/O & Config Library

[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](./LICENSE)
[![Development Status: Beta 0.9.2](https://img.shields.io/badge/Status-Beta%200.9.2-orange.svg)](https://pypi.org/project/utils-api/)
[![Code Style: Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

A shared Python 3.11+ utility library for API SDKs, providing data formatting, CSV/XML file I/O, and credential/output-directory configuration helpers.

**Beta 0.9.2 status:** This library is in active development and provided as-is.

---

## 🌟 Key Architecture & Features

`utils_api` centralizes common formatting, file I/O, and workspace configuration discovery across `sfos-api`, `fusion-api`, `fortios-api`, and `netskope-api`.

| Feature | Sophos Utilities (`utils-api`) |
|---|---|
| **CSV Operations** | **Read & write CSV with nested dot-notation filtering** (`read_csv_to_list_of_dict`, `write_list_of_dict_to_csv`) |
| **XML Processing** | **Parse & generate XML as `dict` or `ElementTree`** (`read_xml`, `write_xml`) |
| **Pretty Printing** | **Format data in `plain`, `json`, `xml`, `xml_as_json`, `json_as_xml`** (`print_data`) |
| **Config & Credentials** | **Locate `.credentials/`, load INI profiles & anchor output dirs** (`find_credentials_file`, `load_ini_profile`, `get_output_dir`) |
| **Type Safety** | **Full Python 3.11+ type hints (`py.typed`)** |
| **Error Handling** | **Granular exception hierarchy rooted at `DataUtilsError`** |

---

## 📦 Installation

```bash
pip install utils-api
```

Or install in editable mode for local development:

```bash
git clone https://github.com/Mitko-n/utils-api.git
cd utils-api
pip install -e .
```

---

## 🚀 Quick Start

```python
from utils_api import (
    find_credentials_file,
    get_output_dir,
    load_ini_profile,
    print_data,
    read_csv_to_list_of_dict,
    read_xml,
    write_list_of_dict_to_csv,
)

# --- 1. CSV Operations (with nested dot-notation filtering) ---
data = read_csv_to_list_of_dict("employees.csv")
print_data(data, output_format="json", numbering=True, total=True)

processed_data = [row for row in data if int(row["age"]) > 25]
write_list_of_dict_to_csv(processed_data, "filtered.csv")

# --- 2. XML Operations ---
config = read_xml("config.xml")
print_data(config, output_format="json")

# --- 3. Credentials & Config Helpers ---
credentials_path = find_credentials_file(start_dir=__file__)
profile = load_ini_profile("firewall", config_path=credentials_path)
output_dir = get_output_dir(start_dir=__file__, subdir="output", create=True)
```

---

## 📚 Module & API Organization

| Module | Key Exports | Description |
|---|---|---|
| `csv_utils` | `read_csv_to_list_of_dict`, `write_list_of_dict_to_csv` | UTF-8 BOM CSV I/O with nested dot-notation `include` / `exclude` |
| `xml_utils` | `read_xml`, `write_xml` | Parse and serialize XML from `dict` or `xml.etree.ElementTree.Element` |
| `printer` | `print_data` | Pretty-print collections and payloads (`plain`, `json`, `xml`, `xml_as_json`, `json_as_xml`) |
| `config` | `find_credentials_file`, `load_ini_profile`, `get_output_dir` | `.credentials/` file discovery, INI profile loading, and output directory anchoring |
| `exceptions` | `DataUtilsError`, `CSVError`, `XMLDataError`, `PrintDataError` | Structured exception hierarchy for I/O and formatting errors |

### Practical Usage Patterns

<details>
<summary>CSV with nested keys, formatted reporting, and XML conversion examples</summary>

#### 1) CSV With Nested Keys

```python
from utils_api import write_list_of_dict_to_csv

rows = [
    {"id": 1, "user": {"name": "Alice", "email": "alice@example.com"}, "meta": {"active": True}},
    {"id": 2, "user": {"name": "Bob"}, "meta": {"active": False}},
]

write_list_of_dict_to_csv(
    rows,
    "users_minimal.csv",
    include=["id", "user.name", "user.email", "meta.active"],
    missing="N/A",
)
```

#### 2) `print_data` For Reporting & XML Conversion

```python
from utils_api import print_data

users = [
    {"id": 10, "name": "Alice", "role": "admin", "status": {"active": True}},
    {"id": 11, "name": "Bob", "role": "analyst", "status": {"active": False}},
]

print_data(
    users,
    output_format="json",
    numbering=True,
    total=True,
    include=["id", "name", "status.active"],
    missing="unknown",
    title="Active user report",
)

# XML <-> JSON conversions
print_data("<config><service><host>localhost</host></service></config>", output_format="xml_as_json")
print_data({"config": {"service": {"host": "localhost"}}}, output_format="json_as_xml")
```

#### 3) Behavior Notes

- `include` and `exclude` are mutually exclusive in both `print_data` and `write_list_of_dict_to_csv`.
- `read_csv_to_list_of_dict` and `read_xml` read with UTF-8 BOM support (`utf-8-sig`).
- CSV reads skip spaces immediately after delimiters, preserve trailing spaces, reject duplicate/blank headers and extra row values, and return empty strings for missing cells. CSV writes serialize `None` as an empty cell.
- XML parsing disables entity expansion; documents with entity declarations are rejected rather than expanded. Callers should still bound untrusted XML input size and processing time.
- `print_data` returns early for `None`, `[]`, and `{}`.
- `write_list_of_dict_to_csv` creates parent directories automatically when needed.

#### 4) Exception Hierarchy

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

</details>

---

## 📖 Documentation Index

- [**Getting Started Guide**](./docs/getting_started.md) — Installation, CSV/XML I/O, `print_data` formatting, and credential/config helpers walkthroughs.
- [**API Reference**](./docs/api_reference.md) — Complete technical reference for all exported functions, configuration helpers, and exception classes.
- [**Architecture Overview**](./docs/architecture.md) — Module architecture, data/config pipeline, and design principles.

---

## 🧪 Running Tests & Code Quality

```bash
# Run unit tests and enforce the CI coverage floor
pytest -q --cov=utils_api --cov-report=term-missing --cov-fail-under=85

# Lint with Ruff
ruff check .

# Type checking
pyright
```

---

## 📄 License & Legal Notice

This project (`src/utils_api/`, `README.md`) is licensed under the MIT License — see [LICENSE](./LICENSE) and [NOTICE](./NOTICE) for full details.

- **Trademarks & Non-Affiliation**: `utils-api` is an independent, unofficial utility library and is not affiliated with, endorsed by, or supported by Sophos Ltd. *Sophos* is a trademark of Sophos Ltd.
