# Sophos Utilities - Getting Started

[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](../LICENSE)
[![Development Status: Beta 0.9.2](https://img.shields.io/badge/Status-Beta%200.9.2-orange.svg)](https://pypi.org/project/utils-api/)
[![Code Style: Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

Step-by-step onboarding guide for CSV/XML I/O, formatted console reporting, and credential/output-directory helpers with `utils-api`.

---

## 📋 Prerequisites

- **Python**: 3.11+
- **Runtime Dependencies**: `tabulate>=0.9.0`, `xmltodict>=0.13.0`, `dicttoxml>=1.7.16`

---

## 📦 1. Installation

Install in editable mode from the `utils-api/` directory:

```bash
cd utils-api
pip install -e .
```

For development tools (`pytest`, `pytest-cov`, `Pyright`, `ruff`):

```bash
pip install -e ".[dev]"
```

---

## 📄 2. CSV Operations

`read_csv_to_list_of_dict()` reads UTF-8 (with BOM support via `utf-8-sig`) CSV files or text streams into dictionaries of strings. Spaces immediately after delimiters are skipped; trailing spaces are preserved. Duplicate/blank headers and rows with extra values are rejected, while missing cells become empty strings. `write_list_of_dict_to_csv()` supports nested dot-notation keys in `include` and `exclude` and creates parent directories automatically; `None` values are written as empty cells, while absent keys use the `missing` placeholder.

```python
from utils_api import read_csv_to_list_of_dict, write_list_of_dict_to_csv

rows = [
    {"id": 1, "user": {"name": "Alice", "email": "alice@example.com"}, "meta": {"active": True}},
    {"id": 2, "user": {"name": "Bob"}, "meta": {"active": False}},
]

# Flatten nested fields into CSV columns
write_list_of_dict_to_csv(
    rows,
    "out/users_minimal.csv",
    include=["id", "user.name", "user.email", "meta.active"],
    missing="N/A",
)

# Read back as list[dict[str, str]]
loaded = read_csv_to_list_of_dict("out/users_minimal.csv")
```

---

## 🔖 3. XML Operations

XML parsing disables entity expansion explicitly. Documents containing entity declarations fail with a parse error rather than expanding those entities. This does not impose input-size or processing-time limits; validate or bound untrusted XML before parsing.

```python
import xml.etree.ElementTree as ET
from utils_api import read_xml, write_xml

# Write from a dictionary
write_xml({"configuration": {"database": {"host": "localhost", "port": "5432"}}}, "config.xml")

# Write from ElementTree
root = ET.Element("root")
ET.SubElement(root, "child").text = "Hello"
write_xml(root, "output.xml")

# Read XML back as dict
config = read_xml("config.xml")
```

---

## 🎨 4. Pretty Printing & Format Conversion

`print_data()` formats lists and dictionaries as `plain`, `json`, `xml`, `xml_as_json`, or `json_as_xml`, with optional `numbering`, `total`, `title`, and `include`/`exclude` filtering.

```python
from utils_api import print_data

users = [
    {"id": 10, "name": "Alice", "status": {"active": True}},
    {"id": 11, "name": "Bob", "status": {"active": False}},
]

print_data(
    users,
    output_format="json",
    numbering=True,
    total=True,
    include=["id", "name", "status.active"],
    missing="unknown",
    title="Active Users",
)
```

---

## 🔐 5. Credentials & Output Directory Helpers

Use `find_credentials_file()`, `load_ini_profile()`, and `get_output_dir()` to locate `.credentials/config.ini` across ancestor directories, load INI profiles cleanly, and anchor report output paths.

```python
from utils_api import find_credentials_file, get_output_dir, load_ini_profile

config_path = find_credentials_file(start_dir=__file__)
profile = load_ini_profile("firewall", config_path=config_path)
output_dir = get_output_dir(start_dir=__file__, subdir="output", create=True)
```
